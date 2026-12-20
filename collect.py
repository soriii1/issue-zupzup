"""1단계: 구글 뉴스 RSS로 기사 수집 → data/raw.csv. (API 키 불필요)

기본은 '키워드 없이' 헤드라인 + 섹션 피드를 통째로 수집한다.
→ 미리 정한 키워드에 묶이지 않아, 군집이 토픽을 스스로 발견한다."""
import urllib.parse

import feedparser
import pandas as pd

import config

BASE = "hl=ko&gl=KR&ceid=KR:ko"
TOP_URL = f"https://news.google.com/rss?{BASE}"
SECTION_URL = "https://news.google.com/rss/headlines/section/topic/{topic}?" + BASE
SEARCH_URL = "https://news.google.com/rss/search?q={q}&" + BASE


def _parse(url, source_label, total):
    """RSS 피드 하나를 파싱해 기사 리스트 반환."""
    items = []
    for e in feedparser.parse(url).entries[:total]:
        title = e.get("title", "")
        press = ""
        src = e.get("source")
        if src and getattr(src, "title", ""):
            press = src.title
        # 구글 뉴스 제목 끝의 "- 언론사" 제거
        if " - " in title and (not press or title.endswith(" - " + press)):
            base, tail = title.rsplit(" - ", 1)
            title = base
            press = press or tail
        items.append({
            "title": title.strip(),
            "press": press.strip(),
            "pubDate": e.get("published", ""),
            "link": e.get("link", ""),
            "source": source_label,  # 어느 피드에서 왔는지 (seed 아님, 참고용)
        })
    return items


def fetch_news(query, total=100):
    """키워드 검색 (데모 앱 app.py 에서 사용)."""
    items = _parse(SEARCH_URL.format(q=urllib.parse.quote(query)), query, total)
    for it in items:
        it["query"] = query
    return items


def fetch_headlines(total=100):
    """키워드 없이 헤드라인 + 섹션 + 언론사 RSS를 통째로 수집."""
    items = _parse(TOP_URL, "헤드라인", total)
    # 구글 뉴스 섹션 피드
    for topic in config.SECTIONS:
        got = _parse(SECTION_URL.format(topic=topic), topic, total)
        print(f"수집: {topic} → {len(got)}건")
        items.extend(got)
    # 언론사별 RSS (안 되는 피드는 0건으로 건너뜀)
    for name, url in config.OUTLET_FEEDS:
        try:
            got = _parse(url, name, total)
        except Exception:
            got = []
        print(f"수집: {name} → {len(got)}건")
        items.extend(got)
    return items


def main():
    print("수집: 헤드라인")
    items = fetch_headlines(config.ARTICLES_PER_QUERY)
    df = pd.DataFrame(items)
    out = config.DATA_DIR / "raw.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n✅ 총 {len(df)}건 저장 → {out}")


if __name__ == "__main__":
    main()
