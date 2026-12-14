# Reproducing the research

[Project](README.md) / [Methods](METHODS.md) / [Data dictionary](data/README.md)

## Public analysis

Run from the root of the extracted release. Python 3.14.4, pandas 3.0.3 and NumPy 2.4.6 were used to generate these tables. No data downloads are needed. To isolate dependencies, create a virtual environment first.

```sh
python -m pip install -r requirements.txt
python code/replicate.py
python code/build_site.py
python code/verify.py
```

The first script regenerates four derived CSVs in [data](data) and ten files in [analysis](analysis). The six input tables and the [event calendar](extensions/sanctions-trade/calendar.csv) are fixed. The second script embeds the monthly file in [the standalone explorer](docs/index.html). Open it locally or [on GitHub Pages](https://lusiki.github.io/geoPolitico_index/). The last script checks the outputs against the published results. Run Python with assertions enabled.

| Working paper | Replication evidence |
| --- | --- |
| Figure 1 and Table 1 | [Index values](data/indices_monthly.csv) and [counts](data/monthly_counts.csv). Group counts by `regime` and sum. |
| Table 2 | [Correlations](analysis/correlations.csv) and [paired block intervals](analysis/bootstrap.csv). The peak omission applies to monthly levels only. |
| Figure 2 and section 4 | [Regression coefficients](analysis/projections.csv), [component residuals](analysis/residuals.csv), [paired outlet shares](analysis/outlet_comparison.csv) |
| Table 3 and Figure 3 | [Selected months](analysis/episodes.csv), [instrument counts and rates](data/sanctions_trade_monthly.csv) |
| Tables 4 and 5 | [Survey estimates](analysis/expectations_models.csv). Select `hac=2` and `spec=global`. Table 4 also uses `omit_peak_pairs`. Table 5 uses `model=threat_act`. |
| Table 6 | [Summary](analysis/forecast_summary.csv) and [each forecast error](analysis/forecast_errors.csv). Select `model=broad`. |
| Section 8 | [Calendar differences](analysis/event_changes.csv) and [longer calendar analysis](extensions/sanctions-trade/results) |

### Estimation details

- Only R0 and R2 enter the fitted models. Each period is treated separately. We calculate first differences within the period, with no interpolation. The simple linear fits in Figure 2 include an intercept and contemporaneous original GPR. Residuals are percentage points of Croatian coverage. `slope_per_100_gpr` uses a 100-point rise in global GPR.
- Paired circular block resampling draws 5,000 sets of consecutive months with replacement using NumPy seed 20261214. Blocks wrap within period and are trimmed to the original length. Three and six months are reported. The difference is security correlation minus broad correlation in each draw. `p025` and `p975` are percentiles. Blank cells in the correlation file mark inapplicable exclusions.
- Survey regressions use an intercept. The outcome in month t is the change in Q4, Q2 or Q4 less Q2. A positive gap coefficient means a relative improvement for the country. News regressors are changes from t−2 to t−1. Each Croatian change is divided by its sample standard deviation over usable rows. GPR changes stay in original units. `beta` is in balance points, `se` is the HAC standard error, and `lo` and `hi` use ±1.96 standard errors.
- `unadjusted` excludes GPR. `global` includes it. `global_ar` adds the previous change in the dependent variable. `omit_peak_pairs` excludes the March through May outcome rows for 2022 or 2026, keeping the original scale and calendar distances for HAC. `both` includes security and economic-only shares together. `threat_act` estimates both flags and their difference with the joint covariance. No single raw standard deviation applies to the contrast. Models are exploratory with no multiplicity correction.
- The forecast comparison uses the lagged change in the survey gap and lagged change in global GPR. It adds lagged domestic news in the extended model. Estimation starts with 14 usable changes and expands one month at a time. Errors are actual minus predicted. A positive RMSE gain favours the extended model. These are pseudo-out-of-sample results with revised inputs.
- Calendar differences compare a two-day rate to the mean of the equivalent rates one, two and three weeks before. Each window uses summed counts. Rates are per 1,000. The separate companion paper has additional comparisons involving third-party benchmarks.

## Figures and editable manuscript

The charts and papers are already included. Optional rebuilds use R with ggplot2, ragg and systemfonts, and Python with matplotlib, python-docx and lxml.

```sh
Rscript -e "install.packages(c('ggplot2','ragg','systemfonts'), repos='https://cloud.r-project.org')"
Rscript code/geopolitical_news.R
Rscript code/decomposition.R
python -m pip install matplotlib python-docx lxml
python extensions/sanctions-trade/charts.py
python paper/build_paper.py
```

The two R scripts were tested with R 4.6.0 and ggplot2 4.0.3. Cairo enables vector PDFs. Font availability can alter the layout. The Python figure script also reads the archived event tables. [The main paper source](paper/build_paper.py) typesets the December 2026 text and tables and embeds the regenerated figures. The narrative and table cells are versioned text, so a new data vintage requires editorial revision. Export the Word document as a PDF to reproduce the print edition. The release PDF was exported in Word.

## What requires access to the underlying archive?

Verification starts at **aggregate daily counts**. Replicating story selection or recoding individual articles requires the licensed archive and stored classifications. [Additional scripts and validation plan](extensions/README.md) document that boundary. The release does not provide a complete raw-text ingestion system. The companion study’s auxiliary euro-area, trade uncertainty and oil sensitivities require the original external files. Their estimates are included separately.
