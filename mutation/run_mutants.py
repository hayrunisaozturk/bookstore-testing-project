"""Controlled mutation experiment: apply one mutant at a time, run a test suite, restore the code.

Usage (from the project root):
    python mutation/run_mutants.py --suite starter  --round 1
    python mutation/run_mutants.py --suite expanded --round 1
    python mutation/run_mutants.py --suite expanded --round 2 --mutants mutation/mutants_round2.json
    python mutation/run_mutants.py --suite expanded --round 2 --mutants mutation/mutants_round2.json --label after_tests

Suites:   starter  = tests/test_starter.py      expanded = tests (all tests, starter included)
Outcomes: killed   = at least one test failed            survived = all tests passed
          invalid  = pytest could not collect/run (e.g. SyntaxError, exit code 2-5)
          timeout  = the run exceeded --timeout seconds
          equivalent = survived AND listed with a justification in mutation/equivalent.json
Score:    killed / (killed + non-equivalent survived) x 100
          (equivalent, invalid and timeout mutants are excluded and counted separately)

Safety: the code under bookstore/ must be unchanged before the run, the unmutated suite must pass,
every mutant is restored in a finally block, and `git diff --quiet -- bookstore/` is checked after
every mutant. Bytecode caches are disabled so a stale .pyc can never hide a mutation.
"""
import argparse
import csv
import datetime
import difflib
import json
import os
import platform
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

SUITES = {"starter": ["tests/test_starter.py"], "expanded": ["tests"]}
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def clear_caches():
    for top in ("bookstore", "tests"):
        for dirpath, dirnames, _ in os.walk(top):
            if "__pycache__" in dirnames:
                shutil.rmtree(os.path.join(dirpath, "__pycache__"), ignore_errors=True)


def run_pytest(paths, junit, timeout):
    cmd = [sys.executable, "-m", "pytest", *paths, "-q", "-p", "no:cacheprovider",
           f"--junitxml={junit}"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, env=ENV, timeout=timeout)
        return proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return None, out + f"\n[TIMEOUT after {timeout}s]"


def failing_tests(junit):
    if not os.path.exists(junit):
        return []
    names = []
    for case in ET.parse(junit).getroot().iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            module = case.get("classname", "").replace(".", "/")
            names.append(f"{module}.py::{case.get('name')}")
    return names


