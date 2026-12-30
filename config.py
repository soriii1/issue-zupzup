"""프로젝트 전역 설정. 경로, 수집 설정, 모델 설정. (API 키 불필요)"""
from pathlib import Path

# ── 경로 ──────────────────────────────────────────────
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ── 수집 설정 ─────────────────────────────────────────
# 키워드 없이 수집: (1) 구글 뉴스 헤드라인+섹션 (2) 언론사별 RSS 전체기사
# → 미리 정한 키워드에 묶이지 않아 군집이 토픽을 스스로 발견.

# 구글 뉴스 표준 섹션 코드
SECTIONS = ["WORLD", "NATION", "BUSINESS", "TECHNOLOGY",
            "ENTERTAINMENT", "SPORTS", "SCIENCE", "HEALTH"]

# 언론사별 RSS (전체/최신 기사). 안 되는 피드는 자동으로 건너뜀(0건).
OUTLET_FEEDS = [
    ("연합뉴스", "https://www.yna.co.kr/rss/news.xml"),
    ("한겨레", "https://www.hani.co.kr/rss/"),
    ("경향신문", "https://www.khan.co.kr/rss/rssdata/total_news.xml"),
    ("동아일보", "https://rss.donga.com/total.xml"),
    ("국민일보", "http://rss.kmib.co.kr/data/kmibRssAll.xml"),
    ("서울신문", "https://www.seoul.co.kr/xml/rss/rss_all.xml"),
    ("세계일보", "http://rss.segye.com/segye_recent.xml"),
    ("머니투데이", "https://rss.mt.co.kr/mt_news.xml"),
    ("전자신문", "https://rss.etnews.com/Section901.xml"),
    ("노컷뉴스", "https://rss.nocutnews.co.kr/nocutnews.xml"),
    ("오마이뉴스", "http://rss.ohmynews.com/rss/ohmynews.xml"),
    ("블로터", "https://www.bloter.net/feed"),
]

# 피드당 수집 기사 수
ARTICLES_PER_QUERY = 100

# 데모 앱(app.py) 키워드 검색용
QUERIES = [
    "경제", "부동산", "정치", "외교", "날씨",
    "인공지능", "스포츠", "연예", "건강", "교육",
    "환경", "사건사고", "증시", "취업", "여행",
]

# ── 모델 설정 ─────────────────────────────────────────
EMBED_MODEL = "jhgan/ko-sroberta-multitask"
N_CLUSTERS = None
K_RANGE = range(6, 16)

# 화면에 보여줄 토픽(UMAP + K-means)의 개수 범위.
# 실루엣은 k가 커져도 비슷해서(0.43~0.46) 점수만으로는 못 고른다.
# 20보다 작으면 '건강', '스포츠' 같은 분야로 뭉치고, 35보다 크면 1~4건짜리로 쪼개진다.
UMAP_K_RANGE = range(20, 36)
