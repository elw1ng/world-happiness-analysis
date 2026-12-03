from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score

root = Path(__file__).resolve().parent
df = pd.read_csv(root / 'data/processed/world_happiness_clean.csv')
features = ['GDP per capita','Social support','Healthy life expectancy','Freedom to make life choices','Generosity','Perceptions of corruption']
target = 'Happiness score'
train = df[df.Year <= 2022]
test = df[df.Year >= 2023]
X_train, y_train = train[features], train[target]
X_test, y_test = test[features], test[target]
models = {
    'Random Forest baseline': RandomForestRegressor(n_estimators=500, random_state=42, n_jobs=-1),
    'Random Forest low-score weights': RandomForestRegressor(n_estimators=500, random_state=42, n_jobs=-1),
    'Gradient Boosting': GradientBoostingRegressor(n_estimators=400, learning_rate=.03, max_depth=2, random_state=42),
    'Histogram Gradient Boosting': HistGradientBoostingRegressor(max_iter=300, learning_rate=.05, max_leaf_nodes=15, l2_regularization=1, random_state=42),
}
rows = []
predictions = test[['Country','Year',target]].copy()
for name, model in models.items():
    pipe = Pipeline([('imputer', SimpleImputer(strategy='median')), ('model', model)])
    fit_params = {}
    if name == 'Random Forest low-score weights':
        weights = np.where(y_train < 3, 6.0, np.where(y_train < 4, 3.0, 1.0))
        fit_params['model__sample_weight'] = weights
    pipe.fit(X_train, y_train, **fit_params)
    pred = pipe.predict(X_test)
    predictions[name] = pred
    low = y_test < 4
    rows.append({
        'Model': name,
        'Overall MAE': mean_absolute_error(y_test, pred),
        'R2': r2_score(y_test, pred),
        'Low-score MAE': mean_absolute_error(y_test[low], pred[low]),
        'Low-score bias': np.mean(pred[low] - y_test[low]),
    })
    print(name, rows[-1])
out = pd.DataFrame(rows)
out.to_csv(root / 'data/processed/alternative_model_metrics.csv', index=False)
predictions.to_csv(root / 'data/processed/alternative_model_predictions.csv', index=False)
print('\n', out.round(3).to_string(index=False))
