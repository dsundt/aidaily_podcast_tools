import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict, Iterable


@dataclass
class SolutionMention:
    name: str
    target_users: Optional[str]
    key_use: Optional[str]
    notes: str
    source: str


SOLUTION_KEYWORDS = re.compile(
    r"\b(launch(?:ed|es|ing)?|announce(?:d|s|ment)|release(?:d|s)|introduce(?:d|s)|unveil(?:ed|s)|roll(?:ed|s)\s+out|open\s*source(?:d)?)\b",
    re.IGNORECASE,
)

ARTEFACT_KEYWORDS = re.compile(
    r"\b(tool|platform|model|framework|api|sdk|service|product|assistant|copilot|agent|feature|integration)\b",
    re.IGNORECASE,
)

# Simple sentence splitter
SENTENCE_SPLIT_REGEX = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")

# Extract capitalized sequences as candidate names (e.g., "OpenAI", "Hugging Face", "Anthropic Claude")
CANDIDATE_NAME_REGEX = re.compile(
    r"(?:\b[A-Z][A-Za-z0-9'\-&]+(?:\s+[A-Z][A-Za-z0-9'\-&]+){0,3}\b)")

# Common short words to exclude as names
EXCLUDED_TOKENS = {
    "AI",
    "The",
    "A",
    "An",
    "This",
    "That",
    "It",
    "We",
    "You",
    "They",
    "He",
    "She",
    "I",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
}

TARGET_PATTERNS = [
    re.compile(r"\bfor\s+(the\s+)?([^.,;:]+)", re.IGNORECASE),
    re.compile(r"\bhelps?\s+([^.,;:]+?)\s+(?:to|do|with|build|create)", re.IGNORECASE),
    re.compile(r"\bdesigned\s+for\s+([^.,;:]+)", re.IGNORECASE),
]

USE_PATTERNS = [
    re.compile(r"\bto\s+([^.,;:]+)", re.IGNORECASE),
    re.compile(r"\bthat\s+([^.,;:]+)", re.IGNORECASE),
]


def split_sentences(text: str) -> List[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    # Guard: if text is very short or has no punctuation, return as one
    if len(text) < 120 or not re.search(r"[.!?]", text):
        return [text]
    return re.split(SENTENCE_SPLIT_REGEX, text)


def find_candidate_names(sentence: str) -> List[str]:
    candidates = []
    for match in re.finditer(CANDIDATE_NAME_REGEX, sentence):
        candidate = match.group(0).strip()
        if candidate in EXCLUDED_TOKENS:
            continue
        # Skip sentence-leading determiners like "The", "This"
        if candidate.lower() in {"the", "this", "that"}:
            continue
        # Favor candidates near artefact keywords
        candidates.append(candidate)
    # Deduplicate preserving order
    seen = set()
    ordered = []
    for c in candidates:
        if c not in seen and len(c) >= 2:
            seen.add(c)
            ordered.append(c)
    return ordered


def extract_target(sentence: str) -> Optional[str]:
    for pat in TARGET_PATTERNS:
        m = pat.search(sentence)
        if m:
            phrase = m.group(2) if m.lastindex and m.lastindex >= 2 else m.group(1)
            if phrase:
                cleaned = cleanup_phrase(phrase)
                # Basic sanity filter: prefer short target descriptors
                if 2 <= len(cleaned.split()) <= 10:
                    return cleaned
                return cleaned
    return None


def extract_use(sentence: str) -> Optional[str]:
    # Prefer the first 'to ...' phrase
    for pat in USE_PATTERNS:
        m = pat.search(sentence)
        if m:
            cleaned = cleanup_phrase(m.group(1))
            if len(cleaned.split()) >= 2:
                return cleaned
    return None


def cleanup_phrase(phrase: str) -> str:
    phrase = phrase.strip()
    # Trim trailing clauses that look like attributions
    phrase = re.sub(r"\s+(?:by|from)\s+[^.,;:]+$", "", phrase, flags=re.IGNORECASE)
    # Remove enclosing quotes
    phrase = phrase.strip('"\'\u201c\u201d')
    return phrase


def looks_like_solution_sentence(sentence: str) -> bool:
    return bool(SOLUTION_KEYWORDS.search(sentence) or ARTEFACT_KEYWORDS.search(sentence))


def select_best_name(candidates: List[str]) -> Optional[str]:
    if not candidates:
        return None
    # Heuristic: prefer 1-3 token names, avoid pure dates or weekdays
    def score(name: str) -> Tuple[int, int]:
        tokens = name.split()
        # shorter (but not 1 char) better
        length_score = max(0, 4 - len(tokens))
        # penalize if contains day names
        weekday_penalty = -1 if any(t in EXCLUDED_TOKENS for t in tokens) else 0
        return (length_score + weekday_penalty, -len(name))

    candidates_sorted = sorted(candidates, key=score, reverse=True)
    return candidates_sorted[0]


def extract_solutions_from_text(text: str, source: str) -> List[SolutionMention]:
    mentions: List[SolutionMention] = []
    sentences = split_sentences(text)
    for idx, sentence in enumerate(sentences):
        if not looks_like_solution_sentence(sentence):
            continue
        candidates = find_candidate_names(sentence)
        name = select_best_name(candidates)
        if not name:
            continue
        target = extract_target(sentence)
        key_use = extract_use(sentence)
        notes = sentence.strip()
        mentions.append(
            SolutionMention(
                name=name,
                target_users=target,
                key_use=key_use,
                notes=notes,
                source=f"{source}:s{idx+1}",
            )
        )
    # Deduplicate by name, keep first occurrence
    deduped: Dict[str, SolutionMention] = {}
    for m in mentions:
        key = m.name.lower()
        if key not in deduped:
            deduped[key] = m
    return list(deduped.values())


def extract_solutions_from_documents(docs: Iterable[Tuple[str, str]]) -> List[SolutionMention]:
    results: List[SolutionMention] = []
    for source, text in docs:
        results.extend(extract_solutions_from_text(text, source))
    # Deduplicate across docs
    deduped: Dict[str, SolutionMention] = {}
    for m in results:
        key = m.name.lower()
        if key not in deduped:
            deduped[key] = m
    return list(deduped.values())
