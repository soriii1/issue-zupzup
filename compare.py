"""K-means · 계층 군집 · DBSCAN 세 알고리즘을 같은 임베딩에 돌려 실루엣 점수로 비교.
사전 준비: preprocess.py, embed.py 실행 (clean.csv, embeddings.npy 필요).
실행: python compare.py
"""
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.metrics import silhouette_score

import config


def best_by_silhouette(emb, make_model, k_range):
    """k를 바꿔가며 실루엣이 가장 높은 설정을 고름 (K-means/계층 공용)."""
    best = {"k": None, "silhouette": -1, "labels": None}
    for k in [x for x in k_range if x < len(emb)]:
        labels = make_model(k).fit_predict(emb)
        if len(set(labels)) < 2:
            continue
        s = silhouette_score(emb, labels)
        if s > best["silhouette"]:
            best = {"k": k, "silhouette": s, "labels": labels}
    return best


def best_dbscan(emb, eps_list, min_samples=3):
    """eps를 바꿔가며 돌려, 노이즈(-1) 제외 실루엣이 가장 좋은 설정을 고름.
    DBSCAN은 군집 개수를 미리 정하지 않고 밀도로 자동으로 찾음."""
    best = {"eps": None, "silhouette": -1, "n_clusters": 0,
            "noise": len(emb), "labels": None}
    for eps in eps_list:
        labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(emb)
        mask = labels != -1  # 노이즈 제외
        n_clusters = len(set(labels[mask]))
        if n_clusters < 2:
            continue
        s = silhouette_score(emb[mask], labels[mask])
        if s > best["silhouette"]:
            best = {"eps": eps, "silhouette": s, "n_clusters": n_clusters,
                    "noise": int((labels == -1).sum()), "labels": labels}
    return best


def main():
    try:
        emb = np.load(config.DATA_DIR / "embeddings.npy")
    except FileNotFoundError:
        raise SystemExit("❌ embeddings.npy 가 없어. 먼저 `python embed.py` (또는 main.py) 를 돌려줘.")

    print(f"임베딩 {emb.shape} 로 3개 알고리즘 비교\n")

    # 1) K-means (개수 정해야 함 → 실루엣으로 자동 선택)
    km = best_by_silhouette(
        emb, lambda k: KMeans(n_clusters=k, random_state=42, n_init=10), config.K_RANGE)
    # 2) 계층 군집 (개수 정해야 함 → 실루엣으로 자동 선택)
    ag = best_by_silhouette(
        emb, lambda k: AgglomerativeClustering(n_clusters=k), config.K_RANGE)
    # 3) DBSCAN (개수 자동 → eps만 탐색)
    db = best_dbscan(emb, eps_list=[round(x, 2) for x in np.arange(0.3, 1.05, 0.1)])

    rows = [
        {"모델": "K-means", "군집수": km["k"],
         "실루엣": round(km["silhouette"], 3),
         "비고": f"k={km['k']} (실루엣으로 자동 선택)"},
        {"모델": "계층 군집", "군집수": ag["k"],
         "실루엣": round(ag["silhouette"], 3),
         "비고": f"k={ag['k']} (실루엣으로 자동 선택)"},
        {"모델": "DBSCAN", "군집수": db["n_clusters"],
         "실루엣": round(db["silhouette"], 3) if db["labels"] is not None else None,
         "비고": (f"eps={db['eps']}, 노이즈 {db['noise']}개 (개수 자동)"
                  if db["labels"] is not None else "적절한 군집 못 찾음")},
    ]
    result = pd.DataFrame(rows)
    print(result.to_string(index=False))

    out = config.OUTPUT_DIR / "algo_comparison.csv"
    result.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n✅ 저장 → {out}")

    # 보고서용 요약
    scores = [("K-means", km["silhouette"]),
              ("계층 군집", ag["silhouette"]),
              ("DBSCAN", db["silhouette"])]
    winner = max(scores, key=lambda x: x[1])
    print(f"\n📌 실루엣 기준 1위: {winner[0]} ({winner[1]:.3f})")
    print("   분류 지표(정밀도·재현율·F1·AUC)는 군집이라 '해당 없음',")
    print("   1순위 지표 = 실루엣 점수.")


if __name__ == "__main__":
    main()
