import React from "react";

export default function QueryInspector({ searchResponse, relevantCount }) {
  if (!searchResponse) return null;
  const { method, top_k, total_found, elapsed_ms, query_analysis } = searchResponse;
  const precisionAtK = total_found > 0 ? relevantCount / top_k : 0;

  return (
    <section className="meta-strip" aria-label="Query metadata and evaluation">
      <div className="meta-left">
        <span>
          <strong>{total_found}</strong> results
        </span>
        <span className="sep">·</span>
        <span>
          {method === "vsm" ? "VSM (TF-IDF + Cosine)" : "Boolean Inverted Index"}
        </span>
        <span className="sep">·</span>
        <span>{elapsed_ms} ms</span>
        <span className="sep">·</span>
        <span className="tokens-inline">
          Tokens:{" "}
          {query_analysis.tokens.length > 0 ? (
            <code>{query_analysis.tokens.join(", ")}</code>
          ) : (
            <em>none</em>
          )}
        </span>
      </div>

      {total_found > 0 && (
        <div className="meta-precision">
          Precision@{top_k}:{" "}
          <strong>
            {relevantCount}/{top_k} ({precisionAtK.toFixed(2)} /{" "}
            {Math.round(precisionAtK * 100)}%)
          </strong>
        </div>
      )}
    </section>
  );
}
