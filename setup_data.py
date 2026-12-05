"""Initialize the example research SQLite database."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

def main() -> None:
    DATA.mkdir(exist_ok=True)
    (DATA / "knowledge.json").write_text(json.dumps([
        {"title": "Evidence quality checklist", "text": "Prefer primary sources, state publication dates, distinguish correlation from causation, report limitations, and corroborate important findings across independent sources.", "source": "Project reference note"},
        {"title": "Research synthesis checklist", "text": "Compare methods and populations before combining results. Explain conflicting findings and avoid treating a small or observational study as causal evidence.", "source": "Project reference note"},
        {"title": "Prompt caching", "text": "Anthropic prompt caching uses cache_control breakpoints. Usage can report cache_read_input_tokens and cache_creation_input_tokens. A cache hit rate can be calculated as read tokens divided by read plus creation tokens.", "source": "Anthropic API concepts; verify current documentation"}
    ], indent=2), encoding="utf-8")
    db = sqlite3.connect(DATA / "research.sqlite3")
    db.execute("CREATE TABLE IF NOT EXISTS studies (id INTEGER PRIMARY KEY, title TEXT, topic TEXT, summary TEXT, source_url TEXT, published TEXT)")
    db.execute("DELETE FROM studies")
    db.executemany("INSERT INTO studies(title, topic, summary, source_url, published) VALUES (?, ?, ?, ?, ?)", [
        ("Prompt caching and usage accounting", "Anthropic API prompt caching", "Prompt caching can reduce repeated input processing. Inspect cache read and cache creation token usage for each Messages API response.", "https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching", "2025-01-01"),
        ("Structured outputs overview", "Anthropic API structured outputs", "Use a JSON schema output format for machine-readable responses when supported by the selected model.", "https://docs.anthropic.com/en/docs/build-with-claude/structured-outputs", "2025-01-01"),
        ("Tool use overview", "Anthropic API tool use", "The client executes tool calls and returns tool_result blocks in a subsequent user message until the assistant finishes.", "https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview", "2025-01-01")
    ])
    db.commit()
    db.close()
    print(f"Initialized {DATA / 'research.sqlite3'} and {DATA / 'knowledge.json'}")

if __name__ == "__main__":
    main()
