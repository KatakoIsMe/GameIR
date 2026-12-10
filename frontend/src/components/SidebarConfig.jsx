import React, { useEffect, useState } from "react";

export default function SidebarConfig({ stats, onReindex, isReindexing }) {
  const [nDocs, setNDocs] = useState(stats?.indexed_docs || 300);

  useEffect(() => {
    if (stats?.indexed_docs) setNDocs(stats.indexed_docs);
  }, [stats?.indexed_docs]);

  return (
    <nav className="utility-bar" aria-label="Collection settings">
      <div className="utility-left">
        <span className="utility-brand">GAME ARCHIVE INDEX</span>
        <span className="sep">·</span>
        <span>
          <strong>{stats?.indexed_docs ?? "—"}</strong> documents
        </span>
        <span className="sep">·</span>
        <span>
          <strong>{stats?.vocabulary_size ?? "—"}</strong> unique terms
        </span>
      </div>

      <div className="utility-right">
        <label htmlFor="doc-slider" className="utility-label">
          Corpus size: <strong>{nDocs}</strong>
        </label>
        <input
          id="doc-slider"
          type="range"
          min={100}
          max={1000}
          step={50}
          value={nDocs}
          onChange={(e) => setNDocs(Number(e.target.value))}
          className="utility-slider"
        />
        <button
          type="button"
          className="text-action"
          disabled={isReindexing}
          onClick={() => onReindex(nDocs)}
        >
          {isReindexing ? "Rebuilding..." : "Rebuild index"}
        </button>
      </div>
    </nav>
  );
}
