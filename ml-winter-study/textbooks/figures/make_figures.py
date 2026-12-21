"""교과서 그림 생성. 실행: python make_figures.py [--font 폰트.ttf]"""
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, FancyArrowPatch

OUT = Path(__file__).parent
ap = argparse.ArgumentParser(); ap.add_argument("--font"); a = ap.parse_args()
if a.font:
    font_manager.fontManager.addfont(a.font)
    plt.rcParams["font.family"] = [font_manager.FontProperties(fname=a.font).get_name(), "DejaVu Sans"]
else:
    names = {f.name for f in font_manager.fontManager.ttflist}
    for f in ["Malgun Gothic", "Noto Sans KR", "NanumGothic", "AppleGothic"]:
        if f in names:
            plt.rcParams["font.family"] = [f, "DejaVu Sans"]; break
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
rng = np.random.default_rng(0)
BLUE, ORANGE, GREEN, RED, GRAY = "#1f4e8c", "#d9822b", "#3a8f3a", "#c0392b", "#7f8c8d"


def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name, dpi=170); plt.close(fig); print(name)


def box(ax, x, y, w, h, text, fc="#eaf0f8", ec=BLUE, fs=8):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(ax, p, q, text=None):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, color=GRAY, lw=1))
    if text:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + .12, text, ha="center", fontsize=7, color=GRAY)


# ---------------- 교과서 1 ----------------
fig, ax = plt.subplots(figsize=(6.2, 2.6)); ax.axis("off"); ax.set_xlim(0, 12.4); ax.set_ylim(0, 5)
ax.text(0, 4.6, "메모리 (연속된 8바이트 칸 12개, float64)", fontsize=8.5, color=GRAY)
for i in range(12):
    box(ax, i * 1.0, 3.4, .95, .8, str(i), fc="#f7f8fa", ec=GRAY)
ax.text(0, 2.55, "a = np.arange(12).reshape(3, 4)\nshape (3,4), strides (32, 8)", fontsize=7)
for r in range(3):
    for c in range(4):
        box(ax, c * .8, 1.6 - r * .55, .75, .5, str(r * 4 + c), fs=7)
ax.text(4.2, 2.55, "b = a[:, 1:3]\n뷰: 같은 메모리, strides (32, 8)", fontsize=7)
for r in range(3):
    for c in range(4):
        sel = c in (1, 2)
        box(ax, 4.2 + c * .8, 1.6 - r * .55, .75, .5, str(r * 4 + c), fc="#ffe7c7" if sel else "#f7f8fa", ec=ORANGE if sel else GRAY, fs=7)
ax.text(8.4, 2.55, "c = a.T\n전치도 뷰, strides (8, 32)", fontsize=7)
for r in range(4):
    for c in range(3):
        box(ax, 8.4 + c * .8, 1.75 - r * .5, .75, .45, str(c * 4 + r), fs=7)
save(fig, "c_ndarray_view.png")

fig, axs = plt.subplots(1, 3, figsize=(6.2, 2.3))
A = np.arange(3).reshape(3, 1) * 10; B = np.arange(4).reshape(1, 4)
for ax, M, t in [(axs[0], np.repeat(A, 4, 1), "A: (3,1) → (3,4)로 늘어남"), (axs[1], np.repeat(B, 3, 0), "B: (1,4) → (3,4)로 늘어남"), (axs[2], A + B, "A + B: (3,4)")]:
    ax.imshow(np.zeros_like(M), cmap="Greys", vmin=0, vmax=1); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(t, fontsize=8)
    for (i, j), v in np.ndenumerate(M):
        orig = (ax is axs[0] and j == 0) or (ax is axs[1] and i == 0) or ax is axs[2]
        ax.text(j, i, str(v), ha="center", va="center", fontsize=9, color="black" if orig else "#aaaaaa")
    for k in range(5):
        ax.axvline(k - .5, c=GRAY, lw=.5)
    for k in range(4):
        ax.axhline(k - .5, c=GRAY, lw=.5)
save(fig, "c_broadcast.png")

fig = plt.figure(figsize=(6.0, 3.0)); fig.patch.set_facecolor("#f7f8fa")
ax1 = fig.add_axes([.08, .18, .38, .65]); ax2 = fig.add_axes([.58, .18, .38, .65])
x = np.linspace(0, 10, 100); ax1.plot(x, np.sin(x), label="sin"); ax1.legend(); ax1.set_xlabel("x 축 이름 (단위)"); ax1.set_ylabel("y 축 이름"); ax1.set_title("Axes 0: ax.set_title")
ax2.imshow(rng.normal(size=(20, 20)), cmap="gray"); ax2.set_title("Axes 1: ax.imshow")
fig.text(.5, .95, "Figure (fig): 그림 전체. 안에 Axes(ax)가 여러 개", ha="center", fontsize=9, color=BLUE)
save(fig, "c_figure_axes.png")

