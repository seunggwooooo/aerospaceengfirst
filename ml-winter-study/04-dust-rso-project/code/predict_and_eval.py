"""학습한 YOLO로 검증·시험 영상을 예측하고, 직접 만든 지표(metrics.py)로 평가한다.

절차 (02장 3-3과 같다):
  1) 검증(val) 예측으로 문턱값을 정한다 (기본: F1 최대, --min-precision 0.9 이면 정밀도 90% 이상 중 재현율 최대)
  2) 그 문턱을 시험(test)에 그대로 적용한다. 시험 데이터로는 아무것도 고르지 않는다.
  3) 전체 + 세션별 결과를 CSV로 남긴다. AP는 문턱과 무관.

실행 예:
  python predict_and_eval.py --weights runs/stack3_s0/weights/best.pt --data-dir yolo_data/stack3 --out results/stack3_s0
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from ultralytics import YOLO
import metrics


def load_gt(label_path, W, H):
    if not label_path.exists() or label_path.stat().st_size == 0:
        return np.zeros((0, 2))
    a = np.loadtxt(label_path, ndmin=2)
    return np.column_stack([a[:, 1] * W, a[:, 2] * H])


def predict_split(model, data_dir, split, imgsz, device, conf=0.001):
    rows, per_img = [], []
    img_dir = Path(data_dir) / "images" / split
    paths = sorted(img_dir.glob("*.png"))
    for res in model.predict([str(p) for p in paths], imgsz=imgsz, conf=conf, device=device,
                             stream=True, verbose=False, max_det=50):
        p = Path(res.path); H, W = res.orig_shape
        xywh = res.boxes.xywh.cpu().numpy(); score = res.boxes.conf.cpu().numpy()
        gt = load_gt(Path(data_dir) / "labels" / split / (p.stem + ".txt"), W, H)
        session = p.stem.rsplit("_", 1)[0]
        per_img.append((session, metrics.match_image(xywh[:, :2], score, gt)))
        for (x, y, w, h), s in zip(xywh, score):
            rows.append(dict(image=p.stem, session=session, x=x, y=y, w=w, h=h, score=s))
    return per_img, pd.DataFrame(rows)


def summarize(per_img, thr):
    tp, sc, n = metrics.pool([r for _, r in per_img])
    out = dict(n_images=len(per_img), n_gt=n, AP=metrics.average_precision(tp, n))
    out.update(metrics.at_threshold(tp, sc, n, thr))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--data-dir", required=True, help="dust_to_yolo.py 출력의 모드 폴더 (예: yolo_data/stack3)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--device", default=None)
    ap.add_argument("--min-precision", type=float, default=None)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    model = YOLO(a.weights)

    val, val_df = predict_split(model, a.data_dir, "val", a.imgsz, a.device)
    tp, sc, n = metrics.pool([r for _, r in val])
    thr = metrics.pick_threshold(tp, sc, n, a.min_precision)
    test, test_df = predict_split(model, a.data_dir, "test", a.imgsz, a.device)

    summary = {"threshold_from_val": thr, "val": summarize(val, thr), "test": summarize(test, thr)}
    by_sess = []
    for s in sorted({s for s, _ in test}):
        r = summarize([x for x in test if x[0] == s], thr); r["session"] = s; by_sess.append(r)
    pd.DataFrame(by_sess).to_csv(out / "test_by_session.csv", index=False)
    val_df.to_csv(out / "pred_val.csv", index=False); test_df.to_csv(out / "pred_test.csv", index=False)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    t = summary["test"]
    print(f"검증에서 정한 문턱 {thr:.3f}")
    print(f"시험: AP {t['AP']:.3f}  정밀도 {t['precision']:.3f}  재현율 {t['recall']:.3f}  F1 {t['F1']:.3f}"
          f"  (TP {t['TP']}, FP {t['FP']}, FN {t['FN']}, 정답 {t['n_gt']})")
    print(pd.DataFrame(by_sess)[["session", "n_gt", "AP", "precision", "recall"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
