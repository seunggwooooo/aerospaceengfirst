"""5장 예제: ML에 필요한 선형대수 — 벡터, 행렬곱, 회전, 최소제곱, 고유값."""
import numpy as np

rng = np.random.default_rng(0)

# 1) 내적과 코사인 유사도
a, b = np.array([1.0, 2.0, 2.0]), np.array([2.0, 0.0, 1.0])
cos = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
print("내적", a @ b, "코사인", round(cos, 3))

# 2) 행렬곱 = 선형변환. 2D 회전: 별 좌표를 3도 돌리고 평행이동
theta = np.deg2rad(3.0)
Rm = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
t = np.array([4.0, -2.0])
stars = rng.uniform(0, 256, (50, 2))          # (N, 2)
moved = stars @ Rm.T + t                       # 행벡터 관례: x' = R x + t
moved += rng.normal(0, 0.3, moved.shape)       # 측정 잡음

# 3) 최소제곱으로 변환 추정: [x y 1] @ M = [x' y']  → M (3x2)
X = np.hstack([stars, np.ones((50, 1))])
M, *_ = np.linalg.lstsq(X, moved, rcond=None)
R_est, t_est = M[:2].T, M[2]
print("추정 회전각 [deg]:", np.rad2deg(np.arctan2(R_est[1, 0], R_est[0, 0])).round(3))
print("추정 평행이동:", t_est.round(2))
# 이 아이디어가 '별 정렬(이전 프레임을 현재 프레임에 맞추기)'의 가장 단순한 형태다

# 4) 고유값/고유벡터 = 공분산의 주축 (PCA의 핵심)
cov_true = np.array([[3.0, 1.2], [1.2, 1.0]])
data = rng.multivariate_normal([0, 0], cov_true, size=2000)
C = np.cov(data.T)
w, V = np.linalg.eigh(C)                        # 대칭행렬 → eigh
print("표본 공분산\n", C.round(2))
print("고유값", w.round(2), "\n가장 큰 분산 방향", V[:, -1].round(3))

# 5) 역행렬 대신 solve: Ax = b
A = np.array([[4.0, 1.0], [2.0, 3.0]])
bvec = np.array([1.0, 2.0])
print("solve:", np.linalg.solve(A, bvec), " inv@b:", np.linalg.inv(A) @ bvec)
