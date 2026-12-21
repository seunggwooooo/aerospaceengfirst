"""교재 Markdown → PDF (휴대폰에서 읽기 좋은 A5 크기). Playwright(Chromium)로 인쇄한다.

실행:  python tools/build_pdfs.py --fonts <폰트폴더> --out pdf
  폰트폴더에 NotoSansKR-400/700.ttf, NanumGothicCoding-400/700.ttf 가 있으면 그걸 쓰고,
  없으면 시스템 폰트(맑은 고딕 등)를 쓴다.
필요: pip install markdown pygments playwright && playwright install chromium
"""
import argparse
import datetime
import html
import re
from pathlib import Path
import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer, get_lexer_by_name
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BOOKS = [
    ("00", "해석 습관: 주장 / 근거 / 한계 / 질문", "00-habits", "상시"),
    ("01", "Python·NumPy·Pandas·Matplotlib + 선형대수·확률", "01-python-math", "1~2주 · 12/21 ~ 1/3"),
    ("02", "ML 기본: 회귀, 분류, 과적합, 교차검증", "02-ml-basics", "3~4주 · 1/4 ~ 1/17"),
    ("03", "딥러닝 + PyTorch, CNN 이미지 분류", "03-deep-learning", "5~6주 · 1/18 ~ 1/31"),
    ("04", "DUST 데이터 RSO 검출 프로젝트", "04-dust-rso-project", "7~9주 · 2/1 ~ 2/21"),
    ("05", "GitHub README·보고서 정리", "05-report", "10주 · 2/22 ~ 2/28"),
    ("A", "사이드 A. MLOps 맛보기", "side-a-mlops", "여유 있을 때"),
    ("B", "사이드 B. 에이전트 개발 입문", "side-b-agent", "여유 있을 때"),
]
FMT = HtmlFormatter(style="friendly", cssclass="hl")


def css(font_dir):
    faces = ""
    if font_dir:
        fd = Path(font_dir).resolve()
        for fam, stem in [("BodyKR", "NotoSansKR"), ("CodeKR", "NanumGothicCoding")]:
            for w in (400, 700):
                f = fd / f"{stem}-{w}.ttf"
                if f.exists():
                    faces += f"@font-face{{font-family:{fam};src:url('{f.as_uri()}');font-weight:{w};}}\n"
    return faces + """
@page { size: A5; margin: 12mm 11mm 14mm 11mm; }
body { font-family: BodyKR, 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
       font-size: 9.6pt; line-height: 1.62; color: #1d1d1f; word-break: keep-all; overflow-wrap: anywhere; }
h1 { font-size: 15pt; border-bottom: 2px solid #2b5797; padding-bottom: 4px; margin-top: 0; }
h2 { font-size: 12.5pt; color: #2b5797; margin-top: 1.4em; break-after: avoid; }
h3 { font-size: 10.8pt; margin-top: 1.1em; break-after: avoid; }
p, li { orphans: 2; widows: 2; }
blockquote { margin: .8em 0; padding: .4em .8em; background: #f3f6fb; border-left: 3px solid #2b5797; color: #333; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin: .6em 0; break-inside: auto; }
th, td { border: 1px solid #c9ced6; padding: 3px 5px; vertical-align: top; }
th { background: #eef1f6; }
tr { break-inside: avoid; }
code { font-family: CodeKR, Consolas, 'D2Coding', monospace; font-size: 8.4pt; background: #f2f2f4; padding: 0 2px; border-radius: 2px; }
pre, .hl pre { font-family: CodeKR, Consolas, monospace; font-size: 7.6pt; line-height: 1.42; white-space: pre-wrap;
       word-break: break-all; background: #f7f7f9; border: 1px solid #e1e3e8; border-radius: 4px; padding: 6px 8px; }
pre code { background: none; padding: 0; font-size: inherit; }
.hl { background: none; }
.hint { border: 1px dashed #9aa6b8; border-radius: 4px; padding: .3em .8em; margin: .6em 0; background: #fbfcfe; }
.hint-title { font-weight: 700; color: #6a5acd; margin: .2em 0; }
.cover { height: 170mm; display: flex; flex-direction: column; justify-content: center; break-after: page; }
.cover .no { font-size: 40pt; color: #2b5797; font-weight: 700; }
.cover .t { font-size: 18pt; font-weight: 700; margin: .3em 0; line-height: 1.35; }
.cover .s { color: #555; }
.file { break-before: page; }
.file h3 { font-family: CodeKR, monospace; font-size: 9.5pt; color: #2b5797; }
.part { break-before: page; }
""" + FMT.get_style_defs(".hl")


