"""분야별(코딩 / ML / 해석) 교재 PDF. 주차별 교재의 절을 분야 기준으로 다시 묶는다.

실행:  python tools/build_area_pdfs.py --fonts <폰트폴더> --out pdf
(build_pdfs.py와 같은 준비물 필요)
"""
import argparse
import html
import re
from pathlib import Path
from playwright.sync_api import sync_playwright
from build_pdfs import ROOT, css, md_to_html, code_html, cover, render


def read(folder):
    return (ROOT / folder / "README.md").read_text(encoding="utf-8")


def section(folder, heading_prefix, level=2):
    """README에서 '#'*level + ' ' + heading_prefix 로 시작하는 절을 다음 같은 수준 이하 제목 전까지 잘라 온다.
    코드 블록 안의 '#' 줄은 제목으로 보지 않는다."""
    lines, out, on, fence = read(folder).splitlines(), [], False, False
    for ln in lines:
        if ln.lstrip().startswith(("```", "~~~")):
            fence = not fence
        m = None if fence else re.match(r"^(#{1,6}) (.*)", ln)
        if m and on and len(m.group(1)) <= level:
            break
        if m and not on and len(m.group(1)) == level and m.group(2).startswith(heading_prefix):
            on = True
        if on:
            out.append(ln)
    if not out:
        raise ValueError(f"{folder}: '{heading_prefix}' 절을 찾지 못함")
    return "\n".join(out)


def whole(folder, drop_title=True):
    t = read(folder)
    return re.sub(r"^# .*\n", "", t, count=1) if drop_title else t


def summaries():
    """각 장의 '내 말로 정리' 질문을 장·절 이름과 함께 모은다."""
    out = []
    for folder, name in [("01-python-math", "01장"), ("02-ml-basics", "02장"), ("03-deep-learning", "03장")]:
        sec_title = None
        lines, fence, grab = read(folder).splitlines(), False, False
        buf = []
        for ln in lines + ["## END"]:
            if ln.lstrip().startswith("```"):
                fence = not fence
            if not fence and ln.startswith("## "):
                if buf:
                    out.append(f"### {name} · {sec_title}\n\n" + "\n".join(buf)); buf = []
                sec_title, grab = ln[3:].strip(), False
                continue
            if not fence and ln.startswith("### "):
                grab = ln.startswith("### 내 말로 정리"); continue
            if grab and ln.strip() and not ln.startswith("---"):
                buf.append(ln)
    return "\n\n".join(out)


def part(title, md):
    return f'<div class="part"><h1>{html.escape(title)}</h1></div>' + md_to_html(md)


def codes(paths, heading="부록. 예제 코드 전문"):
    s = f'<div class="part"><h1>{html.escape(heading)}</h1><p>공부할 때는 복사하지 말고 직접 타이핑한다.</p></div>'
    for p in paths:
        s += f'<div class="file"><h3>{html.escape(str(p.relative_to(ROOT)))}</h3>{code_html(p)}</div>'
    return s


def files(folder, names):
    return [ROOT / folder / n for n in names]


