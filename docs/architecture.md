# Architecture

```mermaid
sequenceDiagram
  participant User
  participant CLI as Python agent
  participant Claude as Anthropic Messages API
  participant Web as Tavily
  participant KB as knowledge.json
  participant DB as SQLite
  User->>CLI: Research question
  loop Until Claude ends (bounded tool rounds)
    CLI->>Claude: system + tools + conversation (cache breakpoints)
    Claude-->>CLI: assistant tool_use or final JSON
    opt Claude requests tools
      CLI->>Web: web_search(query)
      CLI->>KB: knowledge_lookup(query)
      CLI->>DB: research_db(topic)
      CLI->>Claude: user tool_result blocks
    end
  end
  CLI-->>User: JSON report + aggregated usage, cache, cost
```

Tool execution is client-side. Each tool has a JSON input schema. The final response uses JSON schema output formatting. The client sums token usage from every model turn, including tool planning turns, and estimates cost using configurable rates.
