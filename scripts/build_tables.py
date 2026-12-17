#!/usr/bin/env python3
"""Flatten data/*.json into tables/*.csv. Run from the repo root: python3 scripts/build_tables.py"""
import csv
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "tables")


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def bi(x, lang):
    """Pick one language from a {"zh":..., "en":...} value."""
    if isinstance(x, dict):
        return x.get(lang) or ""
    return x or ""


def date(x):
    return (x or {}).get("date") or "" if isinstance(x, dict) else ""


def join(xs):
    return "; ".join(str(x) for x in (xs or []) if x)


def write(name, header, rows):
    path = os.path.join(OUT, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main():
    os.makedirs(OUT, exist_ok=True)
    models = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(DATA, "models", "*.json")))]
    benches = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(DATA, "benchmarks", "*.json")))]
    orgs = load("orgs.json")
    access = load("access.json")["models"]
    pairs = load("pairings.json")
    cls = load("classification.json")
    stale = load("stale_models.json")["models"]

    npair = {}
    for p in pairs["pairings"]:
        npair[p["model"]] = npair.get(p["model"], 0) + 1

    # models.csv
    rows = []
    for m in models:
        os_ = m.get("open_status") or {}
        td = m.get("training_data") or {}
        a = access.get(m["id"], {})
        rows.append([
            m["id"], bi(m["names"]["display"], "en"), bi(m["names"]["display"], "zh"),
            join(m["names"].get("aliases")), m.get("domain"), join(m.get("domains_secondary")),
            join((m.get("org") or {}).get("names")), join(orgs["model_orgs"].get(m["id"])),
            m.get("org_type"), join(m.get("country")),
            bi(m.get("model_class"), "en"), bi(m.get("model_class"), "zh"),
            m.get("status"), "yes" if m["id"] in stale else "",
            date(m.get("first_release")), date(m.get("latest_update")),
            os_.get("code"), os_.get("weights"), os_.get("code_license"), os_.get("weights_license"),
            a.get("access_type"), a.get("gating"),
            (td.get("a_public") or {}).get("value"), (td.get("b_private_licensed") or {}).get("value"),
            (td.get("c_own_wetlab_for_training") or {}).get("value"), (td.get("d_wetlab_validation_only") or {}).get("value"),
            npair.get(m["id"], 0),
            bi(m.get("one_liner"), "en"), bi(m.get("one_liner"), "zh"),
            (m.get("site_urls") or {}).get("en"), (m.get("site_urls") or {}).get("zh"), m.get("as_of"),
        ])
    write("models.csv", [
        "model_id", "name_en", "name_zh", "aliases", "domain", "domains_secondary",
        "org_names", "org_ids", "org_type", "country", "model_class_en", "model_class_zh",
        "status", "no_substantive_update_2026", "first_release", "latest_update",
        "open_status", "weights_terms", "code_license", "weights_license",
        "access_type", "access_gating",
        "train_public_data", "train_private_or_licensed", "train_own_wetlab", "wetlab_validation_only",
        "n_pairings", "one_liner_en", "one_liner_zh", "site_path_en", "site_path_zh", "as_of",
    ], rows)

    # benchmarks.csv
    rows = []
    for b in benches:
        c = cls["benchmarks"].get(b["id"], {})
        ev = b.get("evidence_level") or {}
        pub = b.get("publisher") or {}
        rk = b.get("ranking") or {}
        n = b.get("n_models_reported") or {}
        rows.append([
            b["id"], b.get("nn"), bi(b["names"]["display"], "en"), bi(b["names"]["display"], "zh"),
            join(b["names"].get("aliases")), b.get("domain"), join(b.get("domains_secondary")),
            b.get("type"), ev.get("primary"), join(ev.get("range")),
            c.get("work"), c.get("task"), c.get("section") or ("stale" if b["id"] not in cls["benchmarks"] else ""),
            len(c.get("protocols") or []),
            join(pub.get("orgs")), pub.get("org_type"), b.get("status"),
            date(b.get("first_release")), date(b.get("latest_update")), date(b.get("next_expected")),
            b.get("wetlab_refresh"), b.get("needs_own_wetlab"),
            rk.get("status"), bi(rk.get("metric"), "en"), rk.get("eval_set"),
            n.get("counted") if isinstance(n, dict) else n,
            bi(b.get("one_liner"), "en"), bi(b.get("one_liner"), "zh"),
            (b.get("site_urls") or {}).get("en"), (b.get("site_urls") or {}).get("zh"), b.get("as_of"),
        ])
    write("benchmarks.csv", [
        "benchmark_id", "nn", "name_en", "name_zh", "aliases", "domain", "domains_secondary",
        "legacy_type", "legacy_evidence_level", "legacy_evidence_level_range",
        "work", "task", "section", "n_protocols",
        "publisher_orgs", "publisher_type", "status",
        "first_release", "latest_update", "next_expected",
        "wetlab_refresh", "needs_own_wetlab",
        "ranking_status", "ranking_metric_en", "ranking_eval_set", "n_models_counted",
        "one_liner_en", "one_liner_zh", "site_path_en", "site_path_zh", "as_of",
    ], rows)

    # protocols.csv + protocol_users.csv
    prow, urow = [], []
    for bid, c in cls["benchmarks"].items():
        for p in c.get("protocols") or []:
            five = p.get("five") or {}
            prow.append([
                bid, p.get("pid"), bi(p.get("name"), "zh"), bi(p.get("name"), "en"),
                p.get("judge"), bi(p.get("isolation"), "zh"), bi(p.get("isolation"), "en"), p.get("n_users"),
                five.get("grade"), five.get("d1"), five.get("d2"), five.get("d3"), five.get("d4"), five.get("d5"),
            ])
            for u in p.get("users") or []:
                urow.append([bid, p.get("pid"), u.get("name"), u.get("subset"), u.get("grade"), join(u.get("sources")), u.get("url")])
    write("protocols.csv", [
        "benchmark_id", "protocol_id", "name_zh", "name_en", "judge", "isolation_zh", "isolation_en", "n_users",
        "five_grade", "d1", "d2", "d3", "d4", "d5",
    ], prow)
    write("protocol_users.csv", ["benchmark_id", "protocol_id", "model_name", "subset", "grade", "sources", "url"], urow)

    # pairings.csv (model x benchmark)
    rows = [[p.get("model"), p.get("benchmark"), p.get("relation"), p.get("source_type"), p.get("confidence"), p.get("evidence_url")]
            for p in pairs["pairings"]]
    write("pairings.csv", ["model_id", "benchmark_id", "relation", "source_type", "confidence", "evidence_url"], rows)

    # orgs.csv + funding_rounds.csv + model_orgs.csv
    orow, frow = [], []
    for oid, o in sorted(orgs["orgs"].items()):
        orow.append([
            oid, o.get("name_en"), o.get("name_zh"), o.get("kind"), o.get("parent"), o.get("hq"), o.get("founded"),
            o.get("total_raised_usd"), o.get("total_raised_basis"),
            o.get("valuation_usd"), o.get("valuation_date"), o.get("valuation_basis"), o.get("ticker"),
            join(bi(i, "en") for i in o.get("investors") or []), o.get("website"), o.get("x"),
            o.get("verification"), o.get("reviewed"),
        ])
        for r in o.get("rounds") or []:
            frow.append([
                oid, r.get("round"), r.get("date"), r.get("amount_usd"), r.get("amount_original"), r.get("post_money_usd"),
                join(bi(i, "en") for i in r.get("lead") or []), r.get("source_type"), r.get("verification"), r.get("source_url"),
            ])
    write("orgs.csv", [
        "org_id", "name_en", "name_zh", "kind", "parent", "hq", "founded",
        "total_raised_usd", "total_raised_basis", "valuation_usd", "valuation_date", "valuation_basis", "ticker",
        "investors", "website", "x", "verification", "reviewed",
    ], orow)
    write("funding_rounds.csv", [
        "org_id", "round", "date", "amount_usd", "amount_original", "post_money_usd", "lead", "source_type", "verification", "source_url",
    ], frow)
    write("model_orgs.csv", ["model_id", "org_id"],
          [[mid, oid] for mid, oids in sorted(orgs["model_orgs"].items()) for oid in oids])

    # model_access_links.csv
    rows = []
    for mid, a in sorted(access.items()):
        for l in a.get("links") or []:
            rows.append([mid, a.get("access_type"), a.get("gating"), l.get("kind"), bi(l.get("label"), "en"), l.get("url"), a.get("unverified")])
    write("model_access_links.csv", ["model_id", "access_type", "gating", "link_kind", "label_en", "url", "unverified"], rows)


if __name__ == "__main__":
    main()