fig, ax = plt.subplots(figsize=(6.2, 2.4)); ax.axis("off"); ax.set_xlim(0, 12); ax.set_ylim(0, 4)
box(ax, .2, 2.6, 1.4, .8, "x (입력)"); box(ax, .2, .6, 1.4, .8, "w (학습)", fc="#ffe7c7", ec=ORANGE)
box(ax, 2.6, 1.6, 1.4, .8, "z = w·x"); box(ax, 5.0, 1.6, 1.4, .8, "ŷ = z + b"); box(ax, 2.6, .1, 1.4, .8, "b (학습)", fc="#ffe7c7", ec=ORANGE)
box(ax, 7.4, 1.6, 1.6, .8, "L = (ŷ − y)²"); box(ax, 7.4, 3.0, 1.6, .7, "y (정답)")
arrow(ax, (1.6, 3.0), (2.6, 2.1)); arrow(ax, (1.6, 1.0), (2.6, 1.8)); arrow(ax, (4.0, 2.0), (5.0, 2.0)); arrow(ax, (4.0, .5), (5.0, 1.7))
arrow(ax, (6.4, 2.0), (7.4, 2.0)); arrow(ax, (8.2, 3.0), (8.2, 2.4))
ax.text(9.3, 2.0, "→ backward():\n∂L/∂ŷ = 2(ŷ−y)\n∂L/∂w = ∂L/∂ŷ · x\n∂L/∂b = ∂L/∂ŷ", fontsize=7.5, va="center", color=RED)
ax.text(.2, 3.75, "순전파(forward): 왼쪽 → 오른쪽으로 값 계산, 그래프 기록", fontsize=7.5, color=GRAY)
save(fig, "c_compgraph.png")

# ---------------- 교과서 2 ----------------
fig, axs = plt.subplots(1, 3, figsize=(6.4, 2.3))
X, Y = np.meshgrid(np.linspace(-3, 3, 200), np.linspace(-3, 3, 200)); H = np.array([[1.0, 0], [0, 8.0]])
Z = .5 * (H[0, 0] * X**2 + H[1, 1] * Y**2)
for ax, lr, t in zip(axs, [.05, .2, .26], ["η = 0.05 (느림)", "η = 0.2 (진동하며 수렴)", "η = 0.26 (발산)"]):
    ax.contour(X, Y, Z, levels=15, cmap="Blues", linewidths=.6); p = np.array([-2.5, 1.0]); path = [p.copy()]
    for _ in range(25):
        p = p - lr * (H @ p); path.append(p.copy())
        if np.abs(p).max() > 3:
            break
    path = np.array(path); ax.plot(path[:, 0], path[:, 1], "o-", ms=2.5, lw=1, c=ORANGE)
    ax.set_xlim(-3, 3); ax.set_ylim(-3, 3); ax.set_title(t, fontsize=8); ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
save(fig, "m_gd_paths.png")

xs = rng.uniform(-1, 1, 20); ys = np.sin(3 * xs) + rng.normal(0, .2, 20); t = np.linspace(-1, 1, 300)
fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.6))
for d, c in [(1, BLUE), (4, GREEN), (14, RED)]:
    co = np.polyfit(xs, ys, d); axs[0].plot(t, np.polyval(co, t), c=c, lw=1.2, label=f"차수 {d}")
axs[0].scatter(xs, ys, s=10, c="k", zorder=3); axs[0].set_ylim(-2, 2); axs[0].legend(fontsize=7); axs[0].set_title("과소적합 · 적절 · 과적합", fontsize=8.5)
cx = np.linspace(0, 1, 100); bias = (1 - cx) ** 2 * .9 + .02; var = cx**2 * .9 + .02
axs[1].plot(cx, bias, label="편향²", c=BLUE); axs[1].plot(cx, var, label="분산", c=ORANGE); axs[1].plot(cx, bias + var + .05, label="시험 오차", c="k", lw=2)
axs[1].set_xlabel("모델 복잡도 →"); axs[1].set_yticks([]); axs[1].legend(fontsize=7); axs[1].set_title("편향–분산 절충", fontsize=8.5)
save(fig, "m_bias_variance.png")

