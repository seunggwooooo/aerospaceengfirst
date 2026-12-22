"""5장 예제: 여러 모델을 같은 조건(세션별 교차검증)에서 비교하고 PR 곡선을 그린다."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import GroupKFold, cross_val_predict, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import precision_recall_curve, average_precision_score
from sklearn.inspection import permutation_importance
from candidates import make_candidates

OUT = Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
df = make_candidates()
feats = ["peak", "fwhm", "elong", "motion"]          # 세션 지문(bg)은 뺀다 (4장 참고)
X, y, g = df[feats].to_numpy(), df["y"].to_numpy(), df["session"].to_numpy()
gkf = GroupKFold(n_splits=4)

models = {
    "logistic": make_pipeline(StandardScaler(), LogisticRegression()),
    "kNN(k=15)": make_pipeline(StandardScaler(), KNeighborsClassifier(15)),
    "tree(depth=4)": DecisionTreeClassifier(max_depth=4, random_state=0),
    "random forest": RandomForestClassifier(300, min_samples_leaf=3, random_state=0, n_jobs=-1),
    "grad. boosting": HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, random_state=0),
}
rows = []
fig, ax = plt.subplots(figsize=(5.5, 4.5))
for name, m in models.items():
    s = cross_val_score(m, X, y, cv=gkf, groups=g, scoring="average_precision")
    score = cross_val_predict(m, X, y, cv=gkf, groups=g, method="predict_proba")[:, 1]
    p, r, _ = precision_recall_curve(y, score)
    ax.plot(r, p, label=f"{name} (AP {average_precision_score(y, score):.2f})")
    rows.append(dict(model=name, AP_mean=s.mean(), AP_std=s.std(), AP_min=s.min()))
print(pd.DataFrame(rows).round(3).to_string(index=False))
ax.axhline(y.mean(), ls=":", c="gray", label="무작위 추측 = RSO 비율")
ax.set_xlabel("recall"); ax.set_ylabel("precision"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "ex05_pr_curves.png", dpi=110)

# 어떤 특징이 중요한가: 순열 중요도 (특징 하나를 섞었을 때 점수가 얼마나 떨어지나)
tr = g < 9; te = ~tr                                   # 세션 0~8 학습, 9~11 시험
rf = models["random forest"].fit(X[tr], y[tr])
imp = permutation_importance(rf, X[te], y[te], scoring="average_precision", n_repeats=10, random_state=0)
print("순열 중요도 (AP 감소량):", {f: round(float(v), 3) for f, v in zip(feats, imp.importances_mean)})
