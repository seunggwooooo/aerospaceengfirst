"""01장 4절 연습문제 풀이: 물체 궤적 그림, 2x2 패널."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(1)

fig, axes = plt.subplots(2, 2, figsize=(9, 8))
# 4-1 궤적: 물체 3개, 프레임 번호로 색칠
ax = axes[0, 0]
for k in range(3):
    p0 = rng.uniform(30, 220, 2); v = rng.uniform(-6, 6, 2)
    f = np.arange(12); xy = p0 + f[:, None] * v
    sc = ax.scatter(xy[:, 0], xy[:, 1], c=f, cmap="viridis", s=15)
    ax.plot(xy[:, 0], xy[:, 1], lw=0.8, label=f"id {k+1}")
ax.set_xlim(0, 256); ax.set_ylim(256, 0)  # 영상 좌표: y축 아래로
ax.set_aspect("equal"); ax.legend(); ax.set_title("4-1 trajectories")
fig.colorbar(sc, ax=ax, label="frame")

# 4-2 나머지 3칸: 정규분포 히스토그램 + 이론 곡선, 로그-로그 그래프, 오차막대
x = rng.normal(0, 1, 5000)
axes[0, 1].hist(x, bins=50, density=True, alpha=0.6)
t = np.linspace(-4, 4, 200); axes[0, 1].plot(t, np.exp(-t**2 / 2) / np.sqrt(2 * np.pi))
axes[0, 1].set_title("4-2 normal pdf")
h = np.logspace(2, 4.6, 50); axes[1, 0].loglog(h, 2 * np.pi * np.sqrt((6371 + h)**3 / 398600.4418) / 60)
axes[1, 0].set_xlabel("altitude [km]"); axes[1, 0].set_ylabel("period [min]"); axes[1, 0].set_title("log-log")
axes[1, 1].errorbar([1, 2, 3], [63.0, 86.0, 85.0], yerr=[3, 2, 4], fmt="o", capsize=4)
axes[1, 1].set_xticks([1, 2, 3], ["A", "B", "C"]); axes[1, 1].set_title("mean ± std (3 seeds)")
fig.tight_layout(); fig.savefig(OUT / "sol_ch4.png", dpi=110)
print("저장:", OUT / "sol_ch4.png")
