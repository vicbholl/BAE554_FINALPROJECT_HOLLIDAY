---
name: virtual-outfit-stylist
description: Create outfits from a user's virtual closet of shirts, pants, and shoes. Use when asked to assemble or compare outfits from a closet inventory, with occasion or weather preferences.
metadata:
  course: BAE 554
  version: "1.0"
---

# Virtual outfit stylist

Build outfits using only items in the project closet. Each outfit contains one shirt, one pair of pants, and one pair of shoes. Never claim the synthetic demo inventory represents the user's real wardrobe.

## Stop conditions

- If the project working directory has no `closet.json` and the user has not provided another closet path, ask them to open the closet project. Do not search other folders for a substitute inventory.
- If the user names a weather condition other than `warm`, `cool`, or `rainy` (including snow, snowy, or winter), do not select an outfit. Say that condition is unsupported by this closet and ask which supported condition to use. Never map snow or winter to `cool` or describe a cool-weather outfit as snow suitable.

## Steps

1. Locate the closet inventory in the project folder. In the included demo, it is `closet.json`. For another project, use the inventory the user identifies. If it is absent, apply the stop condition above. Read [references/closet-format.md](references/closet-format.md) when interpreting or creating inventory data.
2. Identify the requested occasion (`casual`, `work`, or `formal`) and weather (`warm`, `cool`, or `rainy`). Use `casual` and `cool` only when the user gives no occasion or weather. A named condition such as snow is a weather request, not a missing value; pass `snow` to the script and do not substitute `cool` or `rainy`.
3. Run `scripts/create_outfit.py` with the inventory path and the user's filters. Add `--shirt`, `--pants`, or `--shoes` for items the user specifically requests, even if the request is phrased only as “Use shirt S99.” Run from the project folder; use the script's full or relative path. Do not answer an item-ID request from memory or infer an item's attributes from its ID.
4. Present the selected item names and IDs, plus a brief reason based on the inventory tags. If the script returns `no_match`, `unsupported_weather`, `unsupported_occasion`, or an error, report its message and do not present an outfit. Do not invent items, claim an item is suitable for untagged conditions, or silently ignore requested item IDs.

The script is deterministic, so the same closet and preferences produce the same selection. It does not edit the closet.
