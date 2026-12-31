#!/usr/bin/env python3
"""Compare TAGS.md with FabaForge figures.csv by ID, name, SKU and language.

Usage: python3 compare_figures.py TAGS.md figures.csv
"""
import csv
import re
import sys

ROW = re.compile(
    r"^\|\s*(\d{4})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*(\d{14})\s*\|"
)


def load_md(path):
    rows = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = ROW.match(line)
            if m:
                fid, lang, name, sku, _ = m.groups()
                rows.setdefault(fid, []).append((name, sku, lang))
    return rows


def load_csv(path):
    rows = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["id"].strip(), []).append(
                (r["name"].strip(), r["sku"].strip(), r["language"].strip())
            )
    return rows


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    md = load_md(sys.argv[1])
    cs = load_csv(sys.argv[2])

    only_md = sorted(set(md) - set(cs))
    only_cs = sorted(set(cs) - set(md))
    print("Only in TAGS.md:", ", ".join(only_md) or "none")
    print("Only in FabaForge CSV:", ", ".join(only_cs) or "none")

    diffs = 0
    for fid in sorted(set(md) & set(cs)):
        if sorted(md[fid]) != sorted(cs[fid]):
            diffs += 1
            print(f"\nDIFF {fid}")
            print(f"  TAGS.md: {sorted(md[fid])}")
            print(f"  CSV:     {sorted(cs[fid])}")
    print(f"\nIDs with differences in both files: {diffs}")


if __name__ == "__main__":
    main()

