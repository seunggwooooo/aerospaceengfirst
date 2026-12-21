"""DUST와 같은 폴더 구조의 '가짜' 미니 데이터셋을 만든다 (코드 시험용).

진짜 DUST 데이터를 쓰기 전에, 변환·학습·평가 코드가 끝까지 도는지 이걸로 먼저 확인한다.
만드는 구조 (DUST V2 배포본의 일부만 흉내):
  <root>/SET 1/<세션>/Images/FAI_YYYYMMDD_HHMMSS.png        256x256 8bit 흑백
  <root>/SET 1/<세션>/RSO_Annotations/<세션>_MOT_gt.txt     frame,id,x,y,w,h,1,-1,-1,-1
  <root>/SET 2/...
별: 프레임마다 작은 회전+이동(자세 변화 흉내). RSO: 별과 다른 방향으로 1~6 px/프레임 이동, 더 어두움.
파일 이름 접두어(FAI_)는 임의로 붙인 것이다. 실제 이름은 내 PC의 DUST 폴더에서 확인할 것.

실행: python make_fake_dust.py --out fake_dust
"""
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from PIL import Image

H = W = 256


def gauss(img, x, y, amp, s):
    x0, x1 = int(max(0, x - 4 * s)), int(min(W, x + 4 * s + 1))
    y0, y1 = int(max(0, y - 4 * s)), int(min(H, y + 4 * s + 1))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    img[y0:y1, x0:x1] += amp * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * s * s))


def make_session(dirpath: Path, n_frames: int, rng, start: datetime):
    (dirpath / "Images").mkdir(parents=True, exist_ok=True)
    (dirpath / "RSO_Annotations").mkdir(parents=True, exist_ok=True)
    stars = np.column_stack([rng.uniform(-40, W + 40, 120), rng.uniform(-40, H + 40, 120)])
    star_amp = rng.lognormal(3.5, 0.8, len(stars))
    d_ang, d_t = np.deg2rad(rng.normal(0, 0.15)), rng.normal(0, 1.2, 2)   # 프레임당 별 움직임
    n_rso = rng.integers(1, 4)
    rso = [dict(p=rng.uniform(40, 216, 2), v=rng.uniform(1, 6) * np.array([np.cos(a := rng.uniform(0, 2 * np.pi)), np.sin(a)]),
                amp=rng.uniform(25, 70), start=int(rng.integers(0, n_frames // 3)), id=k + 1) for k in range(n_rso)]
    lines = []
    R = np.array([[np.cos(d_ang), -np.sin(d_ang)], [np.sin(d_ang), np.cos(d_ang)]])
    centre = np.array([W / 2, H / 2])
    for f in range(n_frames):
        img = rng.normal(18, 2.5, (H, W))
        for (x, y), a in zip(stars, star_amp):
            gauss(img, x, y, a, 1.1)
        for o in rso:
            if f < o["start"]:
                continue
            x, y = o["p"] + o["v"] * (f - o["start"])
            if 3 <= x < W - 3 and 3 <= y < H - 3:
                gauss(img, x, y, o["amp"], 1.0)
                w = h = 5.0
                lines.append(f"{f + 1},{o['id']},{x - w / 2:.2f},{y - h / 2:.2f},{w:.1f},{h:.1f},1,-1,-1,-1")
        name = "FAI_" + (start + timedelta(seconds=f)).strftime("%Y%m%d_%H%M%S") + ".png"
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(dirpath / "Images" / name)
        stars = (stars - centre) @ R.T + centre + d_t
    (dirpath / "RSO_Annotations" / f"{dirpath.name}_MOT_gt.txt").write_text("\n".join(lines) + "\n")
    return len(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="fake_dust")
    ap.add_argument("--frames", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    root = Path(a.out)
    plan = {"SET 2": ["2023_02_01", "2023_02_10", "2023_03_16", "2023_04_02", "2023_06_19"],
            "SET 1": ["2023_01_25", "2023_03_31", "2023_08_04"]}
    for set_name, sessions in plan.items():
        for s in sessions:
            n = make_session(root / set_name / s, a.frames, rng, datetime.strptime(s, "%Y_%m_%d"))
            print(f"{set_name}/{s}: {a.frames} frames, {n} boxes")


if __name__ == "__main__":
    main()
