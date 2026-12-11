"""트렌드 테스트: 한국 일일 급상승 검색어를 뽑아 CSV로 저장한다.

사용법:
    pip install pandas requests
    python trends_test.py

메모:
    pytrends의 trending_searches(pn="south_korea")는 Google 쪽 주소가 바뀌어
    404가 난다 (2026-12-12 확인). 그래서 구글 트렌드 공식 RSS를 쓴다.
    pytrends는 나중에 interest_over_time 같은 심층 분석에 쓸 수 있다.
"""
import csv
import xml.etree.ElementTree as ET
from datetime import date

import requests

RSS_URL = "https://trends.google.com/trending/rss?geo=KR"
HT = "{https://trends.google.com/trending/rss}"

resp = requests.get(RSS_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
resp.raise_for_status()

root = ET.fromstring(resp.content)
rows = []
for item in root.iter("item"):
    title = (item.findtext("title") or "").strip()
    traffic = (item.findtext(f"{HT}approx_traffic") or "").strip()
    if title:
        rows.append({"keyword": title, "approx_traffic": traffic})

for row in rows[:10]:
    print(row["keyword"], row["approx_traffic"])

today = date.today().isoformat()
with open(f"keyword_{today}.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["keyword", "approx_traffic"])
    writer.writeheader()
    writer.writerows(rows)
print(f"saved: keyword_{today}.csv ({len(rows)}개)")
