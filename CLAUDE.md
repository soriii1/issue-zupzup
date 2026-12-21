# CLAUDE.md

이 파일은 AI(Claude)가 이 저장소에서 작업할 때 따르는 규칙과 맥락이다.

## 프로젝트 한 줄 요약
**이슈줍줍** — 구글 뉴스·언론사 RSS로 최신 기사를 모아 한국어 SBERT 임베딩 + K-means로
토픽별 군집을 만들고, 이슈 비중·시계열·소수 이슈(숨은 이슈)를 보여주는 머신러닝 프로젝트.
학교 과제(일상생활 문제 해결, 분류/군집/융합 중 '군집') + 포트폴리오용.

## 구조
| 파일 | 역할 |
|---|---|
| `config.py` | 경로, 수집 피드(섹션·언론사 RSS), 데모용 키워드, 모델·k 범위 |
| `collect.py` | 1단계 수집 → `data/raw.csv` (`fetch_headlines` 파이프라인용, `fetch_news` 데모용) |
| `preprocess.py` | 2단계 정제 → `data/clean.csv` |
| `embed.py` | 3단계 임베딩(`jhgan/ko-sroberta-multitask`) → `data/embeddings.npy` |
| `cluster.py` | 4단계 K-means, 실루엣으로 k 자동 선택 → `data/clustered.csv` |
| `analyze.py` | 5단계 키워드·비중·시계열·2D 지도 그래프 → `outputs/` |
| `compare.py` | K-means / 계층 / DBSCAN 실루엣 비교 → `outputs/algo_comparison.csv` |
| `main.py` | 1~5단계 한 번에 실행 |
| `app.py` | Streamlit 데모 (프론트) |

`data/`, `outputs/`, `.venv/`는 `.gitignore`에 들어 있어 커밋되지 않는다.

## 실행
```bash
source .venv/bin/activate
python main.py          # 분석 파이프라인
python compare.py       # 알고리즘 비교
streamlit run app.py    # 데모
```

## 작업 규칙
- **작업 하나 끝날 때마다 커밋한다.** 여러 작업을 한 커밋에 섞지 않는다.
- 커밋 메시지는 한국어, 접두어 사용: `feat:` 기능, `fix:` 버그, `docs:` 문서, `refactor:` 구조 변경, `chore:` 기타.
  예) `docs: README 프로젝트 소개 형식으로 정리`
- 커밋 후 `ai_log.md`에 무엇을 했는지 한 항목 추가한다 (그 기록도 같은 커밋 또는 바로 다음 `docs:` 커밋).
- 기존 파이프라인(`collect`~`analyze`)은 꼭 필요할 때만 최소한으로 고친다. 함수 이름·출력 파일 경로를 바꾸면 `app.py`, `main.py`도 같이 확인한다.
- 코드를 보여줄 때는 부분 diff보다 파일 전체 또는 함수 전체로 보여준다.
- 주석·문서·UI 문구는 한국어.
- Mac 환경(AppleGothic 폰트) 기준. 그래프 한글 깨짐 주의.
- API 키가 필요 없는 구조를 유지한다 (네이버 API 신규 발급 중단으로 RSS로 전환함).

## 알아둘 점
- 실루엣 점수가 낮게 나온다(K-means 약 0.03). 뉴스 제목 임베딩은 경계가 흐려서 생기는 현상으로, 보고서에서 한계로 설명한다. DBSCAN은 0.67이지만 대부분이 노이즈로 빠져 해석용으로 쓰기 어렵다.
- 수집 결과는 실행 시점에 따라 달라진다. 보고서 수치는 저장된 `data/` 기준.
