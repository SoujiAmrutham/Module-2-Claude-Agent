# Cache performance and cost analysis

The application writes usage totals into each output JSON. Use repeated identical questions with the same model and stable prompt/tool definitions to collect measurements. The first run may populate the cache; later runs may read it. A minimum prompt size and cache TTL apply, so small prompts may show no cache activity.

Metrics:

- **Cache read tokens:** `cache_read_input_tokens` summed across all Messages API turns.
- **Cache creation tokens:** `cache_creation_input_tokens` summed across turns.
- **Token-weighted cache hit rate:** `read / (read + creation)`. This is zero when neither token count is present; it is not an API-provided field.
- **Hits/misses:** request-level indicators for whether any read or creation token usage occurred, not counts of cache breakpoints.
- **Estimated cost:** un-cached input, cache creation, cache reads, and output tokens multiplied by configurable USD per-million-token rates. This is an estimate, not an invoice.

No live run has been performed for this repository's sample artifacts, so no real hit rate or benchmark is claimed. To record one, run the same query at least five times and retain each JSON output in a private/local report. Do not commit API keys or sensitive research output. Update rate settings in `.env` from the current Anthropic pricing page before producing a cost report.
