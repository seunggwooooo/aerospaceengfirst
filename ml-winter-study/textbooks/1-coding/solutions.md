# 해답집 사용법

이 해답집은 『공학도를 위한 과학계산 프로그래밍』의 장말 연습문제 풀이다. 코드 문제는 핵심 부분과 확인할 결과를 실었다. 실행 시간처럼 컴퓨터마다 다른 값은 대략의 범위만 적었다.

- 먼저 최소 30분은 혼자 풀어 본다.
- 해답을 읽은 뒤에는 덮고 **빈 파일에서 다시** 쓴다.
- ★★★ 문제는 정답이 하나가 아니다. "이 정도를 확인했으면 충분하다"는 기준을 적었다.

# 제1장 해답

**1.1** 가상환경 안에서는 `python -c "import numpy; print(numpy.__file__)"`가 `.venv/` 아래 경로를 출력한다. `deactivate` 후 시스템 파이썬에 NumPy가 없으면 `ModuleNotFoundError: No module named 'numpy'`가 난다. 패키지는 **파이썬 실행 파일마다** 따로 설치된다는 뜻이다. 어느 파이썬이 실행되는지는 `which python`(Windows는 `where python`)으로 확인한다.

**1.2**
```python
import math
MU = 3.986004418e14            # m^3/s^2
R_E = 6_378_137.0              # m
def period_min(alt_km):
    r = R_E + alt_km * 1e3
    return 2 * math.pi * math.sqrt(r**3 / MU) / 60
print(period_min(420))         # 약 92.8분
```

**1.3** (a) `TypeError`: 필수 인자 `r`을 넘기지 않았다. (b) `ValueError: math domain error`: `math.sqrt`는 음수를 받지 않는다(`cmath.sqrt`는 복소수를 돌려준다). (c) `IndexError`: 길이 3 리스트의 마지막 인덱스는 2다.

**1.4** 보통 NumPy가 수십~백 배 빠르다. 파이썬 `for`는 원소마다 인터프리터가 자료형을 확인하고 객체를 만들지만, NumPy는 같은 자료형이 연속으로 놓인 메모리를 컴파일된 C 반복문으로 한 번에 처리한다(원리 1.1). 시간을 잴 때 첫 실행은 빼거나 여러 번 재서 최솟값을 쓴다.

**1.5** 셀을 지워도 변수는 커널 메모리에 남아 다른 셀이 계속 동작한다. 커널을 재시작하고 위에서부터 실행하면 `NameError`가 난다. 노트북의 결과를 믿으려면 "재시작 후 전체 실행(Restart & Run All)"이 통과해야 한다.

# 제2장 해답

**2.1** 출력은 `[1, 2, 3] [1, 2]`, 그다음 `[1, 2, 3] [1, 2, 3]`. `a + [3]`은 새 리스트를 만들어 이름 `a`를 옮겨 붙이므로 `b`는 옛 리스트를 계속 가리킨다. `c += [3]`은 리스트의 `__iadd__`(제자리 확장)를 호출하므로 `c`와 `d`가 가리키는 **같은 객체**가 바뀐다.

**2.2** `[[1, 0, 0], [1, 0, 0]]`. 바깥 `* 2`는 안쪽 리스트를 복사하지 않고 **같은 객체를 두 번** 담는다. 올바른 방법: `[[0] * 3 for _ in range(2)]`.

**2.3**
```python
def absdiff(a, b):
    a16, b16 = a.astype(np.int16), b.astype(np.int16)
    return np.abs(a16 - b16).astype(np.uint8)
```
`np.abs(a - b)`는 `uint8` 뺄셈에서 음수가 256을 더한 값으로 감겨(예: 10 − 20 = 246) 틀린 결과를 준다. 대안: `np.maximum(a, b) - np.minimum(a, b)`(자료형을 바꾸지 않고도 안전).

**2.4** `False`. 0.1은 2진수로 정확히 표현되지 않아 더할 때마다 반올림 오차가 쌓인다(합 0.9999999999999999). `math.fsum`은 오차를 추적해 보정하므로 `1.0`을 돌려준다. 실수 비교는 `math.isclose`/`np.isclose`로 한다.

