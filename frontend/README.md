# 이슈줍줍 프론트

흩어진 기사가 모여 이슈가 되는 3D 공간 화면. 많이 다뤄진 이슈가 앞에, 숨은 이슈가 맨 안쪽에 있다.

## 실행
```bash
npm install
npm run dev    # http://localhost:3000
npm run build
```

## 스택
Next.js(App Router) + TypeScript, CSS Modules, Canvas 2D(점), CSS transform(카드)

Tailwind는 뼈대에 그대로 있지만, 이 화면은 피그마 수치를 옮기기 쉬운 CSS Modules로 만들었다.

## 구조
| 파일 | 역할 |
|---|---|
| `src/data/issues.json` | 화면 데이터. 루트의 `export_web.py`가 만든다 (`sample: true`면 '예시 데이터' 표시) |
| `src/lib/types.ts` | 데이터 형식 |
| `src/lib/space.ts` | 점 배치와 원근 계산 |
| `src/lib/search.ts` | 문장 → 가까운 이슈 (SBERT, 서버가 꺼져 있으면 글자 겹침) |
| `src/app/api/search/route.ts` | 검색 요청을 루트의 `search_server.py`로 전달 (주소는 환경 변수 `SEARCH_URL`) |
| `src/components/IssueCard.*` | 피그마 카드 (열림/닫힘) |
| `src/components/IssueSpace.*` | 로딩, 공간, 이동, 검색 |

## 폰트
- 프리젠테이션: SIL OFL, `public/fonts/`에 포함
- 그리운 김탕체: 파일 재배포 금지라 저장소에 넣지 않고 눈누 웹폰트로 불러옴

