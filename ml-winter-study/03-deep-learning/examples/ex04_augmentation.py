"""4장 예제: 데이터가 적을 때 증강(augmentation)이 과적합을 얼마나 줄이나.
학습 데이터 300장으로 (A) 증강 없음 (B) 90도 회전·뒤집기 증강을 비교한다. seed 3개 평균."""
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from patches import PatchDataset
from ex03_cnn_helpers import SmallCNN, train_and_eval


def flip_rot(t):
    """별/줄무늬는 방향이 의미 없으므로 회전·뒤집기를 해도 라벨이 안 바뀐다."""
    k = int(torch.randint(0, 4, (1,)))
    t = torch.rot90(t, k, dims=(1, 2))
    if torch.rand(1) < 0.5:
        t = torch.flip(t, dims=(2,))
    return t


val_ds, test_ds = PatchDataset(600, seed=1), PatchDataset(1000, seed=2)
results = {"증강 없음": [], "회전·뒤집기": []}
for seed in [0, 1, 2]:
    for name, tf in [("증강 없음", None), ("회전·뒤집기", flip_rot)]:
        torch.manual_seed(seed)
        train_ds = PatchDataset(300, seed=100 + seed, transform=tf)
        r = train_and_eval(SmallCNN(), train_ds, val_ds, test_ds, epochs=25, lr=2e-3)
        results[name].append(r)
        print(f"seed {seed} {name:7s} train acc {r['train_acc']:.3f}  val 최고 {r['best_val']:.3f}  test {r['test']:.3f}")
for name, rs in results.items():
    t = np.array([r["test"] for r in rs]); gap = np.array([r["train_acc"] - r["test"] for r in rs])
    print(f"{name:7s}: 시험 정확도 {t.mean():.3f} ± {t.std():.3f},  (학습−시험) 격차 {gap.mean():.3f}")
