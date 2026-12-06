"""Runner for the agent evaluation experiment.
Runs all agents across tasks with repeats, logs raw traces and results,
and computes summary statistics.
Supports resumability and --summarize-only.
"""

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List, Set, Tuple

# Ensure local imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tasks import TASKS, check_answer
from tools import ToolRunner
from agents import (
    run_no_tools,
    run_single_call,
    run_react,
    run_plan_execute,
    run_plan_execute_replan4,
    run_react_reflect
)

AGENT_FUNCS = {
    "no_tools": run_no_tools,
    "single_call": run_single_call,
    "react": run_react,
    "plan_execute": run_plan_execute,
    "plan_execute_replan4": run_plan_execute_replan4,
    "react_reflect": run_react_reflect,
}

RESULTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.jsonl")
SUMMARY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary.json")

def load_completed_runs() -> Set[Tuple[str, str, int, bool]]:
    """Loads set of (agent, task_id, run_idx, flaky) already in results.jsonl."""
    completed = set()
    if not os.path.exists(RESULTS_FILE):
        return completed
    with open(RESULTS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
                key = (d["agent"], d["task_id"], d["run_idx"], d.get("flaky", False))
                completed.add(key)
            except Exception:
                continue
    return completed

def compute_summary() -> Dict[str, Any]:
    """Reads results.jsonl and computes structured summary statistics."""
    if not os.path.exists(RESULTS_FILE):
        return {}

    all_records = []
    with open(RESULTS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                all_records.append(json.loads(line))
            except Exception:
                continue

    # Split standard baseline runs and flaky condition runs
    standard_records = [r for r in all_records if not r.get("flaky", False)]
    flaky_records = [r for r in all_records if r.get("flaky", False)]

    summary: Dict[str, Any] = {
        "total_runs": len(all_records),
        "standard_runs": len(standard_records),
        "flaky_runs": len(flaky_records),
        "agents": {},
        "by_group": {},
        "flaky_condition": {}
    }

    # Standard per-agent stats
    agent_names = ["no_tools", "single_call", "react", "plan_execute", "plan_execute_replan4", "react_reflect"]
    for agent in agent_names:
        recs = [r for r in standard_records if r["agent"] == agent]
        if not recs:
            continue
        total = len(recs)
        correct = sum(1 for r in recs if r["correct"])
        mean_model_calls = sum(r["model_calls"] for r in recs) / total
        mean_tool_calls = sum(r["tool_calls"] for r in recs) / total
        mean_prompt_tokens = sum(r["prompt_tokens"] for r in recs) / total
        mean_comp_tokens = sum(r["completion_tokens"] for r in recs) / total
        mean_total_tokens = sum(r["prompt_tokens"] + r["completion_tokens"] for r in recs) / total
        mean_wall_seconds = sum(r["wall_seconds"] for r in recs) / total

        summary["agents"][agent] = {
            "total_runs": total,
            "correct_runs": correct,
            "accuracy": round(correct / total, 4),
            "mean_model_calls": round(mean_model_calls, 2),
            "mean_tool_calls": round(mean_tool_calls, 2),
            "mean_prompt_tokens": round(mean_prompt_tokens, 1),
            "mean_completion_tokens": round(mean_comp_tokens, 1),
            "mean_total_tokens": round(mean_total_tokens, 1),
            "mean_wall_seconds": round(mean_wall_seconds, 2)
        }

    # Accuracy by group and agent
    groups = ["single_step", "multi_step", "complex"]
    for g in groups:
        summary["by_group"][g] = {}
        for agent in agent_names:
            recs = [r for r in standard_records if r["agent"] == agent and r.get("task_group") == g]
            if not recs:
                continue
            total = len(recs)
            correct = sum(1 for r in recs if r["correct"])
            summary["by_group"][g][agent] = {
                "total_runs": total,
                "correct_runs": correct,
                "accuracy": round(correct / total, 4)
            }

    # Flaky condition comparison (react vs plan_execute vs plan_execute_replan4)
    for agent in ["react", "plan_execute", "plan_execute_replan4"]:
        normal_recs = [r for r in standard_records if r["agent"] == agent]
        flaky_recs = [r for r in flaky_records if r["agent"] == agent]
        
        n_tot = len(normal_recs)
        n_corr = sum(1 for r in normal_recs if r["correct"]) if n_tot else 0
        f_tot = len(flaky_recs)
        f_corr = sum(1 for r in flaky_recs if r["correct"]) if f_tot else 0

        summary["flaky_condition"][agent] = {
            "standard_total": n_tot,
            "standard_correct": n_corr,
            "standard_accuracy": round(n_corr / n_tot, 4) if n_tot else 0.0,
            "flaky_total": f_tot,
            "flaky_correct": f_corr,
            "flaky_accuracy": round(f_corr / f_tot, 4) if f_tot else 0.0,
        }

    # Arithmetic probe results
    arith_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arith_results.jsonl")
    if os.path.exists(arith_file):
        no_tools_c = 0
        no_tools_t = 0
        single_c = 0
        single_t = 0
        with open(arith_file, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    ar = json.loads(line)
                    if ar.get("condition") == "no_tools":
                        no_tools_t += 1
                        if ar.get("correct"):
                            no_tools_c += 1
                    elif ar.get("condition") == "single_call":
                        single_t += 1
                        if ar.get("correct"):
                            single_c += 1
                except Exception:
                    pass
        summary["arithmetic_probe"] = {
            "total_pairs": 20,
            "seed": 144,
            "no_tools_correct": no_tools_c,
            "no_tools_total": no_tools_t,
            "single_call_correct": single_c,
            "single_call_total": single_t
        }

    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return summary


def run_experiment(num_runs: int = 3):
    completed = load_completed_runs()
    total_calls_budget = 600

    print(f"Loaded {len(completed)} existing runs from {RESULTS_FILE}")

    # Standard condition: all agents on all 12 tasks, N = 3
    agents_standard = ["no_tools", "single_call", "react", "plan_execute", "plan_execute_replan4", "react_reflect"]
    for r_idx in range(1, num_runs + 1):
        for task in TASKS:
            for agent_name in agents_standard:
                key = (agent_name, task["id"], r_idx, False)
                if key in completed:
                    continue

                fn = AGENT_FUNCS[agent_name]
                runner = ToolRunner(flaky=False)
                try:
                    res = fn(task, runner)
                    is_correct = check_answer(task, res.get("final_answer", ""))
                    record = {
                        "agent": agent_name,
                        "task_id": task["id"],
                        "task_group": task["group"],
                        "run_idx": r_idx,
                        "flaky": False,
                        "correct": is_correct,
                        "model_calls": res["model_calls"],
                        "tool_calls": res["tool_calls"],
                        "prompt_tokens": res["prompt_tokens"],
                        "completion_tokens": res["completion_tokens"],
                        "wall_seconds": round(res["wall_seconds"], 3),
                        "final_answer": res["final_answer"],
                        "error": res.get("error")
                    }
                except Exception as e:
                    record = {
                        "agent": agent_name,
                        "task_id": task["id"],
                        "task_group": task["group"],
                        "run_idx": r_idx,
                        "flaky": False,
                        "correct": False,
                        "model_calls": 1,
                        "tool_calls": 0,
                        "prompt_tokens": 0,
                        "completion_tokens": 0,
                        "wall_seconds": 0.0,
                        "final_answer": "",
                        "error": str(e)
                    }

                with open(RESULTS_FILE, "a", encoding="utf-8") as f:
                    f.write(json.dumps(record) + "\n")
                completed.add(key)
                print(f"[{agent_name}] Task: {task['id']} Run: {r_idx} -> Correct: {record['correct']} ({record['model_calls']} calls, {record['wall_seconds']}s)")
                # small pause to be gentle with rate limits
                time.sleep(0.1)

    # Flaky condition: react, plan_execute, and plan_execute_replan4 on all 12 tasks, N = 3
    agents_flaky = ["react", "plan_execute", "plan_execute_replan4"]
    for r_idx in range(1, num_runs + 1):
        for task in TASKS:
            for agent_name in agents_flaky:
                key = (agent_name, task["id"], r_idx, True)
                if key in completed:
                    continue

                fn = AGENT_FUNCS[agent_name]
                runner = ToolRunner(flaky=True)
                try:
                    res = fn(task, runner)
                    is_correct = check_answer(task, res.get("final_answer", ""))
                    record = {
                        "agent": agent_name,
                        "task_id": task["id"],
                        "task_group": task["group"],
                        "run_idx": r_idx,
                        "flaky": True,
                        "correct": is_correct,
                        "model_calls": res["model_calls"],
                        "tool_calls": res["tool_calls"],
                        "prompt_tokens": res["prompt_tokens"],
                        "completion_tokens": res["completion_tokens"],
                        "wall_seconds": round(res["wall_seconds"], 3),
                        "final_answer": res["final_answer"],
                        "error": res.get("error")
                    }
                except Exception as e:
                    record = {
                        "agent": agent_name,
                        "task_id": task["id"],
                        "task_group": task["group"],
                        "run_idx": r_idx,
                        "flaky": True,
                        "correct": False,
                        "model_calls": 1,
                        "tool_calls": 0,
                        "prompt_tokens": 0,
                        "completion_tokens": 0,
                        "wall_seconds": 0.0,
                        "final_answer": "",
                        "error": str(e)
                    }

                with open(RESULTS_FILE, "a", encoding="utf-8") as f:
                    f.write(json.dumps(record) + "\n")
                completed.add(key)
                print(f"[FLAKY-{agent_name}] Task: {task['id']} Run: {r_idx} -> Correct: {record['correct']} ({record['model_calls']} calls, {record['wall_seconds']}s)")
                time.sleep(0.1)

    print("Experiment completed. Computing summary...")
    summary = compute_summary()
    print("Summary written to", SUMMARY_FILE)


def rescore_results():
    """Rescores all records in results.jsonl using strict check_answer,
    writes code/rescore_diff.md, updates results.jsonl, and recomputes summary.json.
    """
    task_map = {t["id"]: t for t in TASKS}
    records = []
    diffs = []
    if not os.path.exists(RESULTS_FILE):
        print(f"No {RESULTS_FILE} found to rescore.")
        return []

    with open(RESULTS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            records.append(json.loads(line))

    for r in records:
        task = task_map.get(r["task_id"])
        if not task:
            continue
        old_c = r["correct"]
        new_c = check_answer(task, r.get("final_answer", ""))
        if old_c != new_c:
            diffs.append({
                "agent": r["agent"],
                "task_id": r["task_id"],
                "run_idx": r["run_idx"],
                "flaky": r.get("flaky", False),
                "old": old_c,
                "new": new_c,
                "final_answer": r.get("final_answer", "")
            })
            r["correct"] = new_c

    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")

    diff_md_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rescore_diff.md")
    with open(diff_md_path, "w", encoding="utf-8") as f:
        f.write("# Rescoring Differences (Strict Checker Audit)\n\n")
        f.write(f"Total rows changed: {len(diffs)}\n\n")
        for d in diffs:
            f.write(f"## {d['agent']} - {d['task_id']} (Run {d['run_idx']})\n\n")
            f.write(f"- Flaky condition: {d['flaky']}\n")
            f.write(f"- Old correctness: {d['old']}\n")
            f.write(f"- New correctness: {d['new']}\n")
            f.write("- Final answer text:\n\n```\n" + d["final_answer"] + "\n```\n\n")

    print(f"Rescored {len(records)} records. Found {len(diffs)} changes.")
    print(f"Diff written to {diff_md_path}")
    summary = compute_summary()
    print("Summary recomputed and written to", SUMMARY_FILE)
    return diffs


def main():
    parser = argparse.ArgumentParser(description="Run agent evaluation experiment.")
    parser.add_argument("--summarize-only", action="store_true", help="Only compute summary from existing results.jsonl")
    parser.add_argument("--rescore", action="store_true", help="Rescore existing results.jsonl without new API calls")
    parser.add_argument("--rerun-plan", action="store_true", help="Clear plan_execute rows and run plan_execute and plan_execute_replan4")
    parser.add_argument("--runs", type=int, default=3, help="Number of repetitions per task (default 3)")
    args = parser.parse_args()

    if not (args.rescore or args.summarize_only) and not os.environ.get("AGNES_API_KEY"):
        parser.error("Set AGNES_API_KEY to run the hosted model experiment.")

    if args.rescore:
        rescore_results()
    elif args.summarize_only:
        summary = compute_summary()
        print(f"Summary computed from {RESULTS_FILE}:")
        print(json.dumps(summary, indent=2))
    elif args.rerun_plan:
        if os.path.exists(RESULTS_FILE):
            keep = []
            removed = 0
            with open(RESULTS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip(): continue
                    r = json.loads(line)
                    if r["agent"] in ("plan_execute", "plan_execute_replan4"):
                        removed += 1
                    else:
                        keep.append(r)
            with open(RESULTS_FILE, "w", encoding="utf-8") as f:
                for r in keep:
                    f.write(json.dumps(r) + "\n")
            print(f"Cleared {removed} plan_execute and plan_execute_replan4 rows. Retained {len(keep)} rows for other agents.")

        # Run only plan_execute and plan_execute_replan4 (standard + flaky conditions)
        agents_to_rerun = ["plan_execute", "plan_execute_replan4"]
        completed = load_completed_runs()

        # Standard condition
        for r_idx in range(1, args.runs + 1):
            for task in TASKS:
                for agent_name in agents_to_rerun:
                    key = (agent_name, task["id"], r_idx, False)
                    if key in completed:
                        continue
                    fn = AGENT_FUNCS[agent_name]
                    runner = ToolRunner(flaky=False)
                    try:
                        res = fn(task, runner)
                        is_correct = check_answer(task, res.get("final_answer", ""))
                        record = {
                            "agent": agent_name,
                            "task_id": task["id"],
                            "task_group": task["group"],
                            "run_idx": r_idx,
                            "flaky": False,
                            "correct": is_correct,
                            "model_calls": res["model_calls"],
                            "tool_calls": res["tool_calls"],
                            "prompt_tokens": res["prompt_tokens"],
                            "completion_tokens": res["completion_tokens"],
                            "wall_seconds": round(res["wall_seconds"], 3),
                            "final_answer": res["final_answer"],
                            "error": res.get("error")
                        }
                    except Exception as e:
                        record = {
                            "agent": agent_name,
                            "task_id": task["id"],
                            "task_group": task["group"],
                            "run_idx": r_idx,
                            "flaky": False,
                            "correct": False,
                            "model_calls": 1,
                            "tool_calls": 0,
                            "prompt_tokens": 0,
                            "completion_tokens": 0,
                            "wall_seconds": 0.0,
                            "final_answer": "",
                            "error": str(e)
                        }
                    with open(RESULTS_FILE, "a", encoding="utf-8") as f:
                        f.write(json.dumps(record) + "\n")
                    completed.add(key)
                    print(f"[{agent_name}] Task: {task['id']} Run: {r_idx} -> Correct: {record['correct']} ({record['model_calls']} calls, {record['wall_seconds']}s)")
                    time.sleep(0.1)

        # Flaky condition
        for r_idx in range(1, args.runs + 1):
            for task in TASKS:
                for agent_name in agents_to_rerun:
                    key = (agent_name, task["id"], r_idx, True)
                    if key in completed:
                        continue
                    fn = AGENT_FUNCS[agent_name]
                    runner = ToolRunner(flaky=True)
                    try:
                        res = fn(task, runner)
                        is_correct = check_answer(task, res.get("final_answer", ""))
                        record = {
                            "agent": agent_name,
                            "task_id": task["id"],
                            "task_group": task["group"],
                            "run_idx": r_idx,
                            "flaky": True,
                            "correct": is_correct,
                            "model_calls": res["model_calls"],
                            "tool_calls": res["tool_calls"],
                            "prompt_tokens": res["prompt_tokens"],
                            "completion_tokens": res["completion_tokens"],
                            "wall_seconds": round(res["wall_seconds"], 3),
                            "final_answer": res["final_answer"],
                            "error": res.get("error")
                        }
                    except Exception as e:
                        record = {
                            "agent": agent_name,
                            "task_id": task["id"],
                            "task_group": task["group"],
                            "run_idx": r_idx,
                            "flaky": True,
                            "correct": False,
                            "model_calls": 1,
                            "tool_calls": 0,
                            "prompt_tokens": 0,
                            "completion_tokens": 0,
                            "wall_seconds": 0.0,
                            "final_answer": "",
                            "error": str(e)
                        }
                    with open(RESULTS_FILE, "a", encoding="utf-8") as f:
                        f.write(json.dumps(record) + "\n")
                    completed.add(key)
                    print(f"[FLAKY-{agent_name}] Task: {task['id']} Run: {r_idx} -> Correct: {record['correct']} ({record['model_calls']} calls, {record['wall_seconds']}s)")
                    time.sleep(0.1)

        print("Plan rerun completed. Computing summary...")
        summary = compute_summary()
        print("Summary written to", SUMMARY_FILE)
    else:
        run_experiment(num_runs=args.runs)

if __name__ == "__main__":
    main()
