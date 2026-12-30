import type { Issue } from "./types";

/** 문장과 뜻이 가장 가까운 이슈의 순서를 찾는다(SBERT). 없으면 -1. */
export async function findNearestIssue(query: string, issues: Issue[]): Promise<number> {
  try {
    const response = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    if (!response.ok) throw new Error();
    const { id } = (await response.json()) as { id: string | null };
    if (id === null) return -1;
    const found = issues.findIndex((issue) => issue.id === id);
    if (found >= 0) return found;
  } catch {
    // 아래 글자 겹침 방식으로 넘어간다
  }
  return findByLetters(query, issues);
}

/** 검색 서버가 꺼져 있을 때 쓰는 예비 방식. 글자가 겹치는 정도만 본다. */
function findByLetters(query: string, issues: Issue[]): number {
  const pairs = (text: string) => {
    const set = new Set<string>();
    for (const word of text.split(/[^0-9A-Za-z가-힣]+/))
      for (let i = 0; i < word.length - 1; i++) set.add(word.slice(i, i + 2).toLowerCase());
    return set;
  };
  const wanted = pairs(query);
  let best = -1;
  let bestScore = 0;
  issues.forEach((issue, i) => {
    const strong = pairs([issue.title, ...issue.keywords].join(" "));
    const weak = pairs([issue.summary, ...issue.articles.map((a) => a.title)].join(" "));
    let score = 0;
    for (const p of wanted) score += strong.has(p) ? 3 : weak.has(p) ? 1 : 0;
    if (score > bestScore) [best, bestScore] = [i, score];
  });
  return best;
}
