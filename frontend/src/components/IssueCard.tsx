import type { Issue } from "@/lib/types";
import styles from "./IssueCard.module.css";

type Props = {
  issue: Issue;
  total: number;
  active: boolean; // 맨 앞에 있는 카드인지
  open: boolean; // 기사 목록이 펼쳐졌는지
  onToggle: () => void;
};

export default function IssueCard({ issue, total, active, open, onToggle }: Props) {
  const share = ((issue.count / total) * 100).toFixed(1);
  const listId = `articles-${issue.id}`;

  return (
    <div className={styles.card} inert={!active}>
      <div className={styles.head}>
        <p className={styles.meta}>
          {issue.hidden && "숨은 이슈, "}기사 {issue.count}건, {share}%
        </p>
        <h2 className={styles.title}>{issue.title}</h2>
        <p className={styles.summary}>{issue.summary}</p>
        <ul className={styles.chips} aria-label="키워드">
          {issue.keywords.map((keyword) => (
            <li key={keyword}>{keyword}</li>
          ))}
        </ul>
      </div>

      <button className={styles.toggle} aria-expanded={open} aria-controls={listId} onClick={onToggle}>
        {open ? "기사 닫기" : "기사 보기"}
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/icons/down.svg" width={16} height={16} alt="" data-open={open} />
      </button>

      <div className={styles.fold} data-open={open} id={listId} inert={!open}>
        <div className={styles.clip}>
          <ul className={styles.list}>
            {issue.articles.slice(0, 3).map((article) => (
              <li key={article.title}>
                <a href={article.url} target="_blank" rel="noopener noreferrer" draggable={false}>
                  {article.image ? (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img className={styles.thumb} src={article.image} alt="" draggable={false} />
                  ) : (
                    <span className={styles.thumb} aria-hidden="true">{issue.keywords[0]}</span>
                  )}
                  <span className={styles.text}>
                    <span className={styles.headline}>{article.title}</span>
                    <span className={styles.source}>
                      {article.date && `${article.date.replaceAll("-", ".")}. `}{article.press}
                    </span>
                  </span>
                </a>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
