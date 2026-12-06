"""Implementations of five agent architectures written from scratch without frameworks."""

import ast
import json
import os
import re
import time
from typing import Any, Dict, List, Optional, Tuple

import requests
from tools import TOOL_DEFINITIONS, ToolRunner, calc

API_KEY = os.environ.get("AGNES_API_KEY", "")
BASE_URL = "https://apihub.agnes-ai.com/v1/chat/completions"
MODEL_NAME = "agnes-3.0-flash"
TRACE_FILE = os.path.join(os.path.dirname(__file__), "trace.jsonl")

def call_model(
    messages: List[Dict[str, Any]],
    tools: Optional[List[Dict[str, Any]]] = None,
    tool_choice: Optional[Any] = None,
    temperature: float = 0.0,
    max_retries: int = 3
) -> Tuple[Dict[str, Any], int, int, float]:
    """Calls the model API with exponential backoff and logs requests/responses without keys."""
    if not API_KEY:
        raise RuntimeError("Set AGNES_API_KEY to run the hosted model experiment.")

    payload: Dict[str, Any] = {
        "model": MODEL_NAME,
        "temperature": temperature,
        "messages": messages
    }
    if tools:
        payload["tools"] = tools
    if tool_choice:
        payload["tool_choice"] = tool_choice

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    start_t = time.time()
    last_err = None
    for attempt in range(max_retries + 1):
        try:
            resp = requests.post(BASE_URL, headers=headers, json=payload, timeout=90)
            if resp.status_code in (429, 500, 502, 503, 504):
                time.sleep(1.5 ** attempt)
                continue
            resp.raise_for_status()
            data = resp.json()
            elapsed = time.time() - start_t
            
            usage = data.get("usage", {})
            prompt_toks = usage.get("prompt_tokens", 0)
            comp_toks = usage.get("completion_tokens", 0)

            # Log trace without authorization header
            trace_entry = {
                "timestamp": time.time(),
                "model": MODEL_NAME,
                "request_payload": payload,
                "response_body": {
                    "id": data.get("id"),
                    "choices": data.get("choices"),
                    "usage": usage
                },
                "elapsed_seconds": round(elapsed, 4)
            }
            with open(TRACE_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(trace_entry) + "\n")

            return data, prompt_toks, comp_toks, elapsed
        except Exception as e:
            last_err = e
            if attempt == max_retries:
                break
            time.sleep(1.5 ** attempt)

    elapsed = time.time() - start_t
    raise RuntimeError(f"API call failed after {max_retries} retries: {last_err}")


def run_no_tools(task: Dict[str, Any], runner: ToolRunner) -> Dict[str, Any]:
    """Agent 1: Model answers directly with no external tools."""
    start_t = time.time()
    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Answer the user task concisely. End your response with 'Final Answer: <answer>'."
        },
        {"role": "user", "content": task["question"]}
    ]
    data, p_toks, c_toks, _ = call_model(messages, tools=None)
    content = data["choices"][0]["message"].get("content", "")
    return {
        "model_calls": 1,
        "tool_calls": 0,
        "prompt_tokens": p_toks,
        "completion_tokens": c_toks,
        "wall_seconds": time.time() - start_t,
        "final_answer": content,
        "error": None
    }


