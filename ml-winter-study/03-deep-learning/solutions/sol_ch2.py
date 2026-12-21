"""03장 2절 풀이: 은닉층 크기·학습률 실험 (ex02의 나선 데이터)."""
import numpy as np
import torch
from torch import nn
from torch.utils.data import TensorDataset, DataLoader

rng = np.random.default_rng(0)
def spiral(n):
    t = rng.uniform(0.5, 3 * np.pi, n); c = rng.integers(0, 2, n); r = t / (3 * np.pi)
    x = np.stack([r * np.cos(t + np.pi * c), r * np.sin(t + np.pi * c)], 1) + rng.normal(0, 0.03, (n, 2))
    return torch.tensor(x, dtype=torch.float32), torch.tensor(c)
Xtr, ytr = spiral(2000); Xva, yva = spiral(500)

def fit(hidden, n_layers, lr, epochs=30):
    torch.manual_seed(0)
    layers, d = [], 2
    for _ in range(n_layers):
        layers += [nn.Linear(d, hidden), nn.ReLU()]; d = hidden
    m = nn.Sequential(*layers, nn.Linear(d, 2)); opt = torch.optim.Adam(m.parameters(), lr=lr)
    dl = DataLoader(TensorDataset(Xtr, ytr), batch_size=64, shuffle=True)
    for _ in range(epochs):
        for xb, yb in dl:
            loss = nn.functional.cross_entropy(m(xb), yb); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        acc = (m(Xva).argmax(1) == yva).float().mean().item()
    return sum(p.numel() for p in m.parameters()), acc

for hidden, n_layers in [(4, 1), (16, 1), (64, 1), (16, 2), (64, 2), (64, 4)]:
    n, acc = fit(hidden, n_layers, 3e-3)
    print(f"2-1 은닉 {hidden:3d} × {n_layers}층  파라미터 {n:6d}  val acc {acc:.3f}")
for lr in [1e-1, 1e-2, 1e-3, 1e-4]:
    print(f"2-2 lr={lr:<6} val acc {fit(64, 2, lr)[1]:.3f}")
