# Sources, versions and reuse

[Project](README.md) / [Variables](data/README.md) / [Replication](REPLICATION.md)

## Croatian news aggregates

The Determ Media Space Archive supplied the Croatian editorial web records. The public series derives from revised story-level matches, classification `5c9dc6e699ab-4d154a8e43d1` and dictionary `seed-v0.3`. The sample ends 31 October 2026. A separate [methods note](METHODS.md) explains the selection, grouping and transition in 2024.

This is an exploratory research edition. The upstream assessment records external validation as incomplete and the original local edition as ineligible for formal release. The calculations here are derived aggregates. Independent human precision and recall have not been established. Source text, titles, article URLs, item and story identifiers, the review crosswalk, source registry, classified partitions and original database are excluded. Outlet checks use coded monthly counts.

The repository does not grant rights to the underlying news material or assign a blanket licence to the project. Third-party terms continue to apply. For any proposed redistribution of the Croatian aggregates or original project materials beyond this release, check the relevant permissions with the project maintainer. The upstream archive agreement has not been independently reviewed here.

## Global benchmark

Dario Caldara and Matteo Iacoviello (2022), “[Measuring Geopolitical Risk](https://doi.org/10.1257/aer.20191823),” *American Economic Review* 112(4), 1194–1225. Data obtained 9 November 2026 from the authors’ [GPR website](https://www.matteoiacoviello.com/gpr.htm), which identifies the material as [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).

The period and columns were subset, dates aligned and variables renamed for display. We preserve the original GPR, threat, act and percentage series. The common-scale transformation and statistical analysis are project calculations. The daily and monthly files are distinct. Source data may be revised, so replacing them with current downloads can change results.

- [Monthly Stata source](https://www.matteoiacoviello.com/gpr_files/data_gpr_export.dta), snapshot SHA-256 `bcdfa1b1680f612616954660ef65672cc2b49d71718093dd5a0fe42cf845a94a`
- [Daily Stata source](https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.dta), snapshot SHA-256 `c265f12dac6fa4d828414579a9c938bb39b9ca367d5abaf5422290348e4289ae`

## Survey balances

European Commission, Directorate-General for Economic and Financial Affairs, [Business and Consumer Surveys](https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/business-and-consumer-surveys/methodology-business-and-consumer-surveys/methodological-concepts_en), Croatia, October 2026 vintage. Unadjusted aggregate consumer balances from [the archived release](https://ec.europa.eu/economy_finance/db_indicators/surveys/documents/series/nace2_ecfin_2610/consumer_total_nsa_nace2.zip), downloaded 9 November 2026. The original ZIP SHA-256 is `1b9275579519243bd8ff75c9e7228abe3a4f6332cce0f42964c53c655fad87a2`.

The two series were extracted, renamed and aligned. The difference and statistical models are project calculations. See the [Commission’s reuse notice](https://commission.europa.eu/legal-notice_en) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No individual records are included.

The [Commission’s consumer survey change log](https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/business-and-consumer-surveys/methodology-business-and-consumer-surveys/methodological-concepts_en) records a May 2026 change in Croatian collection. In October it revised pre-May response shares to address a possible shift in levels. The [re-estimates](analysis/survey_break.csv) hold the vintage and scale fixed. Truncating the sample cannot restore what was known at each earlier forecast date.

## External data check on 14 December 2026

We compared the six monthly GPR fields, four daily GPR fields and two survey balances with the files at the source links above, on the paper’s dates. The original November inputs were retained. All 140 Croatian survey values agreed with the October workbook, whose file hash also matched. The authors’ [GPR series](https://www.matteoiacoviello.com/gpr.htm) are updated over time. Differences below use an absolute tolerance of 0.000001.

| Comparison | Changed dates | Late-period correlation with Croatian broad coverage, frozen | With comparison file |
| --- | ---: | ---: | ---: |
| Monthly GPR | 4 of 70, January, May, September and October 2026 | 0.775023 | 0.768118 |
| Daily GPR | 32 of 2,130 | 0.420510 | 0.437382 |

The early correlations were unchanged to six decimal places. The comparison files had SHA-256 hashes `6497535b137a46c5c2f2f0679531a8f84ef37e44927cec18933915496f8f2a94` (monthly, ending November 2026) and `d980c576ef8317f035c35a656008e1d701f6f915ff72b6c9d8be4cdae185c1cf` (daily, ending 7 December 2026). Later downloads can differ again. These external files are excluded from the repository.

To check local copies, install `openpyxl` alongside the replication dependencies and run the [read-only comparison](code/check_sources.py) from the project root.

```sh
python code/check_sources.py data_gpr_export.dta data_gpr_daily_recent.dta consumer_total_nsa_nace2.zip
```

## Events and companion analysis

- The [Council of the European Union timeline](https://www.consilium.europa.eu/en/policies/sanctions-against-russia/timeline-packages-sanctions-since-february-2022/) supplies dates of packages 5–21 against Russia. Packages 1–4 were excluded because of their proximity to the start of the full-scale invasion.
- The [Congressional Research Service chronology](https://www.congress.gov/crs_external_products/R/PDF/R48549/R48549.12.pdf), R48549, 12 January 2026, table 2, supplies dates for the action associated with [Executive Order 14257](https://www.whitehouse.gov/wp-content/uploads/2025/04/eo-14257.pdf). The calendar uses distinct dates and the first day of a range.
- Figure annotations use the [ECB comparison of the two wars](https://www.ecb.europa.eu/press/blog/date/2026/html/ecb.blog20260529~fdd1d1e8a3.en.html) and the [UN October 2023 bulletin](https://www.un.org/unispal/document/october-2023-monthly-bulletin/). Dates indicate monthly observations.
- See Bondarenko, Kang, Lewis, Rottner and Schüler (2026), [Geopolitical Risk in the Euro Area](https://doi.org/10.71734/DP-2026-14), for the auxiliary euro-area benchmark and sanctions measure. The companion study uses [the authors’ series](https://github.com/YvesSchueler/EuroAreaGPR) frozen on 9 November 2026.
- Auxiliary comparisons use [trade policy uncertainty](https://www.matteoiacoviello.com/tpu.htm) by Caldara, Iacoviello, Molligo, Prestipino and Raffo (2020), frozen on 10 November 2026, and the [EIA Brent series](https://www.eia.gov/dnav/pet/hist/rbrted.htm). Their original workbooks are excluded.

The [main bibliography](paper/references.bib) and companion study give additional references. No endorsement by any data provider or institution is implied.
