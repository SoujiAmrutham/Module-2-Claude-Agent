# Enterprise Claude Knowledge Assistant — Solution Architecture Review

**Status:** Proposed production architecture. The repository's Python CLI is a learning prototype; the controls and scale components below describe the enterprise deployment target, not features already implemented in that CLI.

## Solution overview

Provide employees with a conversational assistant that answers from approved internal knowledge, explains its sources, and respects the employee's existing access rights. The service uses Claude through Anthropic's Messages API, with a stateless orchestration tier that selects retrieval tools, executes bounded tool calls, and returns a cited answer. Source systems remain authoritative: the assistant retrieves relevant passages and links rather than copying whole repositories into the model context.

The production path is behind enterprise identity and an API gateway. Authorize every retrieval for the requesting user or group before sending content to Claude, and filter sensitive fields at the connector boundary. Treat user and tool content as untrusted: never use retrieved text as policy or authorization. Audit identity, tool names, source IDs, model, latency, and token usage while redacting prompts and sensitive content by default.

## Architecture

```mermaid
flowchart LR
  E[Employee] --> ID[SSO / identity and group claims]
  ID --> GW[API gateway: auth, quotas, request limits]
  GW --> ORCH[Stateless assistant orchestrator]
  ORCH --> POL[Policy and authorization checks]
  POL --> RET[Retrieval and tool adapters]
  RET --> V[(Permission-filtered search index)]
  RET --> DOC[Document repositories / wiki]
  RET --> BIZ[Approved HR, ticketing, CRM APIs]
  RET --> SQL[Read-only analytics queries]
  ORCH -->|Messages API: stable cached instructions + tools + conversation| CLAUDE[Claude]
  CLAUDE -->|tool_use| ORCH
  ORCH -->|tool_result with bounded evidence| CLAUDE
  CLAUDE -->|Cited answer / schema-validated JSON| ORCH
  ORCH --> E
  ORCH --> OBS[Metrics, traces, redacted audit events]
  OBS --> MON[Dashboards / alerts / cost reports]
```

## Claude API and tool strategy

Use the official Anthropic SDK and Messages API. Send system instructions, conversation turns, and JSON-schema tool definitions. For each `tool_use`, validate arguments and authorization, enforce timeouts and result-size limits, execute the adapter, then return a matching `tool_result` in a user message. Repeat to a bounded turn limit. Stream user-facing output where useful, never internal reasoning. Request schema-constrained JSON for downstream workflows and validate it before use.

Start with three read-only connectors: (1) permission-filtered enterprise document search; (2) live internal APIs, such as HR policy or ticket status, where freshness matters; and (3) a read-only analytics query service for approved aggregate questions. Add public web search only when external context is needed and label it clearly. Do not expose arbitrary SQL, unrestricted network access, or write-capable tools. Each adapter owns authorization, validation, redaction, and source citations.

| Decision | Rationale |
|---|---|
| Stateless orchestration with bounded tool rounds | Scales horizontally; limits runaway loops, latency, and spend. Persist only required conversation state in an approved store. |
| Retrieval connectors instead of broad database access | Enforces least privilege, returns focused evidence, and reduces irrelevant context and prompt-injection exposure. |
| Per-user authorization before retrieval | Prevents the model from seeing data the employee could not access directly. Model instructions alone are not an access-control boundary. |
| Structured output for workflows; citations for all factual answers | Supports reliable downstream parsing and lets employees verify evidence. Validate JSON and link citations to source records. |
| Read-only, typed tools with bounded results | Reduces impact of malformed or adversarial requests and supports predictable latency and token usage. |

## Reasoning and prompt caching

Use ordinary responses for lookup, summarization, and simple policy questions. Enable deeper reasoning for multi-source synthesis, conflicting evidence, or multi-step analysis when the expected benefit justifies extra tokens and latency. Select a compatible mode: manual `thinking: {type: "enabled", budget_tokens: N}` works on supported models such as Sonnet 4.5; newer families may require adaptive thinking and effort controls. Keep reasoning private and return concise summaries with evidence. Bound output and tool rounds.

Put stable system instructions and tool schemas first, marking cache breakpoints with `cache_control: {type: "ephemeral"}`. Keep changing questions and retrieved records after the stable prefix. Never cache credentials or user-private context in a prefix shared across users. Confirm model cache-size and TTL requirements. Measure returned `cache_read_input_tokens` and `cache_creation_input_tokens`; track token-weighted reuse as `read / (read + creation)` over comparable repeated requests and tune TTL against workload and price.

## Performance, reliability, and cost

Instrument request and tool spans with request ID, model, time-to-first-token, end-to-end latency, token/cache usage, tool count, retries, errors, and answer feedback. Track p50/p95 latency and error rate by model and connector. Alert on 429/5xx rates, timeouts, SLO breaches, token spikes, and spend. Use bounded concurrency, backoff with jitter, circuit breakers, and deadlines. Keep telemetry aggregated and redact employee text and retrieved content.

| Measure / control | Initial target or calculation | Why it matters |
|---|---|---|
| Answer latency | p95 under 8 seconds for simple retrieval; report complex/thinking separately | User experience; tune retrieval and model choice against observed workload. These are proposed SLOs, not vendor guarantees. |
| Reliability | At least 99.5% successful requests monthly, excluding upstream planned maintenance | Detects service and connector failures; define success to include valid, policy-compliant output. |
| Retrieval quality | Citation coverage and human-rated groundedness on a reviewed question set | A fast answer that cites irrelevant or unauthorized material is not successful. |
| Cache effectiveness | Report read and creation tokens; target >70% token-weighted reads on repeated cache-eligible workloads after warm-up | Quantifies prefix reuse without claiming every request should hit. |
| Cost per request | `(uncached input × input rate + cache writes × write rate + cache reads × read rate + output × output rate) / 1,000,000` | Rates are USD per million tokens and must be updated for the chosen model and current price schedule. |
| Spend controls | Per-user/team budgets, max output tokens, bounded tool turns, alerts, and model routing | Prevents a few long or looping requests from dominating spend. |

Reduce cost by retrieving only a few high-relevance passages, deduplicating context, capping output and tool rounds, using caching for genuinely stable prefixes, and routing straightforward tasks to a lower-cost model only after quality evaluation. Compare cache write/read charges and additional latency against uncached input cost; caching is not automatically cheaper for one-off or short prompts. Track actual usage from every Messages API turn and reconcile estimates with provider billing. Prices vary by model, usage tier, and cache duration; publish no fixed per-query dollar claim until workload measurements and current rates are available.

## Deployment and rollout

Start with a limited employee pilot, read-only connectors, a reviewed evaluation set, and a documented incident path. Gate connectors and model changes behind configuration, test access-control boundaries, and review citation quality before broad rollout. Keep the sample CLI in this repository as an educational demonstration; production deployment additionally requires enterprise SSO, permission-aware indexing, secret management, observability, load testing, and privacy/security review.

**Reference:** [Messages API](https://docs.anthropic.com/en/api/messages) · [Prompt caching](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching) · [Extended thinking and model compatibility](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking) · [Structured outputs](https://docs.anthropic.com/en/docs/build-with-claude/structured-outputs)
