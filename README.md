# 📰 이슈줍줍

> 쏟아지는 뉴스, AI가 토픽별로 주워 담아 드립니다.

**이슈줍줍**은 최신 뉴스 기사를 자동으로 모아 **비슷한 기사끼리 묶고(군집)**,
지금 어떤 이슈가 크게 다뤄지는지, 언제 떠올랐는지, 덜 주목받는 이슈는 무엇인지 한눈에 보여주는 서비스입니다.

API 키 없이 바로 실행할 수 있어요. (토픽 제목을 AI로 만드는 단계만 선택으로 Claude API를 씁니다)

---

## 🤔 왜 만들었나

뉴스는 하루에도 수천 건씩 쏟아지지만, 포털 메인에 걸린 몇 개만 보고 지나치기 쉽습니다.

- 오늘 **가장 많이 다뤄지는 이슈**는 뭘까?
- 그 이슈는 **언제부터** 떴을까?
- 기사 수는 적지만 **놓치면 안 되는 이슈**는 없을까?

사람이 직접 분류하지 않아도, 기사 제목의 **의미**만으로 토픽을 스스로 찾아내도록 만들었습니다.

## ✨ 주요 기능

| 기능 | 설명 |
|---|---|
| 🔄 실시간 수집 | 버튼 한 번으로 그 시점 최신 기사를 수집 |
| 🗂️ 토픽 카드 | 군집마다 대표 키워드와 기사 목록 표시 |
| 📊 이슈 비중 | 토픽별 기사 수로 "얼마나 크게 다뤄지는지" 비교 |
| 📈 이슈 시계열 | 날짜별로 토픽이 언제 늘고 줄었는지 |
| 🗺️ 뉴스 지도 | 기사들을 2D 평면에 찍어 토픽 간 거리 시각화 |
| 🔎 토픽 찾기 | 문장을 입력하면 가장 가까운 토픽을 알려줌 |

## 🛠️ 어떻게 동작하나

```
수집 ─▶ 정제 ─▶ 임베딩 ─▶ 군집 ─▶ 분석
RSS     중복·태그   SBERT    K-means   비중·시계열·소수 이슈
        제거        벡터화   (k 자동)  키워드·2D 지도
```

1. **수집** — 구글 뉴스 헤드라인·섹션 피드와 주요 언론사 RSS를 키워드 없이 통째로 수집합니다.
   검색어로 모으면 군집이 결국 검색어대로 나뉘기 때문에, 미리 정한 틀 없이 모아야 AI가 토픽을 *스스로* 발견할 수 있습니다.
2. **정제** — HTML 태그, 언론사 꼬리표, 중복 기사와 함께 포토·부고·인사·운세처럼 이슈가 아닌 기사를 제거합니다.
3. **임베딩** — 한국어 문장 임베딩 모델 `jhgan/ko-sroberta-multitask`로 제목을 벡터로 바꿉니다.
   형태소 분석 없이도 "금리 인상"과 "기준금리 올려"처럼 표현이 달라도 뜻이 비슷하면 가까워집니다.
4. **군집** — K-means로 묶고, 군집 개수 k는 실루엣 점수로 자동 선택합니다.
5. **분석** — TF-IDF로 군집별 대표 키워드를 뽑아 자동 라벨을 붙이고, 비중·시계열·소수 군집을 분석합니다.

## 🔬 알고리즘 비교

같은 임베딩(기사 785건)에 세 가지 군집 알고리즘을 적용해 비교했습니다. (`compare.py`)

| 모델 | 군집 수 | 실루엣 | 비고 |
|---|---|---|---|
| **K-means** ✅ | 8 | 0.033 | k 자동 선택, 토픽이 고르게 나뉨 |
| 계층 군집 | 10 | 0.024 | K-means와 비슷하나 점수 낮음 |
| DBSCAN | 2 | 0.672 | 779건이 노이즈로 빠져 실제로 쓸 수 없음 |

DBSCAN은 점수만 높고 거의 모든 기사를 노이즈로 버려서, 해석 가능한 토픽을 주는 **K-means**를 최종 모델로 선택했습니다.

