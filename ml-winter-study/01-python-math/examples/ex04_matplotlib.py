"""4장 예제: Matplotlib로 영상, 산점도, 선 그래프 그리기. 결과는 out/ 폴더에 저장."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")  # 창을 띄우지 않고 파일로 저장 (주피터에서는 지워도 됨)
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 한글 폰트: 윈도우는 맑은 고딕, 없으면 기본 폰트 (한글이 네모로 보일 수 있음)
_names = {f.name for f in font_manager.fontManager.ttflist}
for _f in ["Malgun Gothic", "AppleGothic", "NanumGothic"]:
    if _f in _names:
        plt.rcParams["font.family"] = _f
        break
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(0)

img = rng.normal(20, 3, (256, 256))
ys, xs = rng.integers(0, 256, (2, 40))
img[ys, xs] += rng.uniform(50, 250, 40)

# Figure 하나에 Axes 3개: fig, axes = plt.subplots(...)
fig, axes = plt.subplots(1, 3, figsize=(13, 4))

# 1) 영상: imshow + 컬러바. 별 영상은 밝기 범위가 넓어서 퍼센타일로 자른다
lo, hi = np.percentile(img, [1, 99.5])
im = axes[0].imshow(img, cmap="gray", vmin=lo, vmax=hi, origin="upper")
axes[0].scatter(xs, ys, s=40, facecolors="none", edgecolors="r", linewidths=0.8)
axes[0].set_title("가짜 별 영상 + 별 위치")
fig.colorbar(im, ax=axes[0], fraction=0.046)

# 2) 히스토그램: 픽셀 밝기 분포 (로그 y축)
axes[1].hist(img.ravel(), bins=100)
axes[1].set_yscale("log")
axes[1].set_xlabel("밝기 [DN]"); axes[1].set_ylabel("픽셀 수 (log)")
axes[1].set_title("밝기 히스토그램")

# 3) 선 그래프: 학습 곡선 흉내
epochs = np.arange(1, 31)
train = 1.0 * np.exp(-epochs / 8) + 0.05
val = 1.0 * np.exp(-epochs / 8) + 0.08 + 0.004 * np.maximum(0, epochs - 15) ** 1.3
axes[2].plot(epochs, train, label="train loss")
axes[2].plot(epochs, val, label="val loss")
axes[2].axvline(epochs[val.argmin()], ls="--", c="gray", label="val 최저")
axes[2].set_xlabel("epoch"); axes[2].legend(); axes[2].set_title("과적합이 보이는 학습 곡선")

fig.tight_layout()
fig.savefig(OUT / "ex04_plots.png", dpi=120)
print("저장:", OUT / "ex04_plots.png")
