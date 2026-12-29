"""UMAP 군집 결과를 프론트 화면 데이터로 내보냄 → frontend/src/data/issues.json

사전: python main.py → python cluster_umap.py
실행: python export_web.py
"""
import json

import numpy as np
import pandas as pd

import config
from analyze import cluster_keywords
from preprocess import parse_dates

OUT = config.ROOT / "frontend" / "src" / "data" / "issues.json"
N_KEYWORDS = 3
N_ARTICLES = 3
HIDDEN_RATIO = 0.5  # 평균 기사 수의 절반보다 작으면 숨은 이슈 (analyze.py와 같은 기준)


def make_title(keywords):
    """이슈 제목. 지금은 상위 키워드 2개를 잇는 임시 방식."""
    return ", ".join(keywords[:2])


def make_summary(articles):
    """이슈 요약. 지금은 대표 기사 제목을 그대로 쓰는 임시 방식."""
    return articles[0]["title"]


def press_name(row):
    """언론사 RSS는 press가 비어 있어 피드 이름(source)을 대신 씀."""
    if isinstance(row["press"], str):
        return row["press"]
    return "" if row["source"] in [*config.SECTIONS, "헤드라인"] else row["source"]


def to_article(row):
    return {
        "title": row["title"],
        "press": press_name(row),
        "date": None if pd.isna(row["date"]) else row["date"].strftime("%Y-%m-%d"),
        "url": row["link"],
    }


def representative(emb, index):
    """군집 중심에 가까운 순서로 기사 번호를 정렬."""
    center = emb[index].mean(axis=0)
    return index[np.argsort(-(emb[index] @ center))]


def build(df, emb):
    df = df.assign(date=parse_dates(df["pubDate"]))
    # TF-IDF가 영문을 소문자로 바꾸므로 대문자로 되돌림 (ai → AI)
    keywords = {c: [str(w).upper() for w in words]
                for c, words in cluster_keywords(df, top_n=N_KEYWORDS).items()}
    sizes = df["cluster"].value_counts()
    issues = []
    for c, count in sizes.items():
        index = np.flatnonzero(df["cluster"] == c)
        top = representative(emb, index)[:N_ARTICLES]
        articles = [to_article(df.iloc[i]) for i in top]
        issues.append({
            "id": f"topic-{c}",
            "title": make_title(keywords[c]),
            "summary": make_summary(articles),
            "keywords": keywords[c],
            "count": int(count),
            "hidden": bool(count < sizes.mean() * HIDDEN_RATIO),
            "articles": articles,
        })
    return {"total": len(df), "sample": False, "issues": issues}


def main():
    clean = pd.read_csv(config.DATA_DIR / "clean.csv")
    df = pd.read_csv(config.DATA_DIR / "clustered_umap.csv")
    emb = np.load(config.DATA_DIR / "embeddings.npy")
    if len(emb) != len(df) or not df["text"].equals(clean["text"]):
        raise SystemExit("❌ UMAP 결과가 지금 기사와 달라요. python cluster_umap.py 를 다시 실행하세요.")

    data = build(df, emb)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    hidden = sum(issue["hidden"] for issue in data["issues"])
    print(f"✅ 기사 {data['total']}건, 이슈 {len(data['issues'])}개(숨은 이슈 {hidden}개) → {OUT}")


if __name__ == "__main__":
    main()
