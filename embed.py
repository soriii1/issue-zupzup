"""3단계: clean.csv 의 텍스트를 한국어 SBERT로 임베딩해 embeddings.npy 로 저장.
※ 처음 실행 시 모델(수백 MB)을 자동 다운로드하므로 시간이 좀 걸림."""
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

import config


def main():
    df = pd.read_csv(config.DATA_DIR / "clean.csv")
    print(f"임베딩 모델 로딩: {config.EMBED_MODEL}")
    model = SentenceTransformer(config.EMBED_MODEL)

    emb = model.encode(
        df["text"].tolist(),
        show_progress_bar=True,
        batch_size=32,
        normalize_embeddings=True,  # 코사인 유사도 기반 군집용 정규화
    )

    out = config.DATA_DIR / "embeddings.npy"
    np.save(out, emb)
    print(f"✅ 임베딩 {emb.shape} → {out}")


if __name__ == "__main__":
    main()
