"""pytrends 테스트: 한국 실시간 트렌드를 뽑아 CSV로 저장한다.

사용법:
    pip install pytrends pandas
    python trends_test.py
"""
from datetime import date

from pytrends.request import TrendReq

pytrends = TrendReq(hl="ko-KR", tz=540)  # KST = UTC+9 = 540분
trending = pytrends.trending_searches(pn="south_korea")
print(trending.head(10).to_string(index=False))

today = date.today().isoformat()
trending.to_csv(f"keyword_{today}.csv", index=False, encoding="utf-8-sig")
print(f"saved: keyword_{today}.csv")
