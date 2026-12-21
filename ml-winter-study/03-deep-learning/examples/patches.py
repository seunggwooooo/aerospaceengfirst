"""03장 공용: 별추적기 영상에서 잘라 낸 듯한 32x32 가짜 패치 데이터.

클래스 0 = 배경(잡음만), 1 = 별(둥근 점), 2 = RSO(짧은 줄무늬: 노출 중 움직임)
밝기·위치·방향·잡음을 무작위로 바꿔 '외우기'가 아니라 '모양'을 배워야 맞힐 수 있게 했다.
"""
import numpy as np
import torch
from torch.utils.data import Dataset

CLASSES = ["background", "star", "streak"]


def render(cls, rng, size=32):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    img = rng.normal(20, rng.uniform(2, 5), (size, size)).astype(np.float32)
    if cls == 0:
        return img
    cx, cy = rng.uniform(8, size - 8, 2)
    sigma = rng.uniform(0.8, 1.6)
    amp = rng.uniform(15, 120)
    if cls == 1:
        img += amp * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sigma**2))
    else:
        length, ang = rng.uniform(3, 9), rng.uniform(0, np.pi)
        for t in np.linspace(-length / 2, length / 2, 15):
            px, py = cx + t * np.cos(ang), cy + t * np.sin(ang)
            img += amp / 6 * np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (2 * sigma**2))
    return img


class PatchDataset(Dataset):
    """torch Dataset: __len__ 과 __getitem__ 두 개만 있으면 된다."""

    def __init__(self, n=3000, seed=0, transform=None):
        rng = np.random.default_rng(seed)
        self.y = rng.integers(0, 3, n)
        self.x = np.stack([render(c, rng) for c in self.y])
        self.transform = transform

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        img = self.x[i]
        img = (img - np.median(img)) / 30.0                 # 간단한 정규화
        t = torch.from_numpy(img).unsqueeze(0)              # (1, 32, 32) = (채널, H, W)
        if self.transform is not None:
            t = self.transform(t)
        return t, int(self.y[i])
