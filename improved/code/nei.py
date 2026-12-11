"""Negative Exposure Index (Tables 6 and 7 of Baslandze et al., NBER WP 34984, March 2026)
computed from the coded answers in the authors' public dashboard file.

Written from the paper by the project's improvement agent; the authors published no code.
Usage: python3 nei.py --dashboard PATH --out DIR [switches]; see README.md.
"""
import argparse, collections, csv, json, os, sys

# Dashboard sector name -> name printed in Table 7 (TXT lines 1938 to 1977)
SECTOR_NAMES = {
    "Information": "Information",
    "Transportation and warehousing": "Transportation and Warehousing",
    "Professional and business services": "Professional and Business Services",
    "Health care and social assistance": "Health Care and Social Assistance",
    "Other services (except government)": "Other Services Except Government",
    "Construction": "Construction",
    "Leisure and hospitality": "Leisure and Hospitality",
    "Real estate and rental and leasing": "Real Estate and Rental and Leasing",
    "Manufacturing": "Manufacturing",
    "Finance and insurance": "Finance and Insurance",
    "Retail and wholesale trade": "Retail and Wholesale Trade",
    "Mining and utilities": "Mining and Utilities",
    "Educational services": "Educational Services",
}


def load_dashboard(path):
    """Return the DATA object embedded in the dashboard HTML."""
    text = open(path, encoding="utf-8").read()
    key = "const DATA = "
    i = text.index(key) + len(key)
    obj, _ = json.JSONDecoder().raw_decode(text[i:])
    return obj


def firms(data, sample="all"):
    """One record per response: id, sector, groups replaced, groups enhanced, hidden flag."""
    hidden = set(map(str, data.get("hidden_response_ids", [])))
    out = []
    for rid, v in data["responses"].items():
        h = str(rid) in hidden
        if sample == "panel" and h:
            continue
        out.append(dict(id=str(rid), sector=v["sector"], rep=set(v["jobs_replaced"]),
                        enh=set(v["jobs_enhanced"]), task_rep=set(v["tasks_replaced"]),
                        task_enh=set(v["tasks_enhanced"]), no_rep=v["no_replacement"], hidden=h))
    return out


def tag(f, both):
    """Firm x group tags after the rule for a group named under both questions.
    both = 'replace' (footnote 18: counted as replacement), 'count-both', 'drop'."""
    rep, enh = set(f["rep"]), set(f["enh"])
    common = rep & enh
    if both == "replace":
        enh -= common
    elif both == "drop":
        rep -= common
        enh -= common
    elif both != "count-both":
        raise ValueError(both)
    return rep, enh


def table6(fs, both="replace", threshold=20, threshold_before=False):
    rm, em = collections.Counter(), collections.Counter()
    rm0, em0 = collections.Counter(), collections.Counter()
    for f in fs:
        rep, enh = tag(f, both)
        for g in rep: rm[g] += 1
        for g in enh: em[g] += 1
        for g in f["rep"]: rm0[g] += 1
        for g in f["enh"]: em0[g] += 1
    rows = []
    for g in sorted(set(rm) | set(em)):
        mentions = (rm0[g] + em0[g]) if threshold_before else (rm[g] + em[g])
        if mentions < threshold:
            continue
        nei = rm[g] / em[g] if em[g] else float("nan")
        rows.append(dict(group=g, RM=rm[g], EM=em[g], mentions=mentions, NEI=nei))
    rows.sort(key=lambda r: -r["NEI"])
    return rows


def table7(fs, both="replace", level="firms"):
    """Share of firms exposed and the index by sector. level = 'firms' (default: a firm counts once
    as replacing if it names any group replaced, once as enhancing if it names any group enhanced
    that it does not also name as replaced) or 'pairs' (firm x group mentions)."""
    by = collections.defaultdict(list)
    for f in fs:
        by[f["sector"]].append(f)
    rows = []
    for s, L in by.items():
        if s not in SECTOR_NAMES:
            continue
        exposed = sum(1 for f in L if f["rep"] or f["enh"])
        rm = em = 0
        for f in L:
            rep, enh = tag(f, both)
            if level == "pairs":
                rm += len(rep); em += len(enh)
            else:
                rm += bool(rep); em += bool(enh)
        rows.append(dict(sector=SECTOR_NAMES[s], firms=len(L), exposed=exposed,
                         share_exposed=exposed / len(L), RM=rm, EM=em,
                         NEI=rm / em if em else float("nan")))
    rows.sort(key=lambda r: -r["share_exposed"])
    return rows


