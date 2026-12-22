"""2장 예제: 과적합. 다항식 차수를 올리면 학습 오차는 계속 줄지만 검증 오차는 다시 커진다."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_squared_error

OUT = Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(0)
x = rng.uniform(-1, 1, 40)
y = np.sin(3 * x) + rng.normal(0, 0.2, x.size)
X = x.reshape(-1, 1)
X_tr, X_va, y_tr, y_va = train_test_split(X, y, test_size=0.5, random_state=0)

degrees = range(1, 16)
tr_err, va_err = [], []
for d in degrees:
    m = make_pipeline(PolynomialFeatures(d), StandardScaler(), LinearRegression()).fit(X_tr, y_tr)
    tr_err.append(mean_squared_error(y_tr, m.predict(X_tr)))
    va_err.append(mean_squared_error(y_va, m.predict(X_va)))
best = degrees[int(np.argmin(va_err))]
print("차수별 [학습 MSE, 검증 MSE]:")
for d, a, b in zip(degrees, tr_err, va_err):
    print(f"  {d:2d}: {a:.3f}  {b:9.3f}" + ("  ← 검증 최저" if d == best else ""))

# 규제(Ridge): 차수 15라도 계수 크기에 벌점을 주면 덜 과적합된다
for alpha in [1e-4, 1e-2, 1, 10]:
    m = make_pipeline(PolynomialFeatures(15), StandardScaler(), Ridge(alpha=alpha)).fit(X_tr, y_tr)
    print(f"Ridge alpha={alpha:<6} 검증 MSE {mean_squared_error(y_va, m.predict(X_va)):.3f}")

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot(degrees, tr_err, "o-", label="train"); ax[0].plot(degrees, va_err, "o-", label="val")
ax[0].set_yscale("log"); ax[0].set_xlabel("degree"); ax[0].set_ylabel("MSE"); ax[0].legend()
t = np.linspace(-1, 1, 300).reshape(-1, 1)
for d in [1, best, 15]:
    m = make_pipeline(PolynomialFeatures(d), StandardScaler(), LinearRegression()).fit(X_tr, y_tr)
    ax[1].plot(t, m.predict(t), label=f"deg {d}")
ax[1].scatter(X_tr, y_tr, c="k", s=12, label="train"); ax[1].set_ylim(-2, 2); ax[1].legend()
fig.tight_layout(); fig.savefig(OUT / "ex02_overfitting.png", dpi=110)
print("저장:", OUT / "ex02_overfitting.png")
