"""2장 예제: NumPy 배열, 벡터화, 브로드캐스팅, 불리언 인덱싱."""
import numpy as np

rng = np.random.default_rng(0)  # 재현 가능한 난수

# 1) 배열 만들기와 모양(shape)
h = np.linspace(0, 11_000, 12)  # 대류권 고도 [m]
print("shape:", h.shape, "dtype:", h.dtype)

# 2) 벡터화: for 없이 표준대기 온도·압력 계산 (대류권, ISA)
T0, P0, L, g, R = 288.15, 101325.0, 0.0065, 9.80665, 287.05
T = T0 - L * h
P = P0 * (T / T0) ** (g / (L * R))
rho = P / (R * T)
for hi, Ti, rhoi in zip(h[::3], T[::3], rho[::3]):
    print(f"h={hi:7.0f} m  T={Ti:6.2f} K  rho={rhoi:.3f} kg/m^3")

# 3) 2차원 배열: 256x256 가짜 별 영상
img = rng.normal(20, 3, size=(256, 256))           # 배경 잡음
ys, xs = rng.integers(0, 256, size=(2, 30))       # 별 30개 위치
img[ys, xs] += 200                                 # 팬시 인덱싱으로 밝기 추가
print("영상 크기", img.shape, "평균", img.mean().round(2), "최댓값", img.max().round(1))

# 4) 불리언 인덱싱: 문턱값 넘는 픽셀 찾기
mask = img > img.mean() + 5 * img.std()
print("밝은 픽셀 수:", mask.sum())
rows, cols = np.nonzero(mask)
print("첫 3개 좌표 (y, x):", [(int(r), int(c)) for r, c in zip(rows[:3], cols[:3])])

# 5) 브로드캐스팅: 점 30개 사이 거리 행렬 (30,1,2) - (1,30,2)
pts = np.stack([xs, ys], axis=1).astype(float)    # (30, 2)
diff = pts[:, None, :] - pts[None, :, :]           # (30, 30, 2)
dist = np.sqrt((diff**2).sum(axis=-1))             # (30, 30)
np.fill_diagonal(dist, np.inf)
print("가장 가까운 두 별 거리:", dist.min().round(2), "px")

# 6) 축(axis) 감각: 행 평균 vs 열 평균
a = np.arange(12).reshape(3, 4)
print(a)
print("axis=0 (열마다):", a.mean(axis=0))
print("axis=1 (행마다):", a.mean(axis=1))
