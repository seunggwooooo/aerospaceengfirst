"""03장 4절 풀이: 학습 데이터 양 × 증강 조합 (데이터가 많아지면 증강 효과가 줄어드는가)."""
import numpy as np
import torch
from patches import PatchDataset
from ex03_cnn_helpers import SmallCNN, train_and_eval


def flip_rot(t):
    t = torch.rot90(t, int(torch.randint(0, 4, (1,))), dims=(1, 2))
    return torch.flip(t, dims=(2,)) if torch.rand(1) < 0.5 else t


val_ds, test_ds = PatchDataset(600, seed=1), PatchDataset(1000, seed=2)
for n in [300, 1200]:
    for name, tf in [("없음", None), ("회전·뒤집기", flip_rot)]:
        torch.manual_seed(0)
        epochs = 25 if n == 300 else 10            # 스텝 수를 비슷하게 맞춤
        r = train_and_eval(SmallCNN(), PatchDataset(n, seed=200, transform=tf), val_ds, test_ds, epochs=epochs)
        print(f"4-1 학습 {n:5d}장, 증강 {name:6s}: test {r['test']:.3f}, 학습−시험 격차 {r['train_acc'] - r['test']:.3f}")
# 해석 (seed 0 한 번 결과): 300장에서는 증강이 격차를 크게 줄이고 시험 정확도도 올린다.
# 1200장에서는 증강 없이도 격차가 작아서 효과가 거의 없고, 10 epoch로는 증강 쪽이 덜 수렴했을 수 있다.
# 한 번 돌린 0.016 차이로 "증강이 해롭다"고 결론 내리면 안 된다 → seed를 늘리고 epoch를 맞춰 다시 확인할 것.