def run_single_call(task: Dict[str, Any], runner: ToolRunner) -> Dict[str, Any]:
    """Agent 2: Exactly one round of tool calling is allowed before generating the final answer."""
    start_t = time.time()
    m_calls = 0
    t_calls = 0
    tot_p = 0
    tot_c = 0

    messages = [
        {
            "role": "system",
            "content": "You are an assistant with access to tools. Solve the user task. End your response with 'Final Answer: <answer>'."
        },
        {"role": "user", "content": task["question"]}
    ]

    # First turn: model can output tool calls
    data, p, c, _ = call_model(messages, tools=TOOL_DEFINITIONS)
    m_calls += 1
    tot_p += p
    tot_c += c
    choice_msg = data["choices"][0]["message"]
    messages.append(choice_msg)

    tool_calls = choice_msg.get("tool_calls") or []
    if tool_calls:
        # Execute tool calls in this single round
        for tc in tool_calls:
            t_calls += 1
            fn_name = tc["function"]["name"]
            try:
                fn_args = json.loads(tc["function"]["arguments"])
            except Exception:
                fn_args = {}
            res = runner.execute(fn_name, fn_args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": str(res)
            })

        # Second and final turn: generate answer from results without further tools
        data2, p2, c2, _ = call_model(messages, tools=None)
        m_calls += 1
        tot_p += p2
        tot_c += c2
        final_text = data2["choices"][0]["message"].get("content", "")
    else:
        final_text = choice_msg.get("content", "")

    return {
        "model_calls": m_calls,
        "tool_calls": t_calls,
        "prompt_tokens": tot_p,
        "completion_tokens": tot_c,
        "wall_seconds": time.time() - start_t,
        "final_answer": final_text,
        "error": None
    }


def run_react(task: Dict[str, Any], runner: ToolRunner, max_iterations: int = 12) -> Dict[str, Any]:
    """Agent 3: Reason-Act-Observe loop until model answers or reaches max iterations."""
    start_t = time.time()
    m_calls = 0
    t_calls = 0
    tot_p = 0
    tot_c = 0

    messages = [
        {
            "role": "system",
            "content": "You are a problem-solving agent with access to tools. Execute necessary tool calls step by step to gather information and compute results. Once you have all required information, provide a clear response ending with 'Final Answer: <answer>'."
        },
        {"role": "user", "content": task["question"]}
    ]

    for _ in range(max_iterations):
        data, p, c, _ = call_model(messages, tools=TOOL_DEFINITIONS)
        m_calls += 1
        tot_p += p
        tot_c += c
        msg = data["choices"][0]["message"]
        messages.append(msg)

        tool_calls = msg.get("tool_calls")
        if not tool_calls:
            # Model finished and produced its final answer
            return {
                "model_calls": m_calls,
                "tool_calls": t_calls,
                "prompt_tokens": tot_p,
                "completion_tokens": tot_c,
                "wall_seconds": time.time() - start_t,
                "final_answer": msg.get("content", ""),
                "messages": messages,
                "error": None
            }

        for tc in tool_calls:
            t_calls += 1
            fn_name = tc["function"]["name"]
            try:
                fn_args = json.loads(tc["function"]["arguments"])
            except Exception:
                fn_args = {}
            res = runner.execute(fn_name, fn_args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": str(res)
            })

    return {
        "model_calls": m_calls,
        "tool_calls": t_calls,
        "prompt_tokens": tot_p,
        "completion_tokens": tot_c,
        "wall_seconds": time.time() - start_t,
        "final_answer": messages[-1].get("content", ""),
        "messages": messages,
        "error": "Reached maximum iteration limit"
    }


def _resolve_placeholders(arg_val: Any, step_results: Dict[int, Any]) -> Any:
    """Replaces {{step_1.field}} or {{step_1}} placeholders with concrete values."""
    if not isinstance(arg_val, str):
        return arg_val

    def repl(m: re.Match) -> str:
        tag = m.group(1).strip()
        parts = tag.split(".")
        ref = parts[0].lower().replace("step_", "").replace("s", "")
        try:
            idx = int(ref)
        except ValueError:
            return m.group(0)

        res = step_results.get(idx, "")
        if len(parts) == 1:
            return str(res)

        data = None
        if isinstance(res, dict):
            data = res
        elif isinstance(res, str):
            try:
                data = ast.literal_eval(res)
            except Exception:
                try:
                    data = json.loads(res)
                except Exception:
                    pass

        if isinstance(data, dict):
            key = parts[1].lower()
            if key in data:
                return str(data[key])
            for k, v in data.items():
                if key in k.lower() or k.lower() in key:
                    return str(v)
        return str(res)

    return re.sub(r"\{\{([^\}]+)\}\}", repl, arg_val)