INTRO_CODING = """
# 이 교재를 쓰는 법

**코딩 실력**은 "읽을 수 있다"가 아니라 **"빈 파일에서 쓸 수 있다"**로 잰다. 이 교재는 주차별 교재에서 코딩 기술에 해당하는 절만 모았다.

| 파트 | 원래 위치 | 언제 |
|---|---|---|
| 1. Python 데이터 도구 (기본 문법, NumPy, Pandas, Matplotlib) | 01장 1~4절 | 1~2주 |
| 2. PyTorch 코딩 (텐서, 학습 루프, 빈 파일 도전) | 03장 1·2절, 종합 문제 | 5~6주 |
| 3. 프로젝트 코드 읽고 쓰기 | 04장 코드 설명, 8-1 | 7~8주 |
| 4. 개발 도구 (Git, MLflow, Docker) | 사이드 A | 매일 / 여유 시간 |
| 5. API와 에이전트 코딩 | 사이드 B | 4주 이후 |

## 코딩 연습 규칙

1. 예제는 **타이핑**한다. 복사·붙여넣기 금지. 값 하나를 바꿔서 다시 실행한다.
2. 에러가 나면 **마지막 줄부터** 읽는다. 에러 종류(TypeError, IndexError …)와 줄 번호를 먼저 본다.
3. 모르는 값은 `print(x.shape, x.dtype, x[:3])`로 찍는다. 짐작하지 않는다.
4. 30분 막히면 질문을 3줄로 쓴다(하려던 것 / 해 본 것 / 예상과 다른 것). 그래도 안 풀리면 AI에게 **힌트만** 요청한다.
5. 매 장 끝에 예제를 닫고 **기억으로 다시 쓴다.** 막힌 곳을 `study-log.md`에 적는다. 그 목록이 다음 주 복습 목록이다.

## 자기 점검 (방학 끝에 전부 '예'가 목표)

- [ ] for 문 없이 NumPy로 거리 행렬, 국소 최댓값, 불리언 마스크를 만든다
- [ ] Pandas groupby + diff로 물체별 이동량을 구한다
- [ ] Matplotlib으로 영상 위에 검출 결과를 그린다
- [ ] PyTorch Dataset / DataLoader / 학습 루프 / 검증 / 저장을 빈 파일에서 쓴다
- [ ] 평가 지표(정밀도·재현율·AP)를 라이브러리 없이 구현한다
- [ ] 매일 의미 있는 메시지로 Git 커밋을 한다
"""

INTRO_ML = """
# 이 교재를 쓰는 법

**ML 실력**은 "모델 이름을 안다"가 아니라 **"이 점수를 믿어도 되는지 설명할 수 있다"**로 잰다. 이 교재는 주차별 교재에서 ML 개념과 실험 설계에 해당하는 절을 순서대로 모았다.

| 파트 | 원래 위치 | 언제 |
|---|---|---|
| 1. ML에 필요한 수학 (선형대수, 확률·통계) | 01장 5·6절 | 2주 |
| 2. ML 기본 (회귀, 과적합, 분류 지표, 교차검증, 모델 비교) | 02장 전체 | 3~4주 |
| 3. 딥러닝 (CNN, 증강, 학습 진단) | 03장 3·4절 | 5~6주 |
| 4. 실전 프로젝트 (DUST RSO 검출) | 04장 전체 | 7~9주 |

## 이 교재 전체를 꿰는 질문 다섯 개

1. 학습/검증/시험은 어떻게 나눴고, 시험 데이터로 무언가를 고르지 않았나?
2. 지표는 무엇이고, TP는 어떤 기준으로 정했나? (문턱, IoU, 중심 거리)
3. 기준선은 무엇이고, 비교 조건은 같은가?
4. 차이가 seed·세션 간 편차보다 큰가?
5. 입력에 그 정보가 애초에 들어 있나? (03장 3-3: 1프레임 vs 2프레임)
"""

