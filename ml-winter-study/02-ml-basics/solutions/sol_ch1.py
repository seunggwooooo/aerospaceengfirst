"""02장 1절 풀이: 학습률 실험, 다변수 선형회귀."""
import numpy as np
from sklearn.linear_model import LinearRegression

rng = np.random.default_rng(0)
h = rng.uniform(300, 800, 200); y = 2.0 - 0.012 * h + rng.normal(0, 0.3, h.size)
x = (h - h.mean()) / h.std()

# 1-1 학습률에 따른 수렴/발산
for lr in [0.01, 0.1, 0.5, 0.9, 1.1]:
    w = b = 0.0
    for _ in range(100):
        e = w * x + b - y
        w -= lr * 2 * np.mean(e * x); b -= lr * 2 * np.mean(e)
    loss = np.mean((w * x + b - y) ** 2)
    print(f"1-1 lr={lr:<4} 100스텝 뒤 loss={loss:.4g}")
# 표준화된 1변수 문제에서 lr > 1 이면 매 스텝 오차가 커져 발산한다

# 1-2 다변수: 특징 3개, 경사하강법(행렬 형태) vs sklearn
X = rng.normal(size=(500, 3)); w_true = np.array([1.5, -2.0, 0.3])
y2 = X @ w_true + 0.7 + rng.normal(0, 0.1, 500)
Xb = np.hstack([X, np.ones((500, 1))]); w = np.zeros(4)
for _ in range(500):
    w -= 0.1 * 2 / len(y2) * Xb.T @ (Xb @ w - y2)
sk = LinearRegression().fit(X, y2)
print("1-2 경사하강", w.round(3), " sklearn", np.append(sk.coef_, sk.intercept_).round(3))
