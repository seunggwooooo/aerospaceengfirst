"""B3: 도구를 쓰는 작은 에이전트. PDF 전체를 넣지 않고, 모델이 search_pdf / read_page 도구로 필요한 부분만 찾아 읽는다.

배울 것: 에이전트 = '모델이 도구 호출을 결정 → 내 코드가 실행 → 결과를 돌려줌'을 반복하는 루프.
실행:  python b3_agent_search.py 논문.pdf "시험 세트는 몇 장이고 어떻게 나눴나?"
"""
import json
import sys
from llm import call, text_of
from pdf_tools import pages_text, search

TOOLS = [
    {"name": "search_pdf", "description": "논문에서 키워드로 관련 쪽을 찾는다. 영어 키워드가 잘 맞는다. (쪽 번호, 발췌) 목록을 돌려준다.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "read_page", "description": "논문의 한 쪽 전체 텍스트를 읽는다. 쪽 번호는 1부터.",
     "input_schema": {"type": "object", "properties": {"page": {"type": "integer"}}, "required": ["page"]}},
]
SYSTEM = ("너는 논문 내용 확인을 돕는 조수다. 반드시 도구로 원문을 찾아 읽은 뒤에만 답한다. "
          "답은 한국어로 짧게 쓰고, 근거마다 (p.쪽번호)를 붙인다. 원문에서 못 찾으면 못 찾았다고 말한다.")


def run_tool(name, args, pages):
    if name == "search_pdf":
        hits = search(pages, str(args.get("query", "")))
        return json.dumps([{"page": p, "excerpt": e} for p, e in hits], ensure_ascii=False) or "[]"
    if name == "read_page":
        p = int(args.get("page", 0))
        return pages[p - 1] if 1 <= p <= len(pages) else f"없는 쪽: {p} (전체 {len(pages)}쪽)"
    return f"알 수 없는 도구: {name}"


def main(pdf_path, question, max_turns=8):
    pages = pages_text(pdf_path)
    messages = [{"role": "user", "content": question}]
    for turn in range(max_turns):
        resp = call(messages, system=SYSTEM, tools=TOOLS)
        messages.append({"role": "assistant", "content": resp.content})   # 응답 블록을 통째로 되돌려 준다
        uses = [b for b in resp.content if b.type == "tool_use"]
        if not uses:
            print(text_of(resp)); return
        results = []
        for u in uses:
            print(f"  [도구 {turn + 1}] {u.name}({u.input})")
            results.append({"type": "tool_result", "tool_use_id": u.id, "content": run_tool(u.name, u.input, pages)})
        messages.append({"role": "user", "content": results})               # 결과는 한 메시지에 모아서
    print("[중단] 도구 호출 횟수 한도에 도달")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
