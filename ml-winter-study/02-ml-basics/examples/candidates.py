"""02장 공용: '밝은 점 후보가 별(0)인가 RSO(1)인가' 가짜 표 데이터.

실제 문제를 단순화한 것이다. 후보 하나가 한 행이고, 특징(feature)은
  peak    : 최대 밝기
  bg      : 주변 배경 밝기. 세션(관측일)마다 값이 달라서 '세션 지문' 역할을 한다
  fwhm    : 점의 퍼짐 정도 [px]
  elong   : 길쭉함 (1 = 둥긂). RSO는 노출 중 움직여 줄무늬가 될 수 있다
  motion  : 별 정렬 후 남은 프레임 간 이동량 [px]. 세션마다 정렬 품질이 다르다
  session : 관측 세션 번호
세션마다 RSO 비율도 다르다(1~40%). 4장에서 이것이 '누수'를 만든다.
"""
import numpy as np
import pandas as pd

FEATURES = ["peak", "bg", "fwhm", "elong", "motion"]


def make_candidates(n=3000, n_sessions=12, seed=1):
    rng = np.random.default_rng(seed)
    session = rng.integers(0, n_sessions, n)
    ratio = rng.uniform(0.01, 0.4, n_sessions)[session]        # 세션별 RSO 비율
    bg_level = rng.uniform(10, 60, n_sessions)[session]        # 세션별 배경 밝기
    align_err = np.abs(rng.normal(0, 0.8, n_sessions))[session]  # 세션별 정렬 오차
    y = (rng.random(n) < ratio).astype(int)
    peak = rng.lognormal(4.0, 0.5, n) * np.where(y == 1, 0.85, 1.0)
    bg = rng.normal(bg_level, 1.5, n)
    fwhm = rng.normal(1.8, 0.35, n) + 0.1 * y
    elong = 1 + np.abs(rng.normal(0, 0.2, n)) + y * np.abs(rng.normal(0.15, 0.3, n))
    motion = np.abs(rng.normal(0.5 + align_err, 0.7, n)) + y * np.abs(rng.normal(1.0, 1.2, n))
    return pd.DataFrame(dict(peak=peak, bg=bg, fwhm=fwhm, elong=elong, motion=motion,
                             session=session, y=y))


if __name__ == "__main__":
    df = make_candidates()
    print(df.head())
    print(df.groupby("session")["y"].mean().round(2).to_dict())
