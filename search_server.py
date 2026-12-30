"""검색 서버: 문장을 SBERT로 임베딩해 뜻이 가장 가까운 토픽을 찾아줌. (API 키 불필요)

사전: python export_web.py 까지 실행
실행: python search_server.py   → http://127.0.0.1:8000
웹 화면은 frontend/src/app/api/search/route.ts 를 거쳐 이 서버를 부른다.
"""
import json

import numpy as np
import pandas as pd
import uvicorn
from sentence_transformers import SentenceTransformer
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse
from starlette.routing import Route

import config

TOP_N = 3          # 토픽마다 가장 비슷한 기사 3건의 평균으로 점수를 매긴다
MIN_SCORE = 0.415  # 이보다 낮으면 가까운 이슈가 없다고 본다
MAX_LENGTH = 200


def score_topics(query, emb, clusters):
    """{군집 번호: 점수}. 큰 토픽은 중심이 흐려서 중심 대신 가장 비슷한 기사들을 본다."""
    similarity = emb @ query
    return {int(c): float(np.sort(similarity[clusters == c])[-TOP_N:].mean())
            for c in np.unique(clusters)}


def create_app():
    df = pd.read_csv(config.DATA_DIR / "clustered_umap.csv")
    emb = np.load(config.DATA_DIR / "embeddings.npy")
    if len(emb) != len(df):
        raise SystemExit("❌ 군집 결과가 지금 기사와 달라요. python cluster_umap.py 를 다시 실행하세요.")
    clusters = df["cluster"].to_numpy()
    model = SentenceTransformer(config.EMBED_MODEL)

    def find(text):
        scores = score_topics(model.encode(text, normalize_embeddings=True), emb, clusters)
        best = max(scores, key=scores.get)
        found = scores[best] >= MIN_SCORE
        return {"id": f"topic-{best}" if found else None, "score": round(scores[best], 3)}

    async def search(request):
        try:
            text = (await request.json())["query"].strip()[:MAX_LENGTH]
        except (json.JSONDecodeError, UnicodeDecodeError, KeyError, TypeError, AttributeError):
            text = ""
        if not text:
            return JSONResponse({"error": "query가 필요해요"}, status_code=400)
        return JSONResponse(await run_in_threadpool(find, text))

    return Starlette(routes=[Route("/search", search, methods=["POST"])])


if __name__ == "__main__":
    uvicorn.run(create_app(), host="127.0.0.1", port=8000)
