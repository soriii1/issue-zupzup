export type Article = {
  title: string;
  press: string;
  date: string | null; // YYYY-MM-DD, 피드에 날짜가 없으면 null
  url: string;
  image?: string; // 없으면 첫 키워드로 대신 채운다
};

export type Issue = {
  id: string;
  title: string;
  summary: string;
  keywords: string[];
  count: number;
  hidden: boolean; // 소수 군집 = 숨은 이슈
  articles: Article[];
};

export type IssueData = {
  total: number; // 전체 기사 수 (어디에도 안 묶인 기사 포함)
  sample: boolean; // 목업이면 true → 화면에 '예시 데이터' 표시
  issues: Issue[];
};
