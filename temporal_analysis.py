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

# Compare raw-level profiles using one pooled scale across all years. Within-year
# standardization is deliberately avoided: it can call countries similar despite
# large absolute differences in every factor.
complete = df.dropna(subset=FEATURES + [TARGET]).copy().reset_index(drop=True)
z = StandardScaler().fit_transform(complete[FEATURES])

pairs = []
for i in range(len(complete)):
    row = complete.iloc[i]
    distances = np.linalg.norm(z - z[i], axis=1)
    candidates = np.flatnonzero(complete["Year"].to_numpy() != row["Year"])
    nearest = candidates[np.argsort(distances[candidates])[:80]]
    for j in nearest:
        if i > j or distances[j] > 1.3:
            continue
        other = complete.iloc[j]
        gap = abs(row[TARGET] - other[TARGET])
        if gap < 1.0:
            continue
        high, low = (row, other) if row[TARGET] > other[TARGET] else (other, row)
        # Require genuine trade-offs: the happier country must be worse in at
        # least two factors. Higher corruption counts as worse; others as better.
        worse = []
        better = []
        for feature in FEATURES:
            difference = high[feature] - low[feature]
            if feature == "Perceptions of corruption":
                difference = -difference
            if difference < -0.0001:
                worse.append(feature)
            elif difference > 0.0001:
                better.append(feature)
        if len(worse) < 2:
            continue
        record = {
            "Year 1": int(row["Year"]), "Country 1": row["Country"], "Score 1": row[TARGET],
            "Year 2": int(other["Year"]), "Country 2": other["Country"], "Score 2": other[TARGET],
            "Absolute score gap": gap,
            "Pooled raw-scale six-factor distance": distances[j],
            "Factors worse for happier country": ", ".join(worse),
            "Factors better for happier country": ", ".join(better),
        }
        for feature in FEATURES:
            record[f"{feature} 1"] = row[feature]
            record[f"{feature} 2"] = other[feature]
        pairs.append(record)

contrasts = pd.DataFrame(pairs).sort_values(
    ["Absolute score gap", "Pooled raw-scale six-factor distance"], ascending=[False, True]
)
contrasts.head(50).to_csv(ROOT / "data/processed/cross_year_country_contrasts.csv", index=False)

selected = [
    ("Mexico", 2018, "Botswana", 2019),
    ("Guatemala", 2018, "Zambia", 2024),
]
for country1, year1, country2, year2 in selected:
    mask = ((df["Country"] == country1) & (df["Year"] == year1)) | ((df["Country"] == country2) & (df["Year"] == year2))
    print("\nSelected cross-year trade-off pair:")
    print(df.loc[mask, ["Country", "Year", TARGET] + FEATURES].round(3).to_string(index=False))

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
