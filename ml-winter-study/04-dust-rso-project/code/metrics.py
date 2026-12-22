"""점 표적 검출 지표: 중심 거리 기반 매칭, 정밀도·재현율, AP.

※ 7주 차 과제: 이 파일을 열기 전에 metrics_mine.py를 직접 써 보고, 같은 입력에서 값이 같은지 비교할 것.

매칭 규칙 (영상 한 장 안에서):
  예측을 점수 내림차순으로 보면서, 아직 안 쓰인 정답 중 중심 거리가 가장 가까운 것이 r px 이내면 TP.
  아니면 FP. 끝까지 매칭되지 않은 정답은 FN.
IoU 대신 중심 거리를 쓰는 이유: 박스가 4~6 px로 작아서 1~2 px만 어긋나도 IoU가 0.5 밑으로 떨어진다.
문헌과 비교할 때는 반드시 '어떤 매칭 기준인지'를 같이 적는다.
"""
import numpy as np


def match_image(pred_xy, pred_score, gt_xy, r=3.0):
    """한 영상. 반환: 예측별 TP 여부(bool 배열, 점수 내림차순), 정렬된 점수, 정답 수."""
    order = np.argsort(-np.asarray(pred_score), kind="stable")
    pred_xy = np.asarray(pred_xy, float).reshape(-1, 2)[order]
    gt_xy = np.asarray(gt_xy, float).reshape(-1, 2)
    used = np.zeros(len(gt_xy), bool)
    tp = np.zeros(len(pred_xy), bool)
    for k, p in enumerate(pred_xy):
        if len(gt_xy) == 0:
            break
        d = np.hypot(*(gt_xy - p).T)
        d[used] = np.inf
        j = int(np.argmin(d))
        if d[j] <= r:
            tp[k] = True; used[j] = True
    return tp, np.asarray(pred_score, float)[order], len(gt_xy)


def pool(results):
    """영상별 (tp, score, n_gt) 목록을 합쳐 전체 점수 내림차순으로 정렬."""
    tp = np.concatenate([t for t, _, _ in results]) if results else np.zeros(0, bool)
    sc = np.concatenate([s for _, s, _ in results]) if results else np.zeros(0)
    n_gt = sum(n for _, _, n in results)
    o = np.argsort(-sc, kind="stable")
    return tp[o], sc[o], n_gt


def pr_curve(tp, n_gt):
    ctp = np.cumsum(tp); cfp = np.cumsum(~tp)
    precision = ctp / np.maximum(ctp + cfp, 1)
    recall = ctp / max(n_gt, 1)
    return precision, recall


def average_precision(tp, n_gt):
    """모든 점 보간 AP (VOC2010 이후 방식): 정밀도를 오른쪽에서부터 단조 감소로 만든 뒤 재현율에 대해 적분."""
    if n_gt == 0:
        return float("nan")
    p, r = pr_curve(tp, n_gt)
    mrec = np.concatenate([[0], r, [r[-1] if len(r) else 0]])
    mpre = np.concatenate([[1], p, [0]])
    mpre = np.maximum.accumulate(mpre[::-1])[::-1]
    idx = np.where(mrec[1:] != mrec[:-1])[0]
    return float(np.sum((mrec[idx + 1] - mrec[idx]) * mpre[idx + 1]))


def at_threshold(tp, score, n_gt, thr):
    keep = score >= thr
    TP = int(tp[keep].sum()); FP = int(keep.sum() - TP); FN = n_gt - TP
    P = TP / max(TP + FP, 1); R = TP / max(n_gt, 1)
    F1 = 2 * P * R / max(P + R, 1e-12)
    return dict(TP=TP, FP=FP, FN=FN, precision=P, recall=R, F1=F1)


def pick_threshold(tp, score, n_gt, min_precision=None):
    """검증 데이터에서 문턱 선택. min_precision이 있으면 그 이상 중 재현율 최대, 없으면 F1 최대."""
    best, best_thr = -1.0, float(score.max()) if len(score) else 1.0
    for thr in np.unique(score):
        m = at_threshold(tp, score, n_gt, thr)
        if min_precision is not None:
            if m["precision"] >= min_precision and m["recall"] > best:
                best, best_thr = m["recall"], thr
        elif m["F1"] > best:
            best, best_thr = m["F1"], thr
    return float(best_thr)


if __name__ == "__main__":
    # 손으로 검산할 수 있는 작은 예: 정답 2개, 예측 3개
    tp, sc, n = match_image([[10, 10], [50, 52], [80, 80]], [0.9, 0.8, 0.3], [[11, 10], [50, 50]], r=3)
    print("TP 여부", tp, "점수", sc, "정답 수", n)          # [True True False]
    print("AP", average_precision(tp, n))                   # 두 정답을 1, 2등에서 찾음 → 1.0
    tp2, _, _ = match_image([[80, 80], [10, 10]], [0.9, 0.8], [[11, 10], [50, 50]], r=3)
    print("1등이 오탐일 때 AP", average_precision(tp2, 2))  # 재현율 0.5에서 정밀도 0.5 → 0.25
