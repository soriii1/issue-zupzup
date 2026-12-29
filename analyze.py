"""5단계: 군집 결과에서 인사이트 추출 + 시각화.
- 군집별 대표 키워드 (자동 라벨)
- 군집 크기 = 이슈 비중
- 소수 군집 = 놓치기 쉬운 이슈
- 날짜별 시계열 = 이슈가 언제 떴나
- 2D 지도 (t-SNE)"""
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.manifold import TSNE

import config
from preprocess import parse_dates

# Mac 한글 폰트 (깨짐 방지)
matplotlib.rcParams["font.family"] = "AppleGothic"
matplotlib.rcParams["axes.unicode_minus"] = False


def cluster_keywords(df, top_n=6):
    """각 군집의 대표 키워드 추출 (TF-IDF). 형태소 분석기 없이 간단 버전."""
    vec = TfidfVectorizer(token_pattern=r"(?u)\b\w{2,}\b", max_features=2000)
    X = vec.fit_transform(df["text"])
    terms = np.array(vec.get_feature_names_out())
    result = {}
    for c in sorted(df["cluster"].unique()):
        mask = (df["cluster"] == c).values
        mean_tfidf = np.asarray(X[mask].mean(axis=0)).ravel()
        top = terms[mean_tfidf.argsort()[::-1][:top_n]]
        result[c] = list(top)
    return result


def plot_cluster_sizes(df):
    sizes = df["cluster"].value_counts().sort_index()
    plt.figure(figsize=(8, 4))
    plt.bar(sizes.index.astype(str), sizes.values, color="#4C78A8")
    plt.title("군집별 기사 수 (이슈 비중)")
    plt.xlabel("군집"); plt.ylabel("기사 수")
    plt.tight_layout()
    plt.savefig(config.OUTPUT_DIR / "cluster_sizes.png", dpi=120)
    plt.close()


def plot_scatter(df, emb):
    print("t-SNE 2D 투영 중... (조금 걸림)")
    xy = TSNE(n_components=2, random_state=42, init="pca",
              perplexity=min(30, len(df) - 1)).fit_transform(emb)
    plt.figure(figsize=(8, 7))
    sc = plt.scatter(xy[:, 0], xy[:, 1], c=df["cluster"], cmap="tab20", s=12, alpha=0.7)
    plt.title("뉴스 군집 2D 지도")
    plt.colorbar(sc, label="군집")
    plt.tight_layout()
    plt.savefig(config.OUTPUT_DIR / "scatter.png", dpi=120)
    plt.close()


def plot_timeline(df):
    if "pubDate" not in df.columns:
        return
    df = df.copy()
    df["date"] = parse_dates(df["pubDate"]).dt.date
    pivot = df.pivot_table(index="date", columns="cluster",
                           values="text", aggfunc="count").fillna(0)
    pivot.plot(figsize=(10, 5), cmap="tab20")
    plt.title("날짜별 군집 기사 수 (이슈 시계열)")
    plt.xlabel("날짜"); plt.ylabel("기사 수")
    plt.legend(title="군집", bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    plt.tight_layout()
    plt.savefig(config.OUTPUT_DIR / "timeline.png", dpi=120)
    plt.close()


def main():
    df = pd.read_csv(config.DATA_DIR / "clustered.csv")
    emb = np.load(config.DATA_DIR / "embeddings.npy")

    # 1) 군집 대표 키워드 (자동 라벨)
    kw = cluster_keywords(df)
    print("\n=== 군집별 대표 키워드 ===")
    for c, words in kw.items():
        n = int((df["cluster"] == c).sum())
        print(f"군집 {c:2d} ({n:3d}건): {', '.join(words)}")

    # 2) 소수 군집 = 덜 주목받은 이슈
    sizes = df["cluster"].value_counts()
    small = sizes[sizes < sizes.mean() * 0.5]
    print("\n=== 소수 군집 (놓치기 쉬운 이슈 후보) ===")
    for c in small.index:
        print(f"군집 {c} ({int(small[c])}건): {', '.join(kw[c])}")

    # 3) 시각화
    plot_cluster_sizes(df)
    plot_scatter(df, emb)
    plot_timeline(df)
    print(f"\n✅ 그래프 저장 → {config.OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