**2.5** `float64`에서는 0.2999999998로 거의 0.3이 나오지만, `float32`에서는 0.5가 나온다. 7,000,000 근처에서 `float32`가 표현할 수 있는 값의 간격이 0.5 m이므로 7,000,000.3이 7,000,000.5로 반올림되기 때문이다. 유효숫자 약 7자리를 7,000,000이 다 써 버린 것이다. 위치는 `float64`로 다루고, 큰 값끼리 빼야 하면 `float64`에서 차이를 먼저 구한다.

# 제3장 해답

**3.1** 0 → 아음속, 0.8 → 천음속, 1.2 → 초음속, 5.0 → 극초음속(5.0 이상 분기). $0.8 \le M \le 1.2$로 바꾸려면 `elif mach < 1.2:`를 `elif mach <= 1.2:`로 고친다. 0.8은 이미 `mach < 0.8`에서 걸리지 않으므로 천음속이다.

**3.2** 반복 횟수를 함께 돌려주게 하면, $e = 0$에서는 1~2회, $e = 0.5$에서 4~5회, $e = 0.9$에서 6~10회, $e = 0.99$이고 $M$이 0 근처이면 수십 회 이상 또는 발산할 수 있다. $e$가 1에 가까우면 $f'(E) = 1 - e\cos E$가 $E \approx 0$에서 0에 가까워져 뉴턴 단계가 매우 커지기 때문이다. 초기값을 $E_0 = \pi$(또는 $M + e\sin M$)로 두면 안정적이다.

**3.3**
```python
def bisect(f, a, b, tol=1e-6):
    fa, fb = f(a), f(b)
    if fa * fb >= 0:
        raise ValueError("f(a)와 f(b)의 부호가 달라야 한다")
    # 불변식: f(a)와 f(b)의 부호가 다르다 → [a, b] 안에 근이 있다
    while b - a > tol:
        m = (a + b) / 2; fm = f(m)
        if fa * fm <= 0: b, fb = m, fm
        else: a, fa = m, fm
    return (a + b) / 2
```
대류권 공식만 쓰면 $\rho/\rho_0 = (T/T_0)^{g/(LR) - 1} = 0.5$에서 약 6.6 km다.

**3.4**
```python
def add_bad(x, acc=[]):
    acc.append(x); return acc
add_bad(1); print(add_bad(2))      # [1, 2]  ← 이전 호출의 값이 남음
def add_good(x, acc=None):
    if acc is None: acc = []
    acc.append(x); return acc
```
기본값은 함수를 **정의할 때 한 번** 만들어져 모든 호출이 공유한다.

**3.5** 판단 기준: (1) 독스트링에 입력 형식("이름,고도km"), 출력(`(목록, 경고 목록)`), 예외(입력 자체가 리스트가 아니면 `TypeError`)가 먼저 쓰여 있다. (2) 쉼표 개수가 틀린 줄, 고도가 숫자가 아닌 줄, 음수 고도를 각각 다른 경고 메시지로 처리한다. (3) 한 줄의 오류가 전체를 멈추지 않는다(`try/except ValueError`를 줄 단위로). (4) 경고에는 줄 번호와 원래 문자열이 들어 있다.

# 제4장 해답

**4.1** 리스트는 $O(n)$, 집합은 평균 $O(1)$이므로 보통 수천 배 차이가 난다. 집합은 해시 표로 값의 위치를 바로 계산한다.

**4.2**
```python
from collections import defaultdict
def tracks(rows):
    t = defaultdict(list)
    for f, i, x, y, w, h in rows:
        t[i].append((f, x + w / 2, y + h / 2))
    return {i: [(cx, cy) for _, cx, cy in sorted(v)] for i, v in t.items()}
```

**4.3** (10,10) → 정답 (11,10)까지 1 → TP. (50,52) → 남은 정답 (50,50)까지 2 → TP. (80,80) → 남은 정답 없음 → FP. 결과 `[True, True, False]`, FN 0.

