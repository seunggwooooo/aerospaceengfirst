"""DUST 폴더 읽기 도우미: 세션 목록, 프레임 목록(시간순), MOT 정답 읽기, 데이터 분할.

이 파일은 '지루하지만 틀리면 안 되는' 부분이다. 그래도 한 줄씩 읽고, 진짜 DUST 폴더에서
print로 확인한 뒤 쓴다. 특히 확인할 것:
  - MOT의 frame 번호가 '정렬된 Images 목록의 몇 번째'와 맞는가 (1부터 시작)
  - 파일 이름의 시각 간격이 정말 1초인가 (중간에 빠진 프레임은 없는가)
"""
import re
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd

# 12월 실험과 같은 분할: SET 2에서 두 세션을 검증용, 나머지 SET 2는 학습, SET 1 전체는 시험
VAL_SESSIONS = {"2023_03_16", "2023_06_19"}
TS = re.compile(r"(\d{8}_\d{6})")


def sessions(root):
    return sorted(Path(root).glob("SET */2023*"))


def split_of(session_dir: Path) -> str:
    if session_dir.parent.name == "SET 1":
        return "test"
    return "val" if session_dir.name in VAL_SESSIONS else "train"


def frames(session_dir: Path):
    """(경로 목록, 시각 목록[초]) 시간순. 이름에 시각이 없으면 None."""
    paths = sorted((session_dir / "Images").glob("*.png"))
    times = []
    for p in paths:
        m = TS.search(p.stem)
        times.append(datetime.strptime(m.group(1), "%Y%m%d_%H%M%S").timestamp() if m else None)
    return paths, times


def read_mot(session_dir: Path) -> pd.DataFrame:
    files = list((session_dir / "RSO_Annotations").glob("*_MOT_gt.txt"))
    if not files:
        return pd.DataFrame(columns=["frame", "id", "x", "y", "w", "h"])
    df = pd.read_csv(files[0], header=None).iloc[:, :6]
    df.columns = ["frame", "id", "x", "y", "w", "h"]
    df["cx"], df["cy"] = df.x + df.w / 2, df.y + df.h / 2
    return df


def windows(times, k, gap_s=1.0, tol_s=0.01):
    """프레임 i가 [i-k+1, ..., i] 연속 k장 창의 마지막이 될 수 있으면 True. (간격 = gap_s ± tol_s)"""
    n = len(times); ok = np.zeros(n, bool)
    for i in range(k - 1, n):
        if any(t is None for t in times[i - k + 1:i + 1]):
            ok[i] = True                                   # 시각 정보가 없으면 순서만 믿는다
            continue
        d = np.diff(times[i - k + 1:i + 1])
        ok[i] = bool(np.all(np.abs(d - gap_s) <= tol_s))
    return ok
