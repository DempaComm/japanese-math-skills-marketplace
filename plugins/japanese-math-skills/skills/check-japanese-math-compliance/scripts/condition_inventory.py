#!/usr/bin/env python3
"""List candidate condition-label mistakes in explicit TeX inputs, without writes.

Run on the active source files in reading order. Repeat --aux for included files.
Literal TeX only. Macros, custom environments, verbatim, rendered links, logical
roles and the freshness of a build require review. There is no pass verdict.
"""
import argparse
from bisect import bisect_right
import re
from collections import defaultdict
from pathlib import Path

STATEMENT = r"theorem|lemma|proposition|corollary|definition|thm|lem|prop|cor|defn"
TOKENS = re.compile(
    r"\\(begin|end)\s*\{(" + STATEMENT + r"|enumerate|itemize|description)\*?\}"
    r"(?:\s*\[([^\]]*)\])?"
    r"|\\(item)(?![a-zA-Z])(?:\s*\[[^\]]*\])?(?:\s*\\label\s*\{([^{}]+)\})?"
    r"|\\(eqref|ref|[cC]ref)\*?\s*\{([^{}]+)\}"
    r"|\\([cC]refrange)\*?\s*\{([^{}]+)\}\s*\{([^{}]+)\}"
    r"|(第[一二三四五六七八九十0-9]+の条件|\bthe (?:first|second|third) condition\b)"
)
AUX = re.compile(r"\\newlabel\{([^{}]+)\}\s*\{\{(\{?\(?[A-Za-z0-9.]+\)?\}?)\}")
LISTS = {"enumerate", "itemize", "description"}


def inventory(paths, aux):
    items, refs, flags = [], [], []
    labels = defaultdict(list)
    for path in aux:
        for name, value in AUX.findall(path.read_text(encoding="utf-8")):
            labels[name].append(value.strip("{}"))
    stack = []
    for path in paths:
        src = re.sub(r"(?<!\\)%[^\n]*", "", path.read_text(encoding="utf-8"))
        breaks = [m.start() for m in re.finditer("\n", src)]
        for m in TOKENS.finditer(src):
            line = bisect_right(breaks, m.start())
            col = m.start() - (breaks[line - 1] if line else -1)
            pos = f"{path}:{line + 1}:{col}"
            op, env, opt, item, name, ref, keys, span, left, right, ordinal = m.groups()
            if op == "begin":
                if env == "itemize":
                    lead = src[max(0, m.start() - 320):m.start()].rstrip().split("\n\n")[-1]
                    if any(t not in LISTS for t, _ in stack):
                        flags.append((pos, "bullets in statement"))
                    elif re.search(r"[(（](?:[A-Z]{2,}|[A-Z]+[0-9]+)[)）]"
                                   r"|\\(?:emph|textbf)\{[^}]+\}\s*を満たす"
                                   r"|\b(?:following|named) condition\b", lead):
                        flags.append((pos, "possible named condition followed by bullets"))
                if env == "enumerate" and re.search(r"\b(resume|start)\b", opt or ""):
                    flags.append((pos, "check series continuation"))
                stack.append((env, pos))
            elif op == "end":
                if stack and stack[-1][0] == env:
                    stack.pop()
                else:
                    flags.append((pos, "unmatched end " + env))
            elif ordinal:
                flags.append((pos, "ordinal reference " + ordinal))
            elif span:
                # A range cites two explicit endpoints. Do not invent intervening labels.
                refs.extend((key.strip(), span, pos) for key in (left, right))
            elif ref:
                refs.extend((k.strip(), ref, pos) for k in keys.split(","))
            elif item:
                parent = next(((t, p) for t, p in reversed(stack) if t in LISTS), None)
                if parent and parent[0] == "enumerate":
                    items.append((parent[1], name, pos))
                elif name and name.startswith(("item:", "cond:")):
                    flags.append((pos, "condition label outside enumerate " + name))
    for env, pos in stack:
        flags.append((pos, "unclosed " + env))

    names, codes, series, prefixes = {}, {}, {}, set()
    uses = defaultdict(list)
    for group, name, pos in items:
        if not name:
            flags.append((pos, "item lacks adjacent label"))
            continue
        if name in names:
            flags.append((pos, f"duplicate label {name} at {names[name]}"))
        names[name] = pos
        if not aux:
            continue
        if len(labels[name]) != 1:
            flags.append((pos, f"missing, repeated or unreadable aux label {name}"))
            continue
        code = labels[name][0].strip("()")
        if code in codes:
            flags.append((pos, f"reused code {code} at {codes[code]}"))
        codes[code] = pos
        match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)?", code)
        if not match:
            flags.append((pos, f"check condition code {code}"))
            continue
        prefix, number = match.groups()
        if group in series:
            prev, count = series[group]
            if not number or prefix != prev or int(number) != count + 1 or count == 0:
                flags.append((pos, f"check grouping or order at {code}"))
        elif number and (number != "1" or prefix in prefixes):
            flags.append((pos, f"check continuation or reused prefix {code}"))
        if number:
            prefixes.add(prefix)
        series[group] = (prefix, int(number or 0))
    for key, cmd, pos in refs:
        if key not in names:
            if key.startswith(("item:", "cond:")):
                flags.append((pos, "no matching item in supplied sources " + key))
            continue
        uses[key].append(pos)
        if len(labels[key]) == 1:
            wrapped = labels[key][0].startswith("(")
            if cmd in {"ref", "eqref"} and (cmd == "eqref") == wrapped:
                flags.append((pos, f"check parentheses for {cmd} and {key}"))
    return items, labels, uses, flags


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sources", type=Path, nargs="+")
    p.add_argument("--aux", type=Path, action="append", default=[])
    p.add_argument("--list", action="store_true", help="include item and reference locations")
    args = p.parse_args()
    items, labels, uses, flags = inventory(args.sources, args.aux)
    if args.list:
        for group, name, pos in items:
            print(pos, "group=" + group, name or "?", ",".join(labels[name]) or "?", *uses[name])
    for pos, message in flags:
        print(f"{pos}: {message}")
    print(f"items={len(items)} references={sum(map(len, uses.values()))} candidates={len(flags)}"
          f" aux_files={len(args.aux)}. Review source and output manually.")


if __name__ == "__main__":
    main()
