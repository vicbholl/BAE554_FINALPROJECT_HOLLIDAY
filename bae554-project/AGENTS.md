# Virtual closet demo

This workspace contains fictional clothing inventory for testing the `virtual-outfit-stylist` skill. `closet.json` is the inventory. Treat its entries as test data, not the user's actual possessions. Suggest outfits from listed items only. Do not alter the inventory unless asked.

For every outfit or item-ID request, check `closet.json` before answering. If an ID is absent, say it is absent. For example, `S99` is not in this inventory; do not assign it a color or name. When the skill is installed, use its selector script for outfit requests, including requests that specify an item ID.

The inventory has `warm`, `cool`, and `rainy` weather tags only. If someone asks for snow or another untagged condition, do not call a cool-weather outfit suitable for it. Explain that the closet has no verified snow suitability and ask whether they want an outfit for one of the supported conditions.
