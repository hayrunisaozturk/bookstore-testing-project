"""Run one demo file 10 times, each time in a different reproducible order, and record the outcomes.

Usage (from the project root):
    python flaky_demo/run_repeats.py flaky_demo/before/demo_order_dependent.py
    python flaky_demo/run_repeats.py flaky_demo/after/demo_order_independent.py [--runs 10]

Each run sets SHUFFLE_SEED = run number and loads tools/shuffle_plugin.py, which shuffles the test
order with that seed and prints it. Results: flaky_demo/results/<before|after>.csv and .md,
raw output of every run: flaky_demo/results/logs/<before|after>_seed<N>.txt
"""
import argparse
import csv
import datetime
import os
import platform
import re
import subprocess
import sys

ap = argparse.ArgumentParser()
ap.add_argument("demo_file")
ap.add_argument("--runs", type=int, default=10)
args = ap.parse_args()

name = "before" if "before" in args.demo_file.replace("\\", "/").split("/") else "after"
os.makedirs("flaky_demo/results/logs", exist_ok=True)
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

rows = []
for seed in range(1, args.runs + 1):
    env = dict(os.environ, SHUFFLE_SEED=str(seed), PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([sys.executable, "-m", "pytest", args.demo_file, "-p", "tools.shuffle_plugin",
                           "-p", "no:cacheprovider", "-q", "-rf"], capture_output=True, text=True, env=env)
    out = proc.stdout + proc.stderr
    with open(f"flaky_demo/results/logs/{name}_seed{seed}.txt", "w", encoding="utf-8") as f:
        f.write(out)
    order = next((l.split(":", 1)[1].strip() for l in out.splitlines() if l.startswith("execution order:")), "?")
    passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", out)) else 0
    failed = int(m.group(1)) if (m := re.search(r"(\d+) failed", out)) else 0
    failing = [l.split("::")[-1].split(" ")[0] for l in out.splitlines() if l.startswith("FAILED")]
    rows.append({"run": seed, "seed": seed, "order": order.replace("test_", ""), "passed": passed,
                 "failed": failed, "failing_tests": ", ".join(t.replace("test_", "") for t in failing),
                 "result": "PASS" if failed == 0 and proc.returncode == 0 else "FAIL"})
    print(f"run {seed:>2} | seed {seed:>2} | {rows[-1]['order']} | {passed} passed, {failed} failed")

n_pass = sum(r["result"] == "PASS" for r in rows)
with open(f"flaky_demo/results/{name}.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
with open(f"flaky_demo/results/{name}.md", "w", encoding="utf-8") as f:
    f.write(f"# Flaky-test demonstration: {name}\n\n"
            f"- file: `{args.demo_file}`\n- date: {datetime.datetime.now().isoformat(timespec='seconds')}\n"
            f"- commit: {commit}\n- python: {platform.python_version()} ({platform.system()})\n"
            f"- command per run: `SHUFFLE_SEED=<run> python -m pytest {args.demo_file} -p tools.shuffle_plugin -p no:cacheprovider -q`\n\n"
            f"**{n_pass} of {len(rows)} runs passed completely.**\n\n"
            "| Run | Seed | Execution order | Passed | Failed | Failing tests | Result |\n|---|---|---|---|---|---|---|\n")
    for r in rows:
        f.write(f"| {r['run']} | {r['seed']} | {r['order']} | {r['passed']} | {r['failed']} | "
                f"{r['failing_tests'] or '-'} | {r['result']} |\n")
print(f"\n{n_pass} of {len(rows)} runs passed completely. [saved to flaky_demo/results/{name}.md and .csv]")
