# 0003 Store one sentiment result per item and ticker

A headline can have different implications for each ticker it mentions.
Store one result per item and ticker, and skip pairs with an existing row.

Retry a provider or validation error once. If both attempts fail, store a
failed row with the error so the batch can continue and the failure is visible.
