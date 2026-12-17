#!/usr/bin/env python3
"""Import a snapshot exported by the site build into data/, then normalize it.

Usage: python3 scripts/import_snapshot.py <export_dir>

<export_dir> must contain models/, benchmarks/, pairs_v2.json, team.json,
access.json, v8_classification.json and stale_models.json.
Fields that only make sense inside the site build are dropped.
Run scripts/build_tables.py and scripts/validate.py afterwards.
"""
import glob
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
TOP = {
    "pairs_v2.json": "pairings.json",
    "team.json": "orgs.json",
    "access.json": "access.json",
    "v8_classification.json": "classification.json",
    "stale_models.json": "stale_models.json",
}
DROP = ("global_entity", "global_entity_null_reason")


def dump(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def clean(rec):
    for k in DROP:
        rec.pop(k, None)
    if isinstance(rec.get("org"), dict):
        rec["org"].pop("global_entity_ids", None)
    if isinstance(rec.get("site_urls"), dict):
        rec["site_urls"] = {"en": rec["site_urls"].get("en")}
    return rec


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    for sub in ("models", "benchmarks"):
        out = os.path.join(DATA, sub)
        shutil.rmtree(out, ignore_errors=True)
        os.makedirs(out)
        for p in sorted(glob.glob(os.path.join(src, sub, "*.json"))):
            with open(p, encoding="utf-8") as f:
                dump(clean(json.load(f)), os.path.join(out, os.path.basename(p)))
    for a, b in TOP.items():
        with open(os.path.join(src, a), encoding="utf-8") as f:
            dump(json.load(f), os.path.join(DATA, b))
    print("imported into", DATA)


if __name__ == "__main__":
    main()
