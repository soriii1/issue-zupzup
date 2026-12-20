"""Streamlit 데모: '최신 뉴스로 분석하기' 버튼을 누르면
그 시점 최신 기사를 구글 뉴스 RSS로 모아 → 임베딩 → 군집 → 오늘의 토픽을 보여줌.

실행:  streamlit run app.py
"""
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score
from sentence_transformers import SentenceTransformer

import config
from collect import fetch_news
from preprocess import clean_text

st.set_page_config(page_title="이슈줍줍", page_icon="📰", layout="wide")


@st.cache_resource(show_spinner="임베딩 모델 로딩 중... (처음 한 번만 오래 걸림)")
def load_model():
    return SentenceTransformer(config.EMBED_MODEL)


def collect_df(queries, per_query):
    """키워드들로 최신 기사를 모아 정제된 DataFrame 반환."""
    items = []
    for q in queries:
        items.extend(fetch_news(q, per_query))
    df = pd.DataFrame(items)
    if df.empty:
        return df
    df["title"] = df["title"].map(clean_text)
    df["text"] = df["title"]  # 제목 기반 군집
    df = df[df["text"].str.len() > 5].drop_duplicates(subset="text").reset_index(drop=True)
    return df


def run_clustering(emb, k, k_range):
    if k is None:
        best_k, best_score = None, -1
        for kk in [x for x in k_range if x < len(emb)]:
            labels = KMeans(n_clusters=kk, random_state=42, n_init=10).fit_predict(emb)
            score = silhouette_score(emb, labels)
            if score > best_score:
                best_k, best_score = kk, score
        k = best_k
    return KMeans(n_clusters=k, random_state=42, n_init=10).fit(emb)


def cluster_keywords(df, top_n=5):
    vec = TfidfVectorizer(token_pattern=r"(?u)\b\w{2,}\b", max_features=2000)
    X = vec.fit_transform(df["text"])
    terms = np.array(vec.get_feature_names_out())
    out = {}
    for c in sorted(df["cluster"].unique()):
        mask = (df["cluster"] == c).values
        mean_tfidf = np.asarray(X[mask].mean(axis=0)).ravel()
        out[c] = list(terms[mean_tfidf.argsort()[::-1][:top_n]])
    return out


# ── 사이드바 ──
st.sidebar.header("⚙️ 설정")
kw_text = st.sidebar.text_area("검색 키워드 (쉼표로 구분)",
                               value=", ".join(config.QUERIES), height=120)
per_query = st.sidebar.slider("키워드당 기사 수", 20, 100, 50, step=10)
auto_k = st.sidebar.checkbox("군집 개수 자동 선택 (실루엣)", value=True)
fixed_k = st.sidebar.slider("군집 개수 (수동)", 3, 20, 8, disabled=auto_k)

# ── 본문 ──
st.title("📰 이슈줍줍")
st.caption("구글 뉴스 RSS로 최신 기사를 모아 AI가 토픽별로 묶어줍니다.")

if st.button("🔄 최신 뉴스로 분석하기", type="primary"):
    queries = [q.strip() for q in kw_text.split(",") if q.strip()]
    with st.spinner("최신 기사 수집 중..."):
        df = collect_df(queries, per_query)

    if df.empty or len(df) < 5:
        st.warning("수집된 기사가 너무 적어요. 키워드나 기사 수를 늘려보세요.")
        st.stop()

    model = load_model()
    with st.spinner(f"기사 {len(df)}건 임베딩 + 군집 중..."):
        emb = model.encode(df["text"].tolist(), normalize_embeddings=True, batch_size=32)
        km = run_clustering(emb, None if auto_k else fixed_k, config.K_RANGE)
        df["cluster"] = km.labels_
        kw = cluster_keywords(df)

    st.session_state.update(df=df, emb=emb, km=km, kw=kw)

# ── 결과 ──
if "df" in st.session_state:
    df = st.session_state["df"]
    emb = st.session_state["emb"]
    km = st.session_state["km"]
    kw = st.session_state["kw"]

    c1, c2, c3 = st.columns(3)
    c1.metric("수집 기사", f"{len(df)}건")
    c2.metric("토픽(군집) 수", f"{df['cluster'].nunique()}개")
    c3.metric("키워드 수", f"{df['query'].nunique()}개")

    st.subheader("🗂️ 토픽별 보기 (큰 순)")
    sizes = df["cluster"].value_counts()
    for c in sizes.index:
        with st.expander(f"토픽 {c} · {sizes[c]}건 — {', '.join(kw[c])}"):
            for _, row in df[df["cluster"] == c].head(8).iterrows():
                st.markdown(f"- {row['title']}")

    st.subheader("📊 토픽별 기사 수 (이슈 비중)")
    st.bar_chart(sizes.sort_index())

    if "pubDate" in df.columns:
        tmp = df.copy()
        tmp["date"] = pd.to_datetime(tmp["pubDate"], errors="coerce").dt.date
        timeline = tmp.pivot_table(index="date", columns="cluster",
                                   values="text", aggfunc="count").fillna(0)
        timeline.columns = [f"토픽{c}" for c in timeline.columns]
        st.subheader("📈 날짜별 추이 (이슈 시계열)")
        st.line_chart(timeline)

    st.subheader("🗺️ 뉴스 군집 2D 지도")
    xy = PCA(n_components=2, random_state=42).fit_transform(emb)
    plot_df = pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "토픽": df["cluster"].astype(str)})
    st.scatter_chart(plot_df, x="x", y="y", color="토픽")

    st.subheader("🔎 이 문장은 어느 토픽?")
    user_text = st.text_input("기사 제목이나 문장을 넣어보세요")
    if user_text:
        model = load_model()
        q = model.encode([user_text], normalize_embeddings=True)[0]
        dists = ((km.cluster_centers_ - q) ** 2).sum(axis=1)
        best = int(dists.argmin())
        st.success(f"→ **토픽 {best}** 에 가장 가까워요: {', '.join(kw[best])}")
else:
    st.info("왼쪽에서 설정을 고르고 **'최신 뉴스로 분석하기'** 버튼을 눌러보세요.")