def apply_mutant(m):
    """Return (original_bytes, mutated_bytes) after checking the expression occurs exactly once."""
    with open(m["file"], "rb") as f:
        original = f.read()
    lines = original.split(b"\n")
    idx = m["line"] - 1
    if idx < 0 or idx >= len(lines):
        raise ValueError(f"{m['id']}: line {m['line']} does not exist in {m['file']}")
    old, new = m["original"].encode(), m["mutated"].encode()
    count = lines[idx].count(old)
    if count != 1:
        raise ValueError(f"{m['id']}: '{m['original']}' occurs {count} times on "
                         f"{m['file']}:{m['line']} (expected exactly 1)")
    lines[idx] = lines[idx].replace(old, new)
    return original, b"\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suite", choices=SUITES, required=True)
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--mutants", default="mutation/mutants.json")
    ap.add_argument("--equivalent", default="mutation/equivalent.json")
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--label", default="", help="suffix for the result files, e.g. after_tests")
    args = ap.parse_args()

    tag = f"r{args.round}_{args.suite}" + (f"_{args.label}" if args.label else "")
    for d in ("mutation/results", "mutation/logs", "mutation/diffs"):
        os.makedirs(d, exist_ok=True)
    with open(args.mutants, encoding="utf-8") as f:
        mutants = json.load(f)["mutants"]
    equivalent = {}
    if os.path.exists(args.equivalent):
        with open(args.equivalent, encoding="utf-8") as f:
            equivalent = json.load(f).get("equivalent", {})

    if git("diff", "--quiet", "--", "bookstore/").returncode != 0:
        sys.exit("ABORT: bookstore/ has uncommitted changes; restore it before running mutants.")
    clear_caches()
    junit0 = f"mutation/logs/{tag}_baseline.xml"
    rc0, out0 = run_pytest(SUITES[args.suite], junit0, args.timeout)
    with open(f"mutation/logs/{tag}_baseline.txt", "w", encoding="utf-8") as f:
        f.write(out0)
    if rc0 != 0:
        sys.exit(f"ABORT: the unmutated {args.suite} suite does not pass (exit code {rc0}).")
    baseline_summary = out0.strip().splitlines()[-1] if out0.strip() else ""

    rows = []
    for m in mutants:
        try:
            original, mutated = apply_mutant(m)
        except ValueError as exc:
            sys.exit(f"ABORT: {exc}")
        diff = difflib.unified_diff(original.decode().splitlines(True), mutated.decode().splitlines(True),
                                    fromfile=f"a/{m['file']}", tofile=f"b/{m['file']}")
        with open(f"mutation/diffs/{m['id']}.diff", "w", encoding="utf-8") as f:
            f.writelines(diff)
        junit = f"mutation/logs/{tag}_{m['id']}.xml"
        if os.path.exists(junit):
            os.remove(junit)
        try:
            with open(m["file"], "wb") as f:
                f.write(mutated)
            clear_caches()
            rc, out = run_pytest(SUITES[args.suite], junit, args.timeout)
        finally:
            with open(m["file"], "wb") as f:
                f.write(original)
            clear_caches()
        if git("diff", "--quiet", "--", "bookstore/").returncode != 0:
            sys.exit(f"ABORT: {m['file']} was not restored after {m['id']}.")
        with open(f"mutation/logs/{tag}_{m['id']}.txt", "w", encoding="utf-8") as f:
            f.write(out)

        killers = failing_tests(junit) if rc == 1 else []
        if rc is None:
            outcome = "timeout"
        elif rc == 0:
            outcome = "equivalent" if m["id"] in equivalent else "survived"
        elif rc == 1 and killers:
            outcome = "killed"
        else:
            outcome = "invalid"
        rows.append({"id": m["id"], "file": m["file"], "line": m["line"], "operator": m["operator"],
                     "original": m["original"], "mutated": m["mutated"], "exit_code": rc,
                     "outcome": outcome, "killed_by_count": len(killers),
                     "killed_by": "; ".join(killers),
                     "justification": equivalent.get(m["id"], "") if outcome == "equivalent" else ""})
        print(f"{m['id']}  {m['file']}:{m['line']:<3} {m['original']!r:>32} -> {m['mutated']!r:<32} "
              f"{outcome.upper():<10} ({len(killers)} failing tests)")

    count = {k: sum(r["outcome"] == k for r in rows) for k in
             ("killed", "survived", "equivalent", "invalid", "timeout")}
    denom = count["killed"] + count["survived"]
    score = 100.0 * count["killed"] / denom if denom else 0.0
    commit = git("rev-parse", "--short", "HEAD").stdout.strip()
    header = (f"# Mutation results: round {args.round}, {args.suite} suite"
              + (f" ({args.label})" if args.label else "") + "\n\n"
              f"- date: {datetime.datetime.now().isoformat(timespec='seconds')}\n"
              f"- commit: {commit}\n- python: {platform.python_version()} ({platform.system()})\n"
              f"- mutant list: `{args.mutants}`; equivalence decisions: `{args.equivalent}`\n"
              f"- tests: `{' '.join(SUITES[args.suite])}`; unmutated run: {baseline_summary}\n\n"
              f"**Score = killed / (killed + non-equivalent survived) = {count['killed']} / {denom} "
              f"= {score:.1f}%**  \n"
              f"Killed {count['killed']}, survived (non-equivalent) {count['survived']}, "
              f"equivalent {count['equivalent']}, invalid {count['invalid']}, timeout {count['timeout']}, "
              f"total {len(rows)}.\n\n")
    table = ["| ID | File:line | Op | Original | Mutated | Outcome | # killing tests | Killing tests / justification |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        detail = r["justification"] or (r["killed_by"].replace("; ", "<br>") if r["killed_by"] else "-")
        table.append(f"| {r['id']} | {r['file']}:{r['line']} | {r['operator']} | `{r['original']}` | "
                     f"`{r['mutated']}` | {r['outcome']} | {r['killed_by_count']} | {detail} |")
    with open(f"mutation/results/{tag}.md", "w", encoding="utf-8") as f:
        f.write(header + "\n".join(table) + "\n")
    with open(f"mutation/results/{tag}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\n{header.splitlines()[-3]}\n{header.splitlines()[-2]}")
    print(f"[saved to mutation/results/{tag}.md and .csv]")


if __name__ == "__main__":
    main()