def parse_plan(plan_raw: str) -> List[Dict[str, Any]]:
    """Robustly parses a plan JSON array, JSON Lines, or embedded code block."""
    clean = plan_raw.strip()
    # 1. Try stripping markdown code fences if present
    fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", clean, re.DOTALL)
    if fence_match:
        clean = fence_match.group(1).strip()

    # 2. Try standard json array
    m = re.search(r"\[.*\]", clean, re.DOTALL)
    if m:
        try:
            parsed = json.loads(m.group(0))
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass

    # 3. Try parsing line-by-line JSON (JSON Lines)
    lines = clean.split("\n")
    steps = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        bm = re.search(r"\{.*\}", line)
        if bm:
            try:
                obj = json.loads(bm.group(0))
                if isinstance(obj, dict) and ("step" in obj or "tool" in obj):
                    steps.append(obj)
            except Exception:
                pass
    if steps:
        return steps

    # 4. Try raw json loads
    try:
        parsed = json.loads(clean)
        if isinstance(parsed, list):
            return parsed
        elif isinstance(parsed, dict):
            return [parsed]
    except Exception:
        pass

    return []


def run_plan_execute(task: Dict[str, Any], runner: ToolRunner, max_replans: int = 1) -> Dict[str, Any]:
    """Agent 4: Planner generates an upfront JSON plan, executor runs it, with replanning on error."""
    start_t = time.time()
    m_calls = 0
    t_calls = 0
    tot_p = 0
    tot_c = 0

    plan_prompt = f"""You are a planner. Available tools:
1. lookup(key): looks up product details (unit_price, weight_kg, discount_tier) or employee records (department, office, hire_year).
   Example: {{"step": 1, "tool": "lookup", "args": {{"key": "widget_pro"}}}}
2. calc(expr): safe arithmetic calculator.
   Example: {{"step": 2, "tool": "calc", "args": {{"expr": "3 * 120"}}}}
3. search_docs(query): searches policy handbook (allowances, discount tiers, stipends, shipping rates).
   Example: {{"step": 1, "tool": "search_docs", "args": {{"query": "discount tier B"}}}}

Output a JSON array of sequential steps to solve the task.
Each step must be: {{"step": <N>, "tool": "lookup"|"calc"|"search_docs", "args": {{...}}}}
  - lookup: use key "key" (e.g. {{"key": "widget_pro"}})
  - calc: use key "expr" (e.g. {{"expr": "3 * 120"}})
  - search_docs: use key "query" (e.g. {{"query": "discount tier B"}})
Use placeholders like "{{{{step_1.unit_price}}}}" or "{{{{step_1}}}}" in arguments when later steps depend on earlier results.
Output ONLY a JSON array, nothing else.

Task: {task["question"]}
"""

    data, p, c, _ = call_model([{"role": "user", "content": plan_prompt}])
    m_calls += 1
    tot_p += p
    tot_c += c
    plan_raw = data["choices"][0]["message"].get("content", "").strip()

    steps = parse_plan(plan_raw)

    step_results: Dict[int, Any] = {}
    replans_used = 0
    i = 0
    while i < len(steps):
        s = steps[i]
        step_idx = s.get("step", i + 1)
        tool_name = s.get("tool", "")
        raw_args = s.get("args", {})

        # Resolve placeholders
        resolved_args = {}
        if isinstance(raw_args, dict):
            for k, v in raw_args.items():
                resolved_args[k] = _resolve_placeholders(v, step_results)
        else:
            # args is not a dict: record as format error, do not silently wrap
            step_results[step_idx] = f"Error: plan format error at step {step_idx}: args must be a dict, got {type(raw_args).__name__}"
            i += 1
            continue

        t_calls += 1
        res = runner.execute(tool_name, resolved_args)
        step_results[step_idx] = res

        # Check for error and trigger replan if allowed
        if str(res).startswith("Error:") and replans_used < max_replans:
            replans_used += 1
            replan_prompt = f"""You are a planner. Available tools:
1. lookup(key): looks up product details (unit_price, weight_kg, discount_tier) or employee records (department, office, hire_year).
   Use key "key" (e.g. {{"key": "widget_pro"}})
2. calc(expr): safe arithmetic calculator.
   Use key "expr" (e.g. {{"expr": "3 * 120"}})
3. search_docs(query): searches policy handbook (allowances, discount tiers, stipends, shipping rates).
   Use key "query" (e.g. {{"query": "discount tier B"}})

Task: {task['question']}
The previous execution encountered an error at step {step_idx}:
Failed tool: {tool_name} with args {resolved_args}
Error message: {res}
Current executed results: {step_results}

Generate a revised remaining plan as a JSON array starting from step {step_idx} to finish solving the task.
Output ONLY the JSON array."""
            data_r, pr, cr, _ = call_model([{"role": "user", "content": replan_prompt}])
            m_calls += 1
            tot_p += pr
            tot_c += cr
            replan_raw = data_r["choices"][0]["message"].get("content", "").strip()
            new_steps = parse_plan(replan_raw)
            if new_steps:
                steps = steps[:i] + new_steps
                continue

        i += 1

    # Final synthesis call
    summary_prompt = f"""Task: {task['question']}
Execution results:
{json.dumps(step_results, indent=2)}

Provide the final answer to the task based strictly on the execution results. End your response with 'Final Answer: <answer>'."""
    data_f, pf, cf, _ = call_model([{"role": "user", "content": summary_prompt}])
    m_calls += 1
    tot_p += pf
    tot_c += cf
    final_answer = data_f["choices"][0]["message"].get("content", "")

    return {
        "model_calls": m_calls,
        "tool_calls": t_calls,
        "prompt_tokens": tot_p,
        "completion_tokens": tot_c,
        "wall_seconds": time.time() - start_t,
        "final_answer": final_answer,
        "error": None
    }