def parser_gate(data, fs_all):
    """Recount the dashboard's own aggregates from the per-response records. Returns list of misses."""
    misses, n = [], 0
    by = collections.defaultdict(list)
    for f in fs_all:
        by[f["sector"]].append(f)
    for x in data["industry_breakdown"]:
        L = by[x["sector"]]
        mine = dict(total_responses=len(L),
                    tasks_enhanced=sum(bool(f["task_enh"]) for f in L),
                    tasks_replaced=sum(bool(f["task_rep"]) for f in L),
                    jobs_enhanced=sum(bool(f["enh"]) for f in L),
                    jobs_replaced=sum(bool(f["rep"]) for f in L))
        for k, v in mine.items():
            n += 1
            if x[k] != v: misses.append(("industry_breakdown", x["sector"], k, x[k], v))
        for e in x["top_jobs"]:
            n += 1
            v = sum((e["category"] in f["enh"]) + (e["category"] in f["rep"]) for f in L)
            if v != e["count"]: misses.append(("top_jobs", x["sector"], e["category"], e["count"], v))
        for e in x["top_tasks"]:
            n += 1
            v = sum((e["category"] in f["task_enh"]) + (e["category"] in f["task_rep"]) for f in L)
            if v != e["count"]: misses.append(("top_tasks", x["sector"], e["category"], e["count"], v))
    for c in data["task_job_connections"]:
        n += 1
        t, j = c["task_category"], c["job_category"]
        ids = {f["id"] for f in fs_all if t in (f["task_enh"] | f["task_rep"]) and j in (f["enh"] | f["rep"])}
        if ids != set(map(str, c["response_ids"])) or len(ids) != c["count"]:
            misses.append(("task_job_connections", t, j, c["count"], len(ids)))
    return n, misses


def write_csv(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--dashboard", required=True, help="path to CFO_Survey_AI_Dashboard.html")
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--both", default="replace", choices=["replace", "count-both", "drop"],
                   help="a group a firm names as replaced and enhanced (default: replace, footnote 18)")
    p.add_argument("--sample", default="all", choices=["all", "panel"],
                   help="all responses (default) or only responses not hidden on the dashboard")
    p.add_argument("--threshold", type=int, default=20, help="minimum mentions for Table 6 (default 20)")
    p.add_argument("--threshold-before", action="store_true",
                   help="count the threshold before the footnote 18 rule")
    p.add_argument("--t7-level", default="firms", choices=["pairs", "firms"],
                   help="Table 7 index: firms (default; a firm counts once) or pairs (firm x group mentions)")
    p.add_argument("--no-gate", action="store_true", help="skip the parser gate (for made-up test files)")
    a = p.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    data = load_dashboard(a.dashboard)
    fs_all = firms(data, "all")
    if not a.no_gate:
        n, misses = parser_gate(data, fs_all)
        with open(os.path.join(a.out, "parser_gate.txt"), "w") as fh:
            fh.write(f"Parser gate: {n} aggregates of the dashboard recounted from per-response records; "
                     f"{len(misses)} differ.\n")
            for m in misses: fh.write("MISS\t" + "\t".join(map(str, m)) + "\n")
            fh.write("PASSED\n" if not misses else "FAILED\n")
        if misses:
            print("parser gate FAILED", file=sys.stderr); return 1
    fs = firms(data, a.sample)
    t6 = table6(fs, a.both, a.threshold, a.threshold_before)
    t7 = table7(fs, a.both, a.t7_level)
    write_csv(os.path.join(a.out, "table6.csv"), t6)
    write_csv(os.path.join(a.out, "table7.csv"), t7)
    summary = dict(responses=len(fs),
                   firms_with_replaced=sum(bool(f["rep"]) for f in fs),
                   firms_with_enhanced=sum(bool(f["enh"]) for f in fs),
                   no_replacement_false=sum(1 for f in fs if f["no_rep"] is False),
                   any_enhanced_job_or_task=sum(bool(f["enh"] or f["task_enh"]) for f in fs))
    json.dump(summary, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
