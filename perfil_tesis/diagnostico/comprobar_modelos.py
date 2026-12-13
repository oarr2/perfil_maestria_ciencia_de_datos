"""Prueba de API con números convencionales. No abre los CSV."""

import lightgbm as lgb
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from ejemplos import ndcg

# Una hoja sin particiones y puntuaciones iniciales estrictamente ordenadas
# permiten verificar independientemente la métrica nativa de la biblioteca.
assert lgb.__version__ == "4.7.0"
y = np.array([0, 3, 0, 5, 4, 2])
x = pd.DataFrame({"x": np.zeros(len(y))})
ranker = lgb.LGBMRanker(
    objective="lambdarank",
    metric="ndcg",
    label_gain=list(range(6)),
    lambdarank_truncation_level=3,
    lambdarank_norm=False,
    sigmoid=1.0,
    n_estimators=1,
    verbosity=-1,
    n_jobs=1,
)
ranker.fit(
    x,
    y,
    group=[6],
    eval_X=x.copy(),
    eval_y=y,
    eval_group=[[6]],
    eval_at=[3],
    eval_init_score=[np.arange(6, 0, -1, dtype=float)],
)
value = ranker.evals_result_["valid_0"]["ndcg@3"][0]
assert np.isclose(value, ndcg(dict(enumerate(y)), range(6)))
params = ranker.booster_.params
assert list(params["eval_at"]) == [3] and params["label_gain"] == list(range(6))
assert params["lambdarank_truncation_level"] == 3 and not params["lambdarank_norm"]
targets = np.array([[0, 0], [0, 1], [1, 0], [1, 1], [2, 0], [2, 1]])
forest = RandomForestClassifier(n_estimators=2, random_state=1, bootstrap=False).fit(x, targets)
a, b = forest.predict_proba(x)
assert a.shape == (6, 3) and b.shape == (6, 2)
assert np.allclose(2 * a.dot([0, 1, 2]) + b[:, 1], np.mean(targets.dot([2, 1])))
print(
    "LightGBM",
    lgb.__version__,
    "y scikit-learn",
    sklearn.__version__,
    "verificados con datos de prueba.",
)
