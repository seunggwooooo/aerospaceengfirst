"""02장 4절 풀이: GroupKFold 직접 구현, 세션 분할의 편차 해석."""
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from candidates import make_candidates, FEATURES

df = make_candidates()
X, y, g = df[FEATURES].to_numpy(), df["y"].to_numpy(), df["session"].to_numpy()


# 4-1 세션 단위 K-겹: 세션 목록을 섞어 K조각으로 나눈다
def group_kfold(groups, k, seed=0):
    sess = np.random.default_rng(seed).permutation(np.unique(groups))
    for part in np.array_split(sess, k):
        te = np.isin(groups, part)
        yield np.where(~te)[0], np.where(te)[0], part


scores = []
for tr, te, part in group_kfold(g, 4):
    m = make_pipeline(StandardScaler(), LogisticRegression()).fit(X[tr], y[tr])
    s = average_precision_score(y[te], m.predict_proba(X[te])[:, 1]); scores.append(s)
    print(f"4-1 시험 세션 {sorted(part.tolist())}: AP {s:.3f}, RSO 비율 {y[te].mean():.3f}")
print(f"    평균 {np.mean(scores):.3f} ± {np.std(scores):.3f}")

# 4-2 세션 분할 순서(seed)를 바꾸면 평균이 얼마나 흔들리나
means = [np.mean([average_precision_score(y[te], make_pipeline(StandardScaler(), LogisticRegression())
                  .fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]) for tr, te, _ in group_kfold(g, 4, seed)])
         for seed in range(10)]
print(f"4-2 분할 seed 10개: 평균 AP {np.mean(means):.3f}, 최소 {np.min(means):.3f}, 최대 {np.max(means):.3f}")
# 해석: AP는 시험 세트의 RSO 비율에 영향을 받는다(무작위 추측의 AP = 양성 비율).
# 세션 수가 12개뿐이면 '어느 세션이 시험에 들어갔나'만으로 수 %p가 흔들린다.
