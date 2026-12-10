import React from "react";

export default function ResultCards({
  results,
  scoreLabel,
  relevanceMap,
  onToggleRelevant,
}) {
  if (!results || results.length === 0) return null;

  return (
    <section className="entry-list" aria-label="Retrieved documents">
      {results.map((item) => {
        const isRelevant = relevanceMap[item.doc_id] ?? true;
        const descPreview =
          item.description && item.description.length > 260
            ? `${item.description.slice(0, 260)}...`
            : item.description;

        return (
          <article
            key={item.doc_id}
            className={`archive-entry ${isRelevant ? "" : "is-irrelevant"}`}
          >
            <div className="entry-top">
              <div className="entry-heading">
                <span className="entry-rank">{item.rank}.</span>
                <h2 className="entry-title">{item.title}</h2>
                <span className="entry-id">[{item.doc_id}]</span>
              </div>

              <label className="entry-check">
                <input
                  type="checkbox"
                  checked={isRelevant}
                  onChange={() => onToggleRelevant(item.doc_id)}
                />
                <span>Relevant</span>
              </label>
            </div>

            <div className="entry-meta">
              <span>{item.genres}</span>
              <span className="sep">·</span>
              <span>
                {scoreLabel}: <code>{item.score}</code>
              </span>
              <span className="sep">·</span>
              <span>
                Matched:{" "}
                <code>
                  {item.matched_terms.length > 0 ? item.matched_terms.join(", ") : "—"}
                </code>
              </span>
            </div>

            {descPreview && <p className="entry-desc">{descPreview}</p>}
          </article>
        );
      })}
    </section>
  );
}