INTRO_INTERP = """
# 이 교재를 쓰는 법

**해석 실력**은 "요약할 수 있다"가 아니라 **"주장과 근거 사이의 빈틈을 찾을 수 있다"**로 잰다. 이 교재는 해석 습관 양식, 결과를 읽는 데 필요한 통계 감각, 실험 결과를 해석하는 과제, 보고서 쓰기, AI 출력 검증을 한 권으로 모았다.

| 파트 | 원래 위치 | 언제 |
|---|---|---|
| 1. 해석 습관: 주장 / 근거 / 한계 / 질문 | 00 | 매주 논문 1편 |
| 2. 숫자를 읽는 통계 감각 (베이즈, 부트스트랩) | 01장 6절 | 2주 |
| 3. 점수를 의심하는 법 (지표, 누수, 모델 비교) | 02장 3~5절 | 3~4주 |
| 4. 내 실험 결과 해석하기 | 04장 일부 | 7~9주 |
| 5. 결과를 글로 쓰기 | 05장 | 10주 |
| 6. AI 출력을 검증하기 | 사이드 B 일부 | 4주 이후 |
| 부록. 장별 "내 말로 정리" 질문 모음 | 01~03장 | 매주 복습 |

ML 교재와 겹치는 절이 있다. 여기서는 **"이 숫자를 믿어도 되나?"**라는 관점으로 다시 읽는다.

## 매주 해석 루틴 (60~90분, 주 1회)

1. 그 주 읽기 목록의 논문 1편 또는 내 실험 결과 1개를 고른다.
2. 4칸 양식을 **AI 없이** 채운다. 숫자는 반드시 원문 표에서 옮긴다.
3. 결과 해석 체크리스트(1파트)로 한계 칸을 점검한다.
4. 다 쓴 뒤에만 AI에 물어보고, 내 생각과 다른 점을 원문으로 확인한다.
5. 지난주 기록을 다시 읽고 틀린 곳에 줄을 긋는다.

## 해석 문장 점검표 (결과 한 문장을 쓸 때마다)

- [ ] **비교**: 무엇과 비교했나 (기준선)
- [ ] **크기**: 얼마나 다른가 (숫자와 단위)
- [ ] **불확실성**: seed·세션 편차, 구간
- [ ] **예외**: 반대로 나온 경우
- [ ] **이유**: 왜 그런지, 그리고 그게 추정인지 확인된 것인지
"""


