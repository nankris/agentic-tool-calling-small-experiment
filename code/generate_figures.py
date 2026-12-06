"""Generates high-resolution publication figures and conceptual diagrams.
Off-white background #fbfaf7, clean typography, 200 DPI, dark text.
"""

import json
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

FIGURES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
SUMMARY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary.json")
BG_COLOR = "#fbfaf7"
TEXT_COLOR = "#1c1917"
ACCENT_BLUE = "#1e40af"
ACCENT_GREEN = "#15803d"
ACCENT_AMBER = "#b45309"
ACCENT_RED = "#b91c1c"
ACCENT_PURPLE = "#6b21a8"

def setup_style():
    plt.rcParams["figure.facecolor"] = BG_COLOR
    plt.rcParams["axes.facecolor"] = BG_COLOR
    plt.rcParams["text.color"] = TEXT_COLOR
    plt.rcParams["axes.labelcolor"] = TEXT_COLOR
    plt.rcParams["xtick.color"] = TEXT_COLOR
    plt.rcParams["ytick.color"] = TEXT_COLOR
    plt.rcParams["font.sans-serif"] = ["Helvetica", "DejaVu Sans", "Arial"]
    plt.rcParams["font.family"] = "sans-serif"

def draw_diagram_tool_call():
    """diag_tool_call.png: The mechanical 4-step tool calling message sequence."""
    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=200)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")

    # Titles
    ax.text(5, 6.5, "Tool Calling Execution Sequence", ha="center", va="center", fontsize=14, weight="bold", color=TEXT_COLOR)
    ax.text(5, 6.1, "The model emits structured JSON; host application code executes the tool", ha="center", va="center", fontsize=9.5, color="#57534e")

    # Roles columns
    ax.text(2.0, 5.4, "Host Application (Your Code)", ha="center", va="center", fontsize=11, weight="bold", color="#0369a1")
    ax.text(8.0, 5.4, "Language Model API", ha="center", va="center", fontsize=11, weight="bold", color="#7c2d12")

    # Lifeline verticals
    ax.plot([2.0, 2.0], [0.6, 5.1], color="#cbd5e1", lw=1.5, ls="--")
    ax.plot([8.0, 8.0], [0.6, 5.1], color="#cbd5e1", lw=1.5, ls="--")

    steps = [
        (4.4, "1. User Message + Tool Schemas", "right", "#0284c7"),
        (3.4, "2. tool_calls: calc(expr='3*120')", "left", "#ea580c"),
        (2.4, "3. tool_result: '360' (Executed locally)", "right", "#16a34a"),
        (1.4, "4. Final Answer Text ('Cost is 360')", "left", "#9333ea")
    ]

    for y, label, direction, color in steps:
        if direction == "right":
            # Arrow from 2.0 to 8.0
            ax.annotate("", xy=(7.9, y), xytext=(2.1, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=2, mutation_scale=12))
            ax.text(5.0, y + 0.22, label, ha="center", va="bottom", fontsize=9.5, weight="semibold", color=color,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor=BG_COLOR, edgecolor="#e2e8f0", lw=0.8))
        else:
            # Arrow from 8.0 to 2.0
            ax.annotate("", xy=(2.1, y), xytext=(7.9, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=2, mutation_scale=12))
            ax.text(5.0, y + 0.22, label, ha="center", va="bottom", fontsize=9.5, weight="semibold", color=color,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor=BG_COLOR, edgecolor="#e2e8f0", lw=0.8))

    # Note at bottom
    ax.text(5, 0.4, "Model never runs code directly. Host code dispatches execution and injects result.",
            ha="center", va="center", fontsize=8.5, style="italic", color="#78716c")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "diag_tool_call.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def draw_diagram_react():
    """diag_react.png: The Reason-Act-Observe ReAct loop."""
    fig, ax = plt.subplots(figsize=(8.5, 5.0), dpi=200)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5, 5.7, "ReAct Loop Architecture", ha="center", va="center", fontsize=14, weight="bold", color=TEXT_COLOR)
    ax.text(5, 5.3, "Interleaved Reason, Act, and Observe steps until completion", ha="center", va="center", fontsize=9.5, color="#57534e")

    # Boxes
    boxes = [
        ("Task Input", 1.2, 3.2, 1.4, 0.9, "#f1f5f9", "#475569"),
        ("Model (Reason)\nGenerate Thought &\nTool Request", 3.7, 3.2, 1.9, 1.1, "#e0f2fe", "#0369a1"),
        ("Tool Execution (Act)\nRun local tool\n(calc, lookup, docs)", 7.1, 3.2, 1.9, 1.1, "#dcfce7", "#15803d"),
        ("Final Answer", 3.7, 0.9, 1.8, 0.8, "#fef3c7", "#b45309")
    ]

    for text, x, y, w, h, bg, border in boxes:
        rect = patches.FancyBboxPatch((x - w/2, y - h/2), w, h,
                                      boxstyle="round,pad=0.1", fc=bg, ec=border, lw=1.5)
        ax.add_patch(rect)
        ax.text(x, y, text, ha="center", va="center", fontsize=9, weight="bold", color=TEXT_COLOR)

    # Task -> Reason
    ax.annotate("", xy=(2.7, 3.2), xytext=(2.0, 3.2),
                arrowprops=dict(arrowstyle="->", color="#334155", lw=1.5, mutation_scale=10))

    # Reason -> Act (straight arrow)
    ax.annotate("", xy=(6.1, 3.0), xytext=(4.7, 3.0),
                arrowprops=dict(arrowstyle="->", color="#0369a1", lw=1.5, mutation_scale=10))
    ax.text(5.4, 2.75, "tool_call", ha="center", va="top", fontsize=8.5, color="#0369a1", weight="bold")

    # Act -> Reason (curving over the top, clearly outside boxes)
    ax.annotate("", xy=(3.7, 3.8), xytext=(7.1, 3.8),
                arrowprops=dict(arrowstyle="->", color="#15803d", lw=1.8, mutation_scale=12,
                                connectionstyle="arc3,rad=0.45"))
    ax.text(5.4, 4.75, "Observation (tool_result)", ha="center", va="center", fontsize=8.5, color="#15803d", weight="bold",
            bbox=dict(boxstyle="round,pad=0.2", facecolor=BG_COLOR, edgecolor="#bbf7d0", lw=0.8))

    # Reason -> Final Answer
    ax.annotate("", xy=(3.7, 1.35), xytext=(3.7, 2.6),
                arrowprops=dict(arrowstyle="->", color="#b45309", lw=1.5, mutation_scale=10))
    ax.text(4.4, 1.95, "No tools called\n(Task Solved)", ha="left", va="center", fontsize=8, color="#b45309")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "diag_react.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def draw_diagram_plan_execute():
    """diag_plan_execute.png: The Plan-and-Execute flow with optional replan."""
    fig, ax = plt.subplots(figsize=(8.8, 5.0), dpi=200)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5.25, 5.7, "Plan-and-Execute Architecture", ha="center", va="center", fontsize=14, weight="bold", color=TEXT_COLOR)
    ax.text(5.25, 5.3, "Upfront plan decomposition followed by sequential tool execution and synthesis", ha="center", va="center", fontsize=9.5, color="#57534e")

    # Stages
    stages = [
        ("Task Input", 1.0, 3.2, 1.2, 0.8, "#f1f5f9", "#475569"),
        ("1. Planner LLM\nProduces JSON plan\n[step 1, step 2...]", 3.2, 3.2, 1.9, 1.1, "#e0f2fe", "#0369a1"),
        ("2. Execution Engine\nRuns tools & resolves\nplaceholder values", 6.1, 3.2, 2.1, 1.1, "#dcfce7", "#15803d"),
        ("3. Synthesizer LLM\nFinal Answer from\nall step results", 9.1, 3.2, 1.8, 1.1, "#fef3c7", "#b45309"),
        ("Replanner\n(Triggered on error)", 6.1, 1.2, 2.1, 0.8, "#fee2e2", "#b91c1c")
    ]

    for text, x, y, w, h, bg, border in stages:
        rect = patches.FancyBboxPatch((x - w/2, y - h/2), w, h,
                                      boxstyle="round,pad=0.1", fc=bg, ec=border, lw=1.5)
        ax.add_patch(rect)
        ax.text(x, y, text, ha="center", va="center", fontsize=8.5, weight="bold", color=TEXT_COLOR)

    # Connections
    ax.annotate("", xy=(2.2, 3.2), xytext=(1.65, 3.2),
                arrowprops=dict(arrowstyle="->", color="#334155", lw=1.5, mutation_scale=10))
    ax.annotate("", xy=(5.0, 3.2), xytext=(4.2, 3.2),
                arrowprops=dict(arrowstyle="->", color="#0369a1", lw=1.5, mutation_scale=10))
    ax.annotate("", xy=(8.15, 3.2), xytext=(7.2, 3.2),
                arrowprops=dict(arrowstyle="->", color="#15803d", lw=1.5, mutation_scale=10))

    # Replan downward arrow
    ax.annotate("", xy=(6.5, 1.65), xytext=(6.5, 2.6),
                arrowprops=dict(arrowstyle="->", color="#b91c1c", lw=1.5, mutation_scale=10))
    ax.text(6.65, 2.1, "Step error", ha="left", va="center", fontsize=8, color="#b91c1c", weight="bold")

    # Replan upward arrow
    ax.annotate("", xy=(5.7, 2.6), xytext=(5.7, 1.65),
                arrowprops=dict(arrowstyle="->", color="#b91c1c", lw=1.5, mutation_scale=10))
    ax.text(5.55, 2.1, "Revised plan", ha="right", va="center", fontsize=8, color="#b91c1c", weight="bold")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "diag_plan_execute.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def draw_diagram_orchestrator():
    """diag_orchestrator.png: Orchestrator and Workers / Multi-Agent flow."""
    fig, ax = plt.subplots(figsize=(8.8, 5.0), dpi=200)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(5, 5.7, "Orchestrator and Workers Pattern", ha="center", va="center", fontsize=14, weight="bold", color=TEXT_COLOR)
    ax.text(5, 5.3, "Central agent breaks tasks down and dispatches to specialized subagents", ha="center", va="center", fontsize=9.5, color="#57534e")

    # Orchestrator
    rect_o = patches.FancyBboxPatch((3.7, 3.3), 2.6, 1.2, boxstyle="round,pad=0.1", fc="#e0f2fe", ec="#0369a1", lw=1.5)
    ax.add_patch(rect_o)
    ax.text(5.0, 3.9, "Orchestrator Agent\n(Plans, delegates, synthesizes)", ha="center", va="center", fontsize=9.5, weight="bold", color=TEXT_COLOR)

    # User input
    rect_u = patches.FancyBboxPatch((0.5, 3.55), 1.8, 0.7, boxstyle="round,pad=0.1", fc="#f1f5f9", ec="#475569", lw=1.5)
    ax.add_patch(rect_u)
    ax.text(1.4, 3.9, "Complex Task", ha="center", va="center", fontsize=9, weight="bold", color=TEXT_COLOR)
    ax.annotate("", xy=(3.65, 3.9), xytext=(2.45, 3.9),
                arrowprops=dict(arrowstyle="->", color="#334155", lw=1.5, mutation_scale=10))

    # Workers
    workers = [
        ("Worker 1: Research\n(Search Docs)", 2.0, 1.2, "#dcfce7", "#15803d"),
        ("Worker 2: Data Lookup\n(Product Database)", 5.0, 1.2, "#dcfce7", "#15803d"),
        ("Worker 3: Calculation\n(Safe Calculator)", 8.0, 1.2, "#dcfce7", "#15803d")
    ]

    for title, x, y, bg, ec in workers:
        rect_w = patches.FancyBboxPatch((x - 1.2, y - 0.5), 2.4, 1.0, boxstyle="round,pad=0.1", fc=bg, ec=ec, lw=1.5)
        ax.add_patch(rect_w)
        ax.text(x, y, title, ha="center", va="center", fontsize=8.5, weight="bold", color=TEXT_COLOR)
        # Bi-directional arrows with orchestrator
        ax.annotate("", xy=(x, 1.8), xytext=(4.2 + (x - 2.0)*0.26, 3.25),
                    arrowprops=dict(arrowstyle="<->", color="#0284c7", lw=1.6, mutation_scale=10))

    ax.text(5.0, 2.5, "Dynamic subtask delegation & returned results", ha="center", va="center", fontsize=8, color="#0369a1", style="italic")

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "diag_orchestrator.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def draw_fig_accuracy(summary):
    """fig_accuracy.png: Correct runs per agent split by task group."""
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=200)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    agents = ["no_tools", "single_call", "react", "plan_execute", "plan_execute_replan4", "react_reflect"]
    labels = ["No tools", "Single call", "ReAct", "Plan+Exec\n(1 replan)", "Plan+Exec\n(4 replans)", "ReAct+\nReflect"]
    groups = ["single_step", "multi_step", "complex"]
    group_titles = ["Single-step (12 runs)", "Multi-step (12 runs)", "Complex (12 runs)"]
    
    x = np.arange(len(agents))
    width = 0.25

    colors = ["#94a3b8", "#38bdf8", "#3b82f6"]

    for i, g in enumerate(groups):
        correct_counts = []
        for a in agents:
            stats = summary["by_group"].get(g, {}).get(a, {})
            correct_counts.append(stats.get("correct_runs", 0))
        offset = (i - 1) * width
        rects = ax.bar(x + offset, correct_counts, width, label=group_titles[i], color=colors[i], edgecolor="#1e293b", lw=0.8)
        # Value labels above bars
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f"{height}",
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 2), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8, weight="bold")

    ax.set_title("Tools lift correct runs from 3 of 36 to 28 or more; single call struggles on complex tasks", fontsize=12, weight="bold", pad=12)
    fig.text(0.01, 0.005, "12 tasks, 3 runs each, strict final-answer scoring, one model (agnes-3.0-flash). Toy benchmark.", fontsize=8, color="#64748b")
    ax.set_ylabel("Correct Runs (out of 12 per group)", fontsize=10, weight="semibold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5, weight="semibold")
    ax.set_ylim(0, 15)
    ax.axhline(12, color="#cbd5e1", linestyle="--", lw=1)
    ax.legend(frameon=True, facecolor=BG_COLOR, edgecolor="#e2e8f0", fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    out_path = os.path.join(FIGURES_DIR, "fig_accuracy.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def draw_fig_cost(summary):
    """fig_cost.png: Mean model calls and mean total tokens per agent."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), dpi=200)
    fig.patch.set_facecolor(BG_COLOR)
    ax1.set_facecolor(BG_COLOR)
    ax2.set_facecolor(BG_COLOR)

    agents = ["no_tools", "single_call", "react", "plan_execute", "plan_execute_replan4", "react_reflect"]
    labels = ["No tools", "Single call", "ReAct", "Plan+Exec\n(1 replan)", "Plan+Exec\n(4 replans)", "ReAct+\nReflect"]

    calls = [summary["agents"][a]["mean_model_calls"] for a in agents]
    tokens = [summary["agents"][a]["mean_total_tokens"] for a in agents]

    x = np.arange(len(agents))

    # Bar 1: Model calls
    bars1 = ax1.bar(x, calls, width=0.55, color="#0284c7", edgecolor="#0f172a", lw=0.8)
    ax1.set_title("Mean Model Calls per Task", fontsize=11, weight="bold")
    ax1.set_ylabel("Average Calls", fontsize=9.5, weight="semibold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=0, ha="center", fontsize=8, weight="semibold")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b in bars1:
        h = b.get_height()
        ax1.annotate(f"{h:.1f}", xy=(b.get_x() + b.get_width() / 2, h),
                     xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=8.5, weight="bold")

    # Bar 2: Total tokens
    bars2 = ax2.bar(x, tokens, width=0.55, color="#059669", edgecolor="#0f172a", lw=0.8)
    ax2.set_title("Mean Total Tokens per Task", fontsize=11, weight="bold")
    ax2.set_ylabel("Average Tokens (Prompt + Completion)", fontsize=9.5, weight="semibold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=0, ha="center", fontsize=8, weight="semibold")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b in bars2:
        h = b.get_height()
        ax2.annotate(f"{int(h)}", xy=(b.get_x() + b.get_width() / 2, h),
                     xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=8.5, weight="bold")

    fig.suptitle("ReAct used about twice the tokens of Plan and Execute (2,118 vs 995 per task)", fontsize=12, weight="bold")
    fig.text(0.01, 0.005, "Means over 36 standard runs per agent. Toy benchmark.", fontsize=8, color="#64748b")
    plt.tight_layout(rect=(0, 0.03, 1, 0.95))
    out_path = os.path.join(FIGURES_DIR, "fig_cost.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def draw_fig_flaky(summary):
    """fig_flaky.png: ReAct vs plan_execute (1 replan) vs plan_execute_replan4, normal vs flaky."""
    fig, ax = plt.subplots(figsize=(9, 5), dpi=200)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    agents = ["react", "plan_execute", "plan_execute_replan4"]
    labels = ["ReAct", "Plan+Exec\n(1 replan)", "Plan+Exec\n(4 replans)"]
    x = np.arange(len(agents))
    width = 0.35
    std_acc = [summary["flaky_condition"][a]["standard_correct"] for a in agents]
    flk_acc = [summary["flaky_condition"][a]["flaky_correct"] for a in agents]
    r1 = ax.bar(x - width/2, std_acc, width, label="Normal tools (36 runs)", color="#22c55e", edgecolor="#0f172a", lw=0.8)
    r2 = ax.bar(x + width/2, flk_acc, width, label="Flaky lookup (36 runs)", color="#f97316", edgecolor="#0f172a", lw=0.8)
    ax.set_title("A one-replan cap, not the plan itself, caused most of the flaky-tool gap", fontsize=12, weight="bold", pad=12)
    ax.set_ylabel("Correct runs (out of 36)", fontsize=10, weight="semibold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10, weight="semibold")
    ax.set_ylim(0, 48)
    ax.axhline(36, color="#cbd5e1", linestyle="--", lw=1)
    ax.legend(frameon=True, facecolor=BG_COLOR, edgecolor="#e2e8f0", fontsize=9.5, loc="upper center", ncol=2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for rects in (r1, r2):
        for rect in rects:
            h = rect.get_height()
            ax.annotate(f"{int(h)}/36", xy=(rect.get_x() + rect.get_width() / 2, h), xytext=(0, 2),
                        textcoords="offset points", ha="center", va="bottom", fontsize=9, weight="bold")
    fig.text(0.01, 0.005, "The flaky tool fails the first lookup of every key. 12 tasks, 3 runs each. Toy benchmark.", fontsize=8, color="#64748b")
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out_path = os.path.join(FIGURES_DIR, "fig_flaky.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def draw_fig_arith(summary):
    """fig_arith.png: 20 six digit multiplications, with and without the calc tool."""
    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=200)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    p = summary["arithmetic_probe"]
    vals = [p["no_tools_correct"], p["single_call_correct"]]
    bars = ax.bar(["No tools", "With calc tool"], vals, width=0.5, color=["#94a3b8", "#3b82f6"], edgecolor="#0f172a", lw=0.8)
    for b, v in zip(bars, vals):
        ax.annotate(f"{v}/{p['total_pairs']}", xy=(b.get_x() + b.get_width() / 2, v), xytext=(0, 2),
                    textcoords="offset points", ha="center", va="bottom", fontsize=11, weight="bold")
    ax.set_ylim(0, 24)
    ax.set_ylabel("Exact matches (out of 20)", fontsize=10, weight="semibold")
    ax.set_title("This model multiplied 6 digit numbers correctly without a tool", fontsize=11, weight="bold", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.text(0.01, 0.005, "20 random pairs, seed 144, one run each. agnes-3.0-flash.", fontsize=8, color="#64748b")
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out_path = os.path.join(FIGURES_DIR, "fig_arith.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("Saved", out_path)

def main():
    setup_style()
    # Generate 4 conceptual diagrams immediately
    draw_diagram_tool_call()
    draw_diagram_react()
    draw_diagram_plan_execute()
    draw_diagram_orchestrator()

    # Generate 3 result figures if summary exists
    if os.path.exists(SUMMARY_FILE):
        with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
            summary = json.load(f)
        draw_fig_accuracy(summary)
        draw_fig_cost(summary)
        draw_fig_flaky(summary)
        draw_fig_arith(summary)
        print("All result figures generated.")
    else:
        print("summary.json not yet available, skipped result plots.")

if __name__ == "__main__":
    main()
