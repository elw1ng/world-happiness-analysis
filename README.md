# What Makes Countries Happier?

## Open-Ended Project

**Course:** Cisco Data Science Essentials with Python  
**Topic:** Global Well-Being, 2015–2024  
**Data source:** [World Happiness 2015–2024 on Kaggle](https://www.kaggle.com/datasets/yadiraespinoza/world-happiness-2015-2024)

This project follows the four required stages: **Data Cleaning, Visualization, Modeling, and Storytelling**. The analysis is written in Python and presented for a non-technical audience.

## Research question

How are GDP per capita, social support, healthy life expectancy, freedom, generosity, and perceptions of corruption associated with national happiness, and how well can these indicators predict happiness in unseen report years?

## What each metric means

The target and predictors have different units; none of the six predictor values is a number of happiness points.

| Metric | Meaning and unit |
|---|---|
| **Happiness score** | National average response to the Cantril ladder: **0 = worst possible life, 10 = best possible life**. It is a self-evaluation, not an amount of money or an index calculated from the six factors. |
| **GDP per capita** | In the official WHR methodology, underlying GDP per capita is measured in **PPP-adjusted constant international dollars** (constant 2017 dollars in WHR 2024), and the regression uses its **natural logarithm**. Therefore the log itself is unitless and is not a dollar amount. |
| **Social support** | National mean of binary answers (**0 = no, 1 = yes**) to: “If you were in trouble, do you have relatives or friends you can count on to help you whenever you need them, or not?” Approximately, 0.70 means 70% answered yes, subject to survey weighting. |
| **Healthy life expectancy** | Expected **years of healthy life at birth**, based primarily on WHO series with interpolation/extrapolation in WHR. It is not healthy eating. |
| **Freedom to make life choices** | National mean of binary answers to whether respondents are **satisfied with their freedom to choose what to do with their life**. Approximately, 0.70 means 70% satisfied. |
| **Generosity** | The **residual from regressing** the national share who donated money to charity in the past month on log GDP per capita. It is donation behavior adjusted for income, **not simply a donation percentage**, and may be negative. |
| **Perceptions of corruption** | Mean of binary answers about whether corruption is widespread in **government and business**. In this project's harmonized data, higher means more perceived corruption; 0.80 is roughly an 80% perception level, not a count of corrupt acts. |

Official definitions: [WHR 2024, Technical Box 2](https://www.worldhappiness.report/ed/2024/happiness-of-the-younger-the-older-and-those-in-between/).

**Important Kaggle-scale warning:** the official definition does not make every number in this secondary compilation directly interpretable. The column labeled GDP per capita contains values around 4–7 in most years but around 10 in 2016, without adequate scale metadata. They cannot all be confidently converted back into dollars. The 2016 GDP column was therefore set to missing, and remaining GDP results must be treated as dependent on the Kaggle file's undocumented scaling—not as literal dollar amounts. For a policy-grade analysis, replace this column with documented WHR/WDI log GDP series.

Ukraine's 2018 social-support value is **0.48088 in the raw Kaggle row**, so the dip is not a plotting error. Its isolated fall and rebound make it an **unverified source outlier**: this project does not claim a real collapse in support without checking the underlying Gallup series and compilation methodology.

## Project files

- `world_happiness_analysis.ipynb` — executed notebook with the complete analysis, code, visualizations, results, and conclusions.
- `data/raw/world_happiness_combined.csv` — original Kaggle dataset.
- `data/processed/world_happiness_clean.csv` — cleaned dataset.
- `data/processed/model_metrics.csv` — model evaluation results.
- `data/processed/test_predictions.csv` — predictions for 2023–2024.
- `data/processed/yearly_summary.csv` — annual descriptive statistics.
- `data/processed/regional_summary_2024.csv` — 2024 regional summary.
- `data/processed/distribution_by_year.csv` — annual mean, median, and distribution statistics.
- `data/processed/mean_median_comparison.csv` — mean-versus-median changes for 2015–2024.
- `data/processed/matched_country_changes.csv` — changes for the 138 countries present in both years.
- `data/processed/matched_regional_changes.csv` — regional changes using matched countries only.
- `data/processed/between_within_correlations.csv` — pooled-level, demeaned within-country, and matched-change correlations.
- `data/processed/annual_factor_correlations.csv` — factor correlations calculated separately for each report year.
- `data/processed/cross_year_country_contrasts.csv` — the 50 strongest contrasts among close six-factor profiles from different years.
- `data/processed/temporal_model_errors.csv` — walk-forward Random Forest and baseline errors for 2018–2024.
- `temporal_analysis.py` — reproducible cross-year matching and rolling temporal evaluation.
- `figures/` — eighteen analysis charts.
- `metrics.json` — key numerical findings.
- `requirements.txt` — Python dependencies.

## Cleaning decisions

1. Trimmed column, country, and region names.
2. Standardized historical country-name variants: 175 raw labels became 165 standardized country or territory labels.
3. Filled three missing regional indicators.
4. Replaced 50 implausible sentinel zeros in five indicators with missing values.
5. Detected incompatible GDP units in 2016: the annual median jumps from about 5–7 currency-scaled units to 9.92 and back, while Ukraine appears to double and then reverse. The 2016 GDP values were set to missing rather than interpreted as real growth.
6. Harmonized reversed corruption-perception coding in 2016–2019, 2022, and 2024 using `1 - value`, so higher values consistently mean more perceived corruption. This documented transformation remains an assumption to verify against primary reports.
7. Verified that there are no duplicate country-year rows and retained all 1,502 observations.
8. Used median imputation inside each modeling pipeline to avoid preprocessing outside the model workflow.

## Modeling approach

The models use six explanatory indicators to predict the happiness score.

- **Training set:** 1,225 observations from 2015–2022.
- **Test set:** 277 observations from 2023–2024.
- **Baseline:** training-set mean.
- **Models:** Linear Regression and Random Forest Regressor.
- **Evaluation:** MAE and R² on the later, unseen years.

| Model | MAE | R² |
|---|---:|---:|
| Training mean baseline | 0.966 | -0.008 |
| Linear Regression | 0.431 | 0.719 |
| Random Forest | **0.389** | **0.770** |

The Random Forest is the best-performing tested model. Its average absolute error is approximately 0.39 points on the 0–10 scale, about 9.7% lower than Linear Regression's error. Random Forest can represent nonlinearities and feature interactions, so this comparison is **not a test that proves linearity or causality**. On the prediction charts, each dot is an actual score and its prediction; the diagonal marks perfect predictions.

### Error analysis: low scores are systematically overpredicted

Overall MAE hides substantially weaker performance on the lowest scores. For the 27 test records with an actual score below 4, Random Forest has **MAE = 1.228** and **bias = +1.228**, meaning predictions average 1.228 points too high. For scores of 6 and above, MAE is only **0.254**. Afghanistan in 2024 is an extreme example: actual **1.721**, predicted **4.390**.

| Actual-score band | Test records | Random Forest MAE | Random Forest bias |
|---|---:|---:|---:|
| Below 4 | 27 | 1.228 | +1.228 |
| 4–5 | 61 | 0.410 | +0.340 |
| 5–6 | 78 | 0.274 | +0.070 |
| 6 and above | 111 | 0.254 | −0.075 |

The most plausible explanation is a combination of **omitted crisis variables** and **scarce extreme training examples**. The six indicators do not directly measure war, safety, displacement, political instability, inflation, or economic collapse. In training, only 13 of 1,225 records are below 3, none are below 2, and the minimum is 2.404. Random Forest averages similar training cases and cannot reliably extrapolate into a barely observed range. Both models optimize overall error, so rare crisis cases have less influence than typical countries. Data-quality issues may contribute, but they do not explain the consistent one-direction bias as parsimoniously.

The reproducible outputs are `data/processed/error_by_score_band.csv` and `data/processed/low_score_test_errors.csv`.

### Alternative models: useful, but not a solution to missing context

A sensitivity check compared Gradient Boosting and Histogram Gradient Boosting with a Random Forest that assigns extra weight to training scores below 4, and still more weight below 3. The same temporal split is retained.

| Experimental model | Overall MAE | Low-score MAE | Low-score bias |
|---|---:|---:|---:|
| Random Forest baseline | 0.380 | 1.193 | +1.193 |
| **Random Forest with low-score weights** | **0.364** | **1.029** | **+1.029** |
| Gradient Boosting | 0.391 | 1.291 | +1.291 |
| Histogram Gradient Boosting | 0.400 | 1.165 | +1.165 |

Weighting reduces low-score error by approximately **14%**, but a remaining MAE of 1.029 is still large. The boosting alternatives do not improve this range. The weighting rule is exploratory because it was chosen after inspecting the low-score problem. Outputs are saved in `alternative_model_metrics.csv` and `alternative_model_predictions.csv`.

## Ukraine and nearest-country analysis

Ukraine's life evaluation and perceived freedom both reach a low point in 2017. From 2015 to 2017, life evaluation falls by **0.585** and freedom by **0.188**; from 2017 to 2022, they rise by **0.988** and **0.452**. Generosity generally increases, while social support remains high apart from an isolated 2018 dip that requires source verification. These synchronized movements suggest hypotheses, not causal effects. Conflict, safety, economic instability, and displacement remain unmeasured. The apparent Ukrainian GDP doubling in 2016 is a unit incompatibility, not real growth, and that year is excluded from GDP trend lines. GDP per capita is also an average: it does not measure income or wealth distribution, median living standards, or whether most people benefit from growth.

A nearest-country analysis standardizes all six indicators within each year and uses Euclidean distance. In 2017, Serbia and Moldova are Ukraine's two closest matches. Ukraine and Moldova provide a particularly informative example:

- Life evaluation: **Ukraine 4.096, Moldova 5.838** — a gap of **1.742 points**.
- Ukraine has higher GDP per capita (4.782 versus 3.896) and social support (0.866 versus 0.777).
- Healthy life expectancy is identical at 64 years, while freedom is lower in Ukraine (0.187 versus 0.366).

In 2024, Kosovo is Ukraine's closest match and scores **1.688 points** higher. Freedom is the clearest visible difference in the Ukraine–Moldova pair and therefore a plausible hypothesis, but one pair cannot estimate its causal contribution.

A broader search allows comparisons across different years without erasing absolute differences. All six raw indicators are standardized on one pooled scale across all years, not separately within each year. Candidates must also show genuine trade-offs: the happier country must be worse in at least two factors, with higher corruption counted as worse.

| Pair | Pooled six-factor distance | Life evaluations | Score gap | Factors favoring the lower-score country |
|---|---:|---:|---:|---|
| Mexico 2018–Botswana 2019 | 0.688 | 6.488 vs 3.488 | **3.000** | Social support, freedom, less corruption |
| Guatemala 2018–Zambia 2024 | 0.863 | 6.382 vs 3.502 | **2.880** | Social support, freedom, generosity, less corruption |

These are stronger counterexamples because several measured advantages point opposite to the happiness gap. They generate hypotheses about safety, inequality, median living standards, crisis history, institutions, expectations, and cultural response styles, but no pair identifies a cause by itself.

### Does model error grow as new factors emerge?

A walk-forward test trains Random Forest only on years before each held-out year. MAE is 0.531 in 2018, 0.547 in 2019, 0.385 in 2020, 0.345 in 2021, 0.431 in 2022, 0.357 in 2023, and 0.368 in 2024. The training-mean baseline remains around 0.89–0.99. There is **no monotonic increase in error**, so this test does not support steadily emerging new factors. It does not settle the question either: the training set grows from 470 to 1,362 observations, which may compensate for temporal drift, and country composition changes. Separate annual models would not solve this because their sample sizes and target dispersions differ.

Results are saved in `ukraine_indicator_trends.csv`, `ukraine_nearest_countries.csv`, `closest_country_contrasts.csv`, `cross_year_country_contrasts.csv`, and `temporal_model_errors.csv`.

## Main findings

- After harmonizing corruption coding, its pooled correlation with life evaluation is **−0.425**, and annual correlations remain consistently negative (**−0.388 to −0.470**). The former pooled value near zero was an artifact of opposite scale directions, not evidence that corruption is unimportant.

- The unweighted country mean increased only slightly, from 5.376 in 2015 to 5.531 in 2024 (+0.155), while the median rose much more strongly, from 5.232 to 5.801 (+0.569).
- Among the same 138 countries observed in both years, the median increased by 0.539 but the mean by only 0.108. Thus, changing country coverage does not explain the difference: the middle of the distribution moved upward, while very low scores continued to pull the mean down.
- Of those 138 countries, 81 improved and 57 declined. Ivory Coast (+1.425) and Togo (+1.375) improved most, while Lebanon (−2.133) and Afghanistan (−1.854) declined most.
- Regional paths diverged among matched countries: Central and Eastern Europe gained 0.787 on average, whereas South Asia lost 0.573.
- After excluding incompatible 2016 GDP values, GDP per capita has the strongest pooled Pearson correlation with life evaluation (r = 0.781), followed by social support (r = 0.736) and healthy life expectancy (r = 0.660).
- Social support is also the most stable signal across individual report years: its annual correlation with life evaluation stays between **0.733 and 0.820**.
- Levels and changes tell different stories. For matched 2015–2024 changes within countries, social support has the strongest tested correlation (**r = 0.390**), followed by freedom (**0.317**) and GDP per capita (**0.190**). Between-country differences therefore should not be interpreted automatically as within-country effects.
- Healthy life expectancy has a pooled-level correlation of 0.660 but a matched-change correlation of −0.086. This divergence may reflect lags, simultaneous shocks, or confounding; it is not evidence that better health reduces happiness.
- In 2024, North America and ANZ has the highest regional country average (6.928), while South Asia has the lowest (3.896), a gap of 3.032 points.
- Finland leads the 2024 ranking with a score of 7.741.
- Ukraine ranks 102 of 140 in 2024, with a score of 4.873 compared with 4.681 in 2015.

## Limitations

Country averages are not weighted by population, the set of covered countries changes across years, and neither correlation nor model feature importance proves causation. Results describe associations and predictive performance, not policy impact.

The target is a subjective self-evaluation, vulnerable to response style, cultural interpretation of the scale, and socially desirable answers. The Kaggle files form a secondary compilation with changing formats and country coverage. Before harmonization, annual corruption correlations changed sign, which exposed incompatible scale directions. The harmonized annual correlations are consistently negative (**−0.388 to −0.470**), but the `1 - value` transformation remains a documented assumption that should be checked against primary reports.

The models omit direct measures of war, safety, displacement, inflation, and other shocks. The dataset ends in 2024, so it contains no observations for 2025 or 2026.

## Reproduce the analysis

From this folder:

```bash
python -m pip install -r requirements.txt
jupyter notebook world_happiness_analysis.ipynb
```

Run all notebook cells in order. The raw data are included, so no Kaggle login is required for reproduction.