**4.4** 예: 정답 G1=(0,0), G2=(4,0), 예측 P1=(2,0)(점수 높음), P2=(−1,0), $r = 2.5$. 탐욕: P1이 먼저 G1(거리 2)과 짝 → P2는 G2까지 5로 실패 → TP 1. 헝가리안: P1–G2(2), P2–G1(1) → TP 2. 헝가리안이 총 거리 최소의 짝을 찾지만, 검출 평가의 표준(VOC, COCO)은 **점수 순 탐욕**이다. "점수가 높은 예측이 먼저 정답을 차지한다"는 규칙이 점수의 의미를 평가에 반영하기 때문이다. 어느 쪽을 쓰든 명시하는 것이 중요하다.

**4.5** (b)는 x로 정렬한 뒤, 현재까지의 최소 거리 $\delta$보다 x 차이가 큰 점은 비교하지 않는 방법(또는 분할 정복)으로 $O(n\log n)$에 가깝다. $n = 10^4$에서 (a)는 수십 초, (b)는 1초 이하가 나와야 한다. 두 구현의 결과가 같은지 `assert`로 확인했다면 충분하다.

# 제5장 해답

**5.1**
```python
from pathlib import Path
files = list(Path(folder).rglob("*.png"))
sizes = [f.stat().st_size for f in files]
print(len(files), sum(sizes) / 1e6, max(files, key=lambda f: f.stat().st_size).name)
```

**5.2**
```python
import re
from datetime import datetime
PAT = re.compile(r"(\d{8}_\d{6})")
def gaps(names):
    ts = sorted((datetime.strptime(PAT.search(n).group(1), "%Y%m%d_%H%M%S"), n) for n in names)
    return [(a[1], b[1], (b[0] - a[0]).total_seconds())
            for a, b in zip(ts, ts[1:]) if (b[0] - a[0]).total_seconds() != 1]
```
`PAT.search`가 `None`이면(형식이 다른 이름) 에러가 나므로, 실제로는 걸러 내고 경고한다. DUST 파일 이름이 이 형식인지는 직접 확인해야 한다.

**5.3** UTF-8 파일을 CP949로 읽으면 `UnicodeDecodeError: 'cp949' codec can't decode byte ...`가 나거나 깨진 글자가 나온다. 반대도 `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xb0 ...` 형태다. 인코딩 확인: `file -i 파일`(리눅스/맥), `charset-normalizer` 패키지(`normalizer 파일`). 새로 만드는 파일은 항상 UTF-8로 쓴다.

**5.4** `matching.py`의 `if __name__ == "__main__":` 아래에 `assert greedy_match(...) == [True, True, False]`를 둔다. `python matching.py`로 실행하면 시험이 돌고, `from matching import greedy_match`로 가져오면 `__name__`이 `"matching"`이므로 시험이 실행되지 않는다.

**5.5**
```python
import argparse, math
p = argparse.ArgumentParser(description="원궤도 주기")
p.add_argument("--altitude", type=float, nargs="+", required=True)
p.add_argument("--unit", choices=["km", "m"], default="km")
a = p.parse_args()
for h in a.altitude:
    r = 6_378_137.0 + (h * 1e3 if a.unit == "km" else h)
    print(f"{h} {a.unit}: {2 * math.pi * math.sqrt(r**3 / 3.986004418e14) / 60:.1f} 분")
```

# 제6장 해답

**6.1** `int64`(8바이트), shape (2, 3, 4): strides = (3·4·8, 4·8, 8) = (96, 32, 8). `transpose(2, 0, 1)` 후 shape (4, 2, 3), strides (8, 96, 32). 전치는 strides의 순서만 바꾼다.

**6.2** 공유: `a[::2]`(기본 슬라이싱), `a.reshape(-1)`(연속 배열이면). 공유 안 함: `a[[0, 2]]`(정수 배열 인덱싱), `a[a > 3]`(불리언 인덱싱)은 복사본. `a.T.reshape(-1)`은 전치가 비연속이라 복사본을 만든다(`np.shares_memory`가 `False`).

