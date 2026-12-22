# 04. DUST 데이터 RSO 검출 프로젝트 (7~9주)

> 기간: 2/1(월) ~ 2/21(일). 3주.
> 끝나면: "단일 프레임 YOLO 기준선 대비 2~3프레임 스택이 재현율·정밀도·AP를 얼마나 바꾸는가"를 **내가 만든 실험과 내가 짠 평가 코드**로 답하고, 그 답의 한계까지 말할 수 있다.

## 연구 질문 (한 문장으로 고정)

> **같은 검출기(YOLO11n), 같은 학습 조건, 같은 평가 프레임에서 입력만 1장 → 2장 → 3장으로 바꾸면, 새 관측 세션(SET 1)에서 재현율·정밀도·AP가 얼마나 달라지는가? 그 차이는 세션 간 편차보다 큰가?**

질문을 처음에 고정하는 이유: 실험하다 보면 "이것도 해 볼까"가 끝없이 생긴다. 질문에 답하는 데 필요 없는 실험은 9주 차 "추가 실험" 칸에 적어만 두고 미룬다.

## 12월 작업(rso_alignment_v1)과의 관계

12월에는 자작 경량 CNN(중심점 히트맵) + ICP 별 정렬로 3프레임 효과를 봤다. 이번 프로젝트는 그 결과를 **다시 증명하는 것이 아니라, 내 손으로 처음부터 다시 쌓는 것**이다.

- 7~8주에는 12월 코드를 **열지 않는다.** 막히면 이 교재의 01~03장으로 돌아간다.
- 9주 차에 두 결과를 나란히 놓고 비교한다. 모델(YOLO vs 자작 CNN), 매칭 기준, 정렬 유무가 다르므로 숫자를 직접 비교하지 말고 **경향**이 같은지 본다.

## 데이터 (DUST)

- DUST: CASSIOPE 위성 FAI 별추적기의 궤도상 영상 벤치마크 (Suthakar et al., *Scientific Data*, 2026). 사이트: https://vithurshansuthakar.github.io/DUST/
- 내 PC에 이미 받아 둔 V2를 쓴다. 이 교재 코드가 기대하는 구조:

```
<DUST 루트>/
  SET 1/2023_xx_xx/Images/*.png                 256×256 흑백
  SET 1/2023_xx_xx/RSO_Annotations/*_MOT_gt.txt frame,id,x,y,w,h,...  (frame은 1부터, (x,y)는 박스 왼쪽 위)
  SET 2/...
```

- **분할**(12월과 동일): SET 2 중 `2023_03_16`, `2023_06_19` = 검증, 나머지 SET 2 = 학습, SET 1 전체 = 시험. 바꾸고 싶으면 `code/dust_io.py`의 `VAL_SESSIONS`를 고치고 이유를 실험 노트에 적는다.
- 연속성: 스택을 만들려면 프레임 간격이 일정해야 한다. 코드는 파일 이름의 `YYYYMMDD_HHMMSS`로 1초 간격인지 검사한다. **실제 DUST 파일 이름이 이 형식인지 7주 차 첫날 직접 확인**하고, 아니면 `dust_io.frames()`를 고친다(12월에는 H5 파일의 UTC 속성을 썼다).

## 코드 (`code/`)

| 파일 | 하는 일 | 내가 할 일 |
|---|---|---|
| `make_fake_dust.py` | 같은 구조의 가짜 미니 DUST 생성 | 진짜 데이터 전에 전체 파이프라인 시험 |
| `dust_io.py` | 세션·프레임·MOT 읽기, 분할, 연속 창 검사 | 한 줄씩 읽고 진짜 데이터에서 print로 검증 |
| `dust_to_yolo.py` | MOT → YOLO 형식, single/stack2/stack3 | 결과 영상·라벨을 그려서 확인 |
| `train_yolo.py` | Ultralytics YOLO 학습 (조건 고정) | 인자만 바꿔 실행 |
| `metrics.py` | 중심 거리 매칭, P/R/F1, AP (참고 구현) | **열기 전에 `metrics_mine.py`를 직접 작성** |
| `predict_and_eval.py` | 검증에서 문턱 → 시험 적용, 세션별 CSV | 결과 해석 |
| `visualize.py` | 예측·정답을 영상 위에 그림 | 오류 분석 |

설치: `pip install ultralytics` (requirements.txt에 포함). GPU용 PyTorch는 README의 환경 준비 참고.

**가짜 데이터로 전체 흐름 시험 (7주 차 1일 차, CPU 5분)**

```powershell
cd ml-winter-study\04-dust-rso-project\code
python make_fake_dust.py --out fake_dust
python dust_to_yolo.py --dust fake_dust --out yolo_fake --mode stack3
python train_yolo.py --data yolo_fake/stack3/data.yaml --epochs 3 --imgsz 256 --device cpu --name smoke
python predict_and_eval.py --weights runs/smoke/weights/best.pt --data-dir yolo_fake/stack3 --out results/smoke --imgsz 256 --device cpu
python visualize.py --data-dir yolo_fake/stack3 --pred results/smoke/pred_test.csv --thr 0.1 --n 3 --out results/smoke/vis.png
```

