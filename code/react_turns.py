"""Measures prompt tokens per model call by turn for the ReAct agent only (standard tools, 12 tasks x 3 runs).
Writes react_turns.jsonl and react_turns_summary.json. Uses the same agents.py code as the main benchmark."""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agents, tasks, tools

HERE = os.path.dirname(os.path.abspath(__file__))
orig = agents.call_model
calls = []
def wrapped(*a, **k):
    out = orig(*a, **k)
    calls.append(out[1])  # prompt tokens of this call
    return out
agents.call_model = wrapped

rows = []
for t in tasks.TASKS:
    for run in range(1, 4):
        calls.clear()
        res = agents.run_react(t, tools.ToolRunner(flaky=False))
        rows.append({"task_id": t["id"], "run": run, "correct": tasks.check_answer(t, res["final_answer"]),
                     "prompt_tokens_by_turn": list(calls), "model_calls": res["model_calls"]})
        print(t["id"], run, calls, flush=True)
with open(os.path.join(HERE, "react_turns.jsonl"), "w") as f:
    for r in rows: f.write(json.dumps(r) + "\n")
by = collections.defaultdict(list)
for r in rows:
    for i, p in enumerate(r["prompt_tokens_by_turn"], 1): by[i].append(p)
summ = {str(i): {"n": len(v), "mean_prompt_tokens": round(sum(v)/len(v), 1)} for i, v in sorted(by.items())}
json.dump({"runs": len(rows), "correct": sum(r["correct"] for r in rows), "by_turn": summ}, open(os.path.join(HERE, "react_turns_summary.json"), "w"), indent=1)
print(json.dumps(summ))
