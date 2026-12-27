"""Read-only LaTeX label, citation and optional Kicho ID comparison. No verdict."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re


def groups(line):
    """Read nested literal TeX groups, ignoring escaped braces."""
    depth = 0
    output = []
    for m in re.finditer(r"\\.|[{}]", line):
        if m[0] == "{":
            if depth == 0:
                start = m.end()
            depth += 1
        elif m[0] == "}":
            depth -= 1
            if depth == 0:
                output.append(line[start:m.start()])
            if depth < 0:
                raise ValueError("unbalanced group")
    if depth:
        raise ValueError("unfinished group")
    return output


def read(path, hashes):
    raw = path.read_bytes()
    hashes[str(path)] = sha256(raw).hexdigest()
    return raw.decode("utf-8-sig")


def edition(paths, hashes, warnings):
    labels, cited, kinds = defaultdict(list), Counter(), {}
    for path in paths:
        for n, row in enumerate(read(path, hashes).splitlines(), 1):
            row = row.lstrip()
            loc = f"{path}:{n}"
            if row.startswith(r"\@input{"):
                warnings.append(f"{loc} verify split inputs and order manually: {row}")
            if row.startswith(r"\newlabel{"):
                try:
                    key, value = groups(row)[:2]
                    # amsart writes dimensions for ToC indentation as pseudo-labels.
                    if re.fullmatch(r"tocindent-?\d+", key) and re.fullmatch(r"-?[\d.]+pt", value):
                        continue
                    parts = groups(value)
                    number, page = parts[:2]
                except ValueError:
                    warnings.append(f"{loc} unreadable label")
                    continue
                if key.endswith("@cref"):
                    match = re.match(r"\[([^\]]+)\]", number)
                    if match:
                        kinds[key[:-5]] = match[1]
                    continue
                kind = parts[3].split(".")[0] if len(parts) > 3 else ""
                labels[key].append(dict(number=number, page=page, kind=kind, at=loc))
            elif row.startswith((r"\abx@aux@cite{", r"\citation{")):
                keys = groups(row)[-1]
                cited.update(k.strip() for k in keys.split(",") if k.strip())
    if not labels:
        warnings.append(f"{paths[0]} no readable labels")
    for key, items in labels.items():
        if key in kinds:
            for item in items:
                item["kind"] = kinds[key]
    return labels, cited


def compare(a, b, listing=False):
    left, ca = a
    right, cb = b
    common = set(left) & set(right)
    lorder = [k for k in left if k in common]
    rorder = [k for k in right if k in common]
    result = {
        "source_labels": len(left), "target_labels": len(right),
        "only_source": {k: v for k, v in left.items() if k not in common},
        "only_target": {k: v for k, v in right.items() if k not in common},
        "duplicates": {name: {k: v for k, v in data.items() if len(v) > 1}
                       for name, data in (("source", left), ("target", right))},
        "order_differences": [[x, y] for x, y in zip(lorder, rorder) if x != y],
        "changes": {k: [left[k][0], right[k][0]] for k in lorder
                    if len(left[k]) == len(right[k]) == 1 and
                    any(left[k][0][f] != right[k][0][f] for f in ("kind", "number"))},
        "citation_counts": [sum(ca.values()), sum(cb.values())],
        "citation_differences": {k: [ca[k], cb[k]] for k in sorted(ca.keys() | cb.keys())
                                 if ca[k] != cb[k]},
    }
    if listing:
        result["locations"] = {k: [left.get(k, []), right.get(k, [])]
                               for k in dict.fromkeys([*left, *right])}
    return result


def compare_adoptions(approved, concordance, hashes):
    manifest = json.loads(read(approved, hashes))
    if not isinstance(manifest, dict) or manifest.get("status") != "approved":
        raise ValueError("use only a fully approved Kicho manifest")
    changes = manifest.get("corrections")
    if not isinstance(changes, list) or not changes or any(
        not isinstance(c, dict) or not isinstance(c.get("id"), str) or not c["id"].strip()
        or c.get("status", "approved") != "approved" for c in changes
    ):
        raise ValueError("incomplete or mixed correction records")
    ids = Counter(c["id"].strip() for c in changes)
    table = csv.reader(io.StringIO(read(concordance, hashes)), delimiter="\t", strict=True)
    header = next(table, [])
    if len(header) < 2 or header[0].strip().casefold() not in {"id", "redline_id", "採用id", "赤字id"}:
        raise ValueError("expected ID or 採用ID in the first TSV header")
    rows = Counter()
    for row in table:
        if not row:
            continue
        if len(row) != len(header) or not row[0].strip() or not any(x.strip() for x in row[1:]):
            raise ValueError(f"unmapped or malformed row {table.line_num}")
        rows[row[0].strip()] += 1
    return {"approved": sum(ids.values()), "mapped": sum(rows.values()),
            "missing": sorted(ids.keys() - rows.keys()), "extra": sorted(rows.keys() - ids.keys()),
            "repeated_ids": sorted(k for k, v in ids.items() if v > 1),
            "repeated_rows": sorted(k for k, v in rows.items() if v > 1)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "target"):
        p.add_argument("--" + arg, type=Path, required=True, action="append")
    p.add_argument("--approved", type=Path)
    p.add_argument("--concordance", type=Path)
    p.add_argument("--list", action="store_true")
    args = p.parse_args()
    if bool(args.approved) != bool(args.concordance):
        p.error("--approved and --concordance must be supplied together")
    hashes, warnings = {}, []
    try:
        if {s.resolve() for s in args.source} & {t.resolve() for t in args.target}:
            warnings.append("source and target share an input file")
        result = compare(edition(args.source, hashes, warnings),
                         edition(args.target, hashes, warnings), args.list)
        if args.approved:
            result["adoptions"] = compare_adoptions(args.approved, args.concordance, hashes)
    except (OSError, ValueError, csv.Error) as exc:
        p.error(str(exc))
    result.update(inputs_sha256=hashes, warnings=warnings, semantic_review="not performed")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