def build(fonts, out_dir, chromium=None):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    style = css(fonts)

    coding = cover("코딩", "코딩 실력 교재", "Python · NumPy · Pandas · Matplotlib · PyTorch · Git · API", "분야별 교재")
    coding += md_to_html(INTRO_CODING)
    coding += part("파트 1. Python 데이터 도구", "\n\n".join(section("01-python-math", p) for p in ["1.", "2.", "3.", "4."]))
    coding += part("파트 2. PyTorch 코딩", "\n\n".join([section("03-deep-learning", "1."), section("03-deep-learning", "2."),
                                                      section("03-deep-learning", "종합 문제")]))
    coding += part("파트 3. 프로젝트 코드 읽고 쓰기", section("04-dust-rso-project", "코드") + "\n\n" +
                   section("04-dust-rso-project", "8-1", level=3))
    coding += part("파트 4. 개발 도구: Git, MLflow, W&B, Docker", whole("side-a-mlops"))
    coding += part("파트 5. API와 에이전트 코딩", whole("side-b-agent"))
    coding += codes(files("01-python-math/examples", ["ex01_python_basics.py", "ex02_numpy.py", "ex03_pandas.py", "ex04_matplotlib.py"])
                    + files("03-deep-learning/examples", ["ex01_tensor_autograd.py", "ex02_mlp_training_loop.py"])
                    + files("04-dust-rso-project/code", ["dust_io.py", "dust_to_yolo.py", "visualize.py"])
                    + files("side-a-mlops/code", ["mlflow_sweep.py", "Dockerfile"])
                    + files("side-b-agent/code", ["llm.py", "pdf_tools.py", "b1_first_call.py", "b2_compare_notes.py", "b3_agent_search.py"]))
    coding_sol = cover("코딩", "코딩 실력 교재 — 풀이", "01장 1~4절, 03장 1·2절", "풀이집")
    coding_sol += md_to_html("# 먼저 읽을 것\n\n> 연습문제를 최소 30분 혼자 붙잡은 뒤에 연다. 본 다음에는 닫고 기억으로 다시 쓴다.")
    coding_sol += codes(files("01-python-math/solutions", ["sol_ch1.py", "sol_ch2.py", "sol_ch3.py", "sol_ch4.py"])
                        + files("03-deep-learning/solutions", ["sol_ch1.py", "sol_ch2.py"]), "풀이 코드")

    ml = cover("ML", "머신러닝 실력 교재", "수학 → ML 기본 → 딥러닝 → DUST 프로젝트", "분야별 교재")
    ml += md_to_html(INTRO_ML)
    ml += part("파트 1. ML에 필요한 수학", section("01-python-math", "5.") + "\n\n" + section("01-python-math", "6."))
    ml += part("파트 2. ML 기본", whole("02-ml-basics"))
    ml += part("파트 3. 딥러닝: CNN과 학습 진단", section("03-deep-learning", "3.") + "\n\n" + section("03-deep-learning", "4."))
    ml += part("파트 4. 실전 프로젝트: DUST RSO 검출", whole("04-dust-rso-project"))
    ml += codes(files("01-python-math/examples", ["ex05_linear_algebra.py", "ex06_probability.py"])
                + sorted((ROOT / "02-ml-basics/examples").glob("*.py"))
                + files("03-deep-learning/examples", ["patches.py", "ex03_cnn_patches.py", "ex03_cnn_helpers.py", "ex04_augmentation.py"])
                + files("04-dust-rso-project/code", ["make_fake_dust.py", "train_yolo.py", "metrics.py", "predict_and_eval.py"]))
    ml_sol = cover("ML", "머신러닝 실력 교재 — 풀이", "01장 5·6절, 02장, 03장 3·4절", "풀이집")
    ml_sol += md_to_html("# 먼저 읽을 것\n\n> 연습문제를 최소 30분 혼자 붙잡은 뒤에 연다. 풀이 코드 안의 **해석 주석**이 코드보다 중요하다.")
    ml_sol += codes(files("01-python-math/solutions", ["sol_ch5.py", "sol_ch6.py"])
                    + files("02-ml-basics/solutions", ["sol_ch1.py", "sol_ch3.py", "sol_ch4.py"])
                    + files("03-deep-learning/solutions", ["sol_ch3.py", "sol_ch3_stack.py", "sol_ch4.py"]), "풀이 코드")

    it = cover("해석", "논문·결과 해석 실력 교재", "주장 · 근거 · 한계 · 질문", "분야별 교재")
    it += md_to_html(INTRO_INTERP)
    it += part("파트 1. 해석 습관", whole("00-habits"))
    it += part("파트 2. 숫자를 읽는 통계 감각", section("01-python-math", "6."))
    it += part("파트 3. 점수를 의심하는 법", "\n\n".join(section("02-ml-basics", p) for p in ["0.", "3.", "4.", "5."]))
    it += part("파트 4. 내 실험 결과 해석하기", "\n\n".join([
        section("04-dust-rso-project", "연구 질문"), section("04-dust-rso-project", "7-1", 3),
        section("04-dust-rso-project", "8-3", 3), section("04-dust-rso-project", "9-1", 3),
        section("04-dust-rso-project", "9-3", 3), section("04-dust-rso-project", "자주 하는 실수")]))
    it += part("파트 5. 결과를 글로 쓰기", whole("05-report"))
    it += part("파트 6. AI 출력을 검증하기", "\n\n".join(section("side-b-agent", p) for p in ["이 사이드 트랙의 방향", "B2.", "B4."]))
    it += part("부록. 장별 '내 말로 정리' 질문 모음", "매 장을 마치고 아래 질문에 AI 없이 답한다. 2주에 한 번 전부 다시 답해 보고, 답이 달라진 곳을 표시한다.\n\n" + summaries())

    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=chromium) if chromium else p.chromium.launch()
        page = br.new_page()
        for name, body, title in [("분야별-1-코딩.pdf", coding, "코딩 실력 교재"), ("분야별-1-코딩-풀이.pdf", coding_sol, "코딩 풀이"),
                                  ("분야별-2-ML.pdf", ml, "머신러닝 실력 교재"), ("분야별-2-ML-풀이.pdf", ml_sol, "ML 풀이"),
                                  ("분야별-3-해석.pdf", it, "논문·결과 해석 실력 교재")]:
            render(page, body, style, out / name, title); print("완료:", name)
        br.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", default=None); ap.add_argument("--out", default=str(ROOT / "pdf"))
    ap.add_argument("--chromium", default=None)
    a = ap.parse_args()
    build(a.fonts, a.out, a.chromium)
