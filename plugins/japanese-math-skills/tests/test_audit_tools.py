"""Offline checks on invented TeX, bibliography and revision data."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
for skill in ("audit-math-translation", "audit-math-citations"):
    sys.path.insert(0, str(SKILLS / skill / "scripts"))
from compare_editions import compare, compare_adoptions, edition
from citation_inventory import inventory


class AuditTools(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def file(self, name, source):
        p = self.root / name
        p.write_text(source, encoding="utf-8")
        return p

    def test_aux_differences_even_when_counts_agree(self):
        left = self.file("a.aux", r"""\newlabel{x}{{1}{2}{name {inner}}{theorem.1}{}}
\newlabel{x@cref}{{[lemma][1][]1}{[1][2][]2}{}{}{}}
\newlabel{y}{{2}{3}}
\newlabel{z}{{3}{4}}
\citation{k,l}""")
        right = self.file("b.aux", r"""\newlabel{y}{{2}{8}}
\newlabel{x}{{1}{2}{}{theorem.1}{}}
\newlabel{extra}{{4}{9}}
\abx@aux@cite{0}{l}
\abx@aux@cite{0}{l}""")
        warnings = []
        report = compare(edition([left], {}, warnings), edition([right], {}, warnings))
        self.assertEqual(warnings, [])
        self.assertEqual(report["source_labels"], report["target_labels"])
        self.assertEqual(set(report["only_source"]), {"z"})
        self.assertEqual(set(report["only_target"]), {"extra"})
        self.assertEqual(set(report["changes"]), {"x"})
        self.assertEqual(report["citation_differences"], {"k": [1, 0], "l": [1, 2]})
        self.assertEqual(len(report["order_differences"]), 2)

    def test_aux_never_follows_inputs_and_does_not_silently_drop_errors(self):
        aux = self.file("test.aux", r"""\@input{missing.aux}
\newlabel{x}{{4}{5}}
\newlabel{x}{{6}{7}}
\newlabel{broken}{{4}
\newlabel{tocindent-1}{0pt}""")
        warnings = []
        data = edition([aux], {}, warnings)
        self.assertEqual(len(warnings), 2)
        self.assertEqual(len(compare(data, data)["duplicates"]["source"]["x"]), 2)

    def test_ids_check_missing_extra_duplicate_and_reject_pending(self):
        m = self.file("manifest.json", json.dumps({"status": "approved",
                      "corrections": [{"id": "r1"}, {"id": "r2"}]}))
        t = self.file("map.tsv", "ID\ttarget\nr1\t1\nr1\t2\nr3\t3\n")
        d = compare_adoptions(m, t, {})
        self.assertEqual((d["missing"], d["extra"], d["repeated_rows"]), (["r2"], ["r3"], ["r1"]))
        m.write_text('{"status": "pending"}')
        with self.assertRaises(ValueError):
            compare_adoptions(m, t, {})

    def test_occurrences_notes_and_bibliography(self):
        source = self.file("test.tex", r"""% \cite{ignore}
\parencite[see][Thm.~{[A]}]{a,b} \verb|\cite{i}| \nocite{*}
\cites[p.~3]{a}[p.~4]{missing}
\bibitem[XYZ]{b} An entry.
\begin{verbatim}\cite{not-prose}\end{verbatim}
\customcite{unknown}\end{document}\cite{end}""")
        bib = self.file("refs.bib", "@article{a,\n}\n@book(b,\n)\n")
        d = inventory([source], [bib])
        self.assertEqual(d["occurrences"], 4)
        self.assertEqual(d["uses"][1]["notes"], ["see", "Thm.~{[A]}"])
        self.assertEqual(d["uses"][2]["notes"], ["p.~3"])
        self.assertEqual(d["duplicate_keys"], ["b"])
        self.assertEqual(d["missing_keys"], ["missing"])
        self.assertEqual(d["nocite"][0]["key"], "*")
        self.assertEqual(len(d["warnings"]), 1)

    def test_checklist_has_shared_rules_and_one_language_rule(self):
        expected = """
        scope.local structure.results structure.numbering structure.conditions
        structure.order structure.terms proof.form proof.steps
        proof.referents proof.probability proof.optimization style.voice
        notation.metric notation.closure notation.indices notation.scale
        notation.hierarchy notation.consistency sources.citations sources.statements
        layout.tex regression.uses regression.translation
        """.split()
        path, = SKILLS.glob("write-*/references/mandatory-rules.md")
        expected.append("style.endings" if "write-japanese-math" in path.parts else "style.assumptions")
        rules = re.findall(r"^- \*\*([a-z]+\.[a-z-]+)\*\* .+$", path.read_text(encoding="utf-8"), re.M)
        self.assertCountEqual(rules, expected)


if __name__ == "__main__":
    unittest.main()
