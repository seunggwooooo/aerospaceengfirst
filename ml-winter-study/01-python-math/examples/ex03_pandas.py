"""3장 예제: Pandas로 MOT 형식 주석(표 데이터) 다루기.

DUST의 RSO 주석은 MOT 형식 텍스트다: frame, id, x, y, w, h, ...
여기서는 같은 형식의 가짜 데이터를 만들어 연습한다.
"""
import io
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
rows = []
for obj in range(1, 4):                      # 물체 3개
    x, y = rng.uniform(30, 220, 2)
    vx, vy = rng.uniform(-6, 6, 2)
    start = rng.integers(1, 5)
    for f in range(start, start + 12):
        rows.append([f, obj, x + vx * (f - start), y + vy * (f - start), 6, 6, 1, -1, -1, -1])
text = "\n".join(",".join(f"{v:.2f}" if isinstance(v, float) else str(v) for v in r) for r in rows)

# 1) 읽기: 열 이름이 없으므로 직접 붙인다
cols = ["frame", "id", "x", "y", "w", "h", "conf", "a", "b", "c"]
df = pd.read_csv(io.StringIO(text), header=None, names=cols)
print(df.head())
print(df.dtypes)

# 2) 새 열: 박스 중심
df["cx"] = df["x"] + df["w"] / 2
df["cy"] = df["y"] + df["h"] / 2

# 3) 필터링과 정렬
print("\n프레임 5의 물체들:\n", df[df.frame == 5][["id", "cx", "cy"]])

# 4) groupby: 물체별 등장 프레임 수와 첫/마지막 프레임
summary = df.groupby("id").agg(n=("frame", "size"), first=("frame", "min"), last=("frame", "max"))
print("\n물체별 요약:\n", summary)

# 5) 물체별 프레임 간 이동량 (shift)
df = df.sort_values(["id", "frame"])
df["dx"] = df.groupby("id")["cx"].diff()
df["dy"] = df.groupby("id")["cy"].diff()
df["speed_px"] = np.hypot(df.dx, df.dy)
print("\n물체별 평균 속도 [px/frame]:\n", df.groupby("id")["speed_px"].mean().round(2))

# 6) 프레임별 물체 수 (빈 프레임도 0으로)
counts = df.groupby("frame").size().reindex(range(1, df.frame.max() + 1), fill_value=0)
print("\n프레임별 물체 수:", counts.to_dict())
