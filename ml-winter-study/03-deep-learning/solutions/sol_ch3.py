"""03장 3절 풀이: 출력 크기 공식, 클래스별 정밀도·재현율."""
import numpy as np
import torch
from torch import nn

# 3-1 출력 크기 = floor((입력 + 2*padding - kernel) / stride) + 1
def out_size(n, k, s=1, p=0):
    return (n + 2 * p - k) // s + 1
for (k, s, p) in [(3, 1, 1), (3, 1, 0), (5, 2, 2), (2, 2, 0)]:
    real = nn.Conv2d(1, 1, k, stride=s, padding=p)(torch.zeros(1, 1, 32, 32)).shape[-1]
    print(f"3-1 k={k} s={s} p={p}: 공식 {out_size(32, k, s, p)}, 실제 {real}")
# 파라미터 수: Conv2d(cin, cout, k) = cout * (cin*k*k + 1)
print("    Conv2d(16, 32, 3) 파라미터:", 32 * (16 * 9 + 1), "=", sum(p.numel() for p in nn.Conv2d(16, 32, 3).parameters()))

# 3-2 ex03 출력 혼동행렬로 클래스별 정밀도·재현율
cm = np.array([[210, 0, 0], [6, 182, 9], [0, 27, 166]])
prec = np.diag(cm) / cm.sum(0); rec = np.diag(cm) / cm.sum(1)
for name, p, r in zip(["background", "star", "streak"], prec, rec):
    print(f"3-2 {name:10s} 정밀도 {p:.3f} 재현율 {r:.3f}")
# 해석: 줄무늬(RSO)를 별로 착각하는 경우(27)가 가장 많다 → 짧은 줄무늬는 한 장만 보면 별과 구분이 어렵다
