# Sample query

**Query:** Compare the tradeoffs of prompt caching for a multi-step research assistant. Explain what to measure across repeated runs and how to interpret cache hit rate.

**Suggested run:**

```powershell
python research_assistant.py --thinking "Compare the tradeoffs of prompt caching for a multi-step research assistant. Explain what to measure across repeated runs and how to interpret cache hit rate." --output reports\sample-run.json
```

To measure cache reuse across five identical requests, use `python research_assistant.py --repeat 5 "Compare the tradeoffs of prompt caching for a multi-step research assistant. Explain what to measure across repeated runs and how to interpret cache hit rate."`.

The response should use web evidence, consult the local notes/database as relevant, return schema-constrained JSON, and include usage summed over all model turns. Live outputs vary by model, sources, and API usage.
