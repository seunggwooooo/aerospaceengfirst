"""01장 6절 연습문제 풀이."""
import numpy as np

rng = np.random.default_rng(0)

# 6-1 베이즈: 사전확률을 바꾸면 정밀도가 어떻게 변하나
recall, fpr = 0.90, 0.05
for p in [0.001, 0.01, 0.02, 0.1, 0.5]:
    prec = recall * p / (recall * p + fpr * (1 - p))
    print(f"6-1 P(물체)={p:<6} 정밀도={prec:.3f}")

# 6-2 두 모델 정확도 차이의 부트스트랩 구간 (같은 시험 문제에서 짝지어 비교)
n = 300
a = rng.random(n) < 0.80
b = a.copy(); flip = rng.random(n) < 0.12; b[flip] = rng.random(flip.sum()) < 0.9
diff = [(lambda idx: b[idx].mean() - a[idx].mean())(rng.integers(0, n, n)) for _ in range(5000)]
lo, hi = np.percentile(diff, [2.5, 97.5])
print(f"6-2 A={a.mean():.3f}, B={b.mean():.3f}, 차이 95% 구간 [{lo:+.3f}, {hi:+.3f}]",
      "→ 0을 포함하면 '확실히 낫다'고 말하기 어렵다" if lo < 0 < hi else "→ 0을 포함하지 않음")

# 6-3 표본 수가 구간 폭에 미치는 영향
for n in [50, 200, 800, 3200]:
    c = rng.random(n) < 0.8
    bs = [c[rng.integers(0, n, n)].mean() for _ in range(2000)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f"6-3 n={n:5d} 구간 폭 {hi - lo:.3f}  (대략 1/sqrt(n)에 비례)")
