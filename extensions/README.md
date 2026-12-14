# Companion study and validation tools

[Main project](../README.md) / [Public replication](../REPLICATION.md) / [Companion paper](../paper/sanctions-trade.pdf)

## Sanctions and trade

The companion study asks which instrument dominates a high reading of the geoeconomic index. It compares Croatian sanctions and trade coverage with external measures and dated policy events. It uses the same January 2021–October 2026 period. [The download](../data/sanctions_trade_monthly.csv) calls the union `st`. The earlier analysis code calls it `core`.

[Calendar](sanctions-trade/calendar.csv) and [event differences](../analysis/event_changes.csv) can be checked with the main replication. The additional [result files](sanctions-trade/results) include the following.

| Files | Scope |
| --- | --- |
| `annual_counts` and `period_counts` | Counts by year and collection period. 2026 ends in October |
| `package_dates`, `all_event_windows` and `tariff_dates` | Baseline two-day policy windows and additional lengths, baselines and fixed-panel comparisons |
| `correlations`, `benchmark_uncertainty` and `drop_year` | Daily and monthly agreement with external series, circular block intervals and year sensitivity |
| `survey_models` | Additional controls, outcomes, HAC bandwidths and leave-one-row estimates. Domestic regressor SD is given in per-thousand units |
| `forecast_audit` | Omit-one-month rescoring of a separate earlier forecast of national expectations, with no refitting. This differs from the main paper’s forecast of the gap |

The optional [analysis script](sanctions-trade/analyse.py) uses the local archive layout, fixed macro files and third-party workbooks. A public user can regenerate both policy charts with [charts.py](sanctions-trade/charts.py) using the supplied tables.

## Rebuilding behind the data boundary

The following steps are only for researchers with access to the licensed workspace. The public results can be regenerated without them. The reconstruction starts with stored item classifications. It reconciles their daily totals and subdivides the economic terms. The [geopolitical pattern subset](validation/dictionary.json) documents the search. See [the methods](../METHODS.md) for copy and story rules.

Use the original directory layout containing `risk.duckdb`, the item and classified Parquet partitions, the original configuration dictionary, external files and the frozen macro directory. The database uses views with workstation paths. Set `RISK` to the original risk-indices data directory, `PRIVATE` to a private output folder outside the repository and `AGGREGATES` to a new folder for the six export tables. Example commands use shell variables.

```sh
python -m pip install duckdb scipy openpyxl pandas numpy
python extensions/validation/rebuild.py "$RISK" "$PRIVATE"
python code/prepare_inputs.py "$RISK" "$PRIVATE" "$AGGREGATES"
python extensions/sanctions-trade/analyse.py "$RISK" "$PRIVATE"
```

The first command after installation creates a private sample key and named outlet records. Keep its entire output outside the project. The importer takes only listed count columns, assigns anonymous panel codes, verifies the GPR and survey file hashes and writes the six aggregate inputs. The upstream review status remains unchanged.

## Independent validation plan

A reproducible design for the policy terms draws 200 story groups per year, with 30 trade-only, 30 sanctions-only, 10 both, 60 other broad or full-text matches, and 70 other eligible groups. Weights restore stratum populations. Two fluent readers should pilot a separate sample and then independently apply the [Croatian rubric](validation/Kodiranje.md) to the 1,200 groups. No ratings are supplied.

```sh
python extensions/validation/review.py "$RISK" "$PRIVATE" --check
python extensions/validation/review.py "$RISK" "$PRIVATE"
python extensions/validation/score.py "$PRIVATE" "$PRIVATE/ocjene-A.json" "$PRIVATE/ocjene-B.json"
python extensions/validation/score.py "$PRIVATE" "$PRIVATE/ocjene-A.json" "$PRIVATE/ocjene-B.json" "$PRIVATE/resolved.csv"
```

The second review command writes local HTML pages containing licensed excerpts. The included template is empty. Retain the readers’ original ratings and adjudicate discrepancies against the complete articles in a separate copy of the comparison file. The scoring program summarises agreement and weighted results at two thresholds. Resampling can understate uncertainty when a large background stratum has zero observed misses.

The policy rubric does not validate security matches. Future work should also validate threats and acts independently, compare the two source exports on common dates and freeze definitions before evaluating additional months.
