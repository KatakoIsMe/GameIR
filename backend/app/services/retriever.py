from typing import Dict, List, Set, Tuple
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from app.services.indexer import IRIndexStore
from app.services.preprocessor import preprocess_text, stem_term


def retrieve_boolean(
    user_query: str, store: IRIndexStore, top_k: int = 10
) -> List[Dict[str, object]]:
    raw_tokens = user_query.strip().split()
    if not raw_tokens or store.df.empty:
        return []

    df = store.df
    inverted_index = store.inverted_index
    all_docs: Set[int] = set(range(len(df)))
    precedence = {"NOT": 3, "AND": 2, "OR": 1}

    output_queue: List[object] = []
    op_stack: List[str] = []
    prev_was_operand = False

    # Shunting-Yard infix postfix conversion with implicit OR
    for tok in raw_tokens:
        upper = tok.upper()
        if upper in ("AND", "OR", "NOT"):
            while (
                op_stack
                and op_stack[-1] in precedence
                and (
                    (upper != "NOT" and precedence[op_stack[-1]] >= precedence[upper])
                    or (upper == "NOT" and precedence[op_stack[-1]] > precedence[upper])
                )
            ):
                output_queue.append(op_stack.pop())
            op_stack.append(upper)
            prev_was_operand = False
        else:
            if prev_was_operand:
                while (
                    op_stack
                    and op_stack[-1] in precedence
                    and precedence[op_stack[-1]] >= precedence["OR"]
                ):
                    output_queue.append(op_stack.pop())
                op_stack.append("OR")
            output_queue.append(("TERM", tok))
            prev_was_operand = True

    while op_stack:
        output_queue.append(op_stack.pop())

    eval_stack: List[Set[int]] = []
    query_terms: List[str] = []

    for item in output_queue:
        if isinstance(item, tuple) and item[0] == "TERM":
            stemmed_t = stem_term(item[1])
            if stemmed_t:
                query_terms.append(stemmed_t)
                eval_stack.append(inverted_index.get(stemmed_t, set()))
            else:
                eval_stack.append(set())
        elif item == "NOT":
            a = eval_stack.pop() if eval_stack else set()
            eval_stack.append(all_docs - a)
        elif item == "AND":
            b = eval_stack.pop() if eval_stack else set()
            a = eval_stack.pop() if eval_stack else set()
            eval_stack.append(a & b)
        elif item == "OR":
            b = eval_stack.pop() if eval_stack else set()
            a = eval_stack.pop() if eval_stack else set()
            eval_stack.append(a | b)

    matched_indices = list(eval_stack[-1]) if eval_stack else []
    if not matched_indices:
        return []

    q_set = set(query_terms)
    rows: List[Tuple[int, str, str, Dict[str, object]]] = []

    for idx in matched_indices:
        row = df.loc[idx]
        doc_tokens = set(row["tokens"])
        overlap = sorted(list(q_set & doc_tokens))
        record = {
            "doc_id": row["doc_id"],
            "title": row["title"],
            "genres": row["genres"],
            "tags": row["tags"],
            "description": row["description"],
            "matched_terms": overlap,
            "score": float(len(overlap)),
        }
        rows.append((-len(overlap), row["title"], row["doc_id"], record))

    rows.sort(key=lambda x: (x[0], x[1], x[2]))
    results = []
    for rank, (_, _, _, record) in enumerate(rows[:top_k], start=1):
        results.append({"rank": rank, **record})
    return results


def retrieve_vsm(
    user_query: str, store: IRIndexStore, top_k: int = 10
) -> List[Dict[str, object]]:
    if store.df.empty or store.vectorizer is None or store.tfidf_matrix is None:
        return []

    q_processed = preprocess_text(user_query)
    clean_q = str(q_processed["clean_text"])
    if not clean_q:
        return []

    q_vec = store.vectorizer.transform([clean_q])
    sims = cosine_similarity(store.tfidf_matrix, q_vec).flatten()

    df = store.df
    q_tokens = set(q_processed["tokens"])
    rows: List[Tuple[float, int, str, str, Dict[str, object]]] = []

    for idx, sim in enumerate(sims):
        if sim > 0:
            row = df.loc[idx]
            doc_tokens = set(row["tokens"])
            overlap = sorted(list(q_tokens & doc_tokens))
            record = {
                "doc_id": row["doc_id"],
                "title": row["title"],
                "genres": row["genres"],
                "tags": row["tags"],
                "description": row["description"],
                "matched_terms": overlap,
                "score": round(float(sim), 6),
            }
            rows.append((-float(sim), -len(overlap), row["title"], row["doc_id"], record))

    rows.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    results = []
    for rank, (_, _, _, _, record) in enumerate(rows[:top_k], start=1):
        results.append({"rank": rank, **record})
    return results