z = np.linspace(-6, 6, 300); fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.4))
axs[0].plot(z, 1 / (1 + np.exp(-z)), c=BLUE); axs[0].axhline(.5, ls=":", c=GRAY); axs[0].set_title("시그모이드 σ(z)", fontsize=8.5); axs[0].set_xlabel("z = wᵀx + b")
p = np.linspace(.001, .999, 300); axs[1].plot(p, -np.log(p), label="y = 1 일 때 −log p", c=GREEN); axs[1].plot(p, -np.log(1 - p), label="y = 0 일 때 −log(1−p)", c=RED)
axs[1].set_ylim(0, 5); axs[1].set_xlabel("예측 확률 p"); axs[1].legend(fontsize=7); axs[1].set_title("이진 교차엔트로피", fontsize=8.5)
save(fig, "m_sigmoid_ce.png")

from sklearn.metrics import precision_recall_curve, roc_curve, average_precision_score, roc_auc_score
fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.7))
for ratio, c in [(.5, BLUE), (.05, ORANGE), (.01, RED)]:
    n = 20000; y = (rng.random(n) < ratio).astype(int); s = rng.normal(0, 1, n) + 1.8 * y
    fpr, tpr, _ = roc_curve(y, s); pr, rc, _ = precision_recall_curve(y, s)
    axs[0].plot(fpr, tpr, c=c, lw=1.2, label=f"양성 {ratio:.0%}: AUC {roc_auc_score(y, s):.2f}")
    axs[1].plot(rc, pr, c=c, lw=1.2, label=f"양성 {ratio:.0%}: AP {average_precision_score(y, s):.2f}")
axs[0].plot([0, 1], [0, 1], ":", c=GRAY); axs[0].set_xlabel("FPR"); axs[0].set_ylabel("TPR(재현율)"); axs[0].set_title("ROC: 불균형에 둔감", fontsize=8.5); axs[0].legend(fontsize=6.5)
axs[1].set_xlabel("재현율"); axs[1].set_ylabel("정밀도"); axs[1].set_title("PR: 불균형이 그대로 드러남", fontsize=8.5); axs[1].legend(fontsize=6.5)
save(fig, "m_roc_pr.png")

fig, axs = plt.subplots(2, 1, figsize=(6.2, 2.6))
sess = np.repeat(np.arange(6), 5); idx = np.arange(30)
for ax, title, folds in [(axs[0], "무작위 K-겹: 같은 세션(색)이 학습과 시험에 섞임", rng.permutation(30) % 3), (axs[1], "그룹 K-겹: 세션 통째로 시험", sess // 2)]:
    for i in idx:
        ax.add_patch(Rectangle((i, 0), .9, .9, fc=plt.cm.tab10(sess[i]), ec="white"))
        if folds[i] == 0:
            ax.text(i + .45, .45, "시", ha="center", va="center", fontsize=6.5, color="white", fontweight="bold")
    ax.set_xlim(0, 30); ax.set_ylim(0, 1); ax.axis("off"); ax.set_title(title, fontsize=8, loc="left")
save(fig, "m_group_cv.png")

from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
Xm, ym = make_moons(300, noise=.25, random_state=0)
gx, gy = np.meshgrid(np.linspace(-1.5, 2.5, 200), np.linspace(-1, 1.5, 200)); G = np.c_[gx.ravel(), gy.ravel()]
fig, axs = plt.subplots(1, 4, figsize=(6.6, 1.9))
for ax, (n, m) in zip(axs, [("로지스틱", LogisticRegression()), ("kNN k=15", KNeighborsClassifier(15)), ("트리 깊이 8", DecisionTreeClassifier(max_depth=8, random_state=0)), ("랜덤포레스트", RandomForestClassifier(200, random_state=0))]):
    m.fit(Xm, ym); ax.contourf(gx, gy, m.predict_proba(G)[:, 1].reshape(gx.shape), levels=20, cmap="RdBu", alpha=.6)
    ax.scatter(Xm[:, 0], Xm[:, 1], c=ym, cmap="RdBu", s=4, edgecolors="k", linewidths=.2); ax.set_title(n, fontsize=8); ax.set_xticks([]); ax.set_yticks([])
save(fig, "m_boundaries.png")

fig, ax = plt.subplots(figsize=(6.2, 2.4)); ax.axis("off"); ax.set_xlim(0, 13); ax.set_ylim(0, 5)
I = np.array([[1, 2, 0, 1, 3], [0, 1, 3, 1, 0], [2, 1, 0, 2, 1], [1, 0, 1, 3, 2], [0, 2, 1, 0, 1]]); K = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]])
for (i, j), v in np.ndenumerate(I):
    hl = i < 3 and j < 3; box(ax, j * .8, 4.0 - i * .8, .78, .78, str(v), fc="#ffe7c7" if hl else "#f7f8fa", ec=ORANGE if hl else GRAY)
