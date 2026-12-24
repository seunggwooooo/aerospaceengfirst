"""교과서 3권 조판: Markdown(+수식) → PDF.

실행:  python build_textbooks.py --fonts <폰트폴더> --out ../pdf [--chromium <경로>]
필요:  pip install markdown pymdown-extensions pygments playwright && playwright install chromium
수식은 assets/ 의 KaTeX(MIT 라이선스)로 오프라인 렌더링한다.
"""
import argparse
import datetime
import html
import re
from pathlib import Path
import markdown
from pygments.formatters import HtmlFormatter
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
BOOKS = {
    "1-coding": ("교과서 1", "공학도를 위한 과학계산 프로그래밍", "Python · NumPy · Pandas · Matplotlib · PyTorch"),
    "2-ml": ("교과서 2", "머신러닝: 원리에서 객체 검출까지", "수학적 기초 · 학습 이론 · 신경망 · 검출"),
    "3-interpretation": ("교과서 3", "연구 결과를 읽고 쓰는 법", "주장 · 근거 · 한계 · 질문"),
}
FMT = HtmlFormatter(style="friendly", cssclass="hl")


def style(font_dir):
    faces = ""
    if font_dir:
        fd = Path(font_dir).resolve()
        for fam, stem, weights in [("BodyKR", "NotoSansKR", (400, 700)), ("CodeKR", "NanumGothicCoding", (400, 700)),
                                   ("HeadKR", "NotoSerifKR", (600, 700))]:
            for w in weights:
                f = fd / f"{stem}-{w}.ttf"
                if f.exists():
                    faces += f"@font-face{{font-family:{fam};src:url('{f.as_uri()}');font-weight:{w};}}\n"
    return faces + """
@page { size: A5; }
body { font-family: BodyKR, 'Malgun Gothic', 'Noto Sans KR', sans-serif; font-size: 9.4pt; line-height: 1.68;
       color: #1b1b1f; word-break: keep-all; overflow-wrap: anywhere; text-align: justify; }
h1 { break-before: page; font-size: 17pt; margin: 0 0 1.2em; padding: 14mm 0 4mm; border-bottom: 2.5px solid #1f4e8c; color: #1f4e8c; line-height: 1.35; }
.sol h1 { break-before: auto; padding-top: 6mm; font-size: 14pt; }
.sol h1:first-child { break-before: page; }
h1 .chno { display: block; font-size: 10pt; color: #6b7a90; letter-spacing: .15em; margin-bottom: 2mm; }
h2 { font-size: 12.2pt; color: #1f4e8c; margin: 1.6em 0 .5em; break-after: avoid; }
h3 { font-size: 10.4pt; margin: 1.2em 0 .4em; break-after: avoid; }
p { margin: .5em 0; orphans: 2; widows: 2; }
li { margin: .15em 0; }
table { border-collapse: collapse; width: 100%; font-size: 8.3pt; margin: .7em 0; text-align: left; }
th, td { border: 1px solid #c8ced8; padding: 3px 5px; vertical-align: top; }
th { background: #eaf0f8; }
tr { break-inside: avoid; }
code { font-family: CodeKR, Consolas, monospace; font-size: 8.3pt; background: #f1f2f5; padding: 0 2px; border-radius: 2px; }
pre, .hl pre { font-family: CodeKR, Consolas, monospace; font-size: 7.7pt; line-height: 1.45; white-space: pre-wrap; word-break: break-all;
       background: #f7f8fa; border: 1px solid #dfe3ea; border-left: 3px solid #1f4e8c; border-radius: 3px; padding: 6px 8px; text-align: left; }
pre code { background: none; padding: 0; font-size: inherit; }
.hl { background: none; }
img { display: block; max-width: 100%; margin: .8em auto .2em; }
p.cap { text-align: center; font-size: 8.2pt; color: #4a5566; margin-top: 0; break-before: avoid; }
.admonition { border-radius: 4px; padding: .35em .8em .45em; margin: .9em 0; break-inside: avoid; border: 1px solid; }
.admonition-title { font-weight: 700; margin: .1em 0 .3em; }
.admonition.definition { background: #f0f5fc; border-color: #9db7dc; }
.admonition.theorem { background: #f5f1fb; border-color: #b9a6dd; }
.admonition.example { background: #f3f9f2; border-color: #a9cfa2; }
.admonition.warning { background: #fff7ec; border-color: #e6bd7a; }
.admonition.summary { background: #f4f5f7; border-color: #b9c0cb; }
.admonition.note { background: #fbfbfd; border-color: #cfd5de; border-style: dashed; }
.katex { font-size: 1.02em; }
.katex-display { margin: .6em 0; overflow-x: auto; overflow-y: hidden; }
.cover { height: 175mm; display: flex; flex-direction: column; justify-content: center; break-after: page; }
.cover .vol { color: #6b7a90; letter-spacing: .3em; font-size: 10pt; }
.cover .title { font-size: 21pt; font-weight: 700; color: #1f4e8c; line-height: 1.3; margin: 4mm 0; }
.cover .sub { font-size: 10.5pt; color: #333; }
.cover .meta { margin-top: 20mm; font-size: 8pt; color: #777; }
.toc { break-after: page; }
.toc h1.tt { break-before: auto; padding-top: 0; }
.toc ol { list-style: none; padding-left: 0; }
.toc li.ch { font-weight: 700; margin-top: .5em; }
.toc li.sec { padding-left: 1.2em; font-size: 8.6pt; color: #333; font-weight: 400; }
""" + FMT.get_style_defs(".hl")


