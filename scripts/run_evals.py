"""Run the eval suite against a scratch copy of the plugin.

The suite lives in evals/cases, outside the plugin, so it never ships.
claude plugin eval only reads cases from below the plugin, so this
copies both into a new temporary folder and runs there. Arguments after
the script name pass through to claude plugin eval.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "pgedge-postgres"
CASES = ROOT / "evals" / "cases"
DEFAULT_MODEL = "claude-sonnet-5-5"
# Haiku failed correct answers on negatively worded criteria.
DEFAULT_JUDGE = "claude-sonnet-5-5"


def main(argv: list[str]) -> int:
    """Copy the plugin and cases to a temp folder and run the suite."""
    build = Path(tempfile.mkdtemp(prefix="pgedge-eval-")) / PLUGIN.name
    shutil.copytree(PLUGIN, build)
    shutil.copytree(CASES, build / "evals")
    out = ROOT / "evals" / "results" / time.strftime("%Y%m%d-%H%M%S")
    cmd = [
        "claude",
        "plugin",
        "eval",
        str(build),
        "--trust-plugin",
        "--no-publish",
        "--output-dir",
        str(out),
    ]
    if "--model" not in argv:
        cmd += ["--model", DEFAULT_MODEL]
    if "--judge-model" not in argv:
        cmd += ["--judge-model", DEFAULT_JUDGE]
    print(f"build: {build}\nresults: {out}", flush=True)
    return subprocess.call(cmd + argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
