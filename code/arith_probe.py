"""Arithmetic probe evaluating multi-digit multiplication with and without tools.
Evaluates 20 pairs of random 6-digit integers (seed 144).
Conditions: no_tools vs single_call with calc tool. N = 1 each.
Exact integer match on final answer.
"""

import json
import os
import random
import re
import sys
import time
from typing import Any, Dict, List, Tuple

# Ensure local imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tools import ToolRunner, TOOL_DEFINITIONS
from agents import call_model, run_no_tools, run_single_call
from tasks import check_answer

# Fixed seed 144 for reproducibility
random.seed(144)
PAIRS: List[Tuple[int, int]] = [
    (random.randint(100000, 999999), random.randint(100000, 999999))
    for _ in range(20)
]

ARITH_RESULTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arith_results.jsonl")


def run_arith_probe() -> Dict[str, Any]:
    print(f"Running arithmetic probe on {len(PAIRS)} 6-digit multiplication pairs...")
    results = []

    # Check for already completed runs if resumable
    completed = set()
    if os.path.exists(ARITH_RESULTS_FILE):
        with open(ARITH_RESULTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                    completed.add((d["condition"], d["pair_idx"]))
                    results.append(d)
                except Exception:
                    pass

    for idx, (a, b) in enumerate(PAIRS, 1):
        expected_product = a * b
        task = {
            "id": f"arith_{idx}",
            "group": "arith_probe",
            "question": f"Calculate the exact product of {a} and {b}.",
            "expected": expected_product,
            "type": "numeric"
        }

        # Condition 1: no_tools
        if ("no_tools", idx) not in completed:
            runner_dummy = ToolRunner(flaky=False)
            t_start = time.time()
            try:
                res1 = run_no_tools(task, runner_dummy)
                fa1 = res1.get("final_answer", "")
                is_corr1 = check_answer(task, fa1)
                rec1 = {
                    "pair_idx": idx,
                    "condition": "no_tools",
                    "a": a,
                    "b": b,
                    "expected": expected_product,
                    "final_answer": fa1,
                    "correct": is_corr1,
                    "model_calls": res1["model_calls"],
                    "prompt_tokens": res1["prompt_tokens"],
                    "completion_tokens": res1["completion_tokens"],
                    "wall_seconds": round(res1["wall_seconds"], 3),
                    "error": res1.get("error")
                }
            except Exception as e:
                rec1 = {
                    "pair_idx": idx,
                    "condition": "no_tools",
                    "a": a,
                    "b": b,
                    "expected": expected_product,
                    "final_answer": "",
                    "correct": False,
                    "model_calls": 1,
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "wall_seconds": round(time.time() - t_start, 3),
                    "error": str(e)
                }
            with open(ARITH_RESULTS_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec1) + "\n")
            results.append(rec1)
            completed.add(("no_tools", idx))
            print(f"[Arith #{idx}] no_tools: {a} * {b} -> Correct: {rec1['correct']}")
            time.sleep(0.1)

        # Condition 2: single_call with calc tool
        if ("single_call", idx) not in completed:
            runner_calc = ToolRunner(flaky=False)
            t_start = time.time()
            try:
                res2 = run_single_call(task, runner_calc)
                fa2 = res2.get("final_answer", "")
                is_corr2 = check_answer(task, fa2)
                rec2 = {
                    "pair_idx": idx,
                    "condition": "single_call",
                    "a": a,
                    "b": b,
                    "expected": expected_product,
                    "final_answer": fa2,
                    "correct": is_corr2,
                    "model_calls": res2["model_calls"],
                    "prompt_tokens": res2["prompt_tokens"],
                    "completion_tokens": res2["completion_tokens"],
                    "wall_seconds": round(res2["wall_seconds"], 3),
                    "error": res2.get("error")
                }
            except Exception as e:
                rec2 = {
                    "pair_idx": idx,
                    "condition": "single_call",
                    "a": a,
                    "b": b,
                    "expected": expected_product,
                    "final_answer": "",
                    "correct": False,
                    "model_calls": 1,
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "wall_seconds": round(time.time() - t_start, 3),
                    "error": str(e)
                }
            with open(ARITH_RESULTS_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec2) + "\n")
            results.append(rec2)
            completed.add(("single_call", idx))
            print(f"[Arith #{idx}] single_call: {a} * {b} -> Correct: {rec2['correct']}")
            time.sleep(0.1)

    no_tools_recs = [r for r in results if r["condition"] == "no_tools"]
    single_call_recs = [r for r in results if r["condition"] == "single_call"]

    summary = {
        "probe_pairs_count": len(PAIRS),
        "seed": 144,
        "no_tools_total": len(no_tools_recs),
        "no_tools_correct": sum(1 for r in no_tools_recs if r["correct"]),
        "single_call_total": len(single_call_recs),
        "single_call_correct": sum(1 for r in single_call_recs if r["correct"]),
    }
    print("Arithmetic Probe Results:")
    print(f"no_tools: {summary['no_tools_correct']}/{summary['no_tools_total']}")
    print(f"single_call: {summary['single_call_correct']}/{summary['single_call_total']}")
    return summary


if __name__ == "__main__":
    run_arith_probe()
