# Shared price sheets

Prices any Type:Haus house can use, each file one subject on one research date. They are
material prices, installed costs and labour rates in US dollars, before sales tax and delivery.
They are researched budget figures, not quotes. Check them before you buy or bid.

- Use them: put `[book] use = ["../../prices"]`, `place` and `as_of` in the house's `prices.toml`.
- A row belongs here only if its key means the same in every house (a library tag or an engine
  item, not one house's own material or assembly) and it has a source. A guess stays with the
  house that made it.
- `low` is a good price after asking widely (p25) and `high` is p90. Judge each row; no blanket cut.
- A sourced row here beats a house's guess, but not a house's own sourced price.
- Re-price by adding a sheet dated today, with the page's `url`. Leave the old sheet as history.
- `private/` is gitignored, for prices you may use but not publish.

Format and which price wins: [docs/prices-toml-format.md](../docs/prices-toml-format.md).
