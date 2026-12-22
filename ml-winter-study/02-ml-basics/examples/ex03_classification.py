"""3장 예제: 분류. 로지스틱 회귀로 '후보가 RSO인가'를 맞히고 정밀도·재현율·AP로 평가."""
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, precision_score, recall_score,
                             f1_score, average_precision_score, precision_recall_curve)
from candidates import make_candidates, FEATURES

df = make_candidates()
features = FEATURES
X, y = df[features].to_numpy(), df["y"].to_numpy()
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
print(f"RSO 비율: 학습 {y_tr.mean():.3f}, 시험 {y_te.mean():.3f}")

# 아무것도 안 배운 기준선: 전부 '별'이라고 답하기
print(f"전부 0이라고 답한 정확도: {accuracy_score(y_te, np.zeros_like(y_te)):.3f}  ← 정확도가 쓸모없는 이유")

clf = make_pipeline(StandardScaler(), LogisticRegression()).fit(X_tr, y_tr)
score = clf.predict_proba(X_te)[:, 1]          # RSO일 '점수'(확률)
pred = (score >= 0.5).astype(int)              # 문턱값 0.5로 자른 예측

tn, fp, fn, tp = confusion_matrix(y_te, pred).ravel()
print(f"혼동행렬: TP={tp} FP={fp} FN={fn} TN={tn}")
print(f"정밀도 {precision_score(y_te, pred):.3f} = TP/(TP+FP)")
print(f"재현율 {recall_score(y_te, pred):.3f} = TP/(TP+FN)")
print(f"F1     {f1_score(y_te, pred):.3f}")
print(f"AP     {average_precision_score(y_te, score):.3f}  (문턱값과 무관한 PR 곡선 아래 면적)")

# 문턱값을 바꾸면 정밀도와 재현율이 맞바뀐다
prec, rec, thr = precision_recall_curve(y_te, score)
for t in [0.2, 0.5, 0.8]:
    i = np.searchsorted(thr, t)
    print(f"문턱 {t}: 정밀도 {prec[i]:.3f}, 재현율 {rec[i]:.3f}")

coef = clf[-1].coef_[0]
print("표준화된 특징의 계수:", {f: round(float(c), 2) for f, c in zip(features, coef)})
