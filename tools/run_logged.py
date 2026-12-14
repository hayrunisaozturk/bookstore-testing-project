"""Run a command and save its full output with a reproducibility header.
Usage: python tools/run_logged.py <output-file> <command> [args...]
"""
import datetime
import os
import platform
import subprocess
import sys

out_path, cmd = sys.argv[1], sys.argv[2:]
# On Windows a bare "python" can resolve to the global interpreter instead of
# the active virtual environment, so run it with this script's interpreter.
run_cmd = [sys.executable] + cmd[1:] if cmd and cmd[0] in ("python", "python3") else cmd
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                        capture_output=True, text=True).stdout.strip()
result = subprocess.run(run_cmd, capture_output=True, text=True)
os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    f.write(f"# command : {' '.join(cmd)}\n")
    f.write(f"# date    : {datetime.datetime.now().isoformat(timespec='seconds')}\n")
    f.write(f"# python  : {platform.python_version()} ({platform.system()})\n")
    f.write(f"# commit  : {commit}\n")
    f.write(f"# exit    : {result.returncode}\n\n")
    f.write(result.stdout)
    f.write(result.stderr)
print(result.stdout + result.stderr)
print(f"[saved to {out_path}, exit code {result.returncode}]")