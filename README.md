# trend-shorts-pipeline

Google Trends → Gemini → Drive 저장 → 티스토리 포스팅 / 유튜브 쇼츠 업로드까지 이어지는 일일 콘텐츠 자동화 파이프라인.

- 목표: 매일 키워드 1개로 블로그 글 1개 + 쇼츠 1개
- 기준 시간: KST
- 첫 주는 발행 전 직접 검수 (자동 발행 아님)

## 흐름

1. `trends_test.py`로 pytrends 한국 실시간 트렌드 수집
2. 키워드 1개 선정 (검색량 + 상승률, 중복 제외)
3. Gemini로 블로그 글(1,200–1,500자)과 45초 쇼츠 대본 생성
4. Drive에 날짜·키워드별 폴더로 저장
5. 티스토리 API로 블로그 발행, YouTube Data API로 쇼츠 업로드
6. 매일 07:00 KST 수집·생성, 09:00 블로그, 19:00 쇼츠

## 시작하기 (1일차)

1. API 키 발급: Gemini (Google AI Studio), YouTube Data API v3 (Google Cloud Console), 티스토리 오픈 API
2. `.env` 파일을 만들고 키를 넣는다. 키를 코드나 깃에 직접 넣지 않는다.
3. `pip install pytrends pandas`
4. `python trends_test.py`

자세한 순서는 `docs/pipeline-starter-kit.md`를 참고한다.

## 파일

- `trends_test.py` — pytrends 테스트, 한국 트렌드 수집 후 CSV 저장
- `prompts/blog-prompt.md` — 블로그 글 생성용 Gemini 프롬프트
- `prompts/shorts-prompt.md` — 45초 쇼츠 대본 생성용 Gemini 프롬프트
- `docs/pipeline-starter-kit.md` — 1일차 스타터킷 (API 발급 순서, 폴더 구조, 일정)

## 주의할 점

- pytrends가 가끔 막힌다. 재시도는 1회만, 로그를 남긴다.
- Gemini가 숫자를 지어낼 수 있다. 금융 숫자는 출처를 다시 확인한다.
- YouTube API는 하루 할당량(기본 10,000 units)이 있다. 업로드는 OAuth가 필요하다.
- 이 글은 정보 제공 목적이며 투자 권유가 아니다.
