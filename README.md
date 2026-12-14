# Geopolitical news in Croatia

**[Working paper](paper/working-paper.pdf)** · **[Editable Word file](paper/working-paper.docx)** · **[LaTeX and BibTeX](paper/README.md)** · **[Interactive indices](https://lusiki.github.io/geoPolitico_index/)** · **[Replication guide](REPLICATION.md)**

### Global Shocks and Geopolitical News in Croatia

**Šikić Luka and Kunić Tamara**

Working paper, 14 December 2026. Security, trade policy and consumer expectations, 2021–2026.

When does including economic policy change the direction of geopolitical news coverage? We compare **9,137,974 story groups from Croatian news websites** with Caldara and Iacoviello’s global geopolitical risk index (GPR). In [four of 62 comparable monthly changes](analysis/monthly_changes.csv), broad and security coverage moved in opposite directions. April 2025 saw the largest reversal.

[![Monthly Croatian HGR and global GPR relative to each series' mean from January 2021 to October 2026. Croatia peaks in March 2022 and global GPR peaks in March 2026.](figures/geopolitical_news.png)](https://lusiki.github.io/geoPolitico_index/)

**Research status.** The revised paper uses the [v0.1.0 aggregate data](https://github.com/lusiki/geoPolitico_index/releases/tag/v0.1.0). The January–June 2024 change in archive collection is shaded. We estimate the two longer periods separately. The indices describe news supply. Independent human validation is pending. The [source checks](SOURCES.md#external-data-check-on-14-december-2026) document revisions to the international series.

## Downloads

| File | See it on GitHub | Download directly |
| --- | --- | --- |
| Monthly Croatian HGR and global GPR, original indices, common scale and shares | [70 months](data/indices_monthly.csv) | [CSV](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/indices_monthly.csv) |
| Croatian daily HGR and the authors’ daily GPR | [2,130 days](data/indices_daily.csv) | [CSV](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/indices_daily.csv) |
| Sanctions, trade measures and their overlap | [Monthly series](data/sanctions_trade_monthly.csv) | [CSV](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/sanctions_trade_monthly.csv) |
| Croatian counts and denominators | [Monthly counts](data/monthly_counts.csv) | [CSV](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/monthly_counts.csv) |
| Global Shocks and Geopolitical News in Croatia | [Manuscript source](paper/working-paper.tex) | [PDF](paper/working-paper.pdf) / [Word](paper/working-paper.docx) |
| Sanctions and Trade Policy in Croatian News | [Companion study](paper/sanctions-trade.pdf) | [PDF](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/sanctions-trade.pdf) / [Word](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/sanctions-trade.docx) |
| Two wars, two peaks | [ggplot2 source](code/geopolitical_news.R) | [PDF](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/geopolitical_news.pdf) / [PNG](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/geopolitical_news.png) / [Original scales](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/geopolitical_news_original.pdf) |
| Revised paper, LaTeX, analysis, data and offline explorer | [Build instructions](paper/README.md) | [Revision ZIP](https://github.com/lusiki/geoPolitico_index/archive/refs/heads/paper/academic-revision.zip) |
| Original release including the earlier manuscript | [v0.1.0](https://github.com/lusiki/geoPolitico_index/releases/tag/v0.1.0) | [ZIP](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/croatia-geopolitical-news-v0.1.0.zip) / [Checksums](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/SHA256SUMS.txt) |

For a quick comparison use `hgr_common` and `gpr_common`. Each series averages 100 over the same 70 months. For the original scales use `hgr_index` and `gpr_index`. For economic analysis the underlying percentages and sample periods are often easier to interpret. [See the data dictionary](data/README.md).

## Three findings

1. **The peaks have different sizes.** The Croatian share was 23.52% in March 2022 and 11.70% in March 2026. The global shares were 9.57% and 9.90%. All [22 consistently observed outlets](analysis/outlet_comparison.csv) had higher shares in the first month of the comparison.
2. **Trade coverage can reverse a monthly movement.** In April 2025 the Croatian share rose while the global share fell. Remove economic-only matches and both fell. Economic-only coverage accounted for [88% of April’s residual](analysis/residuals.csv) and [28% of the variation in residuals](analysis/residual_weights.csv) across the later sample. Refitting without April lowers the latter figure to 17%.
3. **Forecasting results vary by period.** Adding Croatian news reduced forecast errors for the national versus household expectations gap in the later exercise and raised them in the earlier one. [See the forecast comparison](analysis/forecast_summary.csv). These are retrospective tests on revised data.

## Reproduce the results

Extract the [revision ZIP](https://github.com/lusiki/geoPolitico_index/archive/refs/heads/paper/academic-revision.zip) or use this checkout. Open `docs/index.html` to use the chart offline. To rebuild the public results, run these commands at the project root with Python 3.11 or newer.

```sh
python -m pip install -r requirements.txt
python code/replicate.py
python code/build_site.py
python code/verify.py
```

[Build the PDF, Word and TeX editions](paper/README.md) · [Methods](METHODS.md) · [Data dictionary](data/README.md) · [Exhibit-by-exhibit guide](REPLICATION.md) · [Sources and reuse](SOURCES.md) · [Research extensions](extensions/README.md)

## Citation

Šikić, Luka, and Tamara Kunić (2026). [*Global Shocks and Geopolitical News in Croatia*](paper/working-paper.pdf). Working paper, 14 December. [Citation metadata](CITATION.cff).

For the data, cite geoPolitico_index (2026), [*Geopolitical news in Croatia, 2021–2026*, version 0.1.0](https://github.com/lusiki/geoPolitico_index/releases/tag/v0.1.0).

For global GPR, also cite Dario Caldara and Matteo Iacoviello (2022), “[Measuring Geopolitical Risk](https://doi.org/10.1257/aer.20191823),” *American Economic Review* 112(4), 1194–1225. Data downloaded from [the authors’ website](https://www.matteoiacoviello.com/gpr.htm) on 9 November 2026 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The comparison aligns dates and rescales monthly shares. Croatian measures use aggregate counts from the Determ archive. Survey balances come from the European Commission, DG ECFIN.

## Hrvatski sažetak

[Interaktivni prikaz](https://lusiki.github.io/geoPolitico_index/) uspoređuje medijsku pozornost geopolitičkim temama u Hrvatskoj s globalnim indeksom GPR. Obuhvaća razdoblje od siječnja 2021. do listopada 2026. Zasebno su dostupni [mjesečni pokazatelji](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/indices_monthly.csv), [dnevni pokazatelji](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/indices_daily.csv) i [podaci o sankcijama i trgovinskim mjerama](https://github.com/lusiki/geoPolitico_index/releases/download/v0.1.0/sanctions_trade_monthly.csv). Pokazatelji mjere zastupljenost tema u odabranim medijima. Pri usporedbama treba uzeti u obzir promjenu načina prikupljanja podataka tijekom 2024. Neovisna provjera klasifikacije još nije dovršena.
