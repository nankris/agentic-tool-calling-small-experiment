"""Computes measured statistics from trace.jsonl and summary.json.

Stats computed:
1. Mean prompt tokens for ReAct turns 1, 2, 3, 4+ (standard condition, temperature=0.0)
2. Mean wall seconds per agent (from summary.json)
3. Mean total tokens per agent (from summary.json)
"""

import json
import math
import os

TRACE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trace.jsonl")
SUMMARY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary.json")


def count_tool_messages(messages):
    """Counts number of 'tool' role messages in the request."""
    return sum(1 for m in messages if m.get("role") == "tool")


def main():
    # --- Load summary.json ---
    with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
        summary = json.load(f)

    print("=== Mean Wall Seconds per Agent (from summary.json) ===")
    for agent, stats in summary.get("agents", {}).items():
        print(f"  {agent}: {stats['mean_wall_seconds']}s")

    print()
    print("=== Mean Total Tokens per Agent (from summary.json) ===")
    for agent, stats in summary.get("agents", {}).items():
        print(f"  {agent}: {stats['mean_total_tokens']} tokens")

    # --- Load trace.jsonl and compute ReAct turn prompt token stats ---
    # For react runs: entries with tools in payload AND temperature=0.0
    # Turn index = number of tool messages in request + 1
    # Turn 1: 0 tool messages (just system + user = 2 messages)
    # Turn 2: 1 tool message  (4 messages total: sys, user, assistant_with_tools, tool)
    # Turn 3: 2 tool messages (6 messages)
    # Turn 4+: 3+ tool messages

    turn_prompt_tokens = {1: [], 2: [], 3: [], 4: []}

    if not os.path.exists(TRACE_FILE):
        print(f"\nTrace file not found: {TRACE_FILE}")
        return

    with open(TRACE_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except Exception:
                continue

            payload = entry.get("request_payload", {})
            temp = payload.get("temperature", None)
            tools = payload.get("tools")
            messages = payload.get("messages", [])
            usage = entry.get("response_body", {}).get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", 0)

            # Only consider: has tools, temperature 0.0, at least 2 messages
            if not tools:
                continue
            if temp != 0.0:
                continue
            if len(messages) < 2:
                continue

            # Count tool messages to determine turn index
            n_tool_msgs = count_tool_messages(messages)
            turn = n_tool_msgs + 1  # Turn 1 = no tool messages yet

            if turn >= 4:
                turn_bucket = 4
            else:
                turn_bucket = turn

            turn_prompt_tokens[turn_bucket].append(prompt_tokens)

    print()
    print("=== Tool-enabled requests by tool-message count (all agents, temp=0.0) ===")
    for turn, tokens in sorted(turn_prompt_tokens.items()):
        if tokens:
            mean_t = sum(tokens) / len(tokens)
            label = f"Turn {turn}" if turn < 4 else "Turn 4+"
            print(f"  {label}: mean={mean_t:.1f} tokens (n={len(tokens)})")
        else:
            label = f"Turn {turn}" if turn < 4 else "Turn 4+"
            print(f"  {label}: no data")

    print()
    print("=== Arithmetic Probe Results (from summary.json) ===")
    arith = summary.get("arithmetic_probe", {})
    if arith:
        print(f"  no_tools: {arith['no_tools_correct']}/{arith['no_tools_total']} correct")
        print(f"  single_call: {arith['single_call_correct']}/{arith['single_call_total']} correct")
        print(f"  Seed: {arith['seed']}, Total pairs: {arith['total_pairs']}")
    else:
        print("  (not in summary.json)")

    print()
    print("=== Flaky Condition Results (from summary.json) ===")
    for agent, stats in summary.get("flaky_condition", {}).items():
        print(f"  {agent}: standard={stats['standard_correct']}/{stats['standard_total']} "
              f"| flaky={stats['flaky_correct']}/{stats['flaky_total']}")


if __name__ == "__main__":
    main()
