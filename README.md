# Agentic tool calling: a small corrected diagnostic

A small synthetic benchmark compares tool-calling agent designs and their recovery from transient lookup failures.

**Write-up:** *Agentic Tool Calling and the Basic Types of Agents, With a Small Experiment I Had to Correct Twice* (draft, not yet published) on [Tech in General](https://nandigamharikrishna.substack.com); the draft is in [blog.md](blog.md).

## Question

How do direct answers, a single tool-call round, ReAct, plan-and-execute, and reflection compare on accuracy and cost, including when lookups fail once per key?

## Setup

The synthetic tasks and local calculator, lookup and document-search tools are defined in `code/tasks.py` and `code/tools.py`. The experiment used `agnes-3.0-flash` through a hosted API at temperature 0. There are 12 tasks, 3 runs per task and agent, and 324 recorded runs in total, including the flaky condition. The six configurations include two plan-and-execute variants with different replan limits. The ReAct loop is capped at 12 iterations. See `code/summary.json` and `blog.md` for details. The provider's inference hardware and the original client hardware were not recorded; no local GPU is needed for analysis.

## Results

Correct runs out of 36 in the standard condition, copied from `code/summary.json`:

| Configuration | Correct | Mean total tokens |
|---|---:|---:|
| no_tools | 3 | 352.5 |
| single_call | 28 | 955.7 |
| react | 34 | 2118.7 |
| plan_execute | 34 | 995.8 |
| plan_execute_replan4 | 34 | 1001.7 |
| react_reflect | 36 | 2564.7 |

In the flaky condition, `code/summary.json` records 36/36 for `react`, 22/36 for `plan_execute`, and 35/36 for `plan_execute_replan4`.

## Reproduce

From a fresh clone, with Python and pip installed:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python code/run_all.py --summarize-only
python code/verify_blog.py
python code/compute_stats.py
python code/generate_figures.py
```

These analysis and chart commands are CPU-only and require no model calls. The summary command rebuilds `code/summary.json` from the committed `code/results.jsonl` and `code/arith_results.jsonl`; figure generation overwrites the generated figures. Run in a copy if preserving the original files matters. `python code/run_all.py --rescore` also rewrites the raw correctness flags and summary using the current checker.

To collect new runs, obtain access to the hosted API, set `AGNES_API_KEY` in the environment, and run `python code/run_all.py`. This uses a network service and may incur charges; it resumes existing records, so use a separate copy with the existing results and trace moved aside for a fresh run. `python code/arith_probe.py` and `python code/react_turns.py` also call the hosted API and overwrite their respective probe outputs. No local GPU is required. Provider availability and reproducibility are outside this repository's control.

## Repository layout

- `code/`: agents, tools, tasks, runner, analysis scripts, raw results and summaries.
- `outputs/`: historical data used to verify the correction discussed in the draft.
- `figures/`: generated diagrams and charts.
- `sources/NOTES.md`: research references; `blog.md`: the draft.

## Licences

The code is MIT licensed; see [LICENSE](LICENSE). The tasks and tool data are synthetic and included in the repository; no external dataset card applies. The hosted `agnes-3.0-flash` model's licence and underlying model identity are not documented in the repository, and its model card could not be verified offline. Confirm the provider's terms and rights before publication. Model weights are not redistributed.

## Caveats

This is a small synthetic diagnostic using one hosted model; results do not establish production performance. The arithmetic probe uses a single seed. The original scorer was too lenient and the plan harness was corrected; historical results are retained for context. The expected answer for `task_c4` omits a shipping credit, making an alternative answer defensible, and scores remain as recorded. The model's identity, licence, inference hardware and service stability are unverified, and reruns may differ. The write-up is still a draft.
