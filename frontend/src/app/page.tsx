import IssueSpace from "@/components/IssueSpace";
import type { IssueData } from "@/lib/types";
import data from "@/data/issues.json";

export default function Home() {
  // 많이 다뤄진 순서로 앞에 놓고, 숨은 이슈는 맨 안쪽에 둔다
  const issues = [...(data as IssueData).issues].sort(
    (a, b) => Number(a.hidden) - Number(b.hidden) || b.count - a.count,
  );
  return <IssueSpace data={{ ...(data as IssueData), issues }} />;
}