ax.text(2.0, 4.95, "입력 5×5", ha="center", fontsize=8)
for (i, j), v in np.ndenumerate(K):
    box(ax, 5.0 + j * .8, 3.2 - i * .8, .78, .78, str(v), fc="#eaf0f8")
ax.text(6.2, 4.15, "필터 3×3", ha="center", fontsize=8); ax.text(4.5, 2.4, "⊛", fontsize=16, ha="center")
Ov = np.array([[(I[i:i + 3, j:j + 3] * K).sum() for j in range(3)] for i in range(3)])
for (i, j), v in np.ndenumerate(Ov):
    hl = i == 0 and j == 0; box(ax, 9.2 + j * .8, 3.2 - i * .8, .78, .78, str(v), fc="#ffe7c7" if hl else "#eaf0f8", ec=ORANGE if hl else BLUE)
ax.text(10.4, 4.15, "출력 3×3 (padding 0)", ha="center", fontsize=8); ax.text(8.5, 2.4, "=", fontsize=16, ha="center")
ax.text(0, .1, f"왼쪽 위 칸: 1·1+2·0+0·(−1) + 0·1+1·0+3·(−1) + 2·1+1·0+0·(−1) = {Ov[0, 0]}", fontsize=7.5, color=GRAY)
save(fig, "m_conv.png")


def iou(d, s):
    inter = max(0, s - d) * s; return inter / (2 * s * s - inter)


fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.5))
d = np.linspace(0, 12, 300)
for s, c in [(4, RED), (6, ORANGE), (16, GREEN), (64, BLUE)]:
    axs[0].plot(d, [iou(x, s) for x in d], c=c, label=f"박스 {s}px")
axs[0].axhline(.5, ls=":", c=GRAY); axs[0].set_xlabel("가로 어긋남 [px]"); axs[0].set_ylabel("IoU"); axs[0].legend(fontsize=7); axs[0].set_title("작은 박스는 1~2 px에도 IoU 급락", fontsize=8.5)
for s, c in [(4, RED), (6, ORANGE), (16, GREEN)]:
    axs[1].bar(f"{s}px", [s / 3], color=c)
axs[1].set_ylabel("IoU 0.5 유지 최대 어긋남 [px]"); axs[1].set_title("허용 오차 = 박스 크기의 1/3", fontsize=8.5)
save(fig, "m_iou_small.png")

yy, xx = np.mgrid[0:64, 0:64]; frames = []
stars = rng.uniform(4, 60, (14, 2)); rso = np.array([14.0, 44.0]); v = np.array([5.0, -3.0])
for k in range(3):
    im = rng.normal(.05, .02, (64, 64))
    for sx, sy in stars + k * np.array([.8, .5]):
        im += .9 * np.exp(-((xx - sx) ** 2 + (yy - sy) ** 2) / 2.2)
    px, py = rso + k * v; im += .7 * np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / 2.0); frames.append(np.clip(im, 0, 1))
fig, axs = plt.subplots(1, 4, figsize=(6.6, 1.95))
for i in range(3):
    axs[i].imshow(frames[i], cmap="gray"); axs[i].set_title(f"t{'−2' if i == 0 else ('−1' if i == 1 else '')}", fontsize=8)
axs[3].imshow(np.stack(frames, -1)); axs[3].set_title("RGB 스택 (R=t−2, G=t−1, B=t)", fontsize=7.5)
axs[3].annotate("RSO", (rso[0] + 2 * v[0], rso[1] + 2 * v[1]), (40, 60), color="w", fontsize=7, arrowprops=dict(color="w", arrowstyle="->"))
for ax in axs:
    ax.set_xticks([]); ax.set_yticks([])
save(fig, "m_stack.png")

# ---------------- 교과서 3 ----------------
correct = rng.random(300) < .82; boot = np.array([correct[rng.integers(0, 300, 300)].mean() for _ in range(5000)])
lo, hi = np.percentile(boot, [2.5, 97.5]); fig, ax = plt.subplots(figsize=(5.4, 2.3))
ax.hist(boot, bins=50, color=BLUE, alpha=.75); ax.axvline(correct.mean(), c="k", lw=1.5, label=f"관측값 {correct.mean():.3f}")
ax.axvspan(lo, hi, color=ORANGE, alpha=.2, label=f"95% 구간 [{lo:.3f}, {hi:.3f}]"); ax.legend(fontsize=7); ax.set_xlabel("재표집한 정확도 (n = 300)"); ax.set_yticks([])
save(fig, "i_bootstrap.png")

fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.4))
a_ = np.array([.60, .64, .63, .61, .62]); b_ = np.array([.65, .60, .62, .63, .61])
axs[0].bar(["A", "B"], [a_[0], b_[0]], color=[GRAY, BLUE]); axs[0].set_ylim(.5, .7); axs[0].set_title("seed 1개: B가 낫다?", fontsize=8.5)
for i, (arr, c) in enumerate([(a_, GRAY), (b_, BLUE)]):
    axs[1].scatter(np.full(5, i) + rng.uniform(-.08, .08, 5), arr, c=c, s=18); axs[1].errorbar(i + .25, arr.mean(), yerr=arr.std(ddof=1), fmt="o", c="k", capsize=3)
axs[1].set_xticks([0, 1], ["A", "B"]); axs[1].set_ylim(.5, .7); axs[1].set_title("seed 5개: 차이 < 흩어짐", fontsize=8.5)
for ax in axs:
    ax.set_ylabel("AP")
save(fig, "i_seeds.png")

fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.5))
groups = ["쉬운 세션", "어려운 세션"]; nA = [80, 20]; nB = [20, 80]; rA = [.90, .50]; rB = [.95, .55]
x = np.arange(2); axs[0].bar(x - .18, rA, .35, label="방법 A", color=GRAY); axs[0].bar(x + .18, rB, .35, label="방법 B", color=BLUE)
axs[0].set_xticks(x, groups); axs[0].set_ylim(0, 1); axs[0].legend(fontsize=7); axs[0].set_title("세션별: 둘 다 B가 높음", fontsize=8.5)
tot = [np.dot(nA, rA) / 100, np.dot(nB, rB) / 100]; axs[1].bar(["방법 A", "방법 B"], tot, color=[GRAY, BLUE]); axs[1].set_ylim(0, 1)
axs[1].set_title(f"합치면: A {tot[0]:.2f} > B {tot[1]:.2f}", fontsize=8.5)
for i, v_ in enumerate(tot):
    axs[1].text(i, v_ + .02, f"{v_:.2f}", ha="center", fontsize=8)
save(fig, "i_simpson.png")

n = 4000; y = (rng.random(n) < .1).astype(int); s = 1 / (1 + np.exp(-(rng.normal(0, 1, n) + 2.2 * y - 2)))
thr = np.linspace(.02, .95, 200); P = [(y[s >= t] == 1).mean() if (s >= t).any() else np.nan for t in thr]; R = [((s >= t) & (y == 1)).sum() / y.sum() for t in thr]
fig, ax = plt.subplots(figsize=(5.6, 2.4)); ax.plot(thr, P, c=BLUE, label="정밀도"); ax.plot(thr, R, c=ORANGE, label="재현율")
ax.axvline(.3, ls=":", c=GRAY); ax.axvline(.7, ls=":", c=GRAY); ax.text(.31, .05, "보고서 A의 문턱", fontsize=7); ax.text(.71, .05, "보고서 B의 문턱", fontsize=7)
ax.set_xlabel("점수 문턱"); ax.legend(fontsize=7); ax.set_title("같은 모델, 문턱만 다른 두 보고서", fontsize=8.5)
save(fig, "i_threshold.png")

fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.3)); vals = [0.861, 0.874]
axs[0].bar(["기존", "제안"], vals, color=[GRAY, BLUE]); axs[0].set_ylim(.855, .876); axs[0].set_title("축을 잘라 그린 그림: 큰 차이처럼", fontsize=8.5)
axs[1].bar(["기존", "제안"], vals, color=[GRAY, BLUE]); axs[1].set_ylim(0, 1); axs[1].set_title("0부터 그린 그림: 실제 크기", fontsize=8.5)
for ax in axs:
    for i, v_ in enumerate(vals):
        ax.text(i, v_, f"{v_:.3f}", ha="center", va="bottom", fontsize=7.5)
save(fig, "i_axis.png")

fig, ax = plt.subplots(figsize=(5.4, 2.3))
lab = ["로지스틱\n(bg 포함)", "랜덤포레스트\n(bg 포함)", "랜덤포레스트\n(bg 제외)"]; rand = [.785, .787, .752]; grp = [.775, .684, .741]
x = np.arange(3); ax.bar(x - .18, rand, .35, label="무작위 분할", color=GRAY); ax.bar(x + .18, grp, .35, label="세션 분할", color=BLUE)
ax.set_xticks(x, lab, fontsize=7.5); ax.set_ylim(.6, .82); ax.set_ylabel("교차검증 AP"); ax.legend(fontsize=7); ax.set_title("세션 지문(bg)이 만든 누수: 무작위 분할만 부풀어 오름", fontsize=8.5)
save(fig, "i_leakage.png")
