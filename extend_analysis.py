from pathlib import Path
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
NOTEBOOK = ROOT / "world_happiness_analysis.ipynb"
nb = nbformat.read(NOTEBOOK, as_version=4)

intro = nbformat.v4.new_markdown_cell("""### Why can the median rise while the mean stays almost flat?

The **median** is the score of the middle country after all scores are ordered. The **mean** adds all scores and divides by the number of countries, so extremely low scores pull it down more strongly.

The next cells test three possible explanations: a changing country list, a shifting distribution, and different regional trends. The matched-country check uses only the **138 locations present in both 2015 and 2024**.""")

distribution_code = nbformat.v4.new_code_cell("""distribution_by_year = clean.groupby('Year')[TARGET].agg(
    count='count', mean='mean', median='median', std='std',
    min='min', max='max', skew='skew',
    p10=lambda values: values.quantile(0.10),
    p25=lambda values: values.quantile(0.25),
    p75=lambda values: values.quantile(0.75),
    p90=lambda values: values.quantile(0.90),
)
distribution_by_year['mean_minus_median'] = (
    distribution_by_year['mean'] - distribution_by_year['median']
)

matched = (
    clean[clean.Year.isin([2015, 2024])]
    .pivot(index='Country', columns='Year', values=TARGET)
    .dropna()
)
matched['change'] = matched[2024] - matched[2015]

comparison = pd.DataFrame({
    'All available countries': [
        clean.loc[clean.Year == 2015, TARGET].mean(),
        clean.loc[clean.Year == 2024, TARGET].mean(),
        clean.loc[clean.Year == 2015, TARGET].median(),
        clean.loc[clean.Year == 2024, TARGET].median(),
    ],
    'Same 138 countries': [
        matched[2015].mean(), matched[2024].mean(),
        matched[2015].median(), matched[2024].median(),
    ],
}, index=['Mean 2015', 'Mean 2024', 'Median 2015', 'Median 2024'])

fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), sharex=True, sharey=True)
for ax, values_2015, values_2024, title in [
    (axes[0], clean.loc[clean.Year == 2015, TARGET], clean.loc[clean.Year == 2024, TARGET], 'All available countries'),
    (axes[1], matched[2015], matched[2024], 'Same 138 countries'),
]:
    sns.kdeplot(values_2015, ax=ax, color='#6B7C93', linewidth=2.5, label='2015')
    sns.kdeplot(values_2024, ax=ax, color='#0F9D8A', linewidth=2.5, label='2024')
    for values, color in [(values_2015, '#6B7C93'), (values_2024, '#0F9D8A')]:
        ax.axvline(values.mean(), color=color, linestyle='--', linewidth=1.5)
        ax.axvline(values.median(), color=color, linestyle='-', linewidth=1.5)
    ax.set(title=title, xlabel='Happiness score', ylabel='')
axes[0].set_ylabel('Distribution density')
axes[0].legend(frameon=False)
fig.suptitle('The middle moves up; the lower tail pulls the mean down', fontsize=18, fontweight='bold')
fig.text(0.5, 0.01, 'Solid vertical line = median  ·  Dashed vertical line = mean', ha='center', fontsize=11)
plt.tight_layout(rect=[0, 0.04, 1, 0.94])
plt.savefig('figures/10_distribution_shift.png', dpi=180, bbox_inches='tight')
plt.show()

print('Matched countries:', len(matched))
print(comparison.round(3))
print('\\nSelected annual distribution statistics:')
distribution_by_year.loc[[2015, 2024]].round(3)""")

changes_code = nbformat.v4.new_code_cell("""changes_long = pd.concat([
    matched.nlargest(6, 'change'), matched.nsmallest(6, 'change')
]).sort_values('change')
fig, ax = plt.subplots(figsize=(10, 7))
colors = ['#E76F51' if value < 0 else '#0F9D8A' for value in changes_long.change]
ax.barh(changes_long.index, changes_long.change, color=colors)
for index, value in enumerate(changes_long.change):
    ax.text(value + (0.04 if value >= 0 else -0.04), index, f'{value:+.2f}',
            va='center', ha='left' if value >= 0 else 'right', fontsize=10)
ax.axvline(0, color='#183153', linewidth=1)
ax.set(title='Largest country changes, 2015–2024', xlabel='Change in happiness score')
plt.tight_layout()
plt.savefig('figures/11_country_changes.png', dpi=180, bbox_inches='tight')
plt.show()

print('Countries with higher scores:', int((matched.change > 0).sum()))
print('Countries with lower scores:', int((matched.change < 0).sum()))
print('Median individual country change:', round(matched.change.median(), 3))
changes_long[['change']].round(3)""")