**6.3** 중복 위치가 있으면 `img[ys, xs] += 1`은 한 번만 더해지고, `np.add.at`은 중복 횟수만큼 더한다. 히스토그램: `h = np.zeros(256, int); np.add.at(h, img.ravel(), 1)`; `np.array_equal(h, np.bincount(img.ravel(), minlength=256))`이 `True`여야 한다.

**6.4**
```python
t = np.percentile(img, 99.5)
ys, xs = np.nonzero(img > t)
coords_xy = np.column_stack([xs, ys])     # (x, y) 순서
```
`uint8`는 값이 256가지뿐이라 동점이 많아 정확히 0.5%가 아닐 수 있다. 이것이 왜 그런지 설명했으면 충분하다.

**6.5** N장 × 256 × 256 × 1바이트. 예: 878장이면 약 57.5 MB, `float32`면 4배인 약 230 MB. `stack[i-2:i+1]`은 첫 축 기본 슬라이싱이므로 **뷰**다(`np.shares_memory`가 `True`). 모델에 넣기 위해 `float32`로 바꾸는 순간 복사가 일어난다.

# 제7장 해답

**7.1** (4,3)+(3,) → (4,3). (4,3)+(4,) → 에러(오른쪽 끝 3 ≠ 4). (4,1)+(1,3) → (4,3). (2,1,5)+(3,1) → (2,3,5). (8,64,64)*(8,) → 에러(64 ≠ 8). 올바른 방법은 `(8,64,64) * w[:, None, None]`.

**7.2** `h[np.argmin(np.abs(rho / rho[0] - 0.5))]` ≈ 6.6 km. 이분법 결과와 격자 간격(11 m) 이내로 같아야 한다.

**7.3**
```python
D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
np.fill_diagonal(D, np.inf)
i, j = np.unravel_index(np.argmin(D), D.shape)
```
$N = 2000$이면 거리 행렬 400만 원소 × 8바이트 = 32 MB, 중간 배열 (N, N, 2)는 64 MB다. $N$이 더 크면 `scipy.spatial.cKDTree`를 쓴다.

**7.4** 반복문 버전은 모든 (y, x)에서 3×3 이웃의 최댓값과 비교한다. 경계는 벡터화 버전과 같게 `-inf` 패딩으로 처리해야 결과가 같다. `np.array_equal(loop_result, vec_result)`가 10장 모두 `True`이고, 벡터화가 수십 배 이상 빠르면 된다.

**7.5** 1) 두 별 목록 P, Q의 거리 행렬로 P의 각 점에 최근접 Q를 대응. 2) 교과서 2의 정리 2.3(Kabsch)으로 R, t 추정. 3) P를 변환해 1)로 돌아간다. 2°, 3 px처럼 작은 변환이면 3~5회 안에 회전 오차 0.01° 이하로 수렴한다. 대응이 없는 점(한 영상에만 있는 별)은 거리 문턱으로 제외해야 안정적이다.

# 제8장 해답

**8.1** 확인 기준: `describe()`에서 frame의 최솟값 1, 최댓값 50; 누락 프레임은 `per_frame = gt.groupby("frame").size()`의 길이가 50보다 작거나, `set(range(1, 51)) - set(gt.frame)`로 드러난다. 결측값을 일부러 넣었다면 `isna().sum()`과 `describe()`의 `count`가 줄어든 것으로 보인다.

**8.2** `df = pd.DataFrame({"v": range(5)})`에서 `df.loc[0:2]`는 3행(0, 1, 2), `df.iloc[0:2]`는 2행. 정렬 후(`df.sort_values("v", ascending=False)`) `loc[0:2]`는 인덱스 이름 0부터 2까지의 **현재 순서상** 구간이어서 빈 결과나 예상과 다른 행이 나온다. 위치로 다루려면 `reset_index(drop=True)`.

**8.3** `gt["speed"] = gt["step"] / gt["gap"]`. 누락 구간에서 `step`은 `gap`배로 크므로, 보정 전 평균은 보정 후보다 크게 나온다. 누락이 적으면 차이가 작고, 많을수록 커진다.

