"""예측 결과를 영상 위에 그려 눈으로 확인한다. 숫자만 보고 판단하지 말 것.

실행 예:
  python visualize.py --data-dir yolo_data/stack3 --pred results/stack3_s0/pred_test.csv --thr 0.25 --n 6 --out results/stack3_s0/vis.png
초록 원 = 정답, 빨간 사각형 = 문턱 이상 예측(숫자 = 점수). 스택 영상은 R/G/B = t-2/t-1/t 이므로
별은 정렬이 안 되어 있으면 무지개색 점 3개로, RSO는 더 멀리 떨어진 색 점 3개로 보인다.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True); ap.add_argument("--pred", required=True)
    ap.add_argument("--split", default="test"); ap.add_argument("--thr", type=float, default=0.25)
    ap.add_argument("--n", type=int, default=6); ap.add_argument("--out", default="vis.png")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    d = Path(a.data_dir); pred = pd.read_csv(a.pred)
    imgs = sorted((d / "images" / a.split).glob("*.png"))
    pick = np.random.default_rng(a.seed).choice(len(imgs), size=min(a.n, len(imgs)), replace=False)
    fig, axes = plt.subplots(1, len(pick), figsize=(4 * len(pick), 4.3), squeeze=False)
    for ax, i in zip(axes[0], pick):
        p = imgs[i]; im = np.asarray(Image.open(p)).astype(float)
        lo, hi = np.percentile(im, [1, 99.7]); ax.imshow(np.clip((im - lo) / (hi - lo + 1e-9), 0, 1))
        lab = d / "labels" / a.split / (p.stem + ".txt")
        if lab.stat().st_size:
            g = np.loadtxt(lab, ndmin=2); H, W = im.shape[:2]
            ax.scatter(g[:, 1] * W, g[:, 2] * H, s=160, facecolors="none", edgecolors="lime", linewidths=1.2)
        for r in pred[(pred.image == p.stem) & (pred.score >= a.thr)].itertuples():
            ax.add_patch(plt.Rectangle((r.x - r.w / 2, r.y - r.h / 2), r.w, r.h, fill=False, ec="r", lw=1))
            ax.text(r.x + r.w, r.y, f"{r.score:.2f}", color="r", fontsize=7)
        ax.set_title(p.stem, fontsize=9); ax.axis("off")
    fig.tight_layout(); fig.savefig(a.out, dpi=130); print("저장:", a.out)


if __name__ == "__main__":
    main()
