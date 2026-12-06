# Research Notes and Sourced Facts

Date fetched: 2026-11-09

## 1. Anthropic: "Building effective agents"
- URL: https://www.anthropic.com/engineering/building-effective-agents
- Authors: Erik S. and Barry Zhang
- Date published: 2024-12-19 (verified in page metadata and dateTime attribute)
- Date fetched: 2026-11-09
- Confirmed points:
  - Definition of workflows: "Workflows are systems where LLMs and tools are orchestrated through predefined code paths."
  - Definition of agents: "Agents, on the other hand, are systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks."
  - Categorization: both are grouped under "agentic systems".
  - Core patterns described: prompt chaining, routing, parallelization (sectioning and voting), orchestrator-workers, evaluator-optimizer, and autonomous agents. Routing and orchestrator-workers are explicitly classified as workflows, not autonomous agents.
  - Tooling landscape update note: The page carries an explicit banner note stating: "Much of the tooling landscape described in this post has changed since December 2024. For our current approach, see Building effective agents with managed tools."
  - Practical advice: start with the simplest solution, use workflows for predictable structured tasks, and use autonomous agents only when flexibility and dynamic decision paths are strictly needed.
- Quote: "Consistently, the most successful implementations weren't using complex frameworks or specialized libraries. Instead, they were building with simple, composable patterns."

## 2. ReAct: Synergizing Reasoning and Acting in Language Models
- URL: http://arxiv.org/abs/2210.03629
- arXiv ID: 2210.03629v3
- Authors: Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao
- Date published: 2022-10-06 (arXiv submission date)
- Date fetched: 2026-11-09
- Confirmed points:
  - ReAct interleaves reasoning traces ("thought") and domain-specific actions ("act"), followed by observations from the environment ("obs").
  - Evaluated on HotpotQA, Fever, ALFWorld, and WebShop.
  - On HotpotQA and Fever, ReAct overcomes issues of hallucination and error propagation prevalent in chain-of-thought prompting by interacting with an external Wikipedia API.
  - On interactive decision making benchmarks, ReAct outperforms imitation and reinforcement learning methods by an absolute success rate of 34% on ALFWorld and 10% on WebShop.
- Quote: "reasoning traces help the model induce, track, and update action plans as well as handle exceptions, while actions allow it to interface with external sources, such as knowledge bases or environments, to gather additional information."

## 3. Toolformer: Language Models Can Teach Themselves to Use Tools
- URL: http://arxiv.org/abs/2302.04761
- arXiv ID: 2302.04761v1
- Authors: Timo Schick, Jane Dwivedi-Yu, Roberto Dessi, Roberta Raileanu, Maria Lomeli, Luke Zettlemoyer, Nicola Cancedda, Thomas Scialom
- Date published: 2023-02-09 (arXiv submission date)
- Date fetched: 2026-11-09
- Confirmed points:
  - Language models struggle with basic functionality like exact arithmetic or factual lookup.
  - Toolformer trains a model in a self-supervised manner to decide which APIs to call, when to call them, what arguments to pass, and how to incorporate the returned results.
  - Incorporated tools include a calculator, Q&A system, search engines, translation system, and calendar.
- Quote: "Language models (LMs) exhibit remarkable abilities to solve new tasks from just a few examples or textual instructions, especially at scale. They also, paradoxically, struggle with basic functionality, such as arithmetic or factual lookup, where much simpler and smaller models excel."

## 4. Reflexion: Language Agents with Verbal Reinforcement Learning
- URL: http://arxiv.org/abs/2303.11366
- arXiv ID: 2303.11366v4
- Authors: Noah Shinn, Federico Cassano, Edward Berman, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao
- Date published: 2023-03-20 (arXiv submission date)
- Date fetched: 2026-11-09
- Confirmed points:
  - Language agents learn from trial and error not by updating weights, but through verbal self reflection.
  - The agent generates task trajectories, receives feedback (scalar reward or text evaluation), produces a verbal self critique, and stores this critique in an episodic memory buffer for subsequent trials.
  - Evaluated on HumanEval, AlfWorld, and HotPotQA.
  - On HumanEval, Reflexion reaches 91% pass@1 accuracy, surpassing the previous state-of-the-art GPT-4 that achieves 80%.