**8.4** 왼쪽 키 a 3행, 오른쪽 a 2행(다른 키 없음): inner 6행, left 6행, outer 6행. 왼쪽에만 있는 키 b가 1행 더 있으면 left·outer는 7행이 된다. `validate="one_to_one"`은 `MergeError`를 낸다(양쪽 모두 중복).

**8.5** (a)는 방법별 `groupby("method")["AP"].agg(["mean", "std"])`. (b)는 `pivot_table(index="seed", columns="method", values="AP")` 후 `stack3 - single`의 평균과 표준편차. seed마다 두 방법이 함께 좋아지거나 나빠지는 공통 변동이 있으면 (b)의 표준편차가 (a)보다 작다. 차이를 짝지으면 공통 변동이 상쇄되기 때문이다(교과서 3, 원리 6.2).

# 제9장 해답

**9.1** `fig, axs = plt.subplots(1, 3, sharey=True)`. 압력·밀도는 고도에 따라 거의 지수적으로 줄어 선형 축에서는 위쪽이 0에 붙어 보이지 않는다. 로그 축에서는 지수 감소가 직선에 가깝게 보여 고도 전체의 변화를 읽을 수 있다.

**9.2** 밝은 점은 화면에서 x = 3, y = 1(위에서 두 번째 행, 왼쪽에서 네 번째 열)에 나타나고, `ax.plot(3, 1, "r+")`가 그 픽셀의 **중심**에 찍힌다. 배열은 `[행, 열] = [y, x]`, 그림은 `(x, y)`.

**9.3** 좌표를 바꿔 그리면 박스가 표적이 없는 곳(대각선 대칭 위치)에 그려진다. 버그를 알아채기 쉬운 설계: (1) 정답과 예측을 다른 색으로 같은 그림에 겹친다, (2) 영상 가장자리 근처 표적처럼 비대칭인 예를 포함한다, (3) 박스 중심에 표적의 밝기 최댓값이 있는지 숫자로도 확인한다.

**9.4** (b)는 0.006 차이를 막대 길이 몇 배로 보이게 한다. 정직한 것은 (a)다. 점 + 오차 막대는 0에서 시작하지 않아도 되며(위치로 표현), 오차 막대가 차이를 해석할 기준을 준다. 셋 중 가장 많은 정보를 준다.

**9.5** 확인 기준: 위 패널에 학습·검증 손실 두 선과 범례, 아래 패널에 val_AP, 공유 x축(epoch), 최고 val_AP epoch의 세로선(`ax.axvline`), 축 이름과 단위, 함수가 파일로 저장하고 Figure를 닫음(`plt.close(fig)`). 점검표 8항목을 하나씩 체크한 목록을 함께 남겼으면 충분하다.

# 제10장 해답

**10.1** $\partial L/\partial x = 2r\cdot w = 2(1.5)(2) = 6$. `x = torch.tensor(3.0, requires_grad=True)`로 확인하면 `x.grad`가 6이다.

**10.2** 기울기가 누적되어 $t$번째 단계의 갱신량이 사실상 지금까지 기울기의 합이 된다. 손실이 처음 몇 단계는 줄다가 진동하며 커지고, 결국 발산한다(원리 10.1).

**10.3** 64×64 입력은 두 번 풀링 후 16×16이 되어 펼친 크기가 32·16·16 = 8192인데, `nn.Linear(32*8*8, ...)`는 2048을 기대하므로 `self.head`에서 "mat1 and mat2 shapes cannot be multiplied (N×8192 and 2048×2)" 에러가 난다. 고친 방법: `features` 끝에 `nn.AdaptiveAvgPool2d(1)`을 넣고 `head = nn.Linear(32, n_cls)`.

**10.4** 작은 묶음 과적합에서는 수백 단계 안에 학습 손실이 0 근처로 내려가야 한다. 라벨을 섞으면 학습 손실은 (외우면서) 천천히 내려가지만 검증 손실은 $\log 2 \approx 0.69$ 근처에 머물거나 올라간다. 입력과 정답의 관계가 없으면 일반화할 것이 없기 때문이다.

