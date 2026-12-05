# Claude-Powered Research Assistant

A runnable Python CLI research agent built with Anthropic's official SDK and the Claude Messages API. It demonstrates client-side tool execution, extended thinking, prompt caching, structured JSON output, token accounting, and estimated request cost.

## Requirements

- Python 3.10+
- An Anthropic API key
- A Tavily API key for live web search (the knowledge and SQLite tools work locally without it)

## Quick start

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set ANTHROPIC_API_KEY and TAVILY_API_KEY
python setup_data.py
python research_assistant.py "Compare recent evidence on prompt caching and explain how cache hit rate is measured"
python research_assistant.py --thinking "Compare the tradeoffs of prompt caching for a multi-step research agent; explain cache economics, what repeated requests should measure, and limitations in interpreting cache hit rates" --output reports\complex-query.json
python research_assistant.py --repeat 5 "Compare recent evidence on prompt caching and explain how cache hit rate is measured"
```

Do not commit `.env` or API keys. Change the model with `ANTHROPIC_MODEL` or `--model`.

## Architecture

The **enterprise design review** for the companion assessment is in [`docs/enterprise-solution-review.md`](docs/enterprise-solution-review.md). It describes a proposed production architecture, security model, tool strategy, cost/performance targets, and operational controls; it distinguishes those proposals from this runnable learning prototype.

```mermaid
flowchart LR
  U[Question] --> A[Python CLI / agent loop]
  A -->|Messages API, cached system + tools| C[Claude]
  C -->|tool_use| A
  A --> W[Tavily web search]
  A --> K[Curated knowledge JSON]
  A --> D[SQLite research catalog]
  W -->|tool_result| A
  K -->|tool_result| A
  D -->|tool_result| A
  A -->|repeat until end_turn| C
  C -->|JSON schema report + usage| A
  A --> O[JSON output + token/cost/cache metrics]
```

## Tools and implementation notes

The three tool schemas (`web_search`, `knowledge_lookup`, `research_db`) are passed to Claude on every Messages API turn. The loop appends Claude's assistant tool-use blocks, executes each requested tool, returns matching `tool_result` blocks, and continues until Claude returns its final answer. Tool inputs are schema constrained; web search uses Tavily, the knowledge tool searches `data/knowledge.json`, and the database tool performs a parameterized SQLite query.

The stable system prompt and final tool definition include `cache_control: {"type":"ephemeral"}` breakpoints. Claude reports `cache_read_input_tokens` and `cache_creation_input_tokens`; the report aggregates these and derives cache effectiveness by token volume (`read / (read + creation)`). Hit/miss event counts indicate whether the request had any cache read or cache creation tokens. Actual hits depend on repeated matching prefixes, minimum cacheable prompt size, model support, and cache lifetime; the example notes may be too short to yield a cache hit on their own. Longer stable context and repeated identical requests improve the demonstration. Never claim a measured hit rate without running repeated requests and inspecting actual returned usage.

Use `--repeat 5` to invoke the same question five times in one CLI run; the JSON response includes per-run and token-weighted aggregate metrics. Each request's usage is also appended to ignored `reports/usage.jsonl` (numbers only, no question text or generated answer).

`--thinking` enables extended thinking with `THINKING_BUDGET_TOKENS`. The assistant requests JSON-schema constrained output. The final JSON includes the answer, findings, sources, caveats, model, thinking configuration, aggregate token counts, cache metrics, duration, and approximate cost. Cost rates are configurable because prices and model rates can change. Cost estimates treat cache reads and writes as separate input categories and should be checked against current Anthropic pricing.

## Sample output

`examples/sample-output.json` is an illustrative, hand-authored schema example, not a live result or measured cache run. It includes explicit zeroed sample metrics so no benchmark is implied. Run the CLI to create a real output with current API usage.

## Cache and cost report

See [`reports/README.md`](reports/README.md) for definitions and the command to collect real data. API billing is usage-based; sample cache performance or cost is not asserted. The report supports aggregating saved JSON outputs.

## Troubleshooting

- `ANTHROPIC_API_KEY is required`: copy `.env.example` to `.env` and add a valid key.
- Web tool returns a missing-key error: configure `TAVILY_API_KEY`; the agent can still use the local tools.
- Model rejects thinking or JSON schema: choose a model that supports both features and check the current Anthropic API documentation.
- Cache read tokens remain zero: ensure repeated calls use the same model and unchanged system/tools prefix, and that the cached prefix meets the current minimum size and TTL requirements.
- DB has no records: run `python setup_data.py`.

## Repository contents

- `research_assistant.py` — Messages API, custom tool loop, JSON report, token/cache/cost metrics.
- `setup_data.py`, `data/` — reproducible local knowledge and SQLite fixtures.
- `examples/` — representative query and illustrative output.
- `reports/` — cache and cost reporting guidance.
- `docs/architecture.md` — standalone architecture documentation.
