# 사이드 A. MLOps 맛보기: Git, 실험 기록(MLflow / W&B), Docker

> 언제: 본 트랙이 일찍 끝난 날, 또는 주말. 총 6~8시간이면 충분하다.
> 목표: "내 실험을 3개월 뒤의 나와 남이 다시 돌릴 수 있게" 만드는 최소한의 도구 세 가지를 써 본다. 깊게 파지 않는다.

| 순서 | 주제 | 추천 시점 | 시간 |
|---|---|---|---|
| A1 | Git 브랜치·커밋 습관 | 1주 차 (지금부터 매일) | 1시간 + 매일 |
| A2 | MLflow로 실험 기록 | 4주 차 (02장 끝날 때) | 2시간 |
| A3 | W&B로 딥러닝 학습 곡선 기록 (선택) | 6주 차 | 1시간 |
| A4 | Docker로 실행 환경 고정 | 10주 차 (보고서 정리 때) | 2~3시간 |

---

## A1. Git: 매일 쓰는 최소한

이 저장소가 이미 Git 저장소다. 공부 기록도 여기에 커밋한다.

```powershell
git switch -c study/week01          # 주마다 브랜치 하나
git add ml-winter-study/study-log.md ml-winter-study/01-python-math/my_*.py
git commit -m "01장 2절: NumPy 국소 최댓값 검출 연습"
git push -u origin study/week01
```

규칙:
- **커밋 메시지는 "무엇을 왜"** 한 줄. "update", "수정" 금지.
- 하루 한 번 이상 커밋. 커밋 기록이 곧 공부 기록이다.
- 실험 결과(숫자)가 바뀌는 코드 수정은 **수정 하나당 커밋 하나**. 그래야 "어느 수정 때문에 AP가 올랐나"를 되짚을 수 있다.
- 커밋하면 안 되는 것: 데이터, 가중치(`*.pt`), `runs/`, `mlflow.db`, API 키. `.gitignore`에 넣어 둔다(이 폴더의 `.gitignore` 참고).
- 주말마다 GitHub에서 Pull Request를 만들어 한 주 동안 한 것을 스스로 리뷰하고 main에 합친다. PR 설명에 "이번 주 배운 것 3줄"을 쓴다.

**연습 A1 ★**: `git log --oneline`으로 지난 1주 커밋을 보고, 메시지만으로 무엇을 했는지 알 수 있는지 점검하라. 모르겠는 커밋이 있으면 다음 주 메시지 규칙을 고친다.

---

## A2. MLflow: 실험 기록 자동화

04장의 `experiments.csv`를 손으로 채우다 보면 빠뜨리는 칸이 생긴다. MLflow는 **파라미터, 지표, 그림, 모델 파일**을 실행마다 자동으로 저장하고 웹 화면에서 비교하게 해 준다. 내 PC에서만 돌고 계정이 필요 없다.

```powershell
pip install mlflow
python ml-winter-study\side-a-mlops\code\mlflow_sweep.py
cd ml-winter-study\side-a-mlops\code
mlflow ui --backend-store-uri sqlite:///mlflow.db     # http://127.0.0.1:5000
```

`code/mlflow_sweep.py`는 02장 로지스틱 회귀를 규제 세기 4개로 돌리며 기록한다. 핵심은 세 줄이다.

```python
with mlflow.start_run(run_name="..."):
    mlflow.log_params({...})      # 바꾼 설정
    mlflow.log_metrics({...})     # 결과 숫자
```

**연습 A2 ★★**: 04장 `predict_and_eval.py` 끝에 MLflow 기록을 붙여라. 기록할 것: 입력 모드, seed, imgsz, epoch, 문턱, val/test AP·정밀도·재현율, 그리고 `test_by_session.csv`를 `mlflow.log_artifact`로. 그다음 MLflow 화면에서 single/stack3 실행을 골라 비교 화면을 캡처한다.

> Ultralytics는 MLflow가 설치되어 있으면 학습 지표를 자동으로 기록하기도 한다. 자동 기록과 내 기록이 겹치면 헷갈리므로, 처음에는 `yolo settings mlflow=False`로 끄고 내 기록만 남기는 것을 권한다.

---

## A3. Weights & Biases (선택)

W&B는 같은 일을 클라우드에서 한다. 장점은 학습 곡선이 실시간으로 웹에 그려지고 어디서나 볼 수 있다는 것, 단점은 계정이 필요하고 데이터가 외부 서버로 간다는 것. 학생 무료 요금제가 있다(가입 시 확인).

```python
import wandb
wandb.init(project="ml-winter", config={"lr": 2e-3, "epochs": 8})
for epoch in range(8):
    ...
    wandb.log({"train_loss": loss, "val_acc": acc})
wandb.finish()
```

**연습 A3 ★**: 03장 `ex03_cnn_patches.py`의 epoch 루프에 위 세 줄을 넣고, lr 두 가지를 돌려 W&B 화면에서 곡선을 겹쳐 보라. MLflow와 비교해 어느 쪽이 내 작업에 맞는지 한 줄로 적는다.

---

## A4. Docker: "내 컴퓨터에선 되는데"를 없애기

Docker 이미지는 OS + 파이썬 + 라이브러리 버전을 통째로 고정한다. 보고서 저장소를 남이 재현할 때 가장 확실한 방법이다.

준비: Windows에 Docker Desktop 설치(WSL2 백엔드).

`code/Dockerfile`은 02장 예제를 CPU에서 돌리는 최소 예시다.

```powershell
# 저장소 최상단에서
docker build -t ml-winter -f ml-winter-study/side-a-mlops/code/Dockerfile .
docker run --rm ml-winter
```

> 이 Dockerfile은 교재 작성 환경에 Docker 데몬이 없어서 **빌드까지 확인하지 못했다.** 직접 빌드해 보고, 에러가 나면 메시지를 읽고 고치는 것까지가 연습이다.

알아 둘 개념:
- `FROM`: 시작 이미지. `python:3.12-slim`처럼 **버전을 고정**한다.
- `RUN pip install ...`: 라이브러리 설치. 실전에서는 `requirements.txt`를 `COPY`한 뒤 설치하고, 버전까지 고정한다.
- `COPY`: 코드 넣기. 데이터는 넣지 말고 실행할 때 `-v 내PC경로:/data`로 연결한다.
- GPU 학습 컨테이너는 NVIDIA Container Toolkit이 필요해서 Windows에서 설정이 까다롭다. **이번 방학에는 CPU 평가 재현까지만** 목표로 한다.

**연습 A4 ★★**: 05장 보고서 저장소용 Dockerfile을 만들어라. 목표: `docker run -v <DUST경로>:/data -v <가중치경로>:/weights 이미지` 한 줄로 `predict_and_eval.py`가 돌고 결과표가 나온다. README의 "재현 방법"에 이 명령을 추가한다.

---

## 정리: 이번 방학에 MLOps에서 가져갈 것

1. 모든 실험은 **코드 커밋 + 설정 + 결과**가 한 묶음으로 남는다.
2. 숫자를 손으로 옮겨 적지 않는다.
3. 남의 컴퓨터에서도 돈다는 것을 직접 확인한다.

더 깊은 주제(데이터 버전 관리 DVC, CI 테스트, 모델 서빙)는 2학기 이후로 미룬다.
