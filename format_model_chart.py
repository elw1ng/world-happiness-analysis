from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
pred = pd.read_csv(root / 'data/processed/test_predictions.csv')
actual = pred['Happiness score']
models = [
    ('Linear prediction', 'Linear regression', '#183153', 0.431, 0.719),
    ('Random forest prediction', 'Random forest', '#16A394', 0.389, 0.770),
]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12})
fig, axes = plt.subplots(1, 2, figsize=(15, 5.5), dpi=180, sharex=True, sharey=True)
fig.patch.set_facecolor('white')
for ax, (column, title, color, mae, r2) in zip(axes, models):
    ax.scatter(actual, pred[column], s=32, alpha=.64, color=color, edgecolors='none')
    ax.plot([1.4, 8.1], [1.4, 8.1], '--', color='#E76F51', lw=2.2)
    ax.set_xlim(1.2, 8.3)
    ax.set_ylim(1.2, 8.3)
    ax.set_aspect('auto')
    ax.set_title(title, fontsize=18, fontweight='bold', color='#202830', pad=10)
    ax.set_xlabel('Actual score', fontsize=13)
    ax.text(.04, .95, f'MAE = {mae:.3f}\nR² = {r2:.3f}', transform=ax.transAxes,
            va='top', fontsize=13, color='#39434E',
            bbox=dict(boxstyle='round,pad=.4', fc='white', ec='#D7DCE0', alpha=.95))
    ax.grid(alpha=.28)
    ax.spines[['top', 'right']].set_visible(False)
axes[0].set_ylabel('Predicted score', fontsize=13)
fig.suptitle('Actual results versus predictions on unseen 2023–2024 reports',
             fontsize=20, fontweight='bold', color='#202830', y=.99)
fig.tight_layout(rect=[0, 0, 1, .94])
fig.savefig(root / 'figures/06_model_predictions.png', bbox_inches='tight', facecolor='white')
plt.close(fig)
