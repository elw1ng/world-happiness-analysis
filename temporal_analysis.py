"""Explore cross-year country contrasts and temporal stability of model error."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
FEATURES = [
    "GDP per capita", "Social support", "Healthy life expectancy",
    "Freedom to make life choices", "Generosity", "Perceptions of corruption",
]
TARGET = "Happiness score"

df = pd.read_csv(ROOT / "data/processed/world_happiness_clean.csv")

# Compare profiles after standardizing each factor separately within its report year.
# This removes year-level scale differences, but not changes in survey methodology.
complete = df.dropna(subset=FEATURES + [TARGET]).copy().reset_index(drop=True)
z = np.zeros((len(complete), len(FEATURES)))
for _, positions in complete.groupby("Year").indices.items():
    z[positions] = StandardScaler().fit_transform(complete.iloc[positions][FEATURES])

pairs = []
for i in range(len(complete)):
    row = complete.iloc[i]
    other_years = complete["Year"].to_numpy() != row["Year"]
    distances = np.linalg.norm(z - z[i], axis=1)
    candidates = np.flatnonzero(other_years)
    nearest = candidates[np.argsort(distances[candidates])[:10]]
    for j in nearest:
        if i > j:
            continue
        other = complete.iloc[j]
        record = {
            "Year 1": int(row["Year"]),
            "Country 1": row["Country"],
            "Score 1": row[TARGET],
            "Year 2": int(other["Year"]),
            "Country 2": other["Country"],
            "Score 2": other[TARGET],
            "Absolute score gap": abs(row[TARGET] - other[TARGET]),
            "Standardized six-factor distance": distances[j],
        }
        for feature in FEATURES:
            record[f"{feature} 1"] = row[feature]
            record[f"{feature} 2"] = other[feature]
        pairs.append(record)

contrasts = pd.DataFrame(pairs)
contrasts = contrasts[contrasts["Standardized six-factor distance"] <= 0.8]
contrasts = contrasts.sort_values(
    ["Absolute score gap", "Standardized six-factor distance"],
    ascending=[False, True],
)
contrasts.head(50).to_csv(ROOT / "data/processed/cross_year_country_contrasts.csv", index=False)

selected = [
    ("Sri Lanka", 2015, "Kosovo", 2024),
    ("India", 2018, "Guatemala", 2022),
]
for country1, year1, country2, year2 in selected:
    rows = df[(df["Country"].isin([country1, country2])) & (df["Year"].isin([year1, year2]))]
    rows = rows[rows.apply(lambda r: (r["Country"], r["Year"]) in [(country1, year1), (country2, year2)], axis=1)]
    print("\nSelected cross-year pair:")
    print(rows[["Country", "Year", TARGET] + FEATURES].round(3).to_string(index=False))

# Walk-forward test: each model is trained only on strictly earlier years.
rolling = []
for test_year in range(2018, 2025):
    train = df[df["Year"] < test_year]
    test = df[df["Year"] == test_year]
    model = make_pipeline(
        SimpleImputer(strategy="median"),
        RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1),
    )
    model.fit(train[FEATURES], train[TARGET])
    predictions = model.predict(test[FEATURES])
    rolling.append({
        "Test year": test_year,
        "Training observations": len(train),
        "Test observations": len(test),
        "Random Forest MAE": mean_absolute_error(test[TARGET], predictions),
        "Training-mean baseline MAE": mean_absolute_error(
            test[TARGET], np.full(len(test), train[TARGET].mean())
        ),
    })
rolling = pd.DataFrame(rolling)
rolling.to_csv(ROOT / "data/processed/temporal_model_errors.csv", index=False)
print("\nWalk-forward temporal evaluation:")
print(rolling.round(3).to_string(index=False))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
fig, ax = plt.subplots(figsize=(12, 5.8), dpi=180)
fig.patch.set_facecolor("white")
ax.plot(rolling["Test year"], rolling["Random Forest MAE"], color="#0F9D8A", lw=3.5,
        marker="o", ms=9, label="Random Forest: train on earlier years")
ax.plot(rolling["Test year"], rolling["Training-mean baseline MAE"], color="#89949E", lw=2.3,
        marker="o", ms=6, ls="--", label="Training-mean baseline")
for x, y in zip(rolling["Test year"], rolling["Random Forest MAE"]):
    ax.annotate(f"{y:.3f}", (x, y), xytext=(0, 12), textcoords="offset points",
                ha="center", color="#087568", fontweight="bold")
ax.set_title("Model error does not rise steadily over time", fontsize=20, fontweight="bold", loc="left", pad=16)
ax.set_xlabel("Held-out report year (training uses only earlier years)")
ax.set_ylabel("Mean absolute error, points on 0–10 scale")
ax.set_xticks(rolling["Test year"])
ax.set_ylim(0.25, 1.06)
ax.grid(axis="y", alpha=.22)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="upper right")
ax.text(0.0, -0.22, "Training data grow each year; this test cannot separate added data from temporal change.",
        transform=ax.transAxes, fontsize=11, color="#65717D")
fig.tight_layout()
fig.savefig(ROOT / "figures/18_temporal_model_errors.png", bbox_inches="tight", facecolor="white")
plt.close(fig)
