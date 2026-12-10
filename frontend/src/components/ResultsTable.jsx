import React from "react";

export default function ResultsTable({ results, scoreLabel }) {
  if (!results || results.length === 0) return null;

  return (
    <div className="index-table-wrap">
      <h3 className="index-heading">Ranked Summary</h3>
      <table className="index-table">
        <thead>
          <tr>
            <th>#</th>
            <th>ID</th>
            <th>Title</th>
            <th className="num-col">{scoreLabel}</th>
          </tr>
        </thead>
        <tbody>
          {results.map((row) => (
            <tr key={row.doc_id}>
              <td className="mono">{row.rank}</td>
              <td className="mono muted">{row.doc_id}</td>
              <td>{row.title}</td>
              <td className="mono num-col">{row.score}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
