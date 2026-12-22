"""3장 예제: CNN으로 32x32 패치를 배경/별/줄무늬(RSO) 3클래스로 분류.
학습 루프, 검증 기준 최고 모델 저장, 혼동행렬, 틀린 예 시각화까지."""
from pathlib import Path
import time
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from patches import PatchDataset, CLASSES

OUT = Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
torch.manual_seed(0)
device = "cuda" if torch.cuda.is_available() else "cpu"

train_ds, val_ds, test_ds = PatchDataset(3000, seed=0), PatchDataset(600, seed=1), PatchDataset(600, seed=2)
train_dl = DataLoader(train_ds, batch_size=64, shuffle=True)
val_dl, test_dl = DataLoader(val_ds, batch_size=256), DataLoader(test_ds, batch_size=256)


class SmallCNN(nn.Module):
    def __init__(self, n_classes=3):
        super().__init__()
        def block(cin, cout):
            return nn.Sequential(nn.Conv2d(cin, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU(),
                                 nn.MaxPool2d(2))
        self.features = nn.Sequential(block(1, 16), block(16, 32), block(32, 64))  # 32→16→8→4
        self.head = nn.Sequential(nn.Flatten(), nn.Dropout(0.3), nn.Linear(64 * 4 * 4, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


model = SmallCNN().to(device)
print("파라미터 수:", sum(p.numel() for p in model.parameters()))
x0, _ = train_ds[0]
with torch.no_grad():
    h = x0.unsqueeze(0).to(device)
    for i, layer in enumerate(model.features):
        h = layer(h); print(f"  block {i} 출력 shape: {tuple(h.shape)}")

opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4)
EPOCHS = 8
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=2e-3, total_steps=EPOCHS * len(train_dl))
loss_fn = nn.CrossEntropyLoss()


def evaluate(dl):
    model.eval(); preds, ys = [], []
    with torch.no_grad():
        for xb, yb in dl:
            preds.append(model(xb.to(device)).argmax(1).cpu()); ys.append(yb)
    p, y = torch.cat(preds).numpy(), torch.cat(ys).numpy()
    return (p == y).mean(), p, y


best_acc, hist = 0.0, []
t0 = time.time()
for epoch in range(1, EPOCHS + 1):
    model.train(); run = 0.0
    for xb, yb in train_dl:
        xb, yb = xb.to(device), yb.to(device)
        loss = loss_fn(model(xb), yb)
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        run += loss.item() * len(yb)
    val_acc, _, _ = evaluate(val_dl)
    hist.append((run / len(train_ds), val_acc))
    if val_acc > best_acc:                    # 검증 기준 최고 모델만 저장
        best_acc = val_acc; torch.save(model.state_dict(), OUT / "best_cnn.pt")
    print(f"epoch {epoch}  train loss {hist[-1][0]:.3f}  val acc {val_acc:.3f}  ({time.time() - t0:.0f}s)")

model.load_state_dict(torch.load(OUT / "best_cnn.pt", map_location=device))
test_acc, p, y = evaluate(test_dl)
print(f"\n시험 정확도 (검증 최고 모델): {test_acc:.3f}")
cm = np.zeros((3, 3), int)
np.add.at(cm, (y, p), 1)
print("혼동행렬 (행=정답, 열=예측):", CLASSES); print(cm)

wrong = np.where(p != y)[0][:8]
if len(wrong):
    fig, axes = plt.subplots(1, len(wrong), figsize=(2 * len(wrong), 2.3), squeeze=False)
    for ax, i in zip(axes[0], wrong):
        ax.imshow(test_ds.x[i], cmap="gray"); ax.axis("off")
        ax.set_title(f"gt {CLASSES[y[i]][:6]}\npred {CLASSES[p[i]][:6]}", fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "ex03_wrong.png", dpi=110)
    print("틀린 예 저장:", OUT / "ex03_wrong.png")
