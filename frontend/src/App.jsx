import React, { useEffect, useState } from "react";
import { irClient } from "./api/irClient";
import SidebarConfig from "./components/SidebarConfig";
import SearchBar from "./components/SearchBar";
import QueryInspector from "./components/QueryInspector";
import ResultsTable from "./components/ResultsTable";
import ResultCards from "./components/ResultCards";

export default function App() {
  const [stats, setStats] = useState(null);
  const [query, setQuery] = useState("");
  const [method, setMethod] = useState("vsm");
  const [topK, setTopK] = useState(5);

  const [searchResponse, setSearchResponse] = useState(null);
  const [relevanceMap, setRelevanceMap] = useState({});
  const [isSearching, setIsSearching] = useState(false);
  const [isReindexing, setIsReindexing] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    irClient
      .getStats()
      .then(setStats)
      .catch((err) => setError(err.message));
  }, []);

  const executeSearch = async (overrideQuery, overrideMethod) => {
    const activeQuery = overrideQuery ?? query;
    const activeMethod = overrideMethod ?? method;
    if (!activeQuery.trim()) return;

    setError("");
    setIsSearching(true);
    try {
      const data = await irClient.search({
        query: activeQuery,
        method: activeMethod,
        topK,
      });
      setSearchResponse(data);
      const initialRel = {};
      data.results.forEach((r) => {
        initialRel[r.doc_id] = true;
      });
      setRelevanceMap(initialRel);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsSearching(false);
    }
  };

  const handleReindex = async (nDocs) => {
    setError("");
    setIsReindexing(true);
    try {
      const updated = await irClient.reindex(nDocs);
      setStats(updated);
      if (searchResponse?.query_analysis?.raw_query) {
        await executeSearch(
          searchResponse.query_analysis.raw_query,
          searchResponse.method
        );
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setIsReindexing(false);
    }
  };

  const handleSelectSample = (sampleQuery, sampleMethod) => {
    setQuery(sampleQuery);
    setMethod(sampleMethod);
    executeSearch(sampleQuery, sampleMethod);
  };

  const toggleRelevant = (docId) => {
    setRelevanceMap((prev) => ({
      ...prev,
      [docId]: !(prev[docId] ?? true),
    }));
  };

  const results = searchResponse?.results ?? [];
  const relevantCount = results.filter((r) => relevanceMap[r.doc_id] ?? true).length;

  return (
    <div className="archive-page">
      <SidebarConfig
        stats={stats}
        onReindex={handleReindex}
        isReindexing={isReindexing}
      />

      <header className={`archive-hero ${searchResponse ? "is-compact" : ""}`}>
        <div className="hero-inner">
          <h1 className="archive-title">Game Information Retrieval</h1>
          <p className="archive-subtitle">
            Search the indexed game corpus via Vector Space Model (TF-IDF + Cosine) or
            Boolean Retrieval
          </p>

          <SearchBar
            query={query}
            setQuery={setQuery}
            method={method}
            setMethod={setMethod}
            topK={topK}
            setTopK={setTopK}
            onSubmit={() => executeSearch()}
            isSearching={isSearching}
            onSelectSample={handleSelectSample}
          />
        </div>
      </header>

      <main className="archive-main">
        {error && <p className="status-line status-error">Error: {error}</p>}

        {searchResponse && (
          <>
            <QueryInspector
              searchResponse={searchResponse}
              relevantCount={relevantCount}
            />

            {results.length === 0 ? (
              <p className="status-line">
                No matching records found for{" "}
                <code>{searchResponse.query_analysis.raw_query}</code>.
              </p>
            ) : (
              <div className="results-columns">
                <div className="results-feed">
                  <ResultCards
                    results={results}
                    scoreLabel={searchResponse.score_label}
                    relevanceMap={relevanceMap}
                    onToggleRelevant={toggleRelevant}
                  />
                </div>

                <aside className="results-index">
                  <ResultsTable
                    results={results}
                    scoreLabel={searchResponse.score_label}
                  />
                </aside>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
