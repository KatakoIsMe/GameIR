import React from "react";

const SAMPLE_QUERIES = [
  { label: "action", method: "vsm" },
  { label: "rpg", method: "vsm" },
  { label: "strategy", method: "vsm" },
  { label: "dragon", method: "vsm" },
  { label: "action AND adventure", method: "boolean" },
  { label: "rpg OR strategy", method: "boolean" },
  { label: "shooter NOT zombie", method: "boolean" },
];

export default function SearchBar({
  query,
  setQuery,
  method,
  setMethod,
  topK,
  setTopK,
  onSubmit,
  isSearching,
  onSelectSample,
}) {
  const handleFormSubmit = (e) => {
    e.preventDefault();
    onSubmit();
  };

  return (
    <form className="search-form" onSubmit={handleFormSubmit}>
      <div className="search-input-row">
        <input
          id="query-input"
          type="text"
          className="search-input"
          placeholder="Enter game title, genre, or Boolean expression (e.g. action AND adventure)"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button
          type="submit"
          className="search-btn"
          disabled={isSearching || !query.trim()}
        >
          {isSearching ? "Searching..." : "Search"}
        </button>
      </div>

      <div className="search-options-row">
        <div className="inline-controls">
          <label htmlFor="method-select">
            Model:
            <select
              id="method-select"
              value={method}
              onChange={(e) => setMethod(e.target.value)}
            >
              <option value="vsm">Vector Space Model (VSM)</option>
              <option value="boolean">Boolean Retrieval</option>
            </select>
          </label>

          <label htmlFor="topk-select">
            Limit:
            <select
              id="topk-select"
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value))}
            >
              <option value={5}>Top 5</option>
              <option value={10}>Top 10</option>
            </select>
          </label>
        </div>

        <div className="sample-links">
          <span className="sample-heading">Examples:</span>
          {SAMPLE_QUERIES.map((item, idx) => (
            <React.Fragment key={item.label}>
              <button
                type="button"
                className="sample-link"
                onClick={() => onSelectSample(item.label, item.method)}
                title={`Run with ${item.method.toUpperCase()}`}
              >
                {item.label}
              </button>
              {idx < SAMPLE_QUERIES.length - 1 && <span className="sep">·</span>}
            </React.Fragment>
          ))}
        </div>
      </div>
    </form>
  );
}
