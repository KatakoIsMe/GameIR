from pathlib import Path
from threading import Lock
from typing import Dict, List, Set
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer

from app.config import DEFAULT_CSV_PATH, DEFAULT_N_DOCS, DEFAULT_SEED
from app.services.preprocessor import preprocess_text


def _pick_col(df: pd.DataFrame, candidates: List[str], fallback_empty: str = "") -> pd.Series:
    for col in candidates:
        if col in df.columns:
            return df[col].fillna(fallback_empty).astype(str)
    return pd.Series([fallback_empty] * len(df), index=df.index)


class IRIndexStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self.df: pd.DataFrame = pd.DataFrame()
        self.inverted_index: Dict[str, Set[int]] = {}
        self.vectorizer: TfidfVectorizer | None = None
        self.tfidf_matrix: csr_matrix | None = None
        self.csv_path: str = str(DEFAULT_CSV_PATH)
        self.n_docs: int = DEFAULT_N_DOCS
        self.total_valid_docs: int = 0
        self.seed: int = DEFAULT_SEED

    def build(
        self,
        csv_path: str | Path = DEFAULT_CSV_PATH,
        n_docs: int = DEFAULT_N_DOCS,
        seed: int = DEFAULT_SEED,
    ) -> None:
        path_obj = Path(csv_path)
        if not path_obj.exists():
            raise FileNotFoundError(f"Dataset not found at: {path_obj}")

        df_raw = pd.read_csv(path_obj)
        df = pd.DataFrame({
            "doc_id": _pick_col(df_raw, ["game_id", "id", "app_id"]),
            "title": _pick_col(df_raw, ["title", "name", "game_name"], fallback_empty="Untitled Game"),
            "genres": _pick_col(df_raw, ["all_genres", "genres", "genre"], fallback_empty=""),
            "tags": _pick_col(df_raw, ["all_tags", "tags"], fallback_empty=""),
            "description": _pick_col(
                df_raw,
                ["description_clean", "description", "short_description", "summary"],
                fallback_empty="",
            ),
        })

        if df["doc_id"].str.strip().eq("").any() or df["doc_id"].nunique() != len(df):
            df["doc_id"] = [f"G{i + 1:04d}" for i in range(len(df))]

        df = df[(df["title"].str.strip() != "") & (df["genres"].str.strip() != "")].reset_index(drop=True)
        total_valid = len(df)

        sampled_df = df.sample(n=min(n_docs, total_valid), random_state=seed).reset_index(drop=True)
        sampled_df["raw_text"] = (
            sampled_df["title"]
            + " | Genre: "
            + sampled_df["genres"]
            + " | Tags: "
            + sampled_df["tags"]
            + " | "
            + sampled_df["description"]
        ).str.replace(r"\s+", " ", regex=True).str.strip()

        processed = sampled_df["raw_text"].apply(preprocess_text)
        sampled_df["tokens"] = [p["tokens"] for p in processed]
        sampled_df["clean_text"] = [p["clean_text"] for p in processed]

        # Build Inverted Index for Boolean Retrieval
        inv_index: Dict[str, Set[int]] = {}
        for idx, toks in enumerate(sampled_df["tokens"]):
            for term in set(toks):
                inv_index.setdefault(term, set()).add(idx)

        # Build TF-IDF Matrix for Vector Space Model
        vectorizer = TfidfVectorizer(
            tokenizer=lambda x: x.split(),
            preprocessor=None,
            token_pattern=None,
            lowercase=False,
        )
        tfidf_matrix = vectorizer.fit_transform(sampled_df["clean_text"])

        with self._lock:
            self.df = sampled_df
            self.inverted_index = inv_index
            self.vectorizer = vectorizer
            self.tfidf_matrix = tfidf_matrix
            self.csv_path = str(path_obj)
            self.n_docs = len(sampled_df)
            self.total_valid_docs = total_valid
            self.seed = seed


index_store = IRIndexStore()
