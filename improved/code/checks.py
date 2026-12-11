"""Compare the outputs of nei.py with the printed Tables 6 and 7 and write out/checks.txt and out/variants.csv."""
import csv, json, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
T6 = [("Office and Administrative Support", 2.025), ("Business and Financial", 0.829),
      ("Computer and Information Technology", 0.596), ("Legal", 0.471), ("Production", 0.308),
      ("Sales", 0.298), ("Management", 0.138), ("Architecture and Engineering", 0.100)]
T7 = [("Information", .704, .929), ("Transportation and Warehousing", .677, .765),
      ("Professional and Business Services", .636, .731), ("Health Care and Social Assistance", .625, .688),
      ("Other Services Except Government", .622, 1.308), ("Construction", .609, .520),
      ("Leisure and Hospitality", .609, 1.000), ("Real Estate and Rental and Leasing", .603, 1.227),
      ("Manufacturing", .596, .580), ("Finance and Insurance", .582, 1.100),
      ("Retail and Wholesale Trade", .575, .758), ("Mining and Utilities", .524, .800),
      ("Educational Services", .409, .714)]
MAIN, LO, HI = 2.025, 2.025 * 0.96, 2.025 * 1.04

def read(path):
    return list(csv.DictReader(open(path)))

def t6_verdict(rows):
    d = {r["group"]: float(r["NEI"]) for r in rows}
    v = d.get("Office and Administrative Support")
    within = v is not None and LO <= v <= HI and v > 1
    groups = [r["group"] for r in rows]
    printed = [g for g, _ in T6]
    same_set = set(groups) == set(printed)
    order_printed = [g for g in groups if g in printed] == printed
    return v, within, groups, same_set, order_printed

L = []
rows = read(os.path.join(OUT, "main", "table6.csv"))
v, within, groups, same_set, order_printed = t6_verdict(rows)
d = {r["group"]: r for r in rows}
L.append("Checks of the improvement of row 26 (Negative Exposure Index), run on the authors' dashboard file")
L.append("Default run: all 743 responses, footnote 18 rule (a group named as replaced and enhanced counts as replaced), at least 20 mentions after the rule, Table 7 index at firm level.")
L.append(open(os.path.join(OUT, "main", "parser_gate.txt")).read().strip().replace("\n", " "))
L.append("")
L.append("Table 6 (printed: PDF page 28), ours against printed")
for g, p in T6:
    o = float(d[g]["NEI"]) if g in d else None
    tag = ""
    if g == "Office and Administrative Support":
        tag = f"  MAIN OUTPUT: band {LO:.3f} to {HI:.3f} and above 1: " + ("MATCH" if within else "MISS")
    else:
        tag = "  reported, no band"
    L.append(f"  {g}: ours {o:.3f} (RM {d[g]['RM']}, EM {d[g]['EM']}, mentions {d[g]['mentions']}) printed {p:.3f}, difference {100*(o-p)/p:+.1f} percent{tag}")
extra = [g for g in groups if g not in [x for x, _ in T6]]
for g in extra:
    L.append(f"  Not printed: {g}: ours {float(d[g]['NEI']):.3f} (RM {d[g]['RM']}, EM {d[g]['EM']}, mentions {d[g]['mentions']}), passes the threshold of at least 20 by {int(d[g]['mentions'])-20}")
L.append(f"  Main output: ours {v:.4f} against 2.025, {100*(v-2.025)/2.025:+.2f} percent: {'MATCH' if within else 'MISS'} under the brief's rule (within 4 percent in levels, same direction).")
L.append(f"  Plan's added conditions (to confirm): same eight groups pass the threshold: {'yes' if same_set else 'no'} (ours {len(groups)} groups); the printed eight in printed order once any extra group is set aside: {'yes' if order_printed else 'no'}.")
L.append("")
L.append("Table 6 variants (diagnostics, not targets): Office and Administrative Support, number of groups passing, printed eight in order")
VAR = [("count-both", "footnote 18 off, a group named both ways counted in both"), ("drop", "a group named both ways dropped from both"),
       ("panel", "the 143 responses hidden on the dashboard (non-numeric ids) excluded"),
       ("panel_countboth", "hidden responses excluded and footnote 18 off"),
       ("threshold_before", "threshold counted before the footnote 18 rule")]
vrows = []
for n, desc in VAR:
    r = read(os.path.join(OUT, "variants", n, "table6.csv"))
    vv, w, gs, ss, op = t6_verdict(r)
    L.append(f"  {n} ({desc}): {vv:.3f}, {'inside' if w else 'outside'} the band; {len(gs)} groups; printed eight in order: {'yes' if op and ss else ('order yes, set differs' if op else 'no')}")
    vrows.append(dict(variant=n, description=desc, office_admin_nei=round(vv, 4), inside_band=w, n_groups=len(gs), groups=";".join(gs)))
L.append("")
L.append("Table 7 (printed: PDF page 31), ours against printed: share of firms exposed; index (firm level, default)")
t7 = {r["sector"]: r for r in read(os.path.join(OUT, "main", "table7.csv"))}
t7p = {r["sector"]: r for r in read(os.path.join(OUT, "variants", "t7pairs", "table7.csv"))}
ns = ni = 0
for s, ps, pn in T7:
    r = t7[s]; os_ = float(r["share_exposed"]); on = float(r["NEI"])
    a = round(os_, 3) == ps; b = round(on, 3) == pn
    ns += a; ni += b
    L.append(f"  {s}: share ours {os_:.3f} ({r['exposed']} of {r['firms']}) printed {ps:.3f} {'equal at 3 decimals' if a else 'differs'}; index ours {on:.3f} printed {pn:.3f} {'equal at 3 decimals' if b else 'differs'}; index at pair level {float(t7p[s]['NEI']):.3f}")
L.append(f"  Equal at three decimals: share {ns} of 13, index {ni} of 13. Table 7 carries no level.")
L.append("")
sm = json.load(open(os.path.join(OUT, "main", "summary.json")))
L.append("Firm counts (diagnostics, never tuned): printed 278 firms with a replacement and 536 with an enhancement (TXT lines 1793 to 1794).")
L.append(f"  Ours: {sm['firms_with_replaced']} firms with a replaced SOC group, {sm['firms_with_enhanced']} with an enhanced SOC group.")
L.append(f"  The dashboard's flag no_replacement is false for {sm['no_replacement_false']} responses (equal to the printed 278); 536 not found (firms with any enhanced job or task: {sm['any_enhanced_job_or_task']}). Unexplained.")
open(os.path.join(OUT, "checks.txt"), "w").write("\n".join(L) + "\n")
with open(os.path.join(OUT, "variants.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(vrows[0])); w.writeheader(); w.writerows(vrows)
print("\n".join(L))
