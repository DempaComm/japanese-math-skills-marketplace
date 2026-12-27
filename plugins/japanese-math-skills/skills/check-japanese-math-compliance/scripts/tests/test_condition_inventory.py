"""Regression examples for the literal TeX condition inventory. Run with python3 -B."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from condition_inventory import inventory


class Conditions(unittest.TestCase):
    def scan(self, text, *pairs):
        with tempfile.TemporaryDirectory() as tmp:
            src, aux = (Path(tmp) / name for name in ("main.tex", "main.aux"))
            src.write_text(text, encoding="utf-8")
            aux.write_text("\n".join(r"\newlabel{%s}{{{%s}}{1}{}{Item.%d}{}}" % (key, code, i)
                                     for i, (key, code) in enumerate(pairs, 1)), encoding="utf-8")
            return inventory([src], [aux] if pairs else [])

    def test_lists_on_the_same_line(self):
        src = (r"\begin{enumerate}[outer]\item\label{item:1} a"
               r"\begin{enumerate}[avoid]\item\label{cond:f} b\end{enumerate}"
               r"\item\label{item:2} c\end{enumerate}\eqref{cond:f}")
        items, _, uses, flags = self.scan(src, ("item:1", "A1"), ("cond:f", "AF"), ("item:2", "A2"))
        self.assertEqual(flags, [])
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0][0], items[2][0])
        self.assertNotEqual(items[0][0], items[1][0])
        self.assertEqual(len(uses["cond:f"]), 1)

    def test_item_and_reference_parentheses(self):
        src = r"\begin{enumerate}[avoid]\item\label{cond:f} a\end{enumerate}"
        for command, code, valid in [(r"\eqref", "AF", True), (r"\ref", "(AF)", True),
                                     (r"\eqref", "(AF)", False), (r"\ref", "AF", False)]:
            with self.subTest(command=command, code=code):
                flags = self.scan(src + command + "{cond:f}", ("cond:f", code))[3]
                self.assertEqual(not flags, valid)

    def test_cref_range_endpoints_and_missing_second_target(self):
        src = (r"\begin{enumerate}\item\label{cond:a}a"
               r"\item\label{cond:b}b\item\label{cond:c}c\end{enumerate}")
        for cmd in (r"\crefrange", r"\Crefrange*", r"\crefrange*", r"\Crefrange"):
            uses, flags = self.scan(src + cmd + "{cond:a}\n {cond:c}")[2:]
            self.assertEqual(set(uses), {"cond:a", "cond:c"})
            self.assertEqual(flags, [])
        flags = self.scan(src + r"\crefrange{cond:a}{cond:absent}")[3]
        self.assertTrue(any("cond:absent" in s for _, s in flags))
        self.assertEqual(self.scan(src + r"% \crefrange{cond:a}{cond:absent}")[3], [])

    def test_statement_and_prose(self):
        bullets = r"\begin{itemize}\item x\end{itemize}"
        self.assertFalse(self.scan(bullets)[3])
        self.assertFalse(self.scan("% " + bullets + "\n")[3])
        for src in (r"\begin{definition}" + bullets + r"\end{definition}",
                    r"\emph{条件} (AF)" + bullets, "第一の条件", "the second condition"):
            with self.subTest(src=src):
                self.assertTrue(self.scan(src)[3])

    def test_wrong_series_and_missing_targets(self):
        series = r"\begin{enumerate}\item\label{item:1} x\item\label{item:2} y\end{enumerate}"
        for left, right in [("1", "2"), ("A1", "A1"), ("A1", "A3"), ("A1", "B1")]:
            with self.subTest(left=left, right=right):
                self.assertTrue(self.scan(series, ("item:1", left), ("item:2", right))[3])
        for src in (series.replace(r"\label{item:1}", ""), series + r"\eqref{cond:unknown}"):
            self.assertTrue(self.scan(src)[3])


if __name__ == "__main__":
    unittest.main()
