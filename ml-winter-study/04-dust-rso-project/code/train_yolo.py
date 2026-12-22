"""Ultralytics YOLO 학습 래퍼. 입력 방식(single/stack2/stack3)만 바꾸고 나머지 조건은 똑같이 둔다.

실행 예 (집 PC, GPU):
  python train_yolo.py --data yolo_data/single/data.yaml --name single_s0 --seed 0
  python train_yolo.py --data yolo_data/stack3/data.yaml --name stack3_s0 --seed 0
빠른 동작 확인 (CPU, 가짜 데이터):
  python train_yolo.py --data yolo_fake/single/data.yaml --epochs 2 --imgsz 256 --device cpu --name smoke

주의: 스택 입력에서 R, G, B는 '색'이 아니라 '시간'이다. 색조(hue)·채도 증강은 채널을 섞어
시간 정보를 망가뜨리므로 끈다. 뒤집기·회전·모자이크는 세 채널에 똑같이 적용되므로 괜찮다.
"""
import argparse
from pathlib import Path
from ultralytics import YOLO


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", default="yolo11n.pt", help="사전학습 가중치 또는 yolo11n.yaml(처음부터)")
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--imgsz", type=int, default=640, help="256 원본을 업스케일. 작은 표적엔 클수록 유리하나 느림")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default=None, help="0 = 첫 GPU, cpu")
    ap.add_argument("--project", default="runs")
    ap.add_argument("--name", required=True)
    a = ap.parse_args()

    model = YOLO(a.model)
    model.train(
        data=a.data, epochs=a.epochs, imgsz=a.imgsz, batch=a.batch, seed=a.seed, deterministic=True,
        device=a.device, project=str(Path(a.project).resolve()),  # 절대경로: runs/<name>/ 에 저장
        name=a.name, exist_ok=True,
        hsv_h=0.0, hsv_s=0.0, hsv_v=0.2,          # 시간 채널을 섞지 않는다
        fliplr=0.5, flipud=0.5, degrees=0.0,       # 별/RSO는 방향 무관
        mosaic=1.0, close_mosaic=10,
        patience=30, plots=True,
    )


if __name__ == "__main__":
    main()
