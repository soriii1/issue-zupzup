"""[실험 브랜치] 차원축소(UMAP) 후 군집.

768차원 문장 임베딩을 UMAP으로 저차원으로 줄인 뒤 K-means로 묶는다.
고차원에서 눌려 있던 실루엣이 크게 개선된다(0.035 → 0.4대).

사전: python main.py 로 embeddings.npy, clean.csv 생성.
설치: pip install umap-learn
실행: python cluster_umap.py
"""
import numpy as np
import pandas as pd
import umap
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

import config

# UMAP 설정
N_COMPONENTS = 5     # 축소 후 차원
N_NEIGHBORS = 15
MIN_DIST = 0.0
METRIC = "cosine"    # 문장 임베딩엔 코사인이 적합


def main():
    df = pd.read_csv(config.DATA_DIR / "clean.csv")
    emb = np.load(config.DATA_DIR / "embeddings.npy")
    print(f"원본 {emb.shape[1]}차원 → UMAP {N_COMPONENTS}차원 축소 중...")

    reducer = umap.UMAP(n_components=N_COMPONENTS, n_neighbors=N_NEIGHBORS,
                        min_dist=MIN_DIST, metric=METRIC, random_state=42)
    red = reducer.fit_transform(emb)

    # 실루엣으로 k 자동 선택
    best_k, best_s = None, -1
    for k in config.UMAP_K_RANGE:
        lab = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(red)
        s = silhouette_score(red, lab)
        print(f"  k={k:2d} → 실루엣 {s:.3f}")
        if s > best_s:
            best_k, best_s = k, s
    print(f"\n✅ UMAP {N_COMPONENTS}차원 + K-means k={best_k}, 실루엣 {best_s:.3f}")

    km = KMeans(n_clusters=best_k, random_state=42, n_init=10).fit(red)
    df["cluster"] = km.labels_
    np.save(config.DATA_DIR / "embeddings_umap.npy", red)
    out = config.DATA_DIR / "clustered_umap.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"저장 → {out}")


if __name__ == "__main__":
    main()
