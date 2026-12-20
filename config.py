"""프로젝트 전역 설정. 경로, 수집 키워드, 모델 설정. (API 키 불필요)"""
from pathlib import Path

# ── 경로 ──────────────────────────────────────────────
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ── 수집 설정 ─────────────────────────────────────────
# 구글 뉴스 RSS에서 키워드별로 최신 기사를 모음. (키워드 자유 변경)
QUERIES = [
    "경제", "부동산", "정치", "외교", "날씨",
    "인공지능", "스포츠", "연예", "건강", "교육",
    "환경", "사건사고", "증시", "취업", "여행",
]

# 키워드당 수집 기사 수 (구글 뉴스 RSS는 키워드당 최대 ~100개)
ARTICLES_PER_QUERY = 100

# ── 모델 설정 ─────────────────────────────────────────
EMBED_MODEL = "jhgan/ko-sroberta-multitask"

# 군집 개수. None 이면 실루엣 점수로 자동 선택.
N_CLUSTERS = None
K_RANGE = range(6, 16)
