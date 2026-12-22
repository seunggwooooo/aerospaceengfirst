"""03장 3-3 풀이 (★★★): 한 장으로는 구분 불가능한 문제를 두 장 쌓기로 푼다.

별과 RSO가 모두 '둥근 점'으로 찍힌다. 차이는 다음 프레임에서 별은 제자리(정렬됨), RSO는 이동한다는 것뿐.
(A) 현재 프레임 1채널, (B) [이전, 현재] 2채널 입력을 같은 CNN으로 비교한다.
"""
import numpy as np
import torch
from torch.utils.data import Dataset
from ex03_cnn_helpers import SmallCNN, train_and_eval


def dot(img, cx, cy, amp, sigma):
    yy, xx = np.mgrid[0:32, 0:32]
    return img + amp * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sigma**2))


class TwoFrameDots(Dataset):
    def __init__(self, n, seed, n_frames=2):
        rng = np.random.default_rng(seed); self.y = rng.integers(0, 2, n); self.n_frames = n_frames
        xs = []
        for c in self.y:
            cx, cy = rng.uniform(10, 22, 2); amp = rng.uniform(15, 100); s = rng.uniform(0.8, 1.5)
            v = rng.uniform(1.5, 4.0) * np.array([np.cos(a := rng.uniform(0, 2 * np.pi)), np.sin(a)]) if c else np.zeros(2)
            frames = []
            for k in (-1, 0):   # 이전, 현재
                bg = rng.normal(20, 3, (32, 32))
                frames.append(dot(bg, cx + k * v[0], cy + k * v[1], amp, s))
            xs.append(np.stack(frames))
        self.x = np.stack(xs).astype(np.float32)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        x = (self.x[i] - 20) / 30
        x = x[-self.n_frames:]                     # 1이면 현재 프레임만
        return torch.from_numpy(x.copy()), int(self.y[i])


for n_frames in [1, 2]:
    accs = []
    for seed in [0, 1]:
        torch.manual_seed(seed)
        r = train_and_eval(SmallCNN(in_ch=n_frames, n_classes=2), TwoFrameDots(2000, 10 + seed, n_frames),
                           TwoFrameDots(500, 20, n_frames), TwoFrameDots(1000, 30, n_frames), epochs=8)
        accs.append(r["test"])
    print(f"3-3 입력 {n_frames}프레임: 시험 정확도 {np.mean(accs):.3f} (seed별 {np.round(accs, 3).tolist()})")
print("    → 1프레임은 동전 던지기(0.5) 수준, 2프레임은 거의 완벽. 정보가 입력에 없으면 모델이 아무리 커도 못 배운다.")
