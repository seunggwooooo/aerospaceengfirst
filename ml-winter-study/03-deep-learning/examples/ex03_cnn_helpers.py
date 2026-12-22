"""03장 공용: 작은 CNN과 '학습 → 검증 최고 시점 선택 → 시험' 함수. (ex03의 코드를 재사용 가능하게 묶은 것)"""
import copy
import torch
from torch import nn
from torch.utils.data import DataLoader


class SmallCNN(nn.Module):
    def __init__(self, in_ch=1, n_classes=3, width=16):
        super().__init__()
        def block(cin, cout):
            return nn.Sequential(nn.Conv2d(cin, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU(), nn.MaxPool2d(2))
        self.features = nn.Sequential(block(in_ch, width), block(width, 2 * width), block(2 * width, 4 * width))
        self.head = nn.Sequential(nn.Flatten(), nn.Dropout(0.3), nn.Linear(4 * width * 16, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


@torch.no_grad()
def accuracy(model, dl, device):
    model.eval(); c = n = 0
    for xb, yb in dl:
        c += (model(xb.to(device)).argmax(1).cpu() == yb).sum().item(); n += len(yb)
    return c / n


def train_and_eval(model, train_ds, val_ds, test_ds, epochs=10, lr=2e-3, bs=64):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(device)
    tr = DataLoader(train_ds, batch_size=bs, shuffle=True)
    va, te = DataLoader(val_ds, batch_size=256), DataLoader(test_ds, batch_size=256)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    loss_fn = nn.CrossEntropyLoss(); best, best_state = -1, None
    for _ in range(epochs):
        model.train()
        for xb, yb in tr:
            loss = loss_fn(model(xb.to(device)), yb.to(device))
            opt.zero_grad(); loss.backward(); opt.step()
        v = accuracy(model, va, device)
        if v > best:
            best, best_state = v, copy.deepcopy(model.state_dict())
    model.load_state_dict(best_state)
    plain_train = copy.copy(train_ds); plain_train.transform = None   # 증강 없이 학습 정확도 측정
    return dict(best_val=best, test=accuracy(model, te, device),
                train_acc=accuracy(model, DataLoader(plain_train, batch_size=256), device))
