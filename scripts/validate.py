#!/usr/bin/env python3
"""Validate data/ and check that tables/ is up to date. Exits non-zero on any error.

Usage: python3 scripts/validate.py
"""
import filecmp
import glob
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
errors = []
notes = []  # known gaps that do not fail the check


def err(msg):
    errors.append(msg)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:  # invalid JSON is the most common contributor mistake
        err(f"{os.path.relpath(path, ROOT)}: not valid JSON ({e})")
        return None


def records(sub, prefix, kind):
    out, keysets = {}, {}
    for p in sorted(glob.glob(os.path.join(DATA, sub, "*.json"))):
        rel = os.path.relpath(p, ROOT)
        d = load(p)
        if d is None:
            continue
        rid = d.get("id")
        if rid != os.path.basename(p)[:-5]:
            err(f"{rel}: id {rid!r} does not match the file name")
        if not str(rid).startswith(prefix):
            err(f"{rel}: id must start with {prefix!r}")
        if d.get("kind") != kind:
            err(f"{rel}: kind must be {kind!r}")
        for k in ("names", "domain", "sources", "as_of"):
            if not d.get(k):
                err(f"{rel}: missing {k}")
        for s in d.get("sources") or []:
            if not str(s.get("url", "")).startswith(("http://", "https://")):
                err(f"{rel}: source url is not http(s): {s.get('url')!r}")
        keysets.setdefault(frozenset(d), []).append(rel)
        out[rid] = d
    if len(keysets) > 1:
        common = max(keysets, key=lambda k: len(keysets[k]))
        for ks, files in keysets.items():
            if ks != common:
                diff = sorted(ks ^ common)
                err(f"{files[0]} (+{len(files) - 1} more): field set differs from the other records: {diff}")
    return out


def main():
    models = records("models", "model-", "model")
    benches = records("benchmarks", "bench-", "benchmark")

    for mid, m in models.items():
        for b in m.get("benchmarks_reported") or []:
            if b.get("benchmark_id") not in benches:
                err(f"{mid}: benchmarks_reported references unknown {b.get('benchmark_id')!r}")
    for bid, b in benches.items():
        for m in b.get("models_reported") or []:
            if m.get("model_id") not in models:
                err(f"{bid}: models_reported references unknown {m.get('model_id')!r}")

    pairs = load(os.path.join(DATA, "pairings.json")) or {}
    seen = set()
    for p in pairs.get("pairings", []):
        key = (p.get("model"), p.get("benchmark"))
        if key[0] not in models or key[1] not in benches:
            err(f"pairings.json: unknown id in {key}")
        if key in seen:
            err(f"pairings.json: duplicate pairing {key}")
        seen.add(key)
        if not str(p.get("evidence_url", "")).startswith(("http://", "https://")):
            notes.append(f"pairings.json: {key} has no evidence_url")

    orgs = load(os.path.join(DATA, "orgs.json")) or {}
    for mid, oids in orgs.get("model_orgs", {}).items():
        if mid not in models:
            err(f"orgs.json: model_orgs references unknown model {mid!r}")
        for oid in oids:
            if oid not in orgs.get("orgs", {}):
                err(f"orgs.json: {mid} references unknown org {oid!r}")

    access = (load(os.path.join(DATA, "access.json")) or {}).get("models", {})
    for mid in sorted(set(access) - set(models)):
        err(f"access.json: unknown model {mid!r}")
    for mid in sorted(set(models) - set(access)):
        err(f"access.json: no entry for {mid!r}")

    cls = (load(os.path.join(DATA, "classification.json")) or {}).get("benchmarks", {})
    for bid in sorted(set(cls) - set(benches)):
        err(f"classification.json: unknown benchmark {bid!r}")
    stale = (load(os.path.join(DATA, "stale_models.json")) or {}).get("models", {})
    for mid in sorted(set(stale) - set(models)):
        err(f"stale_models.json: unknown model {mid!r}")

    if not errors:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_tables.py"), tmp],
                           check=True, stdout=subprocess.DEVNULL)
            for name in sorted(os.listdir(tmp)):
                cur = os.path.join(ROOT, "tables", name)
                if not os.path.exists(cur) or not filecmp.cmp(os.path.join(tmp, name), cur, shallow=False):
                    err(f"tables/{name} is out of date: run python3 scripts/build_tables.py and commit the result")

    if errors:
        print(f"{len(errors)} problem(s):")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    if notes:
        print(f"note: {len(notes)} pairing(s) have no evidence_url yet (new pairings must include one)")
    print(f"OK: {len(models)} models, {len(benches)} benchmarks, {len(seen)} pairings, "
          f"{len(orgs.get('orgs', {}))} organizations")


if __name__ == "__main__":
    main()
