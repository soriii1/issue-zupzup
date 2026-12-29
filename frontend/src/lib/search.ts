import type { Issue } from "./types";

/**
 * 문장과 가장 가까운 이슈의 순서를 찾는다. 없으면 -1.
 * 지금은 글자가 겹치는 정도만 본다. 나중에 SBERT 유사도 API로 바꿀 자리.
 */
export function findNearestIssue(query: string, issues: Issue[]): number {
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