교재를 만들 때 이 흐름을 CPU에서 끝까지 돌려 확인했다(가짜 데이터 30 epoch: 단일 AP 0.04, 3프레임 AP 0.30). **가짜 데이터의 숫자에는 아무 의미가 없다.** "코드가 끝까지 돈다"만 확인하는 용도다.

---

## 7주 차 (2/1 ~ 2/7): 데이터 이해 + 단일 프레임 기준선

### 7-1. 데이터 탐색 노트 (1~2일 차, ★★)

`notebooks/eda.ipynb` 또는 `eda.py`를 **직접** 써서 아래 표를 채운다. 01장 Pandas·Matplotlib 실력으로 충분하다.

| 항목 | SET 2 학습 | SET 2 검증 | SET 1 시험 |
|---|---|---|---|
| 세션 수 | | | |
| 영상 수 | | | |
| 정답 박스 수 | | | |
| 박스 w, h 중앙값 / 최솟값 | | | |
| 영상당 RSO 수 (평균, 0개 영상 비율) | | | |
| 같은 ID 연속 프레임 중심 이동량 중앙값 [px] | | | |
| 연속 프레임 박스 IoU=0 비율 | | | |
| 1초 간격이 깨지는 곳 수 | | | |

그리고 그림 3장: (a) 박스 크기 히스토그램, (b) 세션별 영상당 RSO 수 막대그래프, (c) 아무 세션 하나에서 연속 3장과 정답 표시.

<details><summary>힌트</summary>

`dust_io.read_mot()`가 cx, cy까지 붙인 DataFrame을 준다. 이동량은 01장 3절 `groupby("id").diff()`, IoU는 01장 3-2 풀이 함수를 그대로 쓴다. 연속 프레임 판단은 `frame.diff() == 1`.
</details>

**해석 질문** (노트에 답을 적는다):
1. 박스가 몇 px인가? IoU 0.5 기준 AP가 이 데이터에 적절한가?
2. 연속 프레임 이동량이 박스 크기보다 큰가? 그렇다면 스택 영상에서 RSO는 어떻게 보이나?
3. 학습/시험 세트의 RSO 밀도가 다르면 AP 비교에 어떤 영향이 있나? (02장 4-1 참고)

### 7-2. 변환 결과 확인 (3일 차, ★)

`dust_to_yolo.py`로 single, stack2, stack3를 만들고 **세 모드의 영상 수가 같은지** 확인한다(같은 프레임 집합에서 비교해야 공정하다). 라벨이 맞는 위치에 있는지 `visualize.py`에 빈 예측 CSV를 줘서 정답 원만 그려 확인한다.

### 7-3. 단일 프레임 기준선 학습 (4~7일 차)

```powershell
python train_yolo.py --data yolo_data/single/data.yaml --name single_s0 --seed 0
python predict_and_eval.py --weights runs/single_s0/weights/best.pt --data-dir yolo_data/single --out results/single_s0
```

- 학습 곡선(`runs/single_s0/results.png`)을 03장 4절 진단표로 읽는다.
- 첫 결과가 나쁘면 **바로 모델을 바꾸지 말고** 먼저 시각화로 무엇을 놓치는지 본다.
- 실험 기록표(아래)에 한 줄 추가.

**7주 차 끝 점검**: 단일 프레임 기준선의 시험 AP, 정밀도, 재현율을 내 말로 해석한 3줄이 있는가?

---

## 8주 차 (2/8 ~ 2/14): 평가 코드 직접 구현 + 스택 비교

### 8-1. `metrics_mine.py` 직접 쓰기 (1~2일 차, ★★★)

`metrics.py`를 **열지 말고** 다음 함수를 직접 써라. 02장 3-2(AP)와 같은 원리에 "영상 안에서 예측–정답 짝짓기"가 추가된 것이다.

1. `match_image(pred_xy, pred_score, gt_xy, r)`: 점수 높은 예측부터, 아직 안 쓰인 정답 중 가장 가까운 것이 r px 이내면 TP
2. `average_precision(tp, n_gt)`: 모든 예측을 점수 순으로 합친 뒤 PR 곡선 아래 면적
3. `at_threshold(...)`: 정해진 문턱의 TP/FP/FN, 정밀도, 재현율

**검산**: `metrics.py` 맨 아래 손계산 예제 두 개(AP 1.0, AP 0.25)를 내 코드로 먼저 맞춘다. 그다음 실제 예측 CSV에서 두 구현의 값이 같은지 비교한다. 다르면 어느 쪽이 맞는지 작은 예를 손으로 계산해 판정한다(참고 구현이 틀렸을 수도 있다).

**생각할 거리**: 같은 정답 하나에 예측 두 개가 겹치면 하나는 FP다. 그런데 YOLO는 NMS로 겹친 박스를 지운다. NMS의 IoU 기준이 4 px짜리 박스에 맞는가?