def run_plan_execute_replan4(task: Dict[str, Any], runner: ToolRunner) -> Dict[str, Any]:
    """Agent 4 variant: Plan-and-Execute with up to 4 replans upon tool error."""
    return run_plan_execute(task, runner, max_replans=4)


def run_react_reflect(task: Dict[str, Any], runner: ToolRunner) -> Dict[str, Any]:
    """Agent 5: ReAct loop followed by an explicit self-critique/reflection turn."""
    start_t = time.time()
    react_res = run_react(task, runner)
    m_calls = react_res["model_calls"]
    t_calls = react_res["tool_calls"]
    tot_p = react_res["prompt_tokens"]
    tot_c = react_res["completion_tokens"]
    candidate = react_res["final_answer"]

    # Reflection call: critique and revise
    history_summary = []
    for m in react_res.get("messages", []):
        if m.get("role") == "tool":
            history_summary.append(f"Tool Result ({m.get('tool_call_id')}): {m.get('content')}")
        elif m.get("role") == "assistant" and m.get("tool_calls"):
            calls_str = ", ".join(f"{c['function']['name']}({c['function']['arguments']})" for c in m["tool_calls"])
            history_summary.append(f"Action: {calls_str}")

    reflect_prompt = f"""You are a verification and critique assistant.
Task: {task['question']}

Execution History:
{chr(10).join(history_summary)}

Proposed Candidate Answer:
{candidate}

Review the task, the exact tool results, and the proposed answer.
1. Check if the candidate answer accurately addresses the question.
2. Verify all numbers and arithmetic calculations.
3. If there is any discrepancy or error, correct it.
State a concise critique in 1-2 sentences, then write 'Final Answer: <verified answer>'."""

    data, p, c, _ = call_model([{"role": "user", "content": reflect_prompt}])
    m_calls += 1
    tot_p += p
    tot_c += c
    reflected_answer = data["choices"][0]["message"].get("content", "")

    return {
        "model_calls": m_calls,
        "tool_calls": t_calls,
        "prompt_tokens": tot_p,
        "completion_tokens": tot_c,
        "wall_seconds": time.time() - start_t,
        "final_answer": reflected_answer,
        "error": react_res.get("error")
    }
