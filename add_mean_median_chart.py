from pathlib import Path
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parent
path = root / 'world_happiness_analysis.ipynb'
nb = nbformat.read(path, as_version=4)
cell = next(c for c in nb.cells if c.cell_type == 'code' and c.source.startswith("distribution_by_year ="))
chart = """fig, ax = plt.subplots(figsize=(11, 5.8))
ax.plot(trend.Year, trend['mean'], marker='o', linewidth=3, color='#0F9D8A')
ax.plot(trend.Year, trend['median'], marker='o', linewidth=3, color='#F2B134')
ax.annotate('Mean  5.53', (2024, trend.loc[trend.Year == 2024, 'mean'].iloc[0]),
            xytext=(-5, -25), textcoords='offset points', ha='right', color='#0F9D8A', fontweight='bold')
ax.annotate('Median  5.80', (2024, trend.loc[trend.Year == 2024, 'median'].iloc[0]),
            xytext=(-5, 12), textcoords='offset points', ha='right', color='#9A6A00', fontweight='bold')
ax.set(title='The middle country improved faster than the average',
       xlabel='Report year', ylabel='Happiness score', xticks=trend.Year, ylim=(5.1, 5.95))
sns.despine()
plt.tight_layout()
plt.savefig('figures/09_mean_median_story.png', dpi=180, bbox_inches='tight')
plt.show()

"""
cell.source = chart + cell.source
nbformat.write(nb, path)
client = NotebookClient(nb, timeout=300, kernel_name='python3', resources={'metadata': {'path': str(root)}})
client.execute()
nbformat.write(nb, path)
print('Mean-median chart added')