웹 화면의 토픽은 UMAP으로 5차원까지 줄인 뒤 K-means로 묶습니다(33개, 줄인 공간에서 실루엣 0.445).
구글 뉴스 섹션을 정답 대신 놓고 토픽 8개로 맞춰 비교하면, 순도가 K-means 48%에서 UMAP + K-means 55%로 올라갑니다. (`evaluate.py`)

> **한계** — 뉴스 제목은 여러 주제가 섞여 있어(예: "AI 규제 법안 국회 통과" = 기술 + 정치) 토픽 경계가 흐리고,
> 그래서 실루엣 점수가 전반적으로 낮게 나옵니다.

## 🚀 실행 방법

```bash
git clone https://github.com/soriii1/issue-zupzup.git
cd issue-zupzup

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
> `sentence-transformers`는 처음 설치·실행할 때 모델을 내려받느라 시간이 좀 걸립니다.

**데모 실행**
```bash
streamlit run app.py
```
브라우저가 열리면 **"🔄 최신 뉴스로 분석하기"** 버튼을 누르세요.

**분석 파이프라인 실행**
```bash
python main.py       # 수집 → 정제 → 임베딩 → 군집 → 분석 한 번에
python compare.py    # 알고리즘 비교
```
그래프는 `outputs/` 폴더에 저장됩니다.

**웹 화면 실행** (분석 파이프라인을 먼저 실행)
```bash
python cluster_umap.py    # 화면용 토픽
python label_topics.py    # AI 제목·요약 (선택)
python export_web.py      # 화면 데이터
python search_server.py   # 검색 서버 (켜 둔 채로)
```
```bash
cd frontend && npm install && npm run dev   # 새 터미널에서, http://localhost:3000
```
AI 제목은 Claude API 인증이 필요합니다: `ant auth login   # 또는 ANTHROPIC_API_KEY 설정, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart`

## 📁 폴더 구조

```
issue-zupzup/
├── app.py           # Streamlit 데모
├── main.py          # 파이프라인 전체 실행
├── config.py        # 경로·수집 피드·모델 설정
├── collect.py       # 1. 수집      → data/raw.csv
├── preprocess.py    # 2. 정제      → data/clean.csv
├── embed.py         # 3. 임베딩    → data/embeddings.npy
├── cluster.py       # 4. 군집      → data/clustered.csv
├── analyze.py       # 5. 분석·그래프 → outputs/
├── compare.py       # 알고리즘 비교 → outputs/algo_comparison.csv
├── cluster_umap.py  # UMAP + K-means → data/clustered_umap.csv
├── label_topics.py  # AI 토픽 제목·요약 → data/labels.json
├── search_server.py # 뜻으로 찾는 검색 서버
├── export_web.py    # 웹 화면 데이터 → frontend/src/data/issues.json
├── compare_umap.py  # UMAP 공간에서 알고리즘 비교
├── baseline_rule.py # 키워드 규칙 기준선
├── evaluate.py      # 구글 뉴스 섹션과 일치도 평가
├── frontend/        # Next.js 웹 화면
├── CLAUDE.md        # AI 작업 규칙
├── ai_log.md        # AI 활용 기록
└── requirements.txt
```

## 🧰 기술 스택

`Python` · `Streamlit` · `sentence-transformers (ko-sroberta)` · `scikit-learn` · `pandas` · `matplotlib` · `feedparser`

## 📌 데이터 출처

- 구글 뉴스 RSS (헤드라인 + WORLD·NATION·BUSINESS 등 8개 섹션)
- 언론사 RSS (연합뉴스, 한겨레, 경향신문, 동아일보 등)
- 수집 항목: 제목, 언론사, 발행일, 링크, 수집 피드

## 🌱 앞으로 해볼 것

- 토픽별 감정 분석을 붙여 "어떤 이슈가 부정적으로 다뤄지는지" (군집 + 분류 융합)
- 언론사별로 같은 토픽을 얼마나 다루는지 비교
- 형태소 분석기(KoNLPy)로 대표 키워드 품질 개선
