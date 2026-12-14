# Data dictionary

[Project](../README.md) / [Construction](../METHODS.md) / [Sources](../SOURCES.md)

CSV files are UTF-8 with commas, decimal points and ISO dates. A month is labelled with its first day. Daily dates refer to the Croatian archive’s local calendar. The global daily series is joined by date as published. No intraday alignment is implied. Counts are integers. A value of 5 in a `_pct` column means 5%, while 5 in a `_per1000` column means five stories per thousand eligible stories.

## Main downloads

[Monthly indices](indices_monthly.csv) and [daily indices](indices_daily.csv) share the Croatian fields. `R0` is the legacy period through December 2023, `R1` the January–June 2024 switch and `R2` the period from July 2024 through October 2026.

| Fields | Meaning |
| --- | --- |
| `day` or `month`, `regime` | Period start and collection period |
| `eligible`, `hgr_hits` | Denominator and number of unique broad matches |
| `hgr_pct`, `hgr_reference_pct`, `hgr_index` | Croatian share, mean daily reference share and original index on that reference |
| `security_pct` | Threats or acts, including economically mixed stories |
| `threat_pct`, `act_pct` | Inclusive Croatian threat and act shares. May overlap |
| `economic_pct` | All economic matches, including mixed stories |
| `conflict_only_pct`, `economic_only_pct`, `mixed_pct` | Mutually exclusive shares that add to `hgr_pct` |
| `security_masked_pct` | Security share after the trade-war phrase sensitivity check |
| `st_per1000` | Any sanctions or trade match, counting overlap once |
| `sanctions_per1000`, `trade_per1000`, `trade_and_sanctions_per1000` | Inclusive policy shares and their intersection |
| `hgr_common`, `gpr_common` | Monthly broad shares normalised to separate 70-month means of 100 |
| `gpr_index`, `gpr_pct` | Authors’ published monthly global GPR and article percentage |
| `gprt_index`, `gpra_index` | Global monthly threats and acts indices, each on its original base |
| `gprd_index`, `gprd_threat`, `gprd_act` | Global daily GPR, threat and act indices, from the daily source |

The common and original indices differ by design. For tracking frequency use the percentage columns. International threat and act indices are on separate scales and cannot be summed.

## Counts

[Monthly counts](monthly_counts.csv) are rebuilt from [daily Croatian counts](inputs/croatia_counts.csv). Fields below without a rate suffix count groups. The daily input contains the base counts and the monthly output also contains derived unions.

| Fields | Meaning |
| --- | --- |
| `total`, `eligible` | HGR matches and denominator |
| `conflict_only`, `economic_only`, `mixed` | Security alone, economic terms alone or both |
| `threat_only`, `act_only`, `threat_and_act` | Disjoint partition of security matches irrespective of economics |
| `security`, `threat`, `act`, `economic` | Unions including all relevant overlaps |
| `trade`, `sanctions`, `trade_and_sanctions`, `st` | Trade policy, sanctions, both and either |
| `supply`, `supply_only` | Any supply match and economic stories outside the sanctions/trade union |
| `trade_mixed`, `sanctions_mixed` | Stories matching that instrument and a security term |
| `trade_economic_only` | Trade matches minus `trade_mixed` |
| `sanctions_janaf` | Sanctions matches also naming JANAF or Jadranski naftovod in the screened copy. An exploratory name match |
| `trade_war`, `fragile_mixed`, `security_masked` | Trade-war phrase matches, mixed stories losing the security flag when masked, and adjusted security count |

[Sanctions and trade](sanctions_trade_monthly.csv) combines counts and rates. `panel22_st_per1000` is the mean of the 22 outlet-specific union rates. `sanctions_leading_outlets` and `trade_leading_outlets` count outlets with strictly more matches for the indicated instrument. Ties are omitted.

## Other replication inputs

- [Publication counts](inputs/record_counts.csv) count eligible copies before grouping by headline. `total` is broad coverage and `economic` includes mixed.
- [Outlet panel](inputs/panel_monthly.csv) has 1,540 coded outlet-month rows. `panel_id` identifies a consistent anonymous outlet. `active_days` counts days with eligible items. `core` is the sanctions/trade union. Adding the counts across outlets would count some syndicated stories twice.
- [Global monthly GPR](inputs/gpr_monthly.csv) preserves `GPR`, `GPRT`, `GPRA`, `SHARE_GPR` in percent and `N10`, the ten-paper article count. `GPR_reference_pct` is the mean of monthly shares in 1985–2019 calculated before selecting the 70 months.
- [Global daily GPR](inputs/gpr_daily.csv) preserves `GPRD`, `GPRD_THREAT`, `GPRD_ACT` and `N10D`. No moving average is applied.
- [Survey balances](inputs/expectations.csv) contain European Commission DG ECFIN Croatian unadjusted total consumer balances `national_q4` and `household_q2` in points. The horizons are the next twelve months. The paper subtracts the latter from the former before taking changes.

## Manuscript diagnostics

- [Within-period changes](../analysis/monthly_changes.csv) use the month at the end of the difference. All `_change_pp` fields measure percentage points. `economic_only_trade` is the part of economic-only coverage matching trade terms. `broad_ex_trade_e` removes just that part. Each `opposite_` indicator is one when that comparator and broad coverage change in strictly opposite directions.
- [Residual weights](../analysis/residual_weights.csv) use the full period or refit after omitting the named observation. `security` and `economic_only` are additive covariance contributions. `trade_in_economic_only` is nested in `economic_only`. The `_r` fields are Pearson correlations with original monthly GPR.
- [Survey sensitivity](../analysis/survey_break.csv) reports the broad coefficient on the gap under three outcome windows. See the [May 2026 revision note](../SOURCES.md#survey-balances). The conventions for `news_sd_pp`, `beta`, `se`, `lo`, `hi` and `r2` match the [regression guide](../REPLICATION.md).
