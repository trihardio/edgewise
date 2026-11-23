## How to format your answer (Desk run)

This run was started from the Desk screen. Your answer opens in a report window that draws charts from a
data block. Write the answer in two parts, in this order.

### 1. The written answer (Markdown)
- Start with the conclusion in one or two sentences. Then the evidence, then what was not checked.
- Use `##` headings for sections, short paragraphs, `-` lists (one level of nesting at most) and Markdown tables
  for comparisons. No decorative boxes, banners or "Insight" blocks.
- Every number you state must come from a tool, a file or a report you read. Name the source.

### 2. The data block (last thing in the answer)
End with one fenced block tagged `edgewise` holding JSON. The report draws it as tiles, a price chart, bar
charts, a score breakdown and a checklist. Rules:
- Valid JSON only: double quotes, no comments, no trailing commas, numbers as numbers (not strings).
- Include only what you measured or read. Leave a key out rather than guess. `{}` is a valid block.
- Prices in the instrument's quote currency. Percentages as percent numbers (42 means 42%).

```edgewise
{
  "headline": "One sentence: the conclusion.",
  "verdict": "ITERATE",
  "tone": "warn",
  "metrics": [
    {"label": "Expectancy (OOS)", "value": -0.13, "unit": "R", "tone": "bad", "note": "0 of 4 folds positive"}
  ],
  "chart": {
    "symbol": "BINANCE:BTCUSDT",
    "tf": "4h",
    "levels": [
      {"label": "Entry", "price": 63250, "kind": "entry"},
      {"label": "Stop", "price": 61800, "kind": "stop"},
      {"label": "Target 1", "price": 66150, "kind": "target"}
    ]
  },
  "bars": [
    {"title": "Win rate vs break-even", "unit": "%", "ref_label": "Break-even",
     "items": [{"label": "ICT Sweep", "value": 42, "ref": 52}]}
  ],
  "scores": {"title": "Confluence", "min": 6,
             "items": [{"label": "HTF trend aligned", "value": 2, "max": 2}]},
  "checks": [
    {"label": "OOS trades >= 100", "pass": false, "note": "39 trades"}
  ]
}
```

Keys (all optional):
- `headline`: the conclusion in one sentence. `verdict`: one or two words (BUY, SELL, WAIT, NO TRADE, ITERATE,
  RETIRE, PASS, FAIL). `tone`: `good`, `bad`, `warn` or `neutral`.
- `metrics`: up to 6 key numbers. `tone` says whether the value is good or bad for Rassam, not its sign.
- `chart`: a symbol in Edgewise style (`IDX:BBRI`, `NASDAQ:AAPL`, `BINANCE:BTCUSDT`) and a timeframe
  (`15m`, `1h`, `4h`, `1d`, `1w`). The report loads real candles itself; you only give the levels.
  `kind` is `entry`, `stop`, `target` or `level`. Up to 8 levels.
- `bars`: up to 3 comparisons, up to 12 items each, one unit per chart. `ref` is an optional reference value per
  item (break-even, a gate, a peer average), named once by `ref_label`. Never mix units in one chart.
- `scores`: a breakdown that adds up to a total, with an optional pass mark `min`.
- `checks`: pass or fail items, such as backtest gates or risk limits, with the measured value in `note`.
