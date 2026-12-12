#!/usr/bin/env python3
"""Standalone zero-dependency verifier for the Tianshu IDE FrontierHarness Eval v1.1 public pack.

Usage:
    python3 scripts/recompute.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

BASETEN = {"cache_hit": 0.007, "cache_miss": 0.30, "output": 1.20}


def verify_sha256sums() -> tuple[int, list[str]]:
    sums_path = ROOT / "SHA256SUMS"
    errors: list[str] = []
    checked = 0
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split("  ", 1)
        target = ROOT / rel
        if not target.is_file():
            errors.append(f"MISSING: {rel}")
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"HASH MISMATCH: {rel}")
        checked += 1
    return checked, errors


def main() -> int:
    trials = list(csv.DictReader((DATA / "trials_248.csv").open(encoding="utf-8")))
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))

    total_attempts = len(trials)
    unique_tasks = sorted({t["task_name"] for t in trials})
    passes = sum(int(t["final_reward"]) for t in trials)
    official_zero = sum(1 for t in trials if t["override_code"] == "none" and int(t["final_reward"]) == 0)
    self_penalized = sum(1 for t in trials if t["override_code"] == "online_answer_lookup")
    infra_failed = sum(1 for t in trials if t["override_code"] == "infra_failure")

    pass_rate = passes / total_attempts if total_attempts else 0.0
    by_task_passes = defaultdict(int)
    by_task_baseten = defaultdict(list)
    by_task_deepseek = defaultdict(list)
    by_task_sec = defaultdict(list)

    priced_count = 0
    total_ch = total_cm = total_out = 0
    total_baseten = 0.0

    for t in trials:
        task = t["task_name"]
        by_task_passes[task] += int(t["final_reward"])
        if t["total_sec"]:
            by_task_sec[task].append(float(t["total_sec"]))
        if t["priced"] == "True":
            priced_count += 1
            ch = int(t["cache_hit_tokens"])
            cm = int(t["cache_miss_tokens"])
            out = int(t["output_tokens"])
            total_ch += ch
            total_cm += cm
            total_out += out
            b_cost = (ch * BASETEN["cache_hit"] + cm * BASETEN["cache_miss"] + out * BASETEN["output"]) / 1e6
            total_baseten += b_cost
            by_task_baseten[task].append(b_cost)
            if t["deepseek_api_cost_usd"]:
                by_task_deepseek[task].append(float(t["deepseek_api_cost_usd"]))

    overall = sum(by_task_passes[t] / 4.0 for t in unique_tasks) / len(unique_tasks) if unique_tasks else 0.0
    mean_baseten = sum(sum(v) / len(v) for v in by_task_baseten.values()) / len(by_task_baseten) if by_task_baseten else 0.0
    cost_per_pass_baseten = mean_baseten / pass_rate if pass_rate else 0.0
    mean_deepseek = sum(sum(v) / len(v) for v in by_task_deepseek.values()) / len(by_task_deepseek) if by_task_deepseek else 0.0
    cost_per_pass_deepseek = mean_deepseek / pass_rate if pass_rate else 0.0
    mean_sec = sum(sum(v) / len(v) for v in by_task_sec.values()) / len(by_task_sec) if by_task_sec else 0.0
    time_per_pass_sec = mean_sec / pass_rate if pass_rate else 0.0
    cache_hit_rate = total_ch / (total_ch + total_cm) if (total_ch + total_cm) else 0.0

    # Cross-check request_metrics.jsonl if present
    req_path = DATA / "request_metrics.jsonl"
    req_count = 0
    if req_path.is_file():
        r_ch = r_cm = r_out = 0
        for line in req_path.open(encoding="utf-8"):
            if not line.strip():
                continue
            o = json.loads(line)
            req_count += 1
            r_ch += int(o["cache_hit_tokens"])
            r_cm += int(o["cache_miss_tokens"])
            r_out += int(o["output_tokens"])
        assert (r_ch, r_cm, r_out) == (total_ch, total_cm, total_out), (
            f"request_metrics.jsonl mismatch: {(r_ch, r_cm, r_out)} != {(total_ch, total_cm, total_out)}"
        )

    checked, sum_errors = verify_sha256sums()
    assert not sum_errors, f"SHA256SUMS failures: {sum_errors[:5]}"

    recomputed = {
        "tasks": len(unique_tasks),
        "attempts": total_attempts,
        "passes": passes,
        "official_zero": official_zero,
        "self_penalized": self_penalized,
        "infra_failed": infra_failed,
        "pass_rate": round(pass_rate, 6),
        "overall": round(overall, 6),
        "priced_trials": priced_count,
        "priced_tasks": len(by_task_baseten),
        "cache_hit_tokens": total_ch,
        "cache_miss_tokens": total_cm,
        "output_tokens": total_out,
        "cache_hit_rate": round(cache_hit_rate, 6),
        "total_baseten_cost_usd": round(total_baseten, 6),
        "mean_cost_per_task_baseten_usd": round(mean_baseten, 6),
        "cost_per_pass_baseten_usd": round(cost_per_pass_baseten, 6),
        "mean_cost_per_task_deepseek_usd": round(mean_deepseek, 6),
        "cost_per_pass_deepseek_usd": round(cost_per_pass_deepseek, 6),
        "mean_time_per_task_sec": round(mean_sec, 3),
        "time_per_pass_sec": round(time_per_pass_sec, 3),
        "request_metrics_rows": req_count,
        "sha256_files_verified": checked,
    }

    assert recomputed["passes"] == summary["passes"]
    assert recomputed["attempts"] == summary["attempts"]
    assert abs(recomputed["cost_per_pass_baseten_usd"] - summary["cost_per_pass_baseten_usd"]) < 1e-5
    assert abs(recomputed["mean_cost_per_task_baseten_usd"] - summary["mean_cost_per_task_baseten_usd"]) < 1e-5
    assert abs(recomputed["mean_time_per_task_sec"] - summary["mean_time_per_task_sec"]) < 0.01

    print(json.dumps(recomputed, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
