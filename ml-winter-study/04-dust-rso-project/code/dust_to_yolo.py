"""DUST(MOT 주석) → Ultralytics YOLO 데이터셋 변환. 입력 방식 3가지를 같은 프레임 집합으로 만든다.

  single : 현재 프레임을 R=G=B로 복제          (단일 프레임 기준선)
  stack2 : [t-1, t, t]  → (R, G, B)
  stack3 : [t-2, t-1, t] → (R, G, B)          (3프레임 스택)

공정한 비교를 위해 세 방식 모두 '3장 연속 창이 성립하는 프레임'만 쓴다(--common, 기본값).
라벨은 '현재 프레임 t'의 박스다. YOLO 라벨 형식: class cx cy w h (모두 0~1로 정규화).

실행 예:
  python dust_to_yolo.py --dust "C:/.../DUST" --out yolo_data --mode stack3
  python dust_to_yolo.py --dust fake_dust --out yolo_fake --mode single
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
import dust_io

OFFSETS = {"single": (0, 0, 0), "stack2": (-1, 0, 0), "stack3": (-2, -1, 0)}


def convert(dust_root, out_root, mode, min_box=4.0, common=True):
    out_root = Path(out_root) / mode
    counts = {}
    for sd in dust_io.sessions(dust_root):
        split = dust_io.split_of(sd)
        paths, times = dust_io.frames(sd)
        gt = dust_io.read_mot(sd)
        need = 3 if common else 1 - min(OFFSETS[mode])
        ok = dust_io.windows(times, need)
        (out_root / "images" / split).mkdir(parents=True, exist_ok=True)
        (out_root / "labels" / split).mkdir(parents=True, exist_ok=True)
        imgs = {}
        for i in np.where(ok)[0]:
            chans = []
            for off in OFFSETS[mode]:
                j = i + off
                if j not in imgs:
                    imgs[j] = np.asarray(Image.open(paths[j]).convert("L"))
                chans.append(imgs[j])
            rgb = np.stack(chans, axis=-1)
            H, W = rgb.shape[:2]
            stem = f"{sd.name}_{i + 1:04d}"
            Image.fromarray(rgb).save(out_root / "images" / split / f"{stem}.png")
            rows = gt[gt.frame == i + 1]                     # MOT frame은 1부터
            lines = []
            for r in rows.itertuples():
                w, h = max(r.w, min_box), max(r.h, min_box)   # 너무 작은 박스는 최소 크기로
                lines.append(f"0 {r.cx / W:.6f} {r.cy / H:.6f} {w / W:.6f} {h / H:.6f}")
            (out_root / "labels" / split / f"{stem}.txt").write_text("\n".join(lines))
            counts[split] = counts.get(split, 0) + 1
        imgs.clear()
    yaml = out_root / "data.yaml"
    yaml.write_text(f"path: {out_root.resolve().as_posix()}\ntrain: images/train\nval: images/val\n"
                    f"test: images/test\nnames:\n  0: rso\n")
    print(mode, counts, "→", yaml)
    return yaml


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dust", required=True, help="SET 1, SET 2 폴더가 있는 상위 폴더")
    ap.add_argument("--out", default="yolo_data")
    ap.add_argument("--mode", choices=list(OFFSETS), default="single")
    ap.add_argument("--min-box", type=float, default=4.0)
    a = ap.parse_args()
    convert(a.dust, a.out, a.mode, a.min_box)