def md_to_html(text):
    # <details> 접이식 힌트는 PDF에서 펼친 상자로 바꾼다
    text = re.sub(r"<details>\s*<summary>(.*?)</summary>",
                  lambda m: f'<div class="hint" markdown="1">\n<p class="hint-title">▶ {m.group(1)}</p>\n', text)
    text = text.replace("</details>", "</div>")
    md = markdown.Markdown(extensions=["tables", "fenced_code", "md_in_html", "sane_lists", "codehilite"],
                           extension_configs={"codehilite": {"css_class": "hl", "guess_lang": False}})
    return md.convert(text)


def code_html(path):
    lexer = PythonLexer() if path.suffix == ".py" else get_lexer_by_name("docker" if path.name == "Dockerfile" else "text")
    return highlight(path.read_text(encoding="utf-8"), lexer, FMT)


def cover(no, title, period, kind):
    today = datetime.date.today().isoformat()
    return (f'<div class="cover"><div class="no">{html.escape(no)}</div><div class="t">{html.escape(title)}</div>'
            f'<div class="s">{html.escape(kind)} · {html.escape(period)}</div>'
            f'<div class="s" style="margin-top:2em;font-size:8pt">ML 겨울방학 자습 교재 · {today} 생성</div></div>')


def code_files(d):
    if not d.exists():
        return []
    return sorted([p for p in d.rglob("*") if p.is_file() and (p.suffix == ".py" or p.name == "Dockerfile")
                   and "__pycache__" not in p.parts])


def book_html(no, title, folder, period):
    d = ROOT / folder
    body = cover(no, title, period, "교재") + md_to_html((d / "README.md").read_text(encoding="utf-8"))
    files = code_files(d / "examples") + code_files(d / "code")
    if files:
        body += '<div class="part"><h1>부록. 예제 코드 전문</h1><p>본문의 예제를 그대로 실었다. 공부할 때는 복사하지 말고 직접 타이핑한다.</p></div>'
        for f in files:
            body += f'<div class="file"><h3>{html.escape(str(f.relative_to(d)))}</h3>{code_html(f)}</div>'
    return body


def solutions_html(no, title, folder, period):
    d = ROOT / folder / "solutions"
    files = code_files(d)
    if not files:
        return None
    body = cover(no, title + " — 풀이", period, "풀이집")
    body += ('<h1>먼저 읽을 것</h1><blockquote>연습문제를 최소 30분 혼자 붙잡은 뒤에 연다. 풀이를 본 다음에는 닫고, '
             '기억으로 다시 써 본다. 풀이 코드 안의 주석(해석)이 코드보다 중요하다.</blockquote>')
    for f in files:
        body += f'<div class="file"><h3>{html.escape(f.name)}</h3>{code_html(f)}</div>'
    return body


def render(page, body_html, style, out_pdf, title):
    doc = f"<!DOCTYPE html><html lang='ko'><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{style}</style></head><body>{body_html}</body></html>"
    tmp = out_pdf.with_suffix(".html")
    tmp.write_text(doc, encoding="utf-8")
    page.goto(tmp.as_uri()); page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    page.pdf(path=str(out_pdf), format="A5", print_background=True, display_header_footer=True,
             header_template="<span></span>",
             footer_template=f"<div style='font-size:7px;width:100%;text-align:center;color:#888'>{html.escape(title)} · <span class='pageNumber'></span> / <span class='totalPages'></span></div>",
             margin={"top": "12mm", "bottom": "14mm", "left": "11mm", "right": "11mm"})
    tmp.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", default=None); ap.add_argument("--out", default=str(ROOT / "pdf"))
    ap.add_argument("--chromium", default=None, help="이미 설치된 Chromium 실행 파일 경로 (선택)")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    style = css(a.fonts)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=a.chromium) if a.chromium else p.chromium.launch()
        page = br.new_page()
        all_parts = [cover("ML", "겨울방학 자습 교재 합본", "2026-12-21 ~ 2027-03 초", "전체")
                     + md_to_html((ROOT / "README.md").read_text(encoding="utf-8"))]
        for no, title, folder, period in BOOKS:
            slug = folder
            b = book_html(no, title, folder, period)
            render(page, b, style, out / f"{slug}.pdf", f"{no}. {title}")
            all_parts.append(b)
            s = solutions_html(no, title, folder, period)
            if s:
                render(page, s, style, out / f"{slug}-풀이.pdf", f"{no}. 풀이")
            print("완료:", slug)
        render(page, "".join(all_parts), style, out / "00-전체-합본(풀이 제외).pdf", "ML 겨울방학 교재 합본")
        render(page, cover("ML", "겨울방학 자습 교재 안내", "2026-12-21 ~ 2027-03 초", "안내")
               + md_to_html((ROOT / "README.md").read_text(encoding="utf-8")), style, out / "README-안내.pdf", "교재 안내")
        br.close()


if __name__ == "__main__":
    main()
