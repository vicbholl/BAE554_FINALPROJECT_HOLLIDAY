# Closet inventory format

Store the inventory as a JSON object with an `items` array. Each item has a unique `id`, `name`, `category` (`shirt`, `pants`, or `shoes`), `color`, `occasions` array, and `weather` array. Supported occasion tags are `casual`, `work`, and `formal`; weather tags are `warm`, `cool`, and `rainy`.

```json
{"items":[{"id":"S01","name":"White Oxford shirt","category":"shirt","color":"white","occasions":["work","formal"],"weather":["warm","cool"]}]}
```

Items must be usable for all requested filters to qualify. A `rainy` tag means the item is suitable for rain. A color is descriptive; the script favors neutral pairings but does not enforce a fashion rule. Add garments only when the user supplies them or when explicitly creating synthetic test data.
