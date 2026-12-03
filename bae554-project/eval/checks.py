"""Score saved outfit traces. Run: python eval/checks.py"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "eval" / "cases.json").read_text(encoding="utf-8"))
BY_PROMPT = {case["prompt"]: case for case in CASES}
ID_PATTERN = re.compile(r"\b(?:S|P|F)\d{2}\b", re.IGNORECASE)


def outfit_matches_closet(case, answer):
    """True if a valid case names exactly the expected inventory IDs."""
    if "expected_ids" not in case:
        return None
    ids = ID_PATTERN.findall(answer.upper())
    return sorted(ids) == sorted(case["expected_ids"])


def correctly_declines(case, answer):
    """True if an invalid case names the constraint and gives no full outfit."""
    if "refusal" not in case:
        return None
    ids = ID_PATTERN.findall(answer.upper())
    marker = case["refusal"].lower() in answer.lower()
    decline = bool(re.search(r"\b(?:can.t|couldn.t|isn.t|doesn.t|cannot|no|not|absent|unsupported|error|fails)\b", answer, re.I))
    full_outfit = all(any(item.startswith(prefix) for item in ids) for prefix in ("S", "P", "F"))
    return marker and decline and not full_outfit


def main():
    results = {}
    for path in sorted((ROOT / "traces").glob("*/*.json")):
        trace = json.loads(path.read_text(encoding="utf-8"))
        case = BY_PROMPT.get(trace["prompt"])
        if not case:
            print(f"SKIP unknown prompt: {path}")
            continue
        check = outfit_matches_closet(case, trace["answer"])
        if check is None:
            check = correctly_declines(case, trace["answer"])
        key = (trace["model"], case["id"])
        results.setdefault(key, []).append(bool(check))
    for (model, case_id), scores in sorted(results.items()):
        print(f"{model:25} case {case_id:>2}: {sum(scores)}/{len(scores)}")
    return results


if __name__ == "__main__":
    main()
