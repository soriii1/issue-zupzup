"""1단계: 구글 뉴스 RSS로 기사를 수집해 data/raw.csv 로 저장. (API 키 불필요)"""
import urllib.parse

import feedparser
import pandas as pd

import config

# 구글 뉴스 RSS 검색 피드 (한국어)
RSS_TEMPLATE = "https://news.google.com/rss/search?q={q}&hl=ko&gl=KR&ceid=KR:ko"


def fetch_news(query, total=100):
    """키워드 하나에 대해 구글 뉴스 RSS에서 최신 기사를 가져옴."""
    url = RSS_TEMPLATE.format(q=urllib.parse.quote(query))
    feed = feedparser.parse(url)
    items = []
    for e in feed.entries[:total]:
        title = e.get("title", "")
        press = ""
        src = e.get("source")
        if src and getattr(src, "title", ""):
            press = src.title
        # 구글 뉴스 제목 끝의 "- 언론사" 꼬리표 제거
        if " - " in title and (not press or title.endswith(" - " + press)):
            base, tail = title.rsplit(" - ", 1)
            title = base
            press = press or tail
        items.append({
            "title": title.strip(),
            "press": press.strip(),
            "pubDate": e.get("published", ""),
            "link": e.get("link", ""),
            "query": query,
        })
    return items


def main():
    all_items = []
    for q in config.QUERIES:
        got = fetch_news(q, config.ARTICLES_PER_QUERY)
        print(f"수집: {q} → {len(got)}건")
        all_items.extend(got)

    df = pd.DataFrame(all_items)
    out = config.DATA_DIR / "raw.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n✅ 총 {len(df)}건 저장 → {out}")


if __name__ == "__main__":
    main()