**10.5** `torch.manual_seed`만 고정하면 `DataLoader`의 섞기도 전역 난수 상태를 쓰므로 CPU에서는 대개 같은 결과가 나온다. 그러나 `num_workers > 0`, GPU 비결정적 연산이 있으면 미세하게 달라질 수 있다. `generator=torch.Generator().manual_seed(s)`와 `torch.use_deterministic_algorithms(True)`까지 고정하면 CPU에서는 완전히 같다. 보고는 seed 5개의 평균 ± 표준편차.

# 제11장 해답

**11.1** 오류 메시지의 4608 = 32 × 12 × 12. `SmallCNN`의 풀링 두 번은 크기를 1/4로 줄이므로 입력은 12 × 4 = 48. 확인: 48 → 풀링 → 24 → 풀링 → 12.

**11.2** x = −1이면 중심 `cx`가 작아져 0보다 작아질 수 있고 `assert`에서 멈춘다. 자르기 버전: 박스를 `[0, W]`, `[0, H]`로 자른 뒤(`x1 = max(x, 0)`, `x2 = min(x + w, W)`) 폭이 0 이하면 `None`을 돌려준다. 시험: `to_yolo_clip((-1, 10, 4, 4), 256, 256)`의 결과가 0~1 범위이고 폭이 3/256인지.

**11.3** 무작위 1000개에서 대부분 같지만, **같은 거리의 정답이 두 개**인 경우 반복문 구현은 리스트에서 먼저 나온 것을, 벡터화 구현은 `argmin`이 고른 것을 택해 짝이 달라질 수 있다. 시험에서는 동점 규칙을 명시하거나(인덱스가 작은 정답 우선) TP 개수만 비교한다.

**11.4**
```python
def test_ap_perfect():  assert average_precision([.9, .8], [1, 1], 2) == 1.0
def test_ap_empty():    assert average_precision([], [], 3) == 0.0
def test_ap_hand():     assert np.isclose(average_precision([.9, .8, .7, .6, .5], [1, 0, 1, 0, 1], 3), 34/45)
```
예측이 없을 때 함수가 에러 없이 0을 돌려주는지가 경계 조건의 핵심이다.

**11.5** 확인 기준: 새로 복제한 폴더에서 `pip install -r requirements.txt`와 README의 명령만으로 `metrics.json`의 숫자가 다시 나온다. 막힌 곳(데이터 경로, 빠진 패키지, 하드코딩된 절대 경로 등)을 모두 적고 README를 고쳤으면 충분하다.

# 제12장 해답

**12.1** `git switch --detach HEAD~1`로 과거 커밋을 둘러본 뒤 `git switch main`으로 돌아온다. `git diff HEAD~2`는 두 커밋 전과 현재 작업 폴더의 차이를 보인다.

**12.2** `<<<<<<< HEAD`부터 `=======`까지는 현재 브랜치의 내용, `=======`부터 `>>>>>>> 브랜치이름`까지는 합치려는 브랜치의 내용이다. 둘 중 하나를 고르거나 합쳐서 표시를 지우고 `git add` → `git commit`으로 해결한다.

**12.3** 확인 기준: `src/`에 함수, `scripts/`에 실행 진입점, `tests/`에 11장 시험이 있고 `pytest`가 통과한다. README에 설치·재현 명령이 있고, `.gitignore`에 데이터·결과·비밀이 들어 있다.

**12.4** 확인 실패의 흔한 원인: (1) 모델이 문장을 요약하거나 바꿔 말함, (2) 줄바꿈·하이픈·따옴표 차이, (3) 존재하지 않는 문장. (2)는 정규화를 개선해 해결하고, (1)과 (3)은 인용으로 쓰지 않는다.

**12.5** 확인 기준: `stop_reason`이 `"refusal"`이나 `"max_tokens"`면 처리, JSON 파싱 실패 시 한 번만 재시도, 결과에 인용 검증 결과(`{quote: True/False}`)를 함께 저장. 세 번 호출하면 핵심 주장은 대체로 비슷하지만 표현과 인용 문장이 달라질 수 있다. **같은 요청도 결과가 달라진다**는 것이 이 문제의 요점이다.
