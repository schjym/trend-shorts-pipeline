# 파이프라인 1일차 스타터킷 — 2026-12-12

출처 문서: 「오늘의 대화 내용 요약 및 파이프라인 정리」
(구글 트렌드 → Gemini 콘텐츠 생성 → Drive 저장 → 티스토리 포스팅 / 유튜브 쇼츠 업로드)
기준 시간: KST. 목표: 매일 키워드 1개로 블로그 1개 + 쇼츠 1개. 첫 주는 발행 전 직접 검수.

## 오늘(12/12) 할 일 — 3가지만

1. API 키 3개 발급 (아래 순서대로)
2. Drive 폴더 구조 만들기
3. pytrends 테스트 1회 돌리기

## 1. API 키 발급 순서

### Gemini — Google AI Studio
- Google AI Studio에 로그인 → 왼쪽 **Get API key** → **Create API key**
- 새 프로젝트에 만들거나, 기존 프로젝트를 선택
- 키를 복사해 `.env`에 `GEMINI_API_KEY=...` 로 저장. 코드나 깃에 직접 넣지 않기.
- 참고: https://aistudio.google.com/

### YouTube Data API v3 — Google Cloud Console
- Cloud Console에서 프로젝트를 만들거나 선택
- **APIs & Services > Library**에서 "YouTube Data API v3" 검색 → **Enable**
- **APIs & Services > Credentials** → **Create credentials > API key**
- 키 제한: API restrictions에서 YouTube Data API v3만 선택. 업로드는 API 키만으로 안 되고 OAuth 2.0이 필요함.
- 참고: https://developers.google.com/youtube/v3/getting-started

### 티스토리 — 오픈 API 앱 등록
- 티스토리 로그인 → https://www.tistory.com/guide/api/manage/register 에서 앱 등록
- 서비스명: 블로그명, 서비스 URL: 블로그 주소, 서비스 형태: 웹서비스, 권한: 읽기·쓰기, CallBack: 블로그 주소와 동일하게
- 등록 후 App ID / Secret Key 확인 → OAuth authorize로 code 받고 → access_token 발급
- 참고: https://www.tistory.com/guide/api/manage/register

## 2. Drive 폴더 구조

```
콘텐츠-파이프라인/
2026-12-12_<키워드>/
keyword.json
keyword.csv
blog-draft.md
shorts-script.md
shorts-video.mp4
prompts/
blog-prompt.md
shorts-prompt.md
logs/
run-2026-12-12.log
```

## 3. pytrends 테스트 — trends_test.py

`pip install pytrends pandas` 후 실행. 한국 실시간 트렌드를 뽑아
`keyword_YYYY-MM-DD.json` / `.csv`로 저장한다. 막히면 1~2분 쉬었다가
1회만 재시도하고, 실패 로그를 남긴다.

```python
from pytrends.request import TrendReq
import pandas as pd
from datetime import date

pytrends = TrendReq(hl="ko-KR", tz=540) # KST = UTC+9 = 540분
trending = pytrends.trending_searches(pn="south_korea")
print(trending.head(10).to_string(index=False))

today = date.today().isoformat()
trending.to_csv(f"keyword_{today}.csv", index=False, encoding="utf-8-sig")
```

키워드 1개 고르는 기준: 검색량 + 상승률, 그리고 그날 이미 쓴 키워드와
중복되지 않는 것. 경제·핫 키워드 중에서 고른다.

## 4. Gemini 프롬프트 템플릿

### 블로그 (1,200–1,500자)
```
키워드: {keyword}
오늘 날짜(KST): {date}
트렌드 근거: {trend_evidence}

위 키워드로 한국어 블로그 글을 1,200–1,500자로 써줘.
구성: 도입(왜 지금 화제인지) - 핵심 3가지 - 주의할 점 - 마무리.
숫자·날짜·금액은 출처가 있는 것만 쓰고, 없으면 단정하지 말고
"확인되지 않음"이라고 밝혀줘. 마지막에 출처와
"이 글은 정보 제공 목적이며 투자 권유가 아닙니다"라는 문구를 넣어줘.
```

### 쇼츠 대본 (45초)
```
키워드: {keyword}
블로그 핵심 내용: {blog_summary}

45초짜리 유튜브 쇼츠 대본을 써줘.
구성: 훅(3초) - 핵심 3개 - 마무리 한 줄.
말하는 문장만 쓰고, 화면 자막용 짧은 문구도 따로 적어줘.
숫자는 블로그에서 확인된 것만 써줘.
```

## 5. 쇼츠 영상 MVP

문서에 영상 만드는 방법이 없어서, 처음엔 이 방식으로 한다.
TTS 음성 + 자막 + 이미지 슬라이드 → ffmpeg로 합치기.
자동 발행은 아직 하지 않는다. 영상 1개를 만들고 직접 본 뒤에
티스토리·유튜브 테스트 발행을 한다.

## 6. 일정 (12/12–12/19)

- 12/12 오늘: API 키 3개, Drive 폴더, pytrends 테스트 1회
- 12/13: 키워드 5개 수집, 1개 선정, 프롬프트 초안
- 12/14: 블로그·쇼츠 대본 1세트 생성, 검수
- 12/15: TTS 슬라이드 영상 1개, 티스토리·유튜브 테스트 발행
- 12/17: 매일 스케줄 — 07:00 수집·생성(KST), 09:00 블로그, 19:00 쇼츠
- 12/19: 키워드 3개 끝까지 돌려보고, 수동 승인 → 자동 발행 전환 여부 결정

## 주의할 점

- pytrends가 가끔 막힌다. 재시도는 1회만, 로그를 남긴다.
- Gemini가 숫자를 지어낼 수 있다. 금융 숫자는 출처를 다시 확인한다.
- YouTube API는 하루 할당량(기본 10,000 units)이 있다. 업로드는 OAuth가 필요하다.
- 키·토큰은 `.env`에만 두고, 깃에 올리지 않는다.
