import math
import re
from collections import Counter
from typing import Dict, List, Any

AI_CLICHES = [
    "delve", "delving", "tapestry", "testament", "pivotal", "paramount",
    "multifaceted", "nuanced", "intricate", "comprehensive overview",
    "in conclusion", "it is worth noting", "it is important to note",
    "furthermore", "moreover", "consequently", "additionally", "nevertheless",
    "in today's rapidly evolving", "landscape", "realm", "underscore",
    "underscores", "foster", "fostering", "leverage", "leveraging",
    "utilize", "utilizing", "facilitate", "facilitating", "crucial role",
    "plays a vital role", "a plethora of", "shed light on", "pave the way",
    "seamless", "seamlessly", "cutting-edge", "groundbreaking", "meticulous",
    "meticulously", "embark", "notably", "significantly", "substantially",
]


def tokenize_words(text: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9']+", text.lower())


def split_sentences(text: str) -> List[str]:
    # Avoid splitting on common academic abbreviations
    protected = re.sub(r"\b(et al|e\.g|i\.e|Fig|Eq|Dr|Prof|vs|No|Vol)\.", r"\1<DOT>", text)
    raw = re.split(r"(?<=[.!?])\s+", protected.strip())
    sentences = [s.replace("<DOT>", ".").strip() for s in raw if s.strip()]
    return sentences


def compute_stylometrics(text: str) -> Dict[str, Any]:
    """Compute stylometric metrics and an estimated AI-likeness score (0-100)."""
    words = tokenize_words(text)
    sentences = split_sentences(text)

    word_count = len(words)
    sentence_count = max(1, len(sentences))

    if word_count == 0:
        return {
            "word_count": 0,
            "sentence_count": 0,
            "avg_sentence_length": 0.0,
            "burstiness": 0.0,
            "lexical_diversity": 0.0,
            "cliche_count": 0,
            "detected_cliches": [],
            "ai_score": 0.0,
        }

    sent_lengths = [max(1, len(tokenize_words(s))) for s in sentences]
    avg_len = sum(sent_lengths) / len(sent_lengths)

    # Burstiness: standard deviation of sentence lengths (higher = more human-like variation)
    variance = sum((l - avg_len) ** 2 for l in sent_lengths) / len(sent_lengths)
    std_dev = math.sqrt(variance)
    burstiness = round(min(100.0, (std_dev / max(1.0, avg_len)) * 100.0), 1)

    # Lexical diversity (root TTR normalized for length)
    unique_words = len(set(words))
    ttr = unique_words / max(1, word_count)
    lexical_diversity = round(min(100.0, ttr * 100.0), 1)

    # Detect AI clichés
    lower_text = text.lower()
    detected_cliches: List[str] = []
    cliche_hits = 0
    for phrase in AI_CLICHES:
        matches = re.findall(r"\b" + re.escape(phrase) + r"\b", lower_text)
        if matches:
            cliche_hits += len(matches)
            detected_cliches.append(phrase)

    # Sentence starter repetition
    starters = [tokenize_words(s)[0] for s in sentences if tokenize_words(s)]
    starter_counts = Counter(starters)
    repeated_starters = sum(c - 1 for c in starter_counts.values() if c > 1)
    starter_rep_ratio = repeated_starters / max(1, len(starters))

    # Heuristic AI-likeness score (0 = very human, 100 = very AI-like)
    # 1. Low burstiness (< 35%) increases AI score
    burstiness_penalty = max(0.0, (48.0 - burstiness) * 0.9)
    # 2. Cliché density per 100 words
    cliche_density = (cliche_hits / max(1, word_count)) * 100.0
    cliche_penalty = min(45.0, cliche_density * 14.0)
    # 3. Starter repetition
    starter_penalty = min(20.0, starter_rep_ratio * 40.0)
    # 4. Very uniform medium-long sentences (18-26 words avg with low std_dev)
    uniformity_penalty = 10.0 if (16 <= avg_len <= 28 and std_dev < 6.0) else 0.0

    raw_ai_score = burstiness_penalty + cliche_penalty + starter_penalty + uniformity_penalty
    ai_score = round(max(2.0, min(98.0, raw_ai_score)), 1)

    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "avg_sentence_length": round(avg_len, 1),
        "burstiness": burstiness,
        "lexical_diversity": lexical_diversity,
        "cliche_count": cliche_hits,
        "detected_cliches": detected_cliches[:12],
        "ai_score": ai_score,
    }


def compute_similarity(original: str, rewritten: str, n: int = 4) -> float:
    """Compute n-gram overlap percentage (0-100%) between original and rewritten text."""
    orig_words = tokenize_words(original)
    rew_words = tokenize_words(rewritten)

    if len(orig_words) < n or len(rew_words) < n:
        if not orig_words or not rew_words:
            return 0.0
        overlap = len(set(orig_words) & set(rew_words))
        return round((overlap / max(1, len(set(orig_words)))) * 100.0, 1)

    orig_ngrams = set(tuple(orig_words[i : i + n]) for i in range(len(orig_words) - n + 1))
    rew_ngrams = set(tuple(rew_words[i : i + n]) for i in range(len(rew_words) - n + 1))

    if not rew_ngrams:
        return 0.0

    shared = len(orig_ngrams & rew_ngrams)
    similarity = (shared / len(rew_ngrams)) * 100.0
    return round(min(100.0, similarity), 1)
