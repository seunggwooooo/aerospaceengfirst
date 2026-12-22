"""4장 예제: 교차검증. 그리고 '같은 세션이 학습과 시험에 섞이는' 누수(leakage)."""
import numpy as np
from sklearn.model_selection import cross_val_score, StratifiedKFold, GroupKFold, GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from candidates import make_candidates, FEATURES

df = make_candidates()
X, y, groups = df[FEATURES].to_numpy(), df["y"].to_numpy(), df["session"].to_numpy()
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)   # 행 단위 무작위 분할
gkf = GroupKFold(n_splits=4)                                       # 세션 단위 분할


def cv(model, X, cv_obj, use_groups):
    kw = {"groups": groups} if use_groups else {}
    s = cross_val_score(model, X, y, cv=cv_obj, scoring="average_precision", **kw)
    return s.mean(), s.std(), s


# 1) K-겹 교차검증: 데이터를 K조각으로 나눠 돌아가며 시험
logreg = make_pipeline(StandardScaler(), LogisticRegression())
m, sd, s = cv(logreg, X, skf, False)
print(f"로지스틱  무작위 5-fold AP {m:.3f} ± {sd:.3f}  {s.round(3)}")
m, sd, s = cv(logreg, X, gkf, True)
print(f"로지스틱  세션별 4-fold AP {m:.3f} ± {sd:.3f}  {s.round(3)}")

# 2) 랜덤포레스트는 bg(세션 지문)로 '이 세션은 RSO가 많다'를 외울 수 있다
rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=0, n_jobs=-1)
r_rand, r_grp = cv(rf, X, skf, False)[0], cv(rf, X, gkf, True)[0]
print(f"랜덤포레스트 (bg 포함)  무작위 {r_rand:.3f}  세션별 {r_grp:.3f}  차이 {r_rand - r_grp:+.3f}")
X_nobg = df[[f for f in FEATURES if f != "bg"]].to_numpy()
r_rand2, r_grp2 = cv(rf, X_nobg, skf, False)[0], cv(rf, X_nobg, gkf, True)[0]
print(f"랜덤포레스트 (bg 제외)  무작위 {r_rand2:.3f}  세션별 {r_grp2:.3f}  차이 {r_rand2 - r_grp2:+.3f}")
print("→ 무작위 분할 점수는 '이미 본 세션'에서의 성능이다. 새 관측일에서 기대할 성능은 세션 분할 점수다.")

# 3) 하이퍼파라미터는 교차검증으로 고르고, 시험 세트는 마지막에 한 번만
#    (scikit-learn 1.10부터 규제 세기는 alpha. 예전 버전의 C = 1/alpha)
grid = GridSearchCV(make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
                    {"logisticregression__alpha": [0.1, 1, 10, 100]},
                    cv=gkf, scoring="average_precision")
grid.fit(X, y, groups=groups)
print("최적 alpha:", grid.best_params_["logisticregression__alpha"], " CV AP:", round(grid.best_score_, 3))
