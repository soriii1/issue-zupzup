"""2단계: raw.csv 를 정제해 clean.csv 로 저장.
구글 뉴스 RSS는 '제목'이 핵심 신호라 제목을 군집 텍스트로 사용."""
import html
import re

import pandas as pd

import config

TAG = re.compile(r"<[^>]+>")


def clean_text(s):
    if not isinstance(s, str):
        return ""
    s = TAG.sub(" ", s)        # HTML 태그 제거
    s = html.unescape(s)        # &quot; 같은 엔티티 복원
    s = re.sub(r"\s+", " ", s)  # 공백 정리
    return s.strip()


def parse_dates(dates):
    """피드마다 다른 날짜 형식을 모두 읽어 한국 시간으로 통일. 날짜가 없으면 NaT."""
    parsed = pd.to_datetime(dates, format="mixed", errors="coerce", utc=True)
    return parsed.dt.tz_convert("Asia/Seoul")


def main():
    df = pd.read_csv(config.DATA_DIR / "raw.csv")
    df["title"] = df["title"].map(clean_text)
    df["text"] = df["title"]  # 군집에 쓸 텍스트 = 제목

    df = df[df["text"].str.len() > 5]
    df = df.drop_duplicates(subset="text").reset_index(drop=True)

    out = config.DATA_DIR / "clean.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"✅ 정제 후 {len(df)}건 → {out}")


if __name__ == "__main__":
    main()
