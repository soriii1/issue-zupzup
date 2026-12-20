"""4단계: 임베딩을 K-means로 군집. 군집 개수는 실루엣 점수로 자동 선택 가능."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

import config


def pick_k(emb, k_range):
    """여러 k를 시도해 실루엣 점수가 가장 높은 k를 고름."""
    best_k, best_score = None, -1
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(emb)
        score = silhouette_score(emb, labels)
        print(f"  k={k:2d} → 실루엣 {score:.3f}")
        if score > best_score:
            best_k, best_score = k, score
    print(f"✅ 자동 선택 k = {best_k} (실루엣 {best_score:.3f})")
    return best_k


def main():
    df = pd.read_csv(config.DATA_DIR / "clean.csv")
    emb = np.load(config.DATA_DIR / "embeddings.npy")

    k = config.N_CLUSTERS
    if k is None:
        print("군집 개수 자동 탐색 중...")
        k = pick_k(emb, config.K_RANGE)

    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    df["cluster"] = km.fit_predict(emb)

    out = config.DATA_DIR / "clustered.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"✅ {k}개 군집 완료 → {out}")


if __name__ == "__main__":
    main()
