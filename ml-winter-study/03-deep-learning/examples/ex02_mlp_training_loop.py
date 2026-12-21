"""2장 예제: nn.Module로 MLP를 만들고 표준 학습 루프(학습/검증, DataLoader)를 쓴다.
데이터: 선형으로는 못 나누는 2D 나선(spiral) 두 갈래."""
import numpy as np
import torch
from torch import nn
from torch.utils.data import TensorDataset, DataLoader

torch.manual_seed(0); rng = np.random.default_rng(0)


def spiral(n):
    t = rng.uniform(0.5, 3 * np.pi, n); c = rng.integers(0, 2, n)
    r = t / (3 * np.pi)
    x = np.stack([r * np.cos(t + np.pi * c), r * np.sin(t + np.pi * c)], 1) + rng.normal(0, 0.03, (n, 2))
    return torch.tensor(x, dtype=torch.float32), torch.tensor(c, dtype=torch.long)


Xtr, ytr = spiral(2000); Xva, yva = spiral(500)
train_dl = DataLoader(TensorDataset(Xtr, ytr), batch_size=64, shuffle=True)
val_dl = DataLoader(TensorDataset(Xva, yva), batch_size=256)


class MLP(nn.Module):
    def __init__(self, hidden=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(2, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, 2),          # 클래스 2개의 '로짓'(softmax 전 점수)
        )

    def forward(self, x):
        return self.net(x)


def run_epoch(model, dl, loss_fn, opt=None):
    """opt가 있으면 학습, 없으면 평가. 평균 손실과 정확도를 돌려준다."""
    train = opt is not None
    model.train(train)
    total, correct, loss_sum = 0, 0, 0.0
    with torch.set_grad_enabled(train):
        for xb, yb in dl:
            logits = model(xb)
            loss = loss_fn(logits, yb)
            if train:
                opt.zero_grad(); loss.backward(); opt.step()
            loss_sum += loss.item() * len(yb)
            correct += (logits.argmax(1) == yb).sum().item(); total += len(yb)
    return loss_sum / total, correct / total


for name, model in [("선형(은닉층 없음)", nn.Linear(2, 2)), ("MLP", MLP())]:
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    loss_fn = nn.CrossEntropyLoss()        # 내부에서 softmax + 음의 로그우도
    for epoch in range(1, 41):
        tr = run_epoch(model, train_dl, loss_fn, opt)
        va = run_epoch(model, val_dl, loss_fn)
        if epoch % 10 == 0:
            print(f"{name} epoch {epoch:2d}  train loss {tr[0]:.3f} acc {tr[1]:.3f} | val loss {va[0]:.3f} acc {va[1]:.3f}")
print("파라미터 수:", sum(p.numel() for p in MLP().parameters()))
