#!/usr/bin/env python3
"""Merge TAGS.md and FabaForge figures.csv into one OpenFable registry.

Usage:
  python3 merge_registry.py TAGS.md figures.csv > registry.json
  python3 merge_registry.py TAGS.md figures.csv 0017 0072 > registry.json
"""
import csv
import json
import re
import sys
from pathlib import Path

# Pictures by character id, cover first. Links to the product photos on myfaba.it.
COVERS = json.loads(Path(__file__).with_name("covers.json").read_text(encoding="utf-8"))

# For figures without a photo. Older OpenFable versions crash on entries with no picture at all.
NO_PICTURE = "https://raw.githubusercontent.com/dolcetheleche/openfableplus/main/static/no-picture.png"

ROW = re.compile(
    r"^\|\s*(\d{4})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*(\d{14})\s*\|"
)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def payload_for(fid):
    return f"02190530{fid}00"


def load_md(path):
    # key: (id, language) -> entry dict
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = ROW.match(line)
            if m:
                fid, lang, name, sku, payload = m.groups()
                out[(fid, lang)] = {
                    "name": name, "sku": sku, "payload": payload,
                }
    return out


def load_csv(path):
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            fid = r["id"].strip()
            lang = r["language"].strip()
            out[(fid, lang)] = {
                "name": r["name"].strip(),
                "sku": r["sku"].strip(),
                "payload": payload_for(fid),
            }
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    md_path, csv_path = sys.argv[1], sys.argv[2]
    wanted = set(sys.argv[3:])

    md = load_md(md_path)
    cs = load_csv(csv_path)

    # TAGS.md is the base. CSV-only entries are added.
    merged = dict(md)
    added = []
    for key, entry in cs.items():
        if key not in merged:
            merged[key] = entry
            added.append(key[0])

    characters = []
    for (fid, lang), e in sorted(merged.items(), key=lambda kv: (int(kv[0][0]), kv[0][1])):
        if wanted and fid not in wanted:
            continue
        char_id = f"faba-{fid}-{slug(lang)}"
        images = COVERS.get(char_id, [NO_PICTURE])
        characters.append({
            "id": char_id,
            "name": e["name"],
            "description": f"FABA figure {fid} ({lang})" + (f". SKU: {e['sku']}" if e["sku"] else ""),
            "preview_image": images[0],
            "gallery_images": images,
            "nfc_payload": e["payload"],
            "models_3d": [],
        })

    print(f"Entries: {len(characters)} (CSV-only added: {', '.join(added) or 'none'})",
          file=sys.stderr)

    registry = {
        "meta": {
            "name": "FABA Figures (merged)",
            "version": "1.2.1",
            "maintainer": "dolcetheleche",
        },
        "characters": characters,
    }
    print(json.dumps(registry, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
