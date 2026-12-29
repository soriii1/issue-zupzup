"""군집이 구글 뉴스 섹션과 얼마나 일치하는지 채점.
섹션(스포츠, 건강 등)을 정답 대신 쓰는 참고용 평가. 섹션이 붙은 기사만 사용.

사전: python main.py (UMAP까지 비교하려면 python cluster_umap.py 도 실행)
실행: python evaluate.py
"""
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score

import config

K = 8            # 토픽 수를 똑같이 맞춰야 공정한 비교 (많을수록 순도가 올라감)
SEEDS = range(10)  # 시작값을 바꿔 10번 돌린 평균


def purity(labels, answer):
    """토픽마다 가장 많은 섹션에 속한 기사 비율."""
    return pd.crosstab(labels, answer).max(axis=1).sum() / len(answer)


def main():
    df = pd.read_csv(config.DATA_DIR / "clean.csv")
    emb = np.load(config.DATA_DIR / "embeddings.npy")
    mask = df["source"].isin(config.SECTIONS).values
    answer = df["source"][mask].values
    print(f"섹션이 붙은 기사 {mask.sum()}/{len(df)}건으로 채점 (토픽 {K}개)\n")

    def report(name, make_labels):
        scores = []
        for seed in SEEDS:
            labels = make_labels(seed)[mask]  # 군집은 전체로, 채점만 섹션 기사로
            scores.append((purity(labels, answer), adjusted_rand_score(answer, labels)))
        p, ari = np.mean(scores, axis=0)
        print(f"{name}: 순도 {100 * p:.0f}%, ARI {ari:.2f}")

    report("무작위        ",
           lambda s: np.random.default_rng(s).integers(0, K, len(df)))
    report("계층 군집     ",
           lambda s: AgglomerativeClustering(n_clusters=K).fit_predict(emb))
    report("K-means       ",
           lambda s: KMeans(n_clusters=K, random_state=s, n_init=10).fit_predict(emb))

    umap_path = config.DATA_DIR / "embeddings_umap.npy"
    if not umap_path.exists():
        print("UMAP 결과 없음 → python cluster_umap.py 를 먼저 실행하면 같이 비교돼요.")
        return
    red = np.load(umap_path)
    if len(red) != len(df):
        print("UMAP 결과가 지금 기사 수와 달라요 → python cluster_umap.py 를 다시 실행하세요.")
        return
    report("UMAP + K-means",
           lambda s: KMeans(n_clusters=K, random_state=s, n_init=10).fit_predict(red))


if __name__ == "__main__":
    main()
