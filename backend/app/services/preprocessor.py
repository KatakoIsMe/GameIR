import re
from typing import Dict, List, Set, Tuple
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize


def ensure_nltk_resources() -> Tuple[PorterStemmer, Set[str]]:
    for pkg in ["punkt", "punkt_tab", "stopwords"]:
        resource_path = f"tokenizers/{pkg}" if "punkt" in pkg else f"corpora/{pkg}"
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(pkg, quiet=True)
    return PorterStemmer(), set(stopwords.words("english"))


STEMMER, STOP_WORDS = ensure_nltk_resources()


def preprocess_text(text: str) -> Dict[str, object]:
    # Case folding
    lowered = text.lower()
    # Text normalization
    norm = re.sub(r"[^a-z0-9\s]", " ", lowered)
    norm = re.sub(r"\s+", " ", norm).strip()
    # Tokenization
    tokens: List[str] = word_tokenize(norm) if norm else []
    # Stopword removal / single-char filtering
    no_stop = [w for w in tokens if w not in STOP_WORDS and len(w) > 1]
    # Stemming
    stemmed = [STEMMER.stem(w) for w in no_stop]

    return {
        "normalized": norm,
        "tokens": stemmed,
        "clean_text": " ".join(stemmed),
    }


def stem_term(term: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]", "", term.lower().strip())
    return STEMMER.stem(cleaned) if cleaned else ""
