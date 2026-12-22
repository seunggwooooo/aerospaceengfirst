"""PDF 다루기 (LLM 없이). 쪽별 텍스트 추출, 키워드 검색, '인용문이 원문에 정말 있는가' 검사."""
import base64
import re
from pathlib import Path
from pypdf import PdfReader


def pages_text(pdf_path):
    return [p.extract_text() or "" for p in PdfReader(str(pdf_path)).pages]


def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", s)).strip().lower()


def search(pages, query, k=3, window=600):
    """query 단어가 많이 나오는 쪽을 찾아 (쪽 번호, 발췌) 목록을 돌려준다. 아주 단순한 검색."""
    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 2]
    scored = []
    for i, t in enumerate(pages):
        low = t.lower()
        score = sum(low.count(w) for w in words)
        if score:
            pos = min((low.find(w) for w in words if w in low), default=0)
            scored.append((score, i + 1, t[max(0, pos - window // 3): pos + window]))
    scored.sort(reverse=True)
    return [(page, excerpt) for _, page, excerpt in scored[:k]]


def verify_quote(pages, quote, page=None):
    """인용문이 (해당 쪽 또는 전체) 원문에 그대로 있는지. 공백·줄바꿈·하이픈 줄넘김은 무시."""
    q = _norm(quote)
    if not q:
        return False
    targets = [pages[page - 1]] if page and 1 <= page <= len(pages) else pages
    return any(q in _norm(t) for t in targets)


def pdf_block(pdf_path):
    """Claude API에 PDF를 통째로 넣는 content 블록 (base64)."""
    data = base64.standard_b64encode(Path(pdf_path).read_bytes()).decode()
    return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data}}
