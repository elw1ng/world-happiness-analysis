from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import pairwise_distances

root = Path(__file__).resolve().parent
df = pd.read_csv(root / 'data/processed/world_happiness_clean.csv')
features = ['GDP per capita','Social support','Healthy life expectancy','Freedom to make life choices','Generosity','Perceptions of corruption']
target = 'Happiness score'
ukraine = df[df.Country == 'Ukraine'].sort_values('Year').copy()
ukraine[['Year', target] + features].to_csv(root / 'data/processed/ukraine_indicator_trends.csv', index=False)

matches = []
for year in [2017, 2024]:
    yearly = df[df.Year == year].dropna(subset=features).copy().reset_index(drop=True)
    z = StandardScaler().fit_transform(yearly[features])
    distances = pairwise_distances(z)
    i = yearly.index[yearly.Country == 'Ukraine'][0]
    for j in np.argsort(distances[i])[1:6]:
        matches.append({'Year': year, 'Country 1': 'Ukraine', 'Country 2': yearly.loc[j, 'Country'],
                        'Score 1': yearly.loc[i, target], 'Score 2': yearly.loc[j, target],
                        'Absolute score gap': abs(yearly.loc[i, target] - yearly.loc[j, target]),
                        'Standardized six-factor distance': distances[i, j]})
pd.DataFrame(matches).to_csv(root / 'data/processed/ukraine_nearest_countries.csv', index=False)

# Search all years for close country profiles with unusually different outcomes.
# Each country is compared with its five nearest neighbors within the same year.
pair_rows = []
for year, yearly in df.groupby('Year'):
    yearly = yearly.dropna(subset=features).copy().reset_index(drop=True)
    if len(yearly) < 10:
        continue
    z = StandardScaler().fit_transform(yearly[features])
    distances = pairwise_distances(z)
    for i in range(len(yearly)):
        for j in np.argsort(distances[i])[1:6]:
            if i >= j:
                continue
            pair_rows.append({
                'Year': year,
                'Country 1': yearly.loc[i, 'Country'],
                'Country 2': yearly.loc[j, 'Country'],
                'Score 1': yearly.loc[i, target],
                'Score 2': yearly.loc[j, target],
                'Absolute score gap': abs(yearly.loc[i, target] - yearly.loc[j, target]),
                'Standardized six-factor distance': distances[i, j],
            })
all_pairs = pd.DataFrame(pair_rows)
contrasts = all_pairs[all_pairs['Standardized six-factor distance'] <= 1.0].sort_values(
    ['Absolute score gap', 'Standardized six-factor distance'], ascending=[False, True])
contrasts.head(50).to_csv(root / 'data/processed/closest_country_contrasts.csv', index=False)
selected_pairs = [(2018, 'Guatemala', 'India'), (2023, 'Brazil', 'Sri Lanka')]
for year, country1, country2 in selected_pairs:
    columns = ['Country', target] + features
    print(df[(df.Year == year) & df.Country.isin([country1, country2])][columns].round(3).to_string(index=False))

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})
fig, axes = plt.subplots(2, 2, figsize=(13.5, 5.6), dpi=180)
fig.patch.set_facecolor('white')
series = [
    (target, 'Life evaluation (0–10)', '#183153', (3.7, 5.35)),
    ('Freedom to make life choices', 'Freedom to make life choices', '#0F9D8A', (.15, .79)),
    ('Generosity', 'Generosity', '#D29A24', (.15, .77)),
    ('Social support', 'Social support', '#54718C', (.40, .93)),
]
for ax, (column, title, color, ylim) in zip(axes.flat, series):
    ax.plot(ukraine.Year, ukraine[column], color=color, lw=3, marker='o', ms=6)
    ax.axvline(2017, color='#D7DCE0', lw=1.2, ls='--')
    ax.set_title(title, fontsize=14, fontweight='bold', color='#202830')
    ax.set_xlim(2014.7, 2024.3)
    ax.set_ylim(*ylim)
    ax.set_xticks([2015, 2017, 2019, 2021, 2023])
    ax.grid(axis='y', alpha=.22)
    ax.spines[['top','right']].set_visible(False)
    for year in [2015, 2017, 2022, 2024]:
        value = ukraine.loc[ukraine.Year == year, column].iloc[0]
        ax.annotate(f'{value:.2f}' if column != 'Healthy life expectancy' else f'{value:.0f}',
                    (year, value), xytext=(0, 9), textcoords='offset points',
                    ha='center', fontsize=9, color=color, fontweight='bold')
axes[1,1].scatter([2018], [ukraine.loc[ukraine.Year == 2018, 'Social support'].iloc[0]],
                  s=110, facecolors='none', edgecolors='#E76F51', linewidths=2.5, zorder=5)
axes[1,1].annotate('2018 dip: verify source', xy=(2018, .481), xytext=(2018.6, .51),
                   color='#B65335', fontsize=10, fontweight='bold',
                   arrowprops=dict(arrowstyle='-', color='#B65335'))
fig.tight_layout()
fig.savefig(root / 'figures/14_ukraine_factor_trends.png', bbox_inches='tight', facecolor='white')
plt.close(fig)
print(pd.DataFrame(matches).round(3).to_string(index=False))


