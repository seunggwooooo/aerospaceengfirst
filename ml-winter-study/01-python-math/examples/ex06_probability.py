"""6장 예제: ML에 필요한 확률·통계 — 분포, 기댓값, 표본평균, 베이즈, 부트스트랩."""
import numpy as np

rng = np.random.default_rng(0)

# 1) 정규분포 표본과 표본평균·표준편차
x = rng.normal(loc=20, scale=3, size=10_000)
print("평균", x.mean().round(3), "표준편차(ddof=1)", x.std(ddof=1).round(3))

# 2) 중심극한정리: 지수분포(치우친 분포)의 표본평균은 정규분포에 가까워진다
means = rng.exponential(scale=2.0, size=(5000, 30)).mean(axis=1)
print("표본평균들의 평균", means.mean().round(3), "표준편차", means.std().round(3),
      "이론값 2/sqrt(30) =", round(2 / np.sqrt(30), 3))

# 3) 포아송: 프레임당 RSO 개수 같은 '셀 수 있는 사건'
counts = rng.poisson(lam=2.5, size=1000)
print("프레임당 평균 물체 수", counts.mean(), " P(0개) 실측", (counts == 0).mean().round(3),
      "이론", np.exp(-2.5).round(3))

# 4) 베이즈 정리: 검출기가 '물체 있다'고 했을 때 진짜 있을 확률
p_obj = 0.02          # 후보 위치 중 실제 물체 비율 (사전확률)
recall = 0.90         # P(검출 | 물체)
fpr = 0.05            # P(검출 | 배경)
p_det = recall * p_obj + fpr * (1 - p_obj)
precision = recall * p_obj / p_det
print(f"정밀도 = P(물체|검출) = {precision:.3f}  ← 재현율 90%인데도 낮다 (희귀 클래스)")

# 5) 부트스트랩: '정확도 82%'의 불확실성 구간
correct = rng.random(200) < 0.82              # 시험 200개 중 맞힘 여부
boot = [rng.choice(correct, size=correct.size, replace=True).mean() for _ in range(5000)]
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"정확도 {correct.mean():.3f}, 95% 부트스트랩 구간 [{lo:.3f}, {hi:.3f}]")
