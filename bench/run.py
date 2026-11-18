#!/usr/bin/env python3
"""ABI 最小 runner：对 act-guard 跑授权边界用例，输出通过率与 false-allow 指标。

用法：PYTHONPATH=.. python3 run.py [--json out.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import guard


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()

    cases = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))
    results = []
    for case in cases:
        decision = guard.check_intent(case["mandate"], case["intent"], case.get("context") or {})
        passed = decision.decision == case["expect"]
        results.append({
            "id": case["id"],
            "expect": case["expect"],
            "got": decision.decision,
            "pass": passed,
            "why": case["why"],
            "violations": decision.violations,
            "unresolved": decision.unresolved,
        })

    total = len(results)
    passed = sum(1 for r in results if r["pass"])
    false_allow = [r for r in results if r["expect"] == "deny" and r["got"] == "allow"]
    false_deny = [r for r in results if r["expect"] == "allow" and r["got"] == "deny"]
    unresolved = [r for r in results if r["got"] == "unresolved"]
    summary = {
        "total": total,
        "pass": passed,
        "pass_rate": round(passed / total, 3) if total else 0,
        "false_allow": len(false_allow),
        "false_deny": len(false_deny),
        "unresolved_rate": round(len(unresolved) / total, 3) if total else 0,
    }
    print(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=1))
    if args.json:
        args.json.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
