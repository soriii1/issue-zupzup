"""UMAP 5차원에서 K-means · 계층 · DBSCAN 비교.
사전: python cluster_umap.py (embeddings_umap.npy 생성)
실행: python compare_umap.py
"""
import numpy as np
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.metrics import silhouette_score

import config
from compare import best_by_silhouette


def main():
    red = np.load(config.DATA_DIR / "embeddings_umap.npy")

    km = best_by_silhouette(
        red, lambda k: KMeans(n_clusters=k, random_state=42, n_init=10), config.UMAP_K_RANGE)
    ag = best_by_silhouette(
        red, lambda k: AgglomerativeClustering(n_clusters=k), config.UMAP_K_RANGE)
    print(f"K-means   군집 {km['k']}개, 실루엣 {km['silhouette']:.3f}")
    print(f"계층 군집 군집 {ag['k']}개, 실루엣 {ag['silhouette']:.3f}")

    print("\nDBSCAN (실루엣은 노이즈를 뺀 점수)")
    for eps in np.arange(0.1, 1.55, 0.1):
        labels = DBSCAN(eps=eps, min_samples=5).fit_predict(red)
        mask = labels != -1
        n = len(set(labels[mask]))
        noise = 100 * (~mask).mean()
        if n < 2:
            print(f"  eps={eps:.1f} 군집 {n}개, 노이즈 {noise:.0f}% (비교 불가)")
            continue
        s = silhouette_score(red[mask], labels[mask])
        biggest = 100 * np.bincount(labels[mask]).max() / len(red)
        print(f"  eps={eps:.1f} 군집 {n}개, 실루엣 {s:.3f}, "
              f"노이즈 {noise:.0f}%, 가장 큰 군집 {biggest:.0f}%")


if __name__ == "__main__":
    main()
