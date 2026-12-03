from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
clean = pd.read_csv(root / 'data/processed/world_happiness_clean.csv')
features = ['GDP per capita','Social support','Healthy life expectancy','Freedom to make life choices','Generosity','Perceptions of corruption']
target = 'Happiness score'
pooled = clean[features + [target]].corr()[target].drop(target)
within_df = clean[features + [target]] - clean.groupby('Country')[features + [target]].transform('mean')
within = within_df.corr()[target].drop(target)
wide = clean[clean['Year'].isin([2015, 2024])].pivot(index='Country', columns='Year', values=features + [target])
change = pd.DataFrame({c: wide[(c, 2024)] - wide[(c, 2015)] for c in features + [target]}).dropna(subset=[target])
change_corr = change.corr()[target].drop(target)
annual = pd.DataFrame({year: df[features + [target]].corr()[target].drop(target) for year, df in clean.groupby('Year')}).T
out = pd.DataFrame({'pooled_between_country_r': pooled, 'within_country_demeaned_r': within, 'matched_2015_2024_change_r': change_corr})
out.to_csv(root / 'data/processed/between_within_correlations.csv')
annual.to_csv(root / 'data/processed/annual_factor_correlations.csv')

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), dpi=180, gridspec_kw={'width_ratios':[1.35, 1]})
fig.patch.set_facecolor('white')
labels = ['Social support','Freedom to make life choices','GDP per capita','Healthy life expectancy','Generosity']
short = ['Social support','Freedom','GDP per capita','Healthy life expectancy','Generosity']
y = np.arange(len(labels))[::-1]
ax = axes[0]
for yi, label in zip(y, labels):
    a, b = pooled[label], change_corr[label]
    ax.plot([a,b],[yi,yi], color='#D9D5CB', lw=3, zorder=1)
    ax.scatter(a, yi, s=90, color='#183153', zorder=2)
    ax.scatter(b, yi, s=90, color='#0F9D8A', zorder=2)
    ax.text(max(a,b)+.035, yi, f'{a:.2f} → {b:.2f}', va='center', fontsize=10, color='#39434E')
ax.set_yticks(y, short)
ax.set_xlim(-.2,.9)
ax.axvline(0,color='#65717D',lw=.8)
ax.set_title('Levels between countries vs changes within countries', fontweight='bold', fontsize=13)
ax.set_xlabel('Pearson correlation with life evaluation')
ax.scatter([],[],color='#183153',label='All country-years: levels')
ax.scatter([],[],color='#0F9D8A',label='Matched 2015–2024: changes')
ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(.5, -.15), ncol=2, fontsize=9)
ax.grid(axis='x',alpha=.2)
ax.spines[['top','right','left']].set_visible(False)

ax = axes[1]
ax.plot(annual.index, annual['Social support'], color='#0F9D8A', lw=3, marker='o')
ax.fill_between(annual.index, annual['Social support'], .68, color='#0F9D8A', alpha=.12)
ax.set_ylim(.65,.86)
ax.set_xticks(annual.index)
ax.tick_params(axis='x', rotation=45)
ax.set_title('Social support is consistently strong', fontweight='bold', fontsize=13)
ax.set_ylabel('Annual correlation with life evaluation')
ax.text(2016.0,.835,f"r = {annual['Social support'].min():.2f}–{annual['Social support'].max():.2f}\nin every report year",color='#0F9D8A',fontweight='bold',fontsize=12)
ax.grid(alpha=.22)
ax.spines[['top','right']].set_visible(False)
fig.tight_layout()
fig.savefig(root / 'figures/13_deeper_findings.png', bbox_inches='tight')
plt.close(fig)
print(out.round(3).to_string())
print('\nAnnual social support range:', annual['Social support'].min(), annual['Social support'].max())
print('Corruption annual range:', annual['Perceptions of corruption'].min(), annual['Perceptions of corruption'].max())
print('Matched change sample sizes:\n', change.count().to_string())
print('\nModel error reduction:', (0.431-0.389)/0.431)
