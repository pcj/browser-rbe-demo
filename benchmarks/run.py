#!/usr/bin/env python3
"""Run Bazel with a fresh output base for each labelled trial."""

import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import uuid


ROOT = Path(__file__).resolve().parents[1]
REMOTE_CONFIGS = ("browser-rbe", "native-arm64-rbe")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="*", default=["//:mixed"])
    parser.add_argument("--config", choices=("local", *REMOTE_CONFIGS), default="local")
    parser.add_argument("--label", default="", help="Describe the pool state, for example warm-tabs.")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--portable-guest", action="store_true")
    parser.add_argument("--accept-cached", action="store_true", help="Allow remote action cache hits.")
    parser.add_argument("--download-all", action="store_true")
    parser.add_argument("--bazel", default=os.environ.get("BAZEL", "bazel"))
    args = parser.parse_args()
    if args.jobs < 1 or args.runs < 1:
        parser.error("--jobs and --runs must be positive")
    bazel = shutil.which(args.bazel)
    if bazel is None:
        parser.error(f"Bazel executable not found: {args.bazel}")
    remote = args.config in REMOTE_CONFIGS
    if remote and not (ROOT / ".bazelrc.local").is_file():
        parser.error("configure your executor in .bazelrc.local using .bazelrc.local.example")
    if args.portable_guest and args.config != "browser-rbe":
        parser.error("--portable-guest is for --config browser-rbe")

    results_root = ROOT / "benchmark-results"
    results_root.mkdir(mode=0o700, exist_ok=True)
    results = Path(tempfile.mkdtemp(prefix=f"{args.config}-", dir=results_root))
    print(f"Benchmark results: {results}", flush=True)
    overall_exit = 0
    for run in range(1, args.runs + 1):
        trial = results / f"run-{run:02}"
        trial.mkdir(mode=0o700)
        invocation = str(uuid.uuid4())
        with tempfile.TemporaryDirectory(prefix="browser-rbe-output-") as output:
            startup = [str(Path(bazel).resolve()), f"--output_base={output}", "--nosystem_rc", "--nohome_rc"]
            command = startup + [
                "build",
                f"--jobs={args.jobs}",
                f"--invocation_id={invocation}",
                f"--profile={trial / 'profile.json.gz'}",
                f"--execution_log_compact_file={trial / 'execution.log.zst'}",
                "--symlink_prefix=/",
            ]
            if remote:
                command.append(f"--config={args.config}")
                if not args.accept_cached:
                    command.append("--config=benchmark")
                if args.download_all:
                    command.append("--remote_download_outputs=all")
            if args.portable_guest:
                command.append("--config=portable-guest")

            started_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
            started = time.monotonic()
            exit_code = None
            try:
                exit_code = subprocess.run([*command, *args.targets], cwd=ROOT).returncode
            finally:
                wall_seconds = time.monotonic() - started
                subprocess.run([*startup, "shutdown"], cwd=ROOT, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, check=False)
                row = {
                    "invocation_id": invocation,
                    "started_at": started_at,
                    "wall_seconds": round(wall_seconds, 3),
                    "exit_code": exit_code,
                    "config": args.config,
                    "label": args.label,
                    "jobs": args.jobs,
                    "targets": args.targets,
                    "accept_remote_cached": args.accept_cached if remote else None,
                    "download_outputs": ("all" if args.download_all else "minimal") if remote else None,
                    "portable_guest": args.portable_guest,
                }
                (trial / "result.json").write_text(json.dumps(row, indent=2) + "\n")
                print(json.dumps(row), flush=True)
            if exit_code and overall_exit == 0:
                overall_exit = 1
    return overall_exit


if __name__ == "__main__":
    raise SystemExit(main())
