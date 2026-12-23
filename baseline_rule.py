"""기준선(사람 규칙): 제목에 키워드가 있으면 그 토픽으로 분류.
사전: python main.py (clean.csv, embeddings.npy 생성)
실행: python baseline_rule.py
"""
import numpy as np
import pandas as pd
from sklearn.metrics import silhouette_score

import config

# 앞에 있는 키워드가 우선
RULES = ["경제", "증시", "부동산", "정치", "탄핵", "외교", "트럼프", "날씨", "추위",
         "건강", "치매", "ai", "인공지능", "해킹", "스포츠", "연예", "환경", "취업",
         "사건", "사고"]


def classify(titles):
    """처음 걸린 키워드 번호를 붙임. 하나도 없으면 -1(미분류)."""
    labels = []
    for title in titles:
        label = -1
        for i, keyword in enumerate(RULES):
            if keyword in title:
                label = i
                break
        labels.append(label)
    return np.array(labels)


def report(name, emb, labels):
    mask = labels != -1  # 미분류는 채점에서 제외
    score = silhouette_score(emb[mask], labels[mask])
    print(f"{name}: {mask.sum()}/{len(labels)}건 분류 "
          f"({100 * mask.mean():.1f}%), 실루엣 {score:.3f}")


def main():
    df = pd.read_csv(config.DATA_DIR / "clean.csv")
    emb = np.load(config.DATA_DIR / "embeddings.npy")

    # 보고서에 쓴 규칙: 'ai'가 소문자라 제목의 'AI'를 못 잡음
    report("보고서 규칙      ", emb, classify(df["title"]))
    # 제목을 소문자로 바꿔 'AI'도 잡히게 한 규칙
    report("대소문자 맞춘 규칙", emb, classify(df["title"].str.lower()))


if __name__ == "__main__":
    main()
