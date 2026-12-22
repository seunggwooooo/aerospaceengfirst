"""01장 3절 연습문제 풀이. 예제(ex03)와 같은 가짜 MOT 데이터를 만든다."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
rows = []
for obj in range(1, 4):
    x, y = rng.uniform(30, 220, 2); vx, vy = rng.uniform(-6, 6, 2); s = rng.integers(1, 5)
    for f in range(s, s + 12):
        rows.append([f, obj, x + vx * (f - s), y + vy * (f - s), 6.0, 6.0])
df = pd.DataFrame(rows, columns=["frame", "id", "x", "y", "w", "h"])

# 3-1 물체별 총 이동 거리
df = df.sort_values(["id", "frame"])
step = np.hypot(df.groupby("id")["x"].diff(), df.groupby("id")["y"].diff())
print("3-1 총 이동 거리 [px]:\n", step.groupby(df["id"]).sum().round(1))


# 3-2 연속 프레임 박스 IoU
def iou(a, b):
    """a, b: (..., 4) 배열 [x, y, w, h]. 벡터화."""
    ax2, ay2 = a[..., 0] + a[..., 2], a[..., 1] + a[..., 3]
    bx2, by2 = b[..., 0] + b[..., 2], b[..., 1] + b[..., 3]
    iw = np.clip(np.minimum(ax2, bx2) - np.maximum(a[..., 0], b[..., 0]), 0, None)
    ih = np.clip(np.minimum(ay2, by2) - np.maximum(a[..., 1], b[..., 1]), 0, None)
    inter = iw * ih
    return inter / (a[..., 2] * a[..., 3] + b[..., 2] * b[..., 3] - inter)


box = df[["x", "y", "w", "h"]].to_numpy()
prev = df.groupby("id")[["x", "y", "w", "h"]].shift().to_numpy()
consecutive = df.groupby("id")["frame"].diff().to_numpy() == 1
ious = iou(box[consecutive], prev[consecutive])
print(f"3-2 연속 쌍 {consecutive.sum()}개, IoU=0 비율 {np.mean(ious == 0):.1%}")
print("    물체별 평균 IoU:", pd.Series(ious, index=df["id"][consecutive]).groupby(level=0).mean().round(3).to_dict())
# 해석: 6px 박스가 프레임마다 6px 넘게 움직이면 IoU=0 → '이전 프레임 박스와 겹치는가'로 연결하는 추적은 실패한다