### 8-2. 2·3프레임 스택 학습 (3~6일 차)

조건(epoch, imgsz, batch, 증강, 분할)은 **기준선과 완전히 같게** 두고 `--data`만 바꾼다. seed 0, 1, 2 세 번씩 돌린다(9회 학습). 시간이 모자라면 seed를 줄이되 그 사실을 보고서에 적는다.

```powershell
foreach ($m in "single","stack2","stack3") { foreach ($s in 0,1,2) {
  python train_yolo.py --data yolo_data/$m/data.yaml --name ${m}_s$s --seed $s
  python predict_and_eval.py --weights runs/${m}_s$s/weights/best.pt --data-dir yolo_data/$m --out results/${m}_s$s
}}
```

### 8-3. 결과표 (7일 차)

| 입력 | AP (평균 ± 표준편차, seed 3) | 정밀도 | 재현율 | F1 | 세션별 AP 최솟값 |
|---|---|---|---|---|---|
| single | | | | | |
| stack2 | | | | | |
| stack3 | | | | | |

- 차이가 seed 편차, 세션 간 편차보다 큰가? 01장 6-2처럼 **세션 단위 짝지은 부트스트랩**으로 (stack3 − single)의 구간을 구해 보라.
- 정밀도·재현율은 **검증에서 정한 문턱**으로 계산한 값이다. 문턱 규칙(F1 최대 / 정밀도 0.9 이상)을 명시한다.

---

## 9주 차 (2/15 ~ 2/21): 오류 분석, 추가 실험, 해석

### 9-1. 오류 분석 (1~2일 차, ★★)

`visualize.py`로 시험 세트의 **FN(놓친 것) 20개, FP(오탐) 20개**를 모아 보고 유형을 분류한다. 예: 별 바로 옆, 영상 가장자리, 아주 어두움, 빠른 이동, 정답 라벨이 이상함. 유형별 개수를 표로 만든다. 이 표가 보고서에서 가장 설득력 있는 부분이 된다.

### 9-2. 추가 실험 (하나만 고른다, 3~5일 차)

| 후보 | 확인하는 질문 |
|---|---|
| A. 별 정렬 후 스택 | 01장 5-3 ICP로 과거 프레임을 현재에 맞추면 스택 효과가 커지나? (12월 결론과 같은가?) |
| B. 입력 해상도 256 vs 640 | 업스케일이 작은 표적 재현율을 올리나? 3프레임 효과와 해상도 효과 중 어느 쪽이 큰가? |
| C. 매칭 반경 r = 2, 3, 5 px | 결론이 평가 기준에 따라 바뀌나? |
| D. 차영상 채널 | (t, t − t₋₁, t − t₋₂)처럼 차이를 채널로 넣으면? |

<details><summary>A 힌트</summary>

`dust_to_yolo.py`에서 과거 프레임을 채널로 쌓기 직전에 변환을 적용한다. 밝은 점 추출(01장 2-2) → ICP(01장 5-3) → `scipy.ndimage.affine_transform`으로 과거 영상 이동. 정렬 품질(잔차 중앙값 px)을 프레임마다 기록해서 정렬이 실패한 창을 따로 셀 것.
</details>

### 9-3. 해석 4칸 + 12월 결과와 비교 (6~7일 차)

[해석 습관](../00-habits/README.md) 양식으로 내 프로젝트를 "남의 논문"처럼 평가한다. 그다음 12월 `rso_alignment_v1` README를 열고, 경향이 같은 점·다른 점·다른 이유(모델, 매칭 기준, 정렬)를 3줄씩 적는다.

---

## 실험 기록표 (`experiments.csv`로 관리)

| 날짜 | 이름 | 입력 | 모델 | imgsz | epoch | seed | val AP | test AP | test P | test R | 문턱(val) | 메모 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

메모 칸에는 "왜 이 실험을 했고 결과가 예상과 같았나"를 한 줄로 쓴다. 사이드 A(MLOps)를 하면 이 표를 MLflow가 대신 채워 준다.

## 자주 하는 실수 체크리스트

- [ ] 스택 입력인데 색조(hue)·채도 증강을 켰다 → 시간 채널이 섞인다 (`train_yolo.py`는 꺼 둠)
- [ ] 세 입력 방식의 평가 프레임 집합이 다르다 → 공정 비교 아님 (`dust_to_yolo.convert()`의 `common=True` 기본값 유지)
- [ ] 시험 세트로 문턱이나 체크포인트를 골랐다
- [ ] MOT frame(1부터)과 파이썬 인덱스(0부터)를 섞었다
- [ ] 1초 간격이 깨진 곳에서 스택을 만들었다
- [ ] Ultralytics의 mAP50(IoU 0.5)과 내 중심 거리 AP를 같은 것처럼 비교했다
- [ ] seed 하나 결과로 결론을 냈다
- [ ] 숫자만 보고 영상은 한 번도 안 봤다
