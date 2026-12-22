"""01장 2절 연습문제 풀이."""
import numpy as np

# 2-1 밀도가 해면의 절반이 되는 고도 (ISA 대류권)
T0, P0, L, g, R = 288.15, 101325.0, 0.0065, 9.80665, 287.05
h = np.arange(0, 11_001, 1.0)
T = T0 - L * h
rho = P0 * (T / T0) ** (g / (L * R)) / (R * T)
i = np.argmin(np.abs(rho - rho[0] / 2))
print(f"2-1 밀도 절반 고도 ≈ {h[i]:.0f} m (약 6.6 km)")

# 2-2 3x3 국소 최댓값 검출 (for 없이)
rng = np.random.default_rng(0)
img = rng.normal(20, 3, (256, 256))
ys, xs = rng.integers(2, 254, (2, 30))
img[ys, xs] += 200
pad = np.pad(img, 1, mode="constant", constant_values=-np.inf)
# 9개 이웃을 쌓아서 (9, H, W) 만든 뒤 최댓값
neigh = np.stack([pad[dy:dy + 256, dx:dx + 256] for dy in range(3) for dx in range(3)])
is_peak = (img == neigh.max(axis=0)) & (img > img.mean() + 6 * img.std())
py, px = np.nonzero(is_peak)
found = set(zip(py.tolist(), px.tolist()))
truth = set(zip(ys.tolist(), xs.tolist()))
print(f"2-2 검출 {len(found)}개, 정답 {len(truth)}개, 겹침 {len(found & truth)}개")

# 2-3 차영상: 별은 그대로, 물체만 1px 이동 → 차영상에서 물체만 남는다
a = rng.normal(20, 3, (64, 64)); b = a + rng.normal(0, 1, a.shape)  # 같은 별 배경 + 잡음
a[10, 10] += 150; b[10, 12] += 150                                  # 움직이는 물체
d = b - a
print("2-3 차영상 최댓값 위치", tuple(int(v) for v in np.unravel_index(d.argmax(), d.shape)),
      "최솟값 위치", tuple(int(v) for v in np.unravel_index(d.argmin(), d.shape)))
