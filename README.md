# 이슈줍줍 — 뉴스 토픽 군집 & 이슈 분석

구글 뉴스 RSS로 기사를 모아, 문장 임베딩 + K-means로 **토픽별 군집**을 만들고
이슈 비중·시계열·소수 이슈를 분석하는 포트폴리오용 머신러닝 프로젝트.
**API 키·회원가입이 필요 없다.**

## 문제 정의
수많은 뉴스 속에서 (1) 어떤 이슈가 크게 다뤄지는지, (2) 언제 떴는지,
(3) 덜 주목받지만 존재하는 이슈는 무엇인지 자동으로 파악한다.

## 폴더 구조
```
news-topic-clustering/
├── config.py        # 경로·키워드·모델 설정
├── collect.py       # 1단계: 구글 뉴스 RSS로 기사 수집 → data/raw.csv
├── preprocess.py    # 2단계: 정제(태그 제거·중복 제거) → data/clean.csv
├── embed.py         # 3단계: 한국어 SBERT 임베딩 → data/embeddings.npy
├── cluster.py       # 4단계: K-means 군집 → data/clustered.csv
├── analyze.py       # 5단계: 인사이트 추출 + 그래프 → outputs/
├── main.py          # 1~5단계 한 번에 실행
├── app.py           # Streamlit 데모
└── requirements.txt
```

## 설치
```bash
cd news-topic-clustering
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
> `sentence-transformers` 는 처음 설치/실행 시 용량이 커서 시간이 좀 걸림.

## 실행 (분석 파이프라인)
```bash
python main.py          # 전체 파이프라인
# 또는 단계별로
python collect.py
python preprocess.py
python embed.py
python cluster.py
python analyze.py
```

## 데모 실행 (Streamlit)
```bash
streamlit run app.py
```
브라우저가 열리면 **"최신 뉴스로 분석하기"** 버튼 클릭 → 그 시점 최신 기사를
수집·군집해 토픽 카드, 이슈 비중 차트, 시계열, 2D 지도를 보여준다.
문장을 입력하면 어느 토픽에 가까운지도 알려준다.

## 결과물 (outputs/)
- `cluster_sizes.png` — 군집별 기사 수 (이슈 비중)
- `timeline.png` — 날짜별 군집 분포 (이슈 시계열)
- `scatter.png` — 뉴스 군집 2D 지도 (t-SNE)
- 콘솔: 군집별 대표 키워드, 소수 군집 목록

## 방법론 요약 (발표용)
1. **수집**: 구글 뉴스 RSS, 다양한 키워드로 최신 기사 수집 (키 불필요)
2. **임베딩**: 한국어 SBERT(`ko-sroberta-multitask`)로 제목을 벡터화
   (형태소 분석 없이 문맥 기반 벡터 → 유사한 기사끼리 가까워짐)
3. **군집**: K-means, 군집 개수는 실루엣 점수로 자동 선택
4. **분석**: 군집 크기(비중), 시계열(부상 시점), 소수 군집(숨은 이슈), 2D 시각화

## 데이터 출처
- 구글 뉴스 RSS (`https://news.google.com/rss/search`) 공개 피드
- 주요 열: 제목, 언론사, 날짜(pubDate), 링크, 검색어

## 향후 확장 아이디어
- 토픽별 감정 분석 결합 (군집 + 감정 → "융합")
- 언론사별 토픽 비교
- 형태소 분석기(KoNLPy) 적용해 키워드 품질 개선
