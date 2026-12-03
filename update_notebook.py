from pathlib import Path
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parent
path = root / 'world_happiness_analysis.ipynb'
nb = nbformat.read(path, as_version=4)
marker = '## Deeper analysis: levels versus changes'
if any(marker in cell.get('source', '') for cell in nb.cells):
    raise SystemExit('Deeper-analysis section already exists; not appending a duplicate')

intro = nbformat.v4.new_markdown_cell('''## Deeper analysis: levels versus changes

A pooled correlation compares countries and years together. It does not tell us whether a change inside one country moves with a change in its life evaluation. The next analysis therefore compares:

- **Levels:** all country-year observations pooled together.
- **Changes:** matched changes from 2015 to 2024 within the same country.
- **Annual stability:** a separate correlation for every report year.

These remain associations, not causal effects.''')
code = nbformat.v4.new_code_cell('''from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

root = Path.cwd()
clean = pd.read_csv(root / 'data/processed/world_happiness_clean.csv')
features = ['GDP per capita', 'Social support', 'Healthy life expectancy',
            'Freedom to make life choices', 'Generosity', 'Perceptions of corruption']
target = 'Happiness score'

pooled = clean[features + [target]].corr()[target].drop(target)
within_df = clean[features + [target]] - clean.groupby('Country')[features + [target]].transform('mean')
within = within_df.corr()[target].drop(target)
wide = clean[clean['Year'].isin([2015, 2024])].pivot(
    index='Country', columns='Year', values=features + [target])
change = pd.DataFrame({c: wide[(c, 2024)] - wide[(c, 2015)]
                       for c in features + [target]}).dropna(subset=[target])
change_corr = change.corr()[target].drop(target)
annual = pd.DataFrame({year: df[features + [target]].corr()[target].drop(target)
                       for year, df in clean.groupby('Year')}).T

comparison = pd.DataFrame({
    'pooled_levels_r': pooled,
    'within_country_demeaned_r': within,
    'matched_2015_2024_change_r': change_corr,
})
comparison.to_csv(root / 'data/processed/between_within_correlations.csv')
annual.to_csv(root / 'data/processed/annual_factor_correlations.csv')
display(comparison.round(3))
print('Matched sample sizes:')
display(change.count().rename('n').to_frame())
print(f"Annual social-support correlation: {annual['Social support'].min():.3f} to {annual['Social support'].max():.3f}")
print(f"Annual corruption-perception correlation: {annual['Perceptions of corruption'].min():.3f} to {annual['Perceptions of corruption'].max():.3f}")

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), dpi=180,
                         gridspec_kw={'width_ratios': [1.35, 1]})
fig.patch.set_facecolor('white')
labels = ['Social support', 'Freedom to make life choices', 'GDP per capita',
          'Healthy life expectancy', 'Generosity']
short = ['Social support', 'Freedom', 'GDP per capita', 'Healthy life expectancy', 'Generosity']
y = np.arange(len(labels))[::-1]
ax = axes[0]
for yi, label in zip(y, labels):
    a, b = pooled[label], change_corr[label]
    ax.plot([a, b], [yi, yi], color='#D9D5CB', lw=3, zorder=1)
    ax.scatter(a, yi, s=90, color='#183153', zorder=2)
    ax.scatter(b, yi, s=90, color='#0F9D8A', zorder=2)
    ax.text(max(a, b) + .035, yi, f'{a:.2f} → {b:.2f}', va='center', fontsize=10, color='#39434E')
ax.set_yticks(y, short)
ax.set_xlim(-.2, .9)
ax.axvline(0, color='#65717D', lw=.8)
ax.set_title('Levels between countries vs changes within countries', fontweight='bold', fontsize=13)
ax.set_xlabel('Pearson correlation with life evaluation')
ax.scatter([], [], color='#183153', label='All country-years: levels')
ax.scatter([], [], color='#0F9D8A', label='Matched 2015–2024: changes')
ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(.5, -.15), ncol=2, fontsize=9)
ax.grid(axis='x', alpha=.2)
ax.spines[['top', 'right', 'left']].set_visible(False)

ax = axes[1]
ax.plot(annual.index, annual['Social support'], color='#0F9D8A', lw=3, marker='o')
ax.fill_between(annual.index, annual['Social support'], .68, color='#0F9D8A', alpha=.12)
ax.set_ylim(.65, .86)
ax.set_xticks(annual.index)
ax.tick_params(axis='x', rotation=45)
ax.set_title('Social support is consistently strong', fontweight='bold', fontsize=13)
ax.set_ylabel('Annual correlation with life evaluation')
ax.text(2016.0, .835,
        f"r = {annual['Social support'].min():.2f}–{annual['Social support'].max():.2f}\\nin every report year",
        color='#0F9D8A', fontweight='bold', fontsize=12)
ax.grid(alpha=.22)
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()
fig.savefig(root / 'figures/13_deeper_findings.png', bbox_inches='tight')
plt.show()
''')
interpretation = nbformat.v4.new_markdown_cell('''### Interpretation

Social support has the most stable annual association with life evaluation: **r = 0.733–0.820** in every report year. For matched within-country changes, social support (**r = 0.390**) and freedom (**r = 0.317**) are stronger than GDP per capita (**r = 0.190**). This does not show that income is unimportant; it shows that between-country level comparisons and within-country changes answer different questions.

Healthy life expectancy has a strong pooled-level correlation but almost zero matched-change correlation. This may reflect lags, simultaneous shocks, or confounding; it is not evidence of harm. The annual correlation for perceptions of corruption changes sign, ranging from **−0.470 to +0.457**. That is a warning to check definitions and coding in the primary reports before interpreting this indicator across years. None of these correlations establishes causation.''')
nb.cells.extend([intro, code, interpretation])
nbformat.write(nb, path)
client = NotebookClient(nb, timeout=600, kernel_name='python3', resources={'metadata': {'path': str(root)}})
client.execute()
nbformat.write(nb, path)
errors = [o for c in nb.cells if c.cell_type == 'code' for o in c.get('outputs', []) if o.get('output_type') == 'error']
print(f'Executed {sum(c.cell_type == "code" for c in nb.cells)} code cells; errors: {len(errors)}')
