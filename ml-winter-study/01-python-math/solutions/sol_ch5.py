"""01장 5절 연습문제 풀이."""
import numpy as np

rng = np.random.default_rng(0)

# 5-1 회전행렬 성질: R^T R = I, det R = 1, R(a)R(b) = R(a+b)
def rot(deg):
    t = np.deg2rad(deg); return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
R = rot(37)
print("5-1 R^T R = I ?", np.allclose(R.T @ R, np.eye(2)), " det =", round(np.linalg.det(R), 6),
      " R(10)R(20)=R(30) ?", np.allclose(rot(10) @ rot(20), rot(30)))

# 5-2 정규방정식 (X^T X) w = X^T y 를 직접 풀어 lstsq와 비교
X = np.hstack([rng.uniform(0, 10, (100, 2)), np.ones((100, 1))])
w_true = np.array([2.0, -1.0, 0.5])
y = X @ w_true + rng.normal(0, 0.1, 100)
w_ne = np.linalg.solve(X.T @ X, X.T @ y)
w_ls, *_ = np.linalg.lstsq(X, y, rcond=None)
print("5-2 정규방정식", w_ne.round(3), " lstsq", w_ls.round(3))

# 5-3 미니 ICP: 대응을 모르는 두 점 집합 정렬
stars = rng.uniform(0, 256, (60, 2))
R_true, t_true = rot(4.0), np.array([3.0, -2.0])
target = stars @ R_true.T + t_true + rng.normal(0, 0.2, stars.shape)
target = target[rng.permutation(len(target))]  # 순서를 섞어 대응을 모르게

src = stars.copy(); R_acc, t_acc = np.eye(2), np.zeros(2)
for it in range(30):
    d = ((src[:, None, :] - target[None, :, :]) ** 2).sum(-1)
    nn = target[d.argmin(1)]                     # 최근접점 = 임시 대응
    # 회전+이동 최소제곱 (Kabsch/Procrustes, SVD)
    mu_s, mu_t = src.mean(0), nn.mean(0)
    U, _, Vt = np.linalg.svd((src - mu_s).T @ (nn - mu_t))
    Ri = (U @ Vt).T
    if np.linalg.det(Ri) < 0:
        Vt[-1] *= -1; Ri = (U @ Vt).T
    ti = mu_t - mu_s @ Ri.T
    src = src @ Ri.T + ti
    R_acc, t_acc = Ri @ R_acc, Ri @ t_acc + ti
ang = np.rad2deg(np.arctan2(R_acc[1, 0], R_acc[0, 0]))
print(f"5-3 ICP 추정 회전 {ang:.3f}° (정답 4°), 이동 {t_acc.round(2)} (정답 [3, -2])")
print("    잔차 중앙값", np.median(np.sqrt(d.min(1))).round(3), "px")
