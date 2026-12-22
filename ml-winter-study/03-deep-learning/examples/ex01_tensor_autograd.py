"""1장 예제: 텐서와 자동미분(autograd). 02장의 경사하강법을 PyTorch로 다시."""
import torch

torch.manual_seed(0)

# 1) 텐서: NumPy 배열 + GPU + 자동미분
a = torch.arange(6, dtype=torch.float32).reshape(2, 3)
print(a, a.shape, a.dtype)
print("NumPy로:", a.numpy().sum(), " 디바이스:", a.device)
device = "cuda" if torch.cuda.is_available() else "cpu"
print("사용 가능한 디바이스:", device)

# 2) 자동미분: requires_grad=True 인 텐서로 계산하면 backward()가 기울기를 구한다
x = torch.tensor(3.0, requires_grad=True)
y = x**2 + 2 * x            # dy/dx = 2x + 2 = 8
y.backward()
print("dy/dx at 3 =", x.grad.item())

# 3) 02장 1절 선형회귀를 autograd로: 기울기 식을 손으로 안 써도 된다
X = torch.rand(200, 1) * 2 - 1
Y = 3 * X - 0.5 + 0.1 * torch.randn(200, 1)
w = torch.zeros(1, requires_grad=True)
b = torch.zeros(1, requires_grad=True)
lr = 0.5
for step in range(100):
    loss = ((X * w + b - Y) ** 2).mean()
    loss.backward()                  # w.grad, b.grad 계산
    with torch.no_grad():            # 업데이트는 기록하지 않는다
        w -= lr * w.grad
        b -= lr * b.grad
    w.grad.zero_(); b.grad.zero_()   # 기울기는 누적되므로 매번 0으로
print(f"w={w.item():.3f} (정답 3), b={b.item():.3f} (정답 -0.5), loss={loss.item():.4f}")

# 4) 같은 일을 nn.Linear + optimizer로 (실전에서 쓰는 형태)
model = torch.nn.Linear(1, 1)
opt = torch.optim.SGD(model.parameters(), lr=0.5)
for step in range(100):
    loss = torch.nn.functional.mse_loss(model(X), Y)
    opt.zero_grad(); loss.backward(); opt.step()     # 이 세 줄이 모든 학습 루프의 심장
print(f"nn.Linear: w={model.weight.item():.3f}, b={model.bias.item():.3f}")
