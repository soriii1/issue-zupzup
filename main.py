"""전체 파이프라인을 순서대로 실행.
개별 단계만 돌리고 싶으면 각 파일을 따로 실행해도 됨 (예: python collect.py)."""
import analyze
import cluster
import collect
import embed
import preprocess

if __name__ == "__main__":
    print("1/5 기사 수집"); collect.main()
    print("\n2/5 정제");     preprocess.main()
    print("\n3/5 임베딩");   embed.main()
    print("\n4/5 군집");     cluster.main()
    print("\n5/5 분석");     analyze.main()
    print("\n🎉 완료! outputs/ 폴더에서 그래프 확인")