regional_change_code = nbformat.v4.new_code_cell("""matched_regions = (
    clean[clean.Country.isin(matched.index) & clean.Year.isin([2015, 2024])]
    .pivot(index=['Country', 'Regional indicator'], columns='Year', values=TARGET)
    .reset_index()
)
matched_regions['change'] = matched_regions[2024] - matched_regions[2015]
regional_change = (
    matched_regions.groupby('Regional indicator')
    .agg(countries=('Country', 'count'), mean_change=('change', 'mean'))
    .sort_values('mean_change')
)

fig, ax = plt.subplots(figsize=(11, 6.2))
colors = ['#E76F51' if value < 0 else '#0F9D8A' for value in regional_change.mean_change]
ax.barh(regional_change.index, regional_change.mean_change, color=colors)
for index, value in enumerate(regional_change.mean_change):
    ax.text(value + (0.025 if value >= 0 else -0.025), index, f'{value:+.2f}',
            va='center', ha='left' if value >= 0 else 'right', fontsize=10)
ax.axvline(0, color='#183153', linewidth=1)
ax.set(title='Regional change among the same 138 countries', xlabel='Average change, 2015–2024')
plt.tight_layout()
plt.savefig('figures/12_regional_change.png', dpi=180, bbox_inches='tight')
plt.show()
regional_change.round(3)""")

export_code = nbformat.v4.new_code_cell("""distribution_by_year.to_csv('data/processed/distribution_by_year.csv')
matched_export = matched.reset_index().rename(columns={2015: 'score_2015', 2024: 'score_2024'})
matched_export.to_csv('data/processed/matched_country_changes.csv', index=False)
regional_change.to_csv('data/processed/matched_regional_changes.csv')
comparison.to_csv('data/processed/mean_median_comparison.csv')

metrics_path = Path('metrics.json')
metrics = json.loads(metrics_path.read_text(encoding='utf-8'))
metrics['distribution_story'] = {
    'mean_change_all': float(clean.loc[clean.Year == 2024, TARGET].mean() - clean.loc[clean.Year == 2015, TARGET].mean()),
    'median_change_all': float(clean.loc[clean.Year == 2024, TARGET].median() - clean.loc[clean.Year == 2015, TARGET].median()),
    'mean_change_matched': float(matched[2024].mean() - matched[2015].mean()),
    'median_change_matched': float(matched[2024].median() - matched[2015].median()),
    'matched_countries': int(len(matched)),
    'countries_improved': int((matched.change > 0).sum()),
    'countries_declined': int((matched.change < 0).sum()),
    'skew_2015': float(distribution_by_year.loc[2015, 'skew']),
    'skew_2024': float(distribution_by_year.loc[2024, 'skew']),
    'highest_regional_gain': regional_change.mean_change.idxmax(),
    'highest_regional_gain_value': float(regional_change.mean_change.max()),
    'largest_regional_decline': regional_change.mean_change.idxmin(),
    'largest_regional_decline_value': float(regional_change.mean_change.min()),
}
metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding='utf-8')
print('New tables, charts and metrics saved.')""")

# Insert after the annual trend cell.
insert_at = next(i for i, c in enumerate(nb.cells) if c.cell_type == 'code' and "trend = clean.groupby" in c.source) + 1
nb.cells[insert_at:insert_at] = [intro, distribution_code, changes_code, regional_change_code, export_code]

story = next(c for c in nb.cells if c.cell_type == 'markdown' and c.source.startswith('## 5. Data Storytelling'))
story.source = """## 5. Data Storytelling — findings

### Five evidence-based conclusions

1. **The typical country improved more than the global average suggests.** From 2015 to 2024, the median rose **0.569 points**, while the mean rose only **0.155 points**. In 2024 the mean was **0.270 points below the median**, showing a stronger lower tail.
2. **Changing country coverage is not the main explanation.** Among the same **138 countries**, the median increased **0.539 points**, compared with a **0.108-point** mean increase. The distribution also became more left-skewed (**0.098 → −0.527**).
3. **Most matched countries improved, but declines were often larger.** **81** countries increased and **57** decreased. The largest gains were in Ivory Coast (**+1.425**) and Togo (**+1.375**); Lebanon (**−2.133**) and Afghanistan (**−1.854**) had the largest declines.
4. **Regional experiences diverged.** Among matched countries, Central and Eastern Europe gained **0.787 points on average**, while South Asia declined **0.573**. A single global trend hides these opposite movements.
5. **Social and economic indicators are useful predictors, not proven causes.** Social support has the strongest simple correlation with happiness (**r = 0.736**) and the largest random-forest importance (**42%**). On unseen 2023–2024 reports, random forest achieved **MAE = 0.389** and **R² = 0.770**, compared with the mean baseline's **0.966 / −0.008**.

### Ukraine example

Ukraine's reported score was **4.681 in 2015** and **4.873 in 2024**. In 2024 it ranked **102 of 140** in this compiled dataset. The chart describes the reported values only; it does not isolate the effect of war, policy, sampling, or other events.

### Limitations and responsible interpretation

- Aggregated country/territory data cannot describe every individual.
- Country coverage and variable definitions can vary between annual reports; matched-country checks reduce but do not remove comparability concerns.
- Country averages are not weighted by population.
- Imputation is necessary for a small number of missing indicators and may affect estimates.
- Correlation and feature importance do **not** establish causation.
- Temporal testing reduces overfitting but does not make the model a forecasting tool for future social policy.

**Source:** [Kaggle dataset](https://www.kaggle.com/datasets/yadiraespinoza/world-happiness-2015-2024), derived from the [World Happiness Report](https://worldhappiness.report/)."""

nbformat.write(nb, NOTEBOOK)
client = NotebookClient(nb, timeout=300, kernel_name='python3', resources={'metadata': {'path': str(ROOT)}})
client.execute()
nbformat.write(nb, NOTEBOOK)
print('Notebook extended and executed:', NOTEBOOK)