# 교과서 2 전용 테마: 학술지 지면(흰 바탕, 먹색 본문, 울트라마린 강조 하나)을 한국어 인쇄용으로 옮긴 것.
# 상자는 왼쪽 굵은 띠 없이 평평한 옅은 색 + 가는 테두리로만 구분하고, 새 요소(절차·흔한 실수·MATLAB 비교·
# 곁가지·코드 조각)는 색과 제목 표지로 한눈에 갈리게 한다.
THEME_JOURNAL = """
body { color: #14110f; }
h1, h2, h3, .cover .title, .toc h1.tt { font-family: HeadKR, 'Noto Serif KR', serif; }
h1 { color: #14110f; border-bottom: 1px solid #14110f; font-weight: 700; }
h1 .chno { color: #1d2bd8; letter-spacing: normal; font-family: BodyKR, sans-serif; font-weight: 700; font-size: 9.5pt; }
h2 { color: #14110f; font-weight: 700; border-bottom: .5px solid #d6d3cc; padding-bottom: 1mm; }
h3 { color: #1d2bd8; font-family: BodyKR, sans-serif; }
a { color: #1d2bd8; }
th { background: #f1f0ec; }
th, td { border-color: #d6d3cc; }
code { background: #f1f0ec; }
pre, .hl pre { background: #f8f7f4; border: 1px solid #e2dfd8; border-left: 1px solid #e2dfd8; }
.cover .vol { color: #1d2bd8; letter-spacing: normal; font-weight: 700; }
.cover .title { color: #14110f; font-size: 22pt; }
.cover .sub { color: #4a4640; }
.cover { border-top: 1px solid #14110f; }
.admonition { border-width: 1px; border-radius: 3px; }
.admonition-title { font-size: 8.9pt; }
.admonition.definition { background: #f4f5fe; border-color: #c7ccf6; }
.admonition.definition .admonition-title { color: #1d2bd8; }
.admonition.theorem { background: #f7f6f3; border-color: #d6d3cc; }
.admonition.example { background: #f4f8f3; border-color: #cbdcc8; }
.admonition.warning { background: #fdf6eb; border-color: #ead3a6; }
.admonition.warning .admonition-title { color: #8a5a00; }
.admonition.note { background: #ffffff; border-color: #cfccc4; border-style: solid; }
/* 새 요소 */
.admonition.procedure { background: #eef0fe; border-color: #1d2bd8; }
.admonition.procedure .admonition-title { color: #1d2bd8; }
.admonition.procedure ol { counter-reset: step; list-style: none; padding-left: 0; }
.admonition.procedure ol > li { counter-increment: step; position: relative; padding-left: 7mm; margin: .35em 0; }
.admonition.procedure ol > li::before { content: counter(step); position: absolute; left: 0; top: .1em; width: 4.6mm; height: 4.6mm;
  border-radius: 50%; background: #1d2bd8; color: #fff; font-size: 7.2pt; font-weight: 700; line-height: 4.6mm; text-align: center; }
.admonition.procedure ol > li ul { list-style: disc; padding-left: 1.2em; }
.admonition.mistake { background: #fdf2f1; border-color: #e3b3ad; }
.admonition.mistake .admonition-title { color: #a3261a; }
.admonition.mistake .hl::before { display: block; width: fit-content; margin-top: .4em; font-size: 7pt; font-weight: 700; padding: 0 6px;
  border-radius: 2px 2px 0 0; font-family: BodyKR, sans-serif; line-height: 1.6; }
.admonition.mistake .hl pre { margin-top: 0; border-top-left-radius: 0; }
.admonition.mistake .hl:nth-of-type(1)::before { content: "✗ 틀림"; color: #fff; background: #a3261a; }
.admonition.mistake .hl:nth-of-type(2)::before { content: "✓ 고침"; color: #fff; background: #1f6b3a; }
.admonition.mistake .hl:nth-of-type(1) pre { border-color: #e3b3ad; background: #fffafa; }
.admonition.mistake .hl:nth-of-type(2) pre { border-color: #a9cfb4; background: #f7fcf8; }
.admonition.mistake table { background: #fff; }
.admonition.matlab { background: #f1f6f8; border-color: #b5cfd9; }
.admonition.matlab .admonition-title { color: #0e5870; }
.admonition.matlab .admonition-title::before { content: "MATLAB ↔ Python"; display: inline-block; margin-right: 6px; padding: 0 5px;
  font-size: 7pt; color: #fff; background: #0e5870; border-radius: 2px; vertical-align: .1em; }
.admonition.aside { background: #fff; border: 1px dashed #b9b4aa; font-size: 8.7pt; color: #3d3a35; }
.admonition.aside .admonition-title { color: #6b665c; }
p.fragment-tag { display: inline-block; margin: .7em 0 -1px; padding: 1px 7px; font-size: 7.4pt; line-height: 1.5; text-align: left;
  color: #6a4d00; background: #fff3cc; border: 1px solid #e6cf85; border-bottom: none; border-radius: 3px 3px 0 0; }
p.fragment-tag code { background: none; font-size: 7.2pt; padding: 0; }
p.fragment-tag + .hl pre, p.fragment-tag + pre { border-color: #e6cf85; border-top-left-radius: 0; margin-top: 0; }
"""
THEMES = {"2-ml": THEME_JOURNAL}