- Quote: "For example, Reflexion achieves a 91% pass@1 accuracy on the HumanEval coding benchmark, surpassing the previous state-of-the-art GPT-4 that achieves 80%."

## 5. ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models
- URL: http://arxiv.org/abs/2305.18323
- arXiv ID: 2305.18323v1
- Authors: Binfeng Xu, Zhiyuan Peng, Bowen Lei, Subhabrata Mukherjee, Yuchen Liu, Dongkuan Xu
- Date published: 2023-05-23 (arXiv submission date)
- Date fetched: 2026-11-09
- Confirmed points:
  - Standard ReAct-style interleaved reasoning and acting halts the model to fetch tool observations, sending all previous tokens back on every step, which multiplies prompt token costs.
  - ReWOO detaches reasoning from observation by having a Planner generate a full multi-step execution plan upfront with symbolic placeholders (e.g., #E1, #E2) for tool inputs.
  - A Worker executes the tool calls according to the plan, and a Solver synthesizes the final answer from the original plan and executed outputs.
  - Achieves up to 5x token reduction and 4% accuracy improvement compared to ReAct on HotpotQA specifically.
  - Abstract explicitly states: "Furthermore, ReWOO demonstrates robustness under tool-failure scenarios."
- Quote: "Notably, ReWOO achieves 5x token efficiency and 4% accuracy improvement on HotpotQA, a multi-step reasoning benchmark. Furthermore, ReWOO demonstrates robustness under tool-failure scenarios."

## 6. Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models
- URL: http://arxiv.org/abs/2305.04091
- arXiv ID: 2305.04091v3
- Authors: Lei Wang, Wanyu Xu, Yihuai Lan, Zhiqiang Hu, Yunshi Lan, Roy Ka-Wei Lee, Ee-Peng Lim
- Date published: 2023-05-06 (arXiv submission date)
- Date fetched: 2026-11-09
- Confirmed points:
  - Standard Zero-Shot-CoT ("Let's think step by step") suffers from missing-step errors, calculation errors, and semantic misunderstandings.
  - Plan-and-Solve (PS) Prompting divides the task into two clear stages: first devise a plan that breaks down the task into smaller subtasks, then carry out the subtasks according to the plan.
  - Evaluated across ten NLP reasoning datasets, outperforming standard Zero-Shot-CoT.
- Quote: "It consists of two components: first, devising a plan to divide the entire task into smaller subtasks, and then carrying out the subtasks according to the plan."

## 7. Tree of Thoughts: Deliberate Problem Solving with Large Language Models
- URL: http://arxiv.org/abs/2305.10601
- arXiv ID: 2305.10601v2
- Authors: Shunyu Yao, Dian Yu, Jeffrey Zhao, Izhak Shafran, Thomas L. Griffiths, Yuan Cao, Karthik Narasimhan
- Date published: 2023-05-17 (arXiv submission date)
- Date fetched: 2026-11-09
- Confirmed points:
  - Generalizes chain-of-thought to tree search, allowing exploration over coherent units of thought (steps) with lookahead, heuristic evaluation, and backtracking.
  - Evaluated on Game of 24, Creative Writing, and Mini Crosswords.
- Quote: "ToT allows LMs to perform deliberate decision making by considering multiple different reasoning paths and self-evaluating choices to decide the next course of action."

## 8. OpenAI Function Calling Guide
- URL: https://platform.openai.com/docs/guides/function-calling
- Date published: Omitted (no explicit publication date on documentation page)
- Date fetched: 2026-11-09
- Confirmed points:
  - Tool definitions are provided in the `tools` array using JSON Schema format specifying name, description, and parameter types/descriptions.
  - The model does not execute functions directly; it emits structured JSON function arguments in a `tool_calls` message block.
  - The host application parses the JSON arguments, executes the local function, and returns the result as a message with `role: "tool"` and matching `tool_call_id`.
  - Parallel function calling enables the model to request multiple tool calls in a single turn.
  - `tool_choice` parameter can be set to "none", "auto", "required", or a specific named function `{"type": "function", "function": {"name": "..."}}`.
  - Common failure points noted: invalid argument types, hallucinated function names, and ignoring tool error messages.

## 9. Anthropic Tool Use Documentation
- URL: https://docs.anthropic.com/en/docs/build-with-claude/tool-use
- Date published: Omitted (no explicit publication date on documentation page)
- Date fetched: 2026-11-09
- Confirmed points:
  - Tool definitions use `input_schema` defining JSON Schema objects.
  - Model outputs a `tool_use` content block with `id`, `name`, and `input` dictionary.
  - Client responds with a `tool_result` content block referencing `tool_use_id` and containing text or structured data.
  - Supports `tool_choice` modes: `auto`, `any`, or a specific tool name.

## 10. Model Context Protocol (MCP) Specification and Core Concepts
- URLs:
  - Specification: https://modelcontextprotocol.io/specification
  - Tools concept: https://modelcontextprotocol.io/docs/concepts/tools
  - Resources concept: https://modelcontextprotocol.io/docs/concepts/resources
  - Transports concept: https://modelcontextprotocol.io/docs/concepts/transports
- Date published: Omitted (no explicit publication date on specification documentation pages)
- Date fetched: 2026-11-09
- Confirmed points:
  - Open standard developed to standardize how applications provide context to LLMs.
  - Explicitly framed as solving the M-by-N integration challenge between M models/clients and N data sources/tools (without a standard protocol, connecting M applications to N resources requires M x N custom integrations).
  - Architecture separates MCP Clients (applications like Claude Desktop, IDEs, or agent runners) from MCP Servers (exposing tools, resources, and prompt templates).
  - Standardized tool discovery via `tools/list` and tool invocation via `tools/call`.
  - Standardized resource discovery via `resources/list` and resource retrieval via `resources/read`.
  - Supported standard communication transports: `stdio` (standard input/output for local processes) and `sse` (Server-Sent Events over HTTP for remote servers).

## 11. Simon Willison on Prompt Injection and Indirect Prompt Injection
- URL: https://simonwillison.net/2023/Apr/14/worst-that-can-happen/
- Date published: 2023-04-14 (verified on page)
- Date fetched: 2026-11-09
- Confirmed points:
  - Connects prompt injection risks directly to tool-augmented agents (mentioning ReAct, Auto-GPT, and plugins).
  - Highlights Kai Greshake et al. for coining "Indirect Prompt Injection": attacks where malicious instructions are embedded in untrusted external data retrieved by tools (such as web pages, emails, or search results).
  - When the agent ingests that data into its context, the malicious text can hijack the LLM to trigger unauthorized tool actions, exfiltrate private data, or manipulate subsequent operations.
  - Recommends keeping a human in the loop for high-risk actions and treating external tool outputs as untrusted data.
  - Note: Any specific example email text mentioning attacker domains in the blog is an illustrative example, not from Simon Willison's source post.

## UNVERIFIED
- Multi-Agent Enterprise Dominance: Empirical evidence proving that multi-agent systems universally outperform single-agent ReAct loops on industrial tasks (often contradicted by benchmark cost and latency studies).
- Specific proprietary benchmark numbers for unreleased models not verified in public primary papers.
- Toy harness equivalence to full ReWOO: Our toy plan-and-execute harness does not implement the full ReWOO architecture (which uses specialized prompt decoupling and fine-tuned worker/solver models). ReWOO's claim of robustness under tool-failure scenarios was not tested by our toy benchmark.
