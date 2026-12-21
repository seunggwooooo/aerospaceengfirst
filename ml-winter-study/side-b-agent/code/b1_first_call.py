"""B1: 첫 API 호출. 응답 구조(content 블록, stop_reason, usage)를 눈으로 확인한다."""
from llm import call, text_of

resp = call([{"role": "user", "content": "별추적기 영상에서 RSO를 찾기 어려운 이유를 3줄로 설명해 줘."}])
print(text_of(resp))
print("\nstop_reason:", resp.stop_reason)
print("입력 토큰:", resp.usage.input_tokens, " 출력 토큰:", resp.usage.output_tokens)
print("content 블록 종류:", [b.type for b in resp.content])