def isolate_display_math(text):
    """한 줄짜리 $$...$$ 앞뒤에 빈 줄을 넣어 arithmatex가 블록 수식으로 인식하게 한다(상자 안 포함)."""
    lines, out, fence = text.splitlines(), [], False
    for i, ln in enumerate(lines):
        st = ln.strip()
        if st.startswith("```"):
            fence = not fence
        is_block = (not fence) and st.startswith("$$") and st.endswith("$$") and len(st) > 4
        if is_block and out and out[-1].strip():
            out.append("")
        # 문단 바로 뒤의 목록: 빈 줄을 넣어야 Markdown이 목록으로 인식한다
        is_item = (not fence) and re.match(r"(\d+\.|[-*]) ", st)
        if is_item and out and out[-1].strip() and not re.match(r"(\d+\.|[-*]) ", out[-1].strip()) \
                and not out[-1].strip().startswith("!!!") and len(ln) - len(ln.lstrip()) <= len(out[-1]) - len(out[-1].lstrip()):
            out.append("")
        out.append(ln)
        if is_block and i + 1 < len(lines) and lines[i + 1].strip():
            out.append("")
    return "\n".join(out)


def to_html(text):
    text = isolate_display_math(text)
    md = markdown.Markdown(extensions=[
        "tables", "admonition", "md_in_html", "sane_lists", "attr_list",
        "pymdownx.arithmatex", "pymdownx.superfences", "pymdownx.highlight"],
        extension_configs={"pymdownx.arithmatex": {"generic": True},
                           "pymdownx.highlight": {"css_class": "hl", "guess_lang": False, "use_pygments": True}})
    out = md.convert(text)
    # 이미지 바로 뒤 '그림 x.y' 문단을 캡션 스타일로
    out = re.sub(r"<p>(그림 \d+\.\d+.*?)</p>", r'<p class="cap">\1</p>', out)
    out = re.sub(r"<p>(표 \d+\.\d+.*?)</p>", r'<p class="cap">\1</p>', out)
    return out


def chapter_files(book):
    return sorted((HERE / book).glob("ch*.md"))


