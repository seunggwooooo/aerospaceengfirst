"""02장 3절 풀이: 지표를 직접 구현해 sklearn과 비교, 검증 세트에서 문턱 고르기."""
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, average_precision_score, precision_score, recall_score
from candidates import make_candidates, FEATURES

df = make_candidates()
X, y, g = df[FEATURES].to_numpy(), df["y"].to_numpy(), df["session"].to_numpy()
tr, va, te = g < 7, (g >= 7) & (g < 9), g >= 9        # 세션으로 학습/검증/시험 분할
clf = make_pipeline(StandardScaler(), LogisticRegression()).fit(X[tr], y[tr])
s_va, s_te = clf.predict_proba(X[va])[:, 1], clf.predict_proba(X[te])[:, 1]


# 3-1 혼동행렬 직접
def confusion(y_true, y_pred):
    tp = int(np.sum((y_true == 1) & (y_pred == 1))); fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0))); tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    return tp, fp, fn, tn


p = (s_te >= 0.5).astype(int)
print("3-1 직접", confusion(y[te], p), " sklearn(tn,fp,fn,tp)", tuple(int(v) for v in confusion_matrix(y[te], p).ravel()))


# 3-2 AP 직접: 점수 내림차순으로 하나씩 받아들이며 정밀도를 재현율 증가분으로 가중합
def ap(y_true, score):
    order = np.argsort(-score, kind="stable"); yt = y_true[order]
    tp = np.cumsum(yt); fp = np.cumsum(1 - yt)
    precision = tp / (tp + fp); recall = tp / yt.sum()
    d_recall = np.diff(np.concatenate([[0], recall]))
    return float(np.sum(precision * d_recall))


print(f"3-2 AP 직접 {ap(y[te], s_te):.4f}  sklearn {average_precision_score(y[te], s_te):.4f}")
# (점수에 동점이 없으면 같다. 동점 처리나 '보간 정밀도'를 쓰는 VOC/COCO 방식은 값이 조금 다르다)


# 3-3 검증 세트에서 '정밀도 ≥ 0.9 중 재현율 최대' 문턱을 정하고 시험에 그대로 적용
def pick_threshold(y_true, score, min_prec=0.9):
    best_t, best_r = None, -1
    for t in np.unique(score):
        pr = (score >= t)
        if pr.sum() == 0:
            continue
        prec = (y_true[pr] == 1).mean(); rec = (pr & (y_true == 1)).sum() / y_true.sum()
        if prec >= min_prec and rec > best_r:
            best_t, best_r = t, rec
    return best_t, best_r


t, r_va = pick_threshold(y[va], s_va)
p_te = (s_te >= t).astype(int)
print(f"3-3 검증에서 고른 문턱 {t:.3f} (검증 재현율 {r_va:.3f})")
print(f"    시험: 정밀도 {precision_score(y[te], p_te):.3f}, 재현율 {recall_score(y[te], p_te):.3f}")
t_cheat, r_cheat = pick_threshold(y[te], s_te)
print(f"    (반칙) 시험에서 직접 고른 문턱 {t_cheat:.3f}, 시험 재현율 {r_cheat:.3f} → 보고하면 안 되는 숫자")
# 해석: 검증 세션(7, 8)은 RSO가 3~5%로 드물어서 정밀도 0.9를 맞추려면 문턱이 아주 높아진다.
# 검증 세트가 작거나 시험과 성격이 다르면 문턱이 잘 옮겨 가지 않는다. 검증 세션 선택도 실험 설계다.
