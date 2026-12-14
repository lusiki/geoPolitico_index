# How to read the indices

[Project](README.md) / [Variables](data/README.md) / [Estimation code](code/replicate.py)

## What is Croatian about the index?

The Croatian label refers to the source of the news. A story about Iran on a Croatian news site can enter HGR even if it never names Croatia. A [Caldara–Iacoviello country index](https://www.matteoiacoviello.com/gpr_country.htm) measures country mentions in the benchmark newspapers. The benchmark here is their **global recent GPR** across ten newspapers.

The measures describe the supply of eligible stories. They do not measure exposure, fear, editorial intent, the probability of war or material losses. The archive is a selected web corpus. It is not a census of Croatian media.

## From copies to a daily count

1. The source pipeline selects editorial web outlets and resolves duplicate item identifiers and same-day normalised URLs. It excludes sports and entertainment paths. This edition uses revised keep flags. There are 9,924,344 eligible publications.
2. A local calendar day and the first 80 normalised headline characters identify a story proxy. An empty headline falls back to the item identifier. A rewrite can split a story and generic titles can merge separate ones. There are 9,137,974 groups over 2,130 complete days.
3. For each eligible copy the topic rules search the normalised title plus the first 1,000 normalised body characters if the body contains at least 300 characters. Normalisation includes lowercasing, accent removal, converting đ to d and collapsing whitespace. A separate case-sensitive check recognises the abbreviation SAD in the title or first 1,000 body characters. Selected figurative contexts are masked.
4. An actor or place flag is required. Threats also require threat and military context terms. Acts require an act phrase, a state attack or violence with military context. The economic flag requires a geoeconomic term. See the [actual pattern subset](extensions/validation/dictionary.json). The rule matches within a text window. A grammatical relationship is not required.
5. The union across copies assigns the flags to the story. One copy may carry a security match and another an economic match. A match for one story contributes at most one unit to any one numerator. The same story can occur on different days.

## Shares, intersections and scales

Let `N` denote all eligible stories, `S` those matching threats or acts, `A` all economic matches, and `M` the overlap of S and A. All are counts in the period under study.

| Measure | Formula | Units |
| --- | --- | --- |
| Broad Croatian HGR share | `100 × (S + A − M) / N` | percent |
| Security, including mixed | `100 × S / N` | percent |
| Economic only | `100 × (A − M) / N` | percent |
| Sanctions and trade | `1,000 × (sanctions + trade − both) / N` | per 1,000 |
| Original Croatian index | `100 × broad share / reference share` | index |
| Common-scale comparison | `100 × monthly share / mean of 70 monthly shares` | index |

The paper uses `E = A − M` for economic-only stories in its shorter two-part formula. Monthly calculations sum the daily counts before division. Common-scale means are 5.849805% for Croatia and 4.093167% for global GPR. Each month receives equal weight when computing the reference mean. The source series use different bases.

| Regime | Dates | Original HGR reference | Role |
| --- | --- | --- | --- |
| R0 | Jan 2021–Dec 2023 | 5.84312487%, average daily share in 2021–23 | Early sample, legacy export |
| R1 | Jan–Jun 2024 | 6.11784783%, average daily share in Jul 2024–Dec 2025 | Transition to daily files, displayed |
| R2 | Jul 2024–Oct 2026 | Same as R1 | Late sample |

The global series uses the authors’ 1985–2019 reference. We preserve the numerical monthly GPR and its published percentage `SHARE_GPR`. The authors’ daily index is a separate input. Do not recover monthly GPR by averaging daily GPR. No interpolation or smoothing enters either download. November 2026 was incomplete in the Croatian archive.

## Why the series can diverge

In March 2022 and March 2026 geopolitical coverage in the two news markets rose together. The Croatian responses differed in size. Geographic proximity and economic exposure are possible explanations. The comparisons cannot distinguish them from changes in source coverage or the choice of search terms.

A different kind of divergence appears in April 2025. Economic-only matches rose from 1,275 to 3,225. Security matches fell from 8,658 to 7,316. The broad share rose because the first movement outweighed the second. Of the 3,225 April economic-only matches, 3,050 contained trade terms.

![Monthly security and economic-only residuals from separate global projections](figures/decomposition.png)

For each period, regress each share on an intercept and published global GPR. Ordinary least squares on the same observations gives additive residuals. In April 2025 the broad residual is +1.9873 percentage points, made up of +0.2333 for security and +1.7541 for economic-only news. The 88% figure is `1.7541 / 1.9873`. It does not refer to all Croatian coverage, the month-to-month change or a causal effect. A residual may contain omitted economic news, measurement differences and noise. Never interpret it as a causal domestic shock.

## Checks and unresolved questions

- The panel selects outlets with at least 500 eligible publications and 25 active days in each of 70 months. It counts story proxies within each outlet before averaging rates with equal outlet weights. Its full-sample selection makes it a retrospective check. Outlets may share syndicated reports.
- The security mask removes mixed flags that disappear when trade-war phrases are stripped. The original actor flag is held fixed. This is a sensitivity test. The Croatian word *carina* can denote the customs office, and a sanction can be disciplinary.
- Independent human coding is outstanding. The [review materials](extensions/README.md) cover the sanctions and trade study. Security measurement also needs a blinded validation design including negatives. The two collection systems have not been bridged using an identical feed over the overlap.
- The consumer expectations comparison is exploratory. The outcome is a change in a balance difference. The use of a complete prior news month reduces timing ambiguity but cannot identify media influence. The tests use revised observations, small samples and several specifications.

[Read the paper](paper/working-paper.pdf) for results, inference and limitations. [Sources](SOURCES.md) document vintages.
