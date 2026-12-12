"""API 키가 .env에 잘 들어갔는지, 키 값을 보여주지 않고 확인한다.

사용법 (C:\\dev\\trend-shorts-pipeline 에서):
    python check_keys.py            # .env에 키가 채워졌는지만 확인
    python check_keys.py --gemini   # Gemini에 아주 작은 요청 1번 보내 키가 실제로 되는지 확인
    python check_keys.py --youtube  # YouTube Data API v3에 조회 1번 보내 키가 실제로 되는지 확인

주의:
    - 키 값은 화면에 출력하지 않는다. 길이만 보여준다.
    - 키를 채팅이나 사진으로 보내지 말고, 이 스크립트 결과만 알려주면 된다.
    - 추가 설치 없이 파이썬 기본 라이브러리만 쓴다.
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

KEYS = [
    "GEMINI_API_KEY",
    "YOUTUBE_API_KEY",
    "TISTORY_APP_ID",
    "TISTORY_SECRET_KEY",
    "TISTORY_ACCESS_TOKEN",
    "TISTORY_BLOG_NAME",
]

PLACEHOLDER_HINTS = ("<", "your_", "YOUR_", "xxx", "여기에", "붙여넣")


def load_env(path: Path) -> dict:
    values = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, _, value = line.partition("=")
        values[name.strip()] = value.strip().strip('"').strip("'")
    return values


def is_placeholder(value: str) -> bool:
    return any(hint in value for hint in PLACEHOLDER_HINTS)


def test_gemini(api_key: str) -> bool:
    # gemini-2.5-flash는 신규 사용자에게 404라서 후속 모델을 쓴다.
    url = (
        "https://generativelanguage.googleapis.com"
        "/v1beta/models/gemini-3.5-flash-lite:generateContent"
    )
    body = json.dumps(
        {
            "contents": [{"parts": [{"text": "ping"}]}],
            "generationConfig": {"maxOutputTokens": 8},
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        print(f"Gemini 테스트 실패: HTTP {error.code}")
        try:
            detail = json.loads(error.read().decode("utf-8"))
            message = detail.get("error", {}).get("message", "")
            if message:
                print(f"  사유: {message}")
        except Exception:
            pass
        if error.code in (400, 401, 403):
            print("키가 틀렸거나, 복사할 때 앞뒤가 잘렸을 수 있어요. AI Studio에서 다시 복사해 .env에 넣어보세요.")
        return False
    except Exception as error:  # 네트워크 문제 등
        print(f"Gemini 테스트 실패: {type(error).__name__}")
        print("인터넷 연결을 확인하고 한 번만 다시 실행해보세요.")
        return False

    candidates = data.get("candidates") or []
    if candidates:
        print("Gemini 테스트 성공: 키가 실제로 동작해요.")
        return True
    print("Gemini 응답은 왔지만 내용이 비어 있어요. 키 자체는 통과한 것으로 보여요.")
    return True


def test_youtube(api_key: str) -> bool:
    # 조회용 키 확인: 인기 동영상 1개만 조회한다 (할당량 1단위).
    # 키는 쿼리에 들어가므로, 주소 자체는 절대 출력하지 않는다.
    query = urllib.parse.urlencode(
        {
            "part": "id",
            "chart": "mostPopular",
            "maxResults": "1",
            "key": api_key,
        }
    )
    url = f"https://www.googleapis.com/youtube/v3/videos?{query}"
    request = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        print(f"YouTube 테스트 실패: HTTP {error.code}")
        reason = ""
        message = ""
        try:
            detail = json.loads(error.read().decode("utf-8"))
            err = detail.get("error", {})
            message = err.get("message", "")
            errors = err.get("errors") or []
            if errors:
                reason = errors[0].get("reason", "")
        except Exception:
            pass
        if message:
            print(f"  사유: {message}")
        if reason == "keyInvalid" or "API key not valid" in message:
            print("키가 틀렸거나 복사할 때 앞뒤가 잘렸을 수 있어요. 사용자 인증 정보에서 다시 복사해 .env에 넣어보세요.")
        elif reason in ("accessNotConfigured", "forbidden") or "has not been used" in message or "disabled" in message:
            print("이 프로젝트에서 YouTube Data API v3가 아직 사용 설정되지 않았을 수 있어요. 라이브러리에서 사용 설정을 먼저 눌러주세요.")
        elif reason in ("ipRefererBlocked", "refererBlocked"):
            print("키에 걸린 제한(HTTP 리퍼러/IP)이 이 PC 요청을 막고 있어요. 키 제한을 풀거나 이 환경에 맞게 조정해주세요.")
        return False
    except Exception as error:  # 네트워크 문제 등
        print(f"YouTube 테스트 실패: {type(error).__name__}")
        print("인터넷 연결을 확인하고 한 번만 다시 실행해보세요.")
        return False

    if data.get("items"):
        print("YouTube 테스트 성공: 키가 실제로 동작해요.")
        return True
    print("YouTube 응답은 왔지만 결과가 비어 있어요. 키 자체는 통과한 것으로 보여요.")
    return True


def main() -> int:
    here = Path(__file__).resolve().parent
    env_path = here / ".env"
    if not env_path.exists():
        env_path = Path.cwd() / ".env"
    if not env_path.exists():
        print(".env 파일이 없어요.")
        print("먼저 .env.example을 복사해서 .env를 만들고, 거기에 키를 채워 넣으세요.")
        print("  copy .env.example .env")
        return 1

    values = load_env(env_path)
    print(f".env 확인 중: {env_path}")
    for name in KEYS:
        value = values.get(name, "")
        if not value:
            print(f"- {name}: 비어 있음")
        elif is_placeholder(value):
            print(f"- {name}: 예시 문구가 그대로 들어 있음 (실제 값으로 교체 필요)")
        else:
            print(f"- {name}: 채워짐 (길이 {len(value)}자, 값은 표시 안 함)")

    gitignore = here / ".gitignore"
    if gitignore.exists() and ".env" in gitignore.read_text(encoding="utf-8", errors="ignore"):
        print("- .gitignore: .env가 들어 있어 GitHub에 올라가지 않아요.")
    else:
        print("- 주의: .gitignore에 .env가 없어요. 커밋 전에 .env 한 줄을 꼭 넣어주세요.")

    args = sys.argv[1:]
    checks = []
    if "--gemini" in args:
        checks.append(("GEMINI_API_KEY", test_gemini))
    if "--youtube" in args:
        checks.append(("YOUTUBE_API_KEY", test_youtube))

    if checks:
        ok = True
        for name, test in checks:
            key = values.get(name, "")
            print()
            if not key or is_placeholder(key):
                print(f"{name}가 아직 비어 있어요. .env의 {name}= 뒤에 키를 넣어주세요.")
                ok = False
            else:
                ok = test(key) and ok
        return 0 if ok else 1

    gemini_key = values.get("GEMINI_API_KEY", "")
    if not gemini_key or is_placeholder(gemini_key):
        print("\n다음 단계: Gemini 키부터 .env의 GEMINI_API_KEY= 뒤에 넣어주세요.")
        return 1

    print("\n실제로 되는지 보려면:")
    print("  python check_keys.py --gemini")
    youtube_key = values.get("YOUTUBE_API_KEY", "")
    if youtube_key and not is_placeholder(youtube_key):
        print("  python check_keys.py --youtube")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
