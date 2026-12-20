"""프로젝트 전역 설정. 경로, 수집 설정, 모델 설정. (API 키 불필요)"""
from pathlib import Path

# ── 경로 ──────────────────────────────────────────────
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ── 수집 설정 ─────────────────────────────────────────
# 기본: 키워드 없이 '헤드라인 + 섹션 피드'를 통째로 수집 → 군집이 토픽을 스스로 발견.
# 구글 뉴스 표준 섹션 코드 (정치/경제/세계/IT/연예/스포츠/과학/건강 등)
SECTIONS = ["WORLD", "NATION", "BUSINESS", "TECHNOLOGY",
            "ENTERTAINMENT", "SPORTS", "SCIENCE", "HEALTH"]

# 피드당 수집 기사 수
ARTICLES_PER_QUERY = 100

# 데모 앱(app.py)에서 쓰는 키워드 검색용 (키워드 모드일 때)
QUERIES = [
    "경제", "부동산", "정치", "외교", "날씨",
    "인공지능", "스포츠", "연예", "건강", "교육",
    "환경", "사건사고", "증시", "취업", "여행",
]

# ── 모델 설정 ─────────────────────────────────────────
EMBED_MODEL = "jhgan/ko-sroberta-multitask"
N_CLUSTERS = None
K_RANGE = range(6, 16)
