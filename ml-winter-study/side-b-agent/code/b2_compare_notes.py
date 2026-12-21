"""B2: '요약기'가 아니라 '내 해석 4칸 검토기'.

내가 먼저 쓴 4칸 노트(주장/근거/한계/질문)와 논문 PDF를 함께 주고,
모델에게 (1) 내 노트가 원문과 어긋나는 곳, (2) 내가 놓친 근거·한계를 '원문 인용 + 쪽 번호'와 함께 JSON으로 받는다.
그다음 인용문이 PDF에 정말 있는지 코드로 검사한다(환각 확인).

실행:  python b2_compare_notes.py 논문.pdf 내노트.md
"""
import json
import sys
from llm import call, text_of
from pdf_tools import pages_text, pdf_block, verify_quote

SCHEMA = {
    "type": "object",
    "properties": {
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "kind": {"type": "string", "enum": ["어긋남", "빠진 근거", "빠진 한계", "좋은 지적"]},
                    "my_note": {"type": "string", "description": "관련된 내 노트 문장 (없으면 빈 문자열)"},
                    "comment": {"type": "string", "description": "무엇이 왜 문제인지 2문장 이내, 한국어"},
                    "quote": {"type": "string", "description": "근거가 되는 원문 문장을 그대로 (영어 원문, 30단어 이내)"},
                    "page": {"type": "integer"},
                },
                "required": ["kind", "my_note", "comment", "quote", "page"],
                "additionalProperties": False,
            },
        },
        "question_for_me": {"type": "string", "description": "내가 스스로 더 생각해 볼 질문 하나. 답은 주지 않는다"},
    },
    "required": ["findings", "question_for_me"],
    "additionalProperties": False,
}

SYSTEM = ("너는 대학원 세미나의 깐깐한 조교다. 학생이 논문을 읽고 쓴 노트를 원문과 대조해 검토한다. "
          "논문을 요약해 주지 말고, 학생 노트의 오류와 빈틈만 지적한다. 모든 지적에는 원문을 글자 그대로 인용하고 쪽 번호를 단다. "
          "원문에서 찾을 수 없는 내용은 지적하지 않는다.")


def main(pdf_path, notes_path):
    notes = open(notes_path, encoding="utf-8").read()
    resp = call(
        [{"role": "user", "content": [pdf_block(pdf_path),
                                      {"type": "text", "text": f"내 노트:\n\n{notes}\n\n위 노트를 검토해 줘."}]}],
        system=SYSTEM, output_format={"type": "json_schema", "schema": SCHEMA})
    data = json.loads(text_of(resp))
    pages = pages_text(pdf_path)
    ok = 0
    for f in data["findings"]:
        v = verify_quote(pages, f["quote"], f["page"])
        v_any = v or verify_quote(pages, f["quote"])
        ok += v
        mark = "✔ 원문 확인" if v else ("△ 다른 쪽에 있음" if v_any else "✘ 원문에 없음 (직접 확인!)")
        print(f"[{f['kind']}] p.{f['page']} {mark}\n  내 노트: {f['my_note']}\n  지적: {f['comment']}\n  인용: \"{f['quote']}\"\n")
    print(f"인용 검증: {ok}/{len(data['findings'])}개가 해당 쪽에서 그대로 발견됨")
    print("\n생각해 볼 질문:", data["question_for_me"])
    print(f"(토큰: 입력 {resp.usage.input_tokens}, 출력 {resp.usage.output_tokens})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