def toc(book):
    items = []
    fence = False
    for f in [HERE / book / "preface.md"] + chapter_files(book):
        if not f.exists():
            continue
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.startswith("```"):
                fence = not fence
            if fence:
                continue
            if ln.startswith("# "):
                items.append(f'<li class="ch">{html.escape(ln[2:].strip())}</li>')
            elif ln.startswith("## ") and f.name != "preface.md":
                items.append(f'<li class="sec">{re.sub(r"[$](.+?)[$]", r"\\(\\1\\)", html.escape(ln[3:].strip()))}</li>')
    return '<div class="toc"><h1 class="tt">차례</h1><ol>' + "".join(items) + "</ol></div>"


def chapter_html(path):
    t = path.read_text(encoding="utf-8")
    m = re.match(r"# (제\s*\d+\s*장)\s+(.*)", t)
    body = to_html(t)
    if m:
        body = body.replace(f"<h1>{m.group(1)} {html.escape(m.group(2), quote=False)}</h1>",
                            f'<h1><span class="chno">{m.group(1)}</span>{html.escape(m.group(2), quote=False)}</h1>', 1)
    return body


def page_html(book, extra_files=None, title_suffix=""):
    vol, title, sub = BOOKS[book]
    figs = (HERE / "figures").as_uri()
    parts = [f'<div class="cover"><div class="vol">{vol}</div><div class="title">{html.escape(title + title_suffix)}</div>'
             f'<div class="sub">{html.escape(sub)}</div>'
             f'<div class="meta">ML 겨울방학 자습용 · {datetime.date.today():%Y년 %m월}</div></div>']
    if extra_files is None:
        if (HERE / book / "preface.md").exists():
            parts.append(to_html((HERE / book / "preface.md").read_text(encoding="utf-8")))
        parts.append(toc(book))
        parts += [chapter_html(f) for f in chapter_files(book)]
    else:
        parts += ['<div class="sol">' + to_html(f.read_text(encoding="utf-8")) + '</div>' for f in extra_files]
    body = "".join(parts).replace('src="../figures/', f'src="{figs}/')
    a = (HERE / "assets").as_uri()
    return body, a


def render(page, book, body, assets, css, out_pdf, footer):
    doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<link rel="stylesheet" href="{assets}/katex.min.css"><style>{css}</style>
<script src="{assets}/katex.min.js"></script><script src="{assets}/contrib/auto-render.min.js"></script>
</head><body>{body}
<script>renderMathInElement(document.body, {{delimiters: [{{left: "\\\\[", right: "\\\\]", display: true}},
 {{left: "\\\\(", right: "\\\\)", display: false}}], throwOnError: false}}); window.__done = true;</script></body></html>"""
    tmp = HERE / f"_{out_pdf.stem}.html"
    tmp.write_text(doc, encoding="utf-8")
    page.goto(tmp.as_uri()); page.wait_for_function("window.__done === true")
    page.evaluate("document.fonts.ready")
    errs = page.evaluate("Array.from(document.querySelectorAll('.katex-error')).map(e => e.title || e.textContent).slice(0, 10)")
    if errs:
        print("  [수식 오류]", errs)
    page.pdf(path=str(out_pdf), format="A5", print_background=True, display_header_footer=True,
             header_template="<span></span>",
             footer_template=f"<div style='font-size:7px;width:100%;text-align:center;color:#888'>{html.escape(footer)} · <span class='pageNumber'></span></div>",
             margin={"top": "12mm", "bottom": "14mm", "left": "12mm", "right": "12mm"})
    tmp.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts"); ap.add_argument("--out", default=str(HERE.parent / "pdf")); ap.add_argument("--chromium")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); css = style(a.fonts)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=a.chromium) if a.chromium else p.chromium.launch()
        page = br.new_page()
        for book, (vol, title, _) in BOOKS.items():
            if a.only and book not in a.only:
                continue
            if not chapter_files(book):
                continue
            body, assets = page_html(book)
            css = style(a.fonts) + THEMES.get(book, "")
            name = f"교과서{book[0]}-{title.split(':')[0].replace(' ', '_')}.pdf"
            render(page, book, body, assets, css, out / name, title); print("완료:", name)
            sol = HERE / book / "solutions.md"
            if sol.exists():
                body, assets = page_html(book, [sol], " — 해답집")
                name = f"교과서{book[0]}-해답집.pdf"
                render(page, book, body, assets, css, out / name, title + " 해답집"); print("완료:", name)
        br.close()


if __name__ == "__main__":
    main()
