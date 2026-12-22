"""03장 1절 풀이: autograd 결과를 수치미분과 비교."""
import torch

# 1-1 f(x, y) = x^2 y + sin(y)  →  df/dx = 2xy, df/dy = x^2 + cos(y)
x = torch.tensor(1.5, requires_grad=True, dtype=torch.float64)
y = torch.tensor(0.7, requires_grad=True, dtype=torch.float64)
f = x**2 * y + torch.sin(y); f.backward()
h = 1e-6
fx = lambda a, b: a**2 * b + torch.sin(b)
num_dx = (fx(x.detach() + h, y.detach()) - fx(x.detach() - h, y.detach())) / (2 * h)
num_dy = (fx(x.detach(), y.detach() + h) - fx(x.detach(), y.detach() - h)) / (2 * h)
print(f"1-1 autograd dx={x.grad.item():.6f} dy={y.grad.item():.6f}")
print(f"    수치미분 dx={num_dx.item():.6f} dy={num_dy.item():.6f}")
print(f"    손계산   dx={2*1.5*0.7:.6f} dy={1.5**2 + torch.cos(torch.tensor(0.7)).item():.6f}")

# 1-2 zero_grad를 빼먹으면? 기울기가 누적된다
w = torch.tensor(1.0, requires_grad=True)
for i in range(3):
    (w * 2).backward()
    print(f"1-2 {i+1}번째 backward 뒤 w.grad = {w.grad.item()}  (매번 2여야 하는데 누적됨)")
