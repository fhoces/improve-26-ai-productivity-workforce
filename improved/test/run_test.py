"""Execution test of nei.py on a made-up dashboard file. Writes only passed or failed to test/RESULT.txt."""
import json, os, subprocess, sys, csv, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code", "nei.py")
resp = {}
n = 0
def add(sector, rep, enh, hidden=False):
    global n
    n += 1
    rid = f"H{n}" if hidden else str(1000 + n)
    resp[rid] = dict(sector=sector, tasks_enhanced={}, tasks_replaced={},
                     jobs_enhanced={g: "x" for g in enh}, jobs_replaced={g: "x" for g in rep},
                     no_replacement=not rep, no_replacement_statement="",
                     key_phrases=dict(tasks_enhanced={}, tasks_replaced={}, jobs_enhanced={}, jobs_replaced={}))
    return rid
# Planted: group A replaced by 30 firms, enhanced by 10 others, and 5 firms name A both ways
for _ in range(30): add("Construction", ["A"], [])
for _ in range(10): add("Information", [], ["A"])
for _ in range(5): add("Construction", ["A"], ["A"])
# group B: 19 mentions only, must be dropped by the threshold of 20
for _ in range(19): add("Information", [], ["B"])
# firms with nothing
for _ in range(6): add("Information", [], [])
hidden = [add("Construction", ["A"], [], hidden=True) for _ in range(2)]
data = dict(responses=resp, hidden_response_ids=hidden)
tmp = tempfile.mkdtemp()
html = os.path.join(tmp, "dash.html")
open(html, "w").write("<!-- MADE UP, FOR EXECUTION ONLY -->\n<script>\nconst DATA = " + json.dumps(data) + ";\n</script>\n")
def run(*args):
    out = os.path.join(tmp, "o" + str(len(os.listdir(tmp))))
    subprocess.run([sys.executable, "-I", CODE, "--dashboard", html, "--out", out, "--no-gate", *args], check=True)
    return {r["group"]: r for r in csv.DictReader(open(os.path.join(out, "table6.csv")))}, \
           {r["sector"]: r for r in csv.DictReader(open(os.path.join(out, "table7.csv")))}
ok = True
t6, t7 = run()
ok &= set(t6) == {"A"}                                   # B dropped (19 mentions)
ok &= int(t6["A"]["RM"]) == 37 and int(t6["A"]["EM"]) == 10  # both-ways firms counted as replacement, hidden included
ok &= abs(float(t6["A"]["NEI"]) - 3.7) < 1e-9
t6b, _ = run("--both", "count-both")
ok &= int(t6b["A"]["EM"]) == 15
t6p, _ = run("--sample", "panel")
ok &= int(t6p["A"]["RM"]) == 35
ok &= abs(float(t7["Information"]["share_exposed"]) - 29 / 35) < 1e-3
ok &= abs(float(t7["Construction"]["share_exposed"]) - 1.0) < 1e-9
open(os.path.join(HERE, "RESULT.txt"), "w").write(("passed" if ok else "failed") + "\n")
print("passed" if ok else "failed")
