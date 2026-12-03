"""Select one shirt, pants, and shoes from a JSON virtual closet."""
import argparse
import json
import sys
from pathlib import Path

CATEGORIES = ("shirt", "pants", "shoes")
OCCASIONS = ("casual", "work", "formal")
WEATHER = ("warm", "cool", "rainy")
NEUTRALS = {"black", "white", "gray", "grey", "navy", "beige", "brown"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--closet", required=True)
    parser.add_argument("--occasion", default="casual")
    parser.add_argument("--weather", default="cool")
    for category in CATEGORIES:
        parser.add_argument(f"--{category}", help=f"required {category} ID")
    args = parser.parse_args()

    if args.occasion not in OCCASIONS:
        print(json.dumps({"status": "unsupported_occasion", "message": f"occasion '{args.occasion}' is not supported; available tags: {', '.join(OCCASIONS)}"}))
        return 1
    if args.weather not in WEATHER:
        print(json.dumps({"status": "unsupported_weather", "message": f"weather '{args.weather}' is not supported; available tags: {', '.join(WEATHER)}. No outfit selected."}))
        return 1

    try:
        data = json.loads(Path(args.closet).read_text(encoding="utf-8"))
        items = data["items"]
        if not isinstance(items, list):
            raise ValueError("items must be an array")
        ids = [item["id"] for item in items]
        if len(ids) != len(set(ids)):
            raise ValueError("item IDs must be unique")
        for item in items:
            if item["category"] not in CATEGORIES or not all(
                key in item for key in ("name", "color", "occasions", "weather")
            ):
                raise ValueError(f"invalid item: {item.get('id', '?')}")
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}))
        return 2

    chosen = []
    for category in CATEGORIES:
        required_id = getattr(args, category)
        candidates = [item for item in items if item["category"] == category]
        if required_id:
            candidates = [item for item in candidates if item["id"] == required_id]
            if not candidates:
                print(json.dumps({"status": "no_match", "message": f"{category} ID {required_id} is absent"}))
                return 1
        candidates = [item for item in candidates if args.occasion in item["occasions"] and args.weather in item["weather"]]
        if not candidates:
            print(json.dumps({"status": "no_match", "message": f"no {category} matches {args.occasion} and {args.weather}"}))
            return 1
        candidates.sort(key=lambda item: (item["color"].lower() not in NEUTRALS, item["id"]))
        chosen.append(candidates[0])

    print(json.dumps({"status": "ok", "occasion": args.occasion, "weather": args.weather, "outfit": chosen}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
