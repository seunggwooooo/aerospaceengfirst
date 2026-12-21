"""Claude API 공용 도우미. 모든 예제가 이 파일의 ask()로 모델을 부른다.

인증: 터미널에서 `ant auth login` (브라우저 로그인, Claude Console 계정) 또는 환경변수 ANTHROPIC_API_KEY.
키를 코드에 적지 않는다. 비용이 나간다: 실행 전 Console에서 사용량 한도를 걸어 둘 것.
"""
import anthropic

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()          # 키/로그인 정보는 환경에서 자동으로 찾는다


def call(messages, system=None, tools=None, output_format=None, max_tokens=16000):
    """한 번 호출. 거절(refusal) 시 서버가 다른 모델로 자동 재시도하도록 fallbacks를 켠다."""
    kw = dict(model=MODEL, max_tokens=max_tokens, messages=messages,
              betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    if system:
        kw["system"] = system
    if tools:
        kw["tools"] = tools
    if output_format:
        kw["output_config"] = {"format": output_format}
    resp = client.beta.messages.create(**kw)
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"모델이 요청을 거절했다: {resp.stop_details}")
    if resp.stop_reason == "max_tokens":
        print("[경고] max_tokens에 걸려 답이 잘렸다")
    return resp


def text_of(resp):
    return "".join(b.text for b in resp.content if b.type == "text")


def ask(prompt, **kw):
    return text_of(call([{"role": "user", "content": prompt}], **kw))
