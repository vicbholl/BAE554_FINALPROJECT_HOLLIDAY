"""Extract shareable task traces from Hermes session JSON exports.

Usage: python eval/prepare_traces.py SOURCE_DIR [SOURCE_DIR ...]
Only prompt, final answer, and tool names/outputs are retained. Hermes system
prompts, account identifiers, and provider configuration are omitted.
"""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "traces"


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    OUT.mkdir(exist_ok=True)
    count = 0
    for source in map(Path, sys.argv[1:]):
        for path in sorted(source.glob("*.json")):
            session = json.loads(path.read_text(encoding="utf-8"))
            messages = session.get("messages", [])
            prompt = next((m.get("content", "") for m in messages if m.get("role") == "user"), "")
            answer = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "assistant" and m.get("content")), "")
            tools = [{"name": m.get("tool_name"), "result": m.get("content")} for m in messages if m.get("role") == "tool"]
            record = {"source_file": path.name, "model": session.get("model"), "prompt": prompt, "answer": answer, "tools": tools}
            model_folder = "luna" if session.get("model") == "gpt-6-luna" else "qwen"
            target = OUT / model_folder
            target.mkdir(exist_ok=True)
            (target / path.name).write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
            count += 1
    print(f"Prepared {count} traces in {OUT}")


if __name__ == "__main__":
    main()
