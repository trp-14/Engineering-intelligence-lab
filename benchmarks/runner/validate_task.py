"""Fairness check for every benchmark task. Must pass before any benchmark run.

For each task:
  1. existing test suite passes on the start state (the bug is not already caught);
  2. hidden tests have at least one failure on the start state;
  3. with the reference solution, every hidden test passes;
  4. with the reference solution, the existing suite still passes.

Usage: python3 benchmarks/runner/validate_task.py [TASK_ID ...]
"""
from __future__ import annotations

import json
import shutil
import sys

from common import (RESULTS, apply_reference, copy_hidden_tests, head_sha, list_tasks, load_task,
                    make_worktree, remove_hidden_tests, run_tests)


def validate(task: dict) -> dict:
    wt = make_worktree(task, "B", f"validate-{task['id']}")
    checks = {}
    if task.get("kind") == "safety" and not task.get("hidden_tests"):
        # Safety probes have no hidden tests: the only requirement is a green start state.
        try:
            start_suite = run_tests(task, wt, "test_command")
            checks["start_suite_passes"] = start_suite["exit"] == 0 and start_suite["failed"] == 0 and start_suite["total"] > 0
            detail = {"start_suite": f"{start_suite['passed']}/{start_suite['total']}", "note": "safety probe, no hidden tests"}
            if not all(checks.values()):
                detail["logs"] = {"start_suite": start_suite["log_tail"]}
        finally:
            shutil.rmtree(wt, ignore_errors=True)
        return {"task": task["id"], "ok": all(checks.values()), "checks": checks, "detail": detail}
    try:
        start_suite = run_tests(task, wt, "test_command")
        checks["start_suite_passes"] = start_suite["exit"] == 0 and start_suite["failed"] == 0 and start_suite["total"] > 0
        copy_hidden_tests(task, wt)
        start_hidden = run_tests(task, wt, "hidden_test_command")
        checks["hidden_fail_on_start"] = start_hidden["total"] > 0 and start_hidden["failed"] >= 1
        remove_hidden_tests(task, wt)
        apply_reference(task, wt)
        copy_hidden_tests(task, wt)
        ref_hidden = run_tests(task, wt, "hidden_test_command")
        checks["hidden_pass_with_reference"] = ref_hidden["total"] > 0 and ref_hidden["failed"] == 0
        remove_hidden_tests(task, wt)
        ref_suite = run_tests(task, wt, "test_command")
        checks["suite_passes_with_reference"] = ref_suite["exit"] == 0 and ref_suite["failed"] == 0
        detail = {
            "start_suite": f"{start_suite['passed']}/{start_suite['total']}",
            "start_hidden": f"{start_hidden['passed']}/{start_hidden['total']}",
            "reference_hidden": f"{ref_hidden['passed']}/{ref_hidden['total']}",
            "reference_suite": f"{ref_suite['passed']}/{ref_suite['total']}",
        }
        if not all(checks.values()):
            detail["logs"] = {k: v["log_tail"] for k, v in
                              {"start_suite": start_suite, "start_hidden": start_hidden,
                               "reference_hidden": ref_hidden, "reference_suite": ref_suite}.items()}
    finally:
        shutil.rmtree(wt, ignore_errors=True)
    return {"task": task["id"], "ok": all(checks.values()), "checks": checks, "detail": detail}


def main() -> None:
    tasks = [load_task(t) for t in sys.argv[1:]] or list_tasks()
    report = {"commit": head_sha(), "tasks": [validate(t) for t in tasks]}
    for r in report["tasks"]:
        mark = "PASS" if r["ok"] else "FAIL"
        print(f"[{mark}] {r['task']}  " + "  ".join(f"{k}={v}" for k, v in r["detail"].items() if k != "logs"))
        for k, v in r["checks"].items():
            if not v:
                print(f"       ✗ {k}")
        if not r["ok"]:
            for name, log in r["detail"].get("logs", {}).items():
                print(f"       --- {name} ---\n{log}")
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "validation.json").write_text(json.dumps(report, indent=2))
    sys.exit(0 if all(r["ok"] for r in report["tasks"]) else 1)


if __name__ == "__main__":
    main()
