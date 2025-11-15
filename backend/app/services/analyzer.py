# app/services/analyzer.py
import re
from collections import Counter
from typing import Tuple, List, Dict

# Try to import TextBlob, otherwise fallback
try:
    from textblob import TextBlob
    _HAS_TEXTBLOB = True
except Exception:
    _HAS_TEXTBLOB = False

_STOPWORDS = {
    "the", "a", "an", "is", "of", "and", "to", "your", "you", "in", "for", "on",
    "that", "this", "it", "with", "as", "are", "be", "by", "from", "or"
}

def _sentence_split(text: str):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p.strip() for p in parts if p.strip()]

def get_keywords(text: str, top_n: int = 6) -> List[str]:
    words = re.findall(r"\w+", text.lower())
    freq = Counter(w for w in words if w not in _STOPWORDS and len(w) >= 3)
    return [w for w, _ in freq.most_common(top_n)]

def analyze_text(text: str) -> Tuple[List[str], Dict]:
    """
    Return (suggestions, meta).
    suggestions: list[str]
    meta: {word_count, sentiment_polarity, sentiment_subjectivity, avg_sentence_length, top_keywords}
    """
    if not text or not text.strip():
        return ["No text found."], {
            "word_count": 0,
            "sentiment_polarity": 0.0,
            "sentiment_subjectivity": 0.0,
            "avg_sentence_length": 0.0,
            "top_keywords": []
        }

    # Words & sentences
    words = re.findall(r"\b\w+\b", text)
    word_count = len(words)
    sentences = _sentence_split(text)
    avg_sentence_len = (sum(len(s.split()) for s in sentences) / len(sentences)) if sentences else 0.0

    # Sentiment (use TextBlob if installed)
    polarity = 0.0
    subjectivity = 0.0
    if _HAS_TEXTBLOB:
        try:
            blob = TextBlob(text)
            polarity = round(blob.sentiment.polarity, 6)
            subjectivity = round(blob.sentiment.subjectivity, 6)
        except Exception:
            polarity = 0.0
            subjectivity = 0.0

    suggestions = []

    # Tone suggestion
    if polarity > 0.3:
        suggestions.append("Tone is positive — keep the upbeat language and add a clear call-to-action (CTA).")
    elif polarity < -0.2:
        suggestions.append("Tone is negative — consider softening wording or adding positive context.")
    else:
        suggestions.append("Tone is neutral — add an emotional hook (question/curiosity) to increase engagement.")

    # Readability
    if avg_sentence_len > 20:
        suggestions.append("Average sentence length is high. Break long sentences into shorter ones for clarity.")
    else:
        suggestions.append("Sentence length looks good. Maintain variety: short + medium sentences.")

    # Length-based CTA / hashtag suggestion
    if word_count < 20:
        suggestions.append("Short post — add 1–3 targeted hashtags and a CTA to boost visibility.")
    elif word_count > 200:
        suggestions.append("Long post — consider shortening or splitting into a thread for social platforms.")

    # Keywords -> hashtags hint
    top_keywords = get_keywords(text, top_n=6)
    if top_keywords:
        hashtag_suggestions = [f"#{kw}" for kw in top_keywords[:5]]
        suggestions.append(f"Try using hashtags like: {' '.join(hashtag_suggestions)}")

    meta = {
        "word_count": word_count,
        "sentiment_polarity": polarity,
        "sentiment_subjectivity": subjectivity,
        "avg_sentence_length": avg_sentence_len,
        "top_keywords": top_keywords
    }

    return suggestions, meta
