"""Read-only literal TeX citation occurrences. No inclusion, TeX execution or source verification."""
import argparse
from bisect import bisect_right
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

MASK = re.compile(
    r"\\begin\s*\{(verbatim\*?|comment|minted|lstlisting)\}.*?\\end\s*\{\1\}"
    r"|\\verb\*?([^\w\s])[^\n]*?\2|\\[%\\]|%[^\n]*", re.S)
COMMAND = re.compile(r"\\([a-zA-Z]*[cC]ite[a-zA-Z]*|bibitem)\*?(?![a-zA-Z])")
SIMPLE = {"cite", "citet", "citep", "nocite", "parencite", "textcite", "footcite",
          "autocite", "smartcite", "supercite", "fullcite", "citeauthor", "citetitle",
          "citeyear", "citeyearpar", "footfullcite", "citenum", "citealt", "citealp", "bibitem"}
BIB = re.compile(r"^[ \t]*@([a-zA-Z]+)\s*[{(]\s*([^,\s{}()]+)\s*,", re.M)


def clean(text):
    def blank(m):
        return re.sub(r"[^\n]", " ", m[0])
    text = MASK.sub(blank, text)
    return re.split(r"\\(?:endinput\b|end\s*\{document\})", text, maxsplit=1)[0]


def argument(text, start, opening):
    """Read balanced TeX braces or an optional argument with braced material."""
    i = start
    while i < len(text) and text[i].isspace():
        i += 1
    if text[i:i + 1] != opening:
        return None, start
    first = i + 1
    stack = ["}" if opening == "{" else "]"]
    i += 1
    while i < len(text):
        char = text[i]
        if char == "\\":
            i += 2
            continue
        if char == stack[-1]:
            stack.pop()
            if not stack:
                return text[first:i].strip(), i + 1
        elif char == "{":
            stack.append("}")
        elif char == "[" and stack[-1] == "]":
            stack.append("]")
        i += 1
    raise ValueError("unterminated argument")


def scan(text, name):
    source = clean(text)
    breaks = [m.start() for m in re.finditer("\n", source)]
    rows, warnings = [], []
    for m in COMMAND.finditer(source):
        at = f"{name}:{bisect_right(breaks, m.start()) + 1}"
        cmd = m[1].lower()
        multi = cmd.endswith("s") and cmd[:-1] in SIMPLE
        if cmd not in SIMPLE and not multi:
            warnings.append(f"{at} inspect custom command {m[0]}")
            continue
        cursor = m.end()
        while True:
            notes = []
            try:
                for _ in range(2):
                    note, cursor = argument(source, cursor, "[")
                    if note is None:
                        break
                    notes.append(" ".join(note.split()))
                keys, end = argument(source, cursor, "{")
            except ValueError as exc:
                warnings.append(f"{at} {exc}")
                break
            if keys is None and multi and cursor != m.end() and not notes:
                break
            if not keys or any(x in keys for x in ("\\", "{", "}", "#")):
                warnings.append(f"{at} missing or dynamic key in {m[0]}")
                break
            for key in map(str.strip, keys.split(",")):
                if not key:
                    warnings.append(f"{at} empty key")
                    continue
                rows.append(dict(at=at, command=m[0], kind=cmd, key=key, notes=notes))
            cursor = end
            if not multi:
                break
    return rows, warnings


def inventory(sources, bibs):
    records, warnings, hashes = [], [], {}
    entries = defaultdict(list)

    def read(path):
        raw = path.read_bytes()
        hashes[str(path)] = sha256(raw).hexdigest()
        return raw.decode("utf-8-sig")

    for path in sources:
        rows, issues = scan(read(path), path)
        records.extend(rows)
        warnings.extend(issues)
    for path in bibs:
        text = read(path)
        for m in BIB.finditer(text):
            if m[1].lower() not in {"comment", "string", "preamble"}:
                entries[m[2]].append(f"{path}:{text.count(chr(10), 0, m.start()) + 1}")
    for row in records:
        if row["kind"] == "bibitem":
            entries[row["key"]].append(row["at"])
    uses = [v for v in records if v["kind"] not in {"bibitem", "nocite"}]
    keys = {v["key"] for v in uses}
    return {"inputs_sha256": hashes, "occurrences": len(uses), "cited_keys": len(keys),
            "uses": uses, "nocite": [v for v in records if v["kind"] == "nocite"],
            "bibliography": dict(entries),
            "missing_keys": sorted(keys - entries.keys()) if entries or bibs else None,
            "duplicate_keys": sorted(k for k, v in entries.items() if len(v) > 1),
            "warnings": warnings, "source_review": "not performed"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sources", nargs="+", type=Path)
    p.add_argument("--bib", action="append", type=Path, default=[])
    args = p.parse_args()
    try:
        print(json.dumps(inventory(args.sources, args.bib), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
