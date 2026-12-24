# 교과서 3권

주차별 교재(01~05장)가 "따라 하는 실습서"라면, 이 폴더는 원리부터 설명하는 **교과서**다. 장마다 학습 목표 → 본문(정의·정리·유도·예제) → 요약 → 연습문제(★~★★★) → 더 읽을거리 순서이고, 풀이는 해답집으로 분리했다.

| 권 | 제목 | 장 | 다루는 것 |
|---|---|---|---|
| 1 | 공학도를 위한 과학계산 프로그래밍 | 12 | 파이썬 객체 모델, 자료구조, NumPy 메모리 모델·벡터화, Pandas, Matplotlib, PyTorch, 디버깅·테스트·재현성, Git, LLM API |
| 2 | 머신러닝: 원리에서 객체 검출까지 | 12 | ERM, 선형대수(최소제곱·SVD·Kabsch/ICP), 확률·MLE, 선형/로지스틱 회귀, 편향–분산·규제, P/R/AP, 교차검증·누수, 트리·앙상블, 역전파, CNN, 객체 검출과 다중 프레임 |
| 3 | 연구 결과를 읽고 쓰는 법 | 10 | 주장의 종류와 강도, 논문 읽기, 주장–근거–한계–질문, 실험 설계, 지표, 불확실성, 함정, 그림·표, AI 출력 검증, 결과 쓰기와 DUST 사례 |

PDF는 [`../pdf/`](../pdf/)의 `교과서1-…pdf` ~ `교과서3-해답집.pdf`.

## 다시 만들기

```bash
pip install markdown pymdown-extensions pygments playwright
python figures/make_figures.py --font <NotoSansKR-Regular.ttf 경로>      # 그림 20개
python build_textbooks.py --fonts <한글 폰트 폴더> --out ../pdf
```

폰트 폴더에는 `NotoSansKR-400.ttf`, `NotoSansKR-700.ttf`, `NanumGothicCoding-400.ttf`, `NanumGothicCoding-700.ttf`가 있어야 한다. 수식은 `assets/`의 KaTeX(오프라인)로 렌더링한다. 교과서 2의 제목 글꼴은 `NotoSerifKR-600.ttf`, `NotoSerifKR-700.ttf`(없으면 고딕으로 대체)이고, 교과서 2만 `build_textbooks.py`의 `THEME_JOURNAL` 테마(절차·흔한 실수·MATLAB 비교·곁가지·코드 조각 상자)를 쓴다.