def save_ukraine_pair(filename, columns):
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.1), dpi=180)
    fig.patch.set_facecolor('white')
    for ax, column in zip(axes, columns):
        title, color, ylim = next((t, c, y) for cname, t, c, y in series if cname == column)
        ax.plot(ukraine.Year, ukraine[column], color=color, lw=3.5, marker='o', ms=8)
        ax.axvline(2017, color='#B9C0C7', lw=1.4, ls='--')
        ax.text(2017, ylim[0] + (ylim[1]-ylim[0])*.04 if column == 'Social support' else ylim[1] - (ylim[1]-ylim[0])*.04,
                '2017', ha='center', va='bottom' if column == 'Social support' else 'top',
                fontsize=11, color='#65717D', fontweight='bold')
        ax.set_title(title, fontsize=17, fontweight='bold', color='#202830', pad=12)
        ax.set_xlim(2014.7, 2024.3)
        ax.set_ylim(*ylim)
        ax.set_xticks([2015, 2017, 2019, 2021, 2023])
        ax.grid(axis='y', alpha=.22)
        ax.spines[['top','right']].set_visible(False)
        for year in [2015, 2017, 2022, 2024]:
            value = ukraine.loc[ukraine.Year == year, column].iloc[0]
            ax.annotate(f'{value:.2f}', (year, value), xytext=(0, 12), textcoords='offset points',
                        ha='center', fontsize=11, color=color, fontweight='bold')
        if column == 'Social support':
            dip = ukraine.loc[ukraine.Year == 2018, column].iloc[0]
            ax.scatter([2018], [dip], s=150, facecolors='none', edgecolors='#E76F51', linewidths=3, zorder=5)
            ax.annotate('2018: verify source', xy=(2018, dip), xytext=(2019.0, .56),
                        color='#B65335', fontsize=11, fontweight='bold',
                        arrowprops=dict(arrowstyle='-', color='#B65335'))
    fig.tight_layout()
    fig.savefig(root / 'figures' / filename, bbox_inches='tight', facecolor='white')
    plt.close(fig)

save_ukraine_pair('15_ukraine_happiness_freedom.png', [target, 'Freedom to make life choices'])
save_ukraine_pair('16_ukraine_generosity_support.png', ['Generosity', 'Social support'])

# Pooled correlations use the harmonized data; negative corruption values now
# consistently mean that more perceived corruption accompanies lower life evaluation.
correlations = df[features + [target]].corr()[target].drop(target).sort_values()
fig, ax = plt.subplots(figsize=(11.7, 5.9), dpi=180)
colors = ['#E76F51' if value < 0 else '#0F9D8A' for value in correlations]
bars = ax.barh(correlations.index, correlations.values, color=colors)
ax.axvline(0, color='#183153', lw=1)
ax.set_xlim(-.6, 1.0)
ax.set_xlabel('Pearson correlation with life evaluation')
ax.set_title('Economic and social factors travel with happiness', fontweight='bold', fontsize=17)
ax.grid(axis='x', alpha=.22)
ax.spines[['top','right','left']].set_visible(False)
for bar, value in zip(bars, correlations):
    ax.text(value + (.025 if value >= 0 else -.025), bar.get_y() + bar.get_height()/2,
            f'{value:.2f}', va='center', ha='left' if value >= 0 else 'right', fontsize=12)
fig.tight_layout()
fig.savefig(root / 'figures/04_correlations.png', bbox_inches='tight', facecolor='white')
plt.close(fig)

remaining = [
    ('GDP per capita', 'GDP per capita', '#183153'),
    ('Healthy life expectancy', 'Healthy life expectancy (years)', '#0F9D8A'),
    ('Perceptions of corruption', 'Perceived corruption (higher = more)', '#D29A24'),
]
fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.1), dpi=180)
fig.patch.set_facecolor('white')
for ax, (column, title, color) in zip(axes, remaining):
    observed = ukraine.dropna(subset=[column])
    ax.plot(observed.Year, observed[column], color=color, lw=3.2, marker='o', ms=7)
    ax.axvline(2017, color='#B9C0C7', lw=1.3, ls='--')
    ax.set_title(title, fontsize=14, fontweight='bold', color='#202830', pad=12)
    ax.set_xlim(2014.7, 2024.3)
    ax.set_xticks([2015, 2017, 2019, 2021, 2023])
    ax.grid(axis='y', alpha=.22)
    ax.spines[['top','right']].set_visible(False)
    if column == 'GDP per capita':
        ax.text(2016, 5.55, '2016\nlog scale\nexcluded', ha='center', va='center',
                fontsize=9, color='#B65335', fontweight='bold')
    if column == 'Perceptions of corruption':
        ax.set_ylim(.90, 1.0)
    for year in [2015, 2017, 2022, 2024]:
        value = ukraine.loc[ukraine.Year == year, column].iloc[0]
        ax.annotate(f'{value:.2f}' if column != 'Healthy life expectancy' else f'{value:.0f}',
                    (year, value), xytext=(0, 10), textcoords='offset points',
                    ha='center', fontsize=10, color=color, fontweight='bold')
fig.tight_layout()
fig.savefig(root / 'figures/17_ukraine_gdp_health_corruption.png', bbox_inches='tight', facecolor='white')
plt.close(fig)
print(ukraine.loc[ukraine.Year.isin([2015, 2017, 2022, 2024]), ['Year'] + [x[0] for x in remaining]].round(3).to_string(index=False))
