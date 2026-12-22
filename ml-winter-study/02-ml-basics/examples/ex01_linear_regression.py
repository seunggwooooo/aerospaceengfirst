"""1장 예제: 선형회귀를 (1) 경사하강법으로 직접, (2) scikit-learn으로."""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

rng = np.random.default_rng(0)
# 데이터: 고도 h [km] → 대기 항력 가속도의 로그 (가짜 선형 관계 + 잡음)
h = rng.uniform(300, 800, 200)
y = 2.0 - 0.012 * h + rng.normal(0, 0.3, h.size)

# (1) 직접 구현: 손실 L = mean((w*x + b - y)^2), 기울기로 업데이트
x = (h - h.mean()) / h.std()          # 표준화하지 않으면 학습률 잡기가 매우 어렵다
w, b, lr = 0.0, 0.0, 0.1
for step in range(200):
    pred = w * x + b
    err = pred - y
    grad_w = 2 * np.mean(err * x)
    grad_b = 2 * np.mean(err)
    w -= lr * grad_w
    b -= lr * grad_b
    if step % 50 == 0:
        print(f"step {step:3d}  loss {np.mean(err**2):.4f}")
# 표준화된 x의 계수를 원래 단위로 되돌린다
slope = w / h.std(); intercept = b - w * h.mean() / h.std()
print(f"직접 구현: 기울기 {slope:.5f}, 절편 {intercept:.3f}  (정답 -0.012, 2.0)")

# (2) scikit-learn: fit / predict 두 줄
model = LinearRegression().fit(h.reshape(-1, 1), y)   # X는 항상 2차원 (샘플 수, 특징 수)
pred = model.predict(h.reshape(-1, 1))
print(f"sklearn  : 기울기 {model.coef_[0]:.5f}, 절편 {model.intercept_:.3f}")
print(f"MSE {mean_squared_error(y, pred):.4f}, R^2 {r2_score(y, pred):.3f}")
