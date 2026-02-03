"""Extractive heuristic summarizer."""

import math
import re
from typing import List, Tuple, Dict


def split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def summarize(text: str, max_sentences: int = 3, max_chars: int = 500) -> str:
    sentences = select_sentences(text, max_sentences=max_sentences)
    if not sentences:
        return ""
    return _truncate(" ".join(sentences), max_chars)


def _truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3].rstrip() + "..."


def _is_heading(line: str) -> bool:
    if not line:
        return False
    if len(line) > 80:
        return False
    if line.endswith(":"):
        return True
    alpha = [c for c in line if c.isalpha()]
    if not alpha:
        return False
    upper_ratio = sum(1 for c in alpha if c.isupper()) / len(alpha)
    return upper_ratio > 0.7


def _tokenize_words(text: str) -> List[str]:
    return re.findall(r"[A-Za-z']+", text.lower())


def _split_paragraphs(text: str) -> List[str]:
    blocks = re.split(r"\n\s*\n", text.strip())
    return [b.strip() for b in blocks if b.strip()]


def _sectionize(text: str) -> List[Dict]:
    lines = [ln.rstrip() for ln in text.splitlines()]
    sections = []
    current_title = None
    current_lines = []

    def flush():
        if current_lines:
            content = " ".join(l.strip() for l in current_lines if l.strip())
            if content:
                sections.append(
                    {"title": current_title or "Section", "text": content}
                )

    for line in lines:
        line_stripped = line.strip()
        if _is_heading(line_stripped):
            flush()
            current_title = line_stripped.rstrip(":")
            current_lines = []
        else:
            current_lines.append(line_stripped)

    flush()
    if sections:
        return sections

    paragraphs = _split_paragraphs(text)
    return [{"title": f"Section {i+1}", "text": p} for i, p in enumerate(paragraphs)]


def _summarize_by_sections(text: str, max_sentences: int = 3) -> str:
    lines = [ln.strip() for ln in text.splitlines()]
    headings = []
    for idx, line in enumerate(lines):
        if _is_heading(line):
            headings.append(idx)

    if not headings:
        return ""

    picks = []
    for h_idx in headings:
        for j in range(h_idx + 1, len(lines)):
            if lines[j]:
                first_sentence = split_sentences(lines[j])
                if first_sentence:
                    picks.append(first_sentence[0])
                break
        if len(picks) >= max_sentences:
            break

    if not picks:
        return ""
    return " ".join(picks[:max_sentences])


def select_sentences(text: str, max_sentences: int = 3):
    sentences = split_sentences(text)
    if not sentences:
        return []
    if len(sentences) <= max_sentences:
        return sentences

    section_summary = _summarize_by_sections(text, max_sentences=max_sentences)
    if section_summary:
        return split_sentences(section_summary)

    words = _tokenize_words(text)
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1

    scored = []
    for i, s in enumerate(sentences):
        s_words = re.findall(r"[A-Za-z']+", s.lower())
        if not s_words:
            score = 0.0
        else:
            score = sum(freq.get(w, 0) for w in s_words) / len(s_words)
        score += max(0, (len(sentences) - i) / len(sentences) * 0.1)
        scored.append((score, i, s))

    top = sorted(scored, key=lambda x: x[0], reverse=True)[:max_sentences]
    top_sorted = sorted(top, key=lambda x: x[1])
    return [s for _, _, s in top_sorted]


def extract_sections(text: str, max_sections: int = 4):
    lines = [ln.rstrip() for ln in text.splitlines()]
    sections = []
    current_title = None
    current_lines = []

    def flush():
        if current_title and current_lines:
            section_text = " ".join(l.strip() for l in current_lines if l.strip())
            if section_text:
                sections.append({"title": current_title, "text": section_text})

    for line in lines:
        line_stripped = line.strip()
        if _is_heading(line_stripped):
            flush()
            current_title = line_stripped.rstrip(":")
            current_lines = []
        else:
            if current_title is not None:
                current_lines.append(line_stripped)

    flush()
    return sections[:max_sections]


def select_sentences_mode(text: str, mode: str, min_sentences: int = 3):
    sentences = split_sentences(text)
    if not sentences:
        return [], []

    total = len(sentences)
    if mode == "detailed":
        ratio_min, ratio_max = 0.65, 0.80
        min_target = max(5, min_sentences)
    else:
        ratio_min, ratio_max = 0.35, 0.50
        min_target = max(3, min_sentences)

    input_words = len(_tokenize_words(text))
    if input_words <= 0:
        input_words = total

    scale = min(1.0, input_words / 1000.0)
    ratio = ratio_min + (ratio_max - ratio_min) * scale

    target = max(min_target, int(math.ceil(total * ratio)))
    target = min(target, total)

    sections = _sectionize(text)
    sentence_meta = []
    all_tokens = []

    # Build sentence metadata with section mapping
    sent_index = 0
    for sec_idx, sec in enumerate(sections):
        sec_sents = split_sentences(sec["text"])
        for s in sec_sents:
            tokens = _tokenize_words(s)
            all_tokens.extend(tokens)
            sentence_meta.append(
                {
                    "text": s,
                    "idx": sent_index,
                    "section": sec_idx,
                    "section_title": sec["title"],
                    "tokens": tokens,
                }
            )
            sent_index += 1

    # If sectionization didn't cover all sentences, fall back to flat
    if len(sentence_meta) != total:
        sentence_meta = []
        for i, s in enumerate(sentences):
            tokens = _tokenize_words(s)
            all_tokens.extend(tokens)
            sentence_meta.append(
                {
                    "text": s,
                    "idx": i,
                    "section": 0,
                    "section_title": "Section",
                    "tokens": tokens,
                }
            )
        sections = [{"title": "Section", "text": text}]

    # Keyword density
    stop = {
        "the", "a", "an", "and", "or", "but", "if", "then", "to", "of", "in",
        "on", "for", "with", "as", "by", "is", "are", "was", "were", "be",
        "this", "that", "it", "from", "at", "we", "you", "they", "he", "she",
        "i", "my", "our", "your", "their", "not"
    }
    freq = {}
    for w in all_tokens:
        if w in stop:
            continue
        freq[w] = freq.get(w, 0) + 1

    markers = {
        "however", "but", "yet", "then", "later", "after", "finally", "therefore",
        "because", "so", "in conclusion", "in summary", "overall", "meanwhile"
    }

    # Precompute adjacency overlap for continuity bonus
    token_sets = [set(m["tokens"]) for m in sentence_meta]

    for i, m in enumerate(sentence_meta):
        tokens = m["tokens"]
        pos = m["idx"] / max(total - 1, 1)
        pos_weight = min(0.2, (1 - pos) * 0.2)
        density = (sum(freq.get(t, 0) for t in tokens) / max(len(tokens), 1)) * 0.4
        text_l = m["text"].lower()
        has_marker = any(marker in text_l for marker in markers)
        marker_bonus = 0.12 if has_marker else 0.0
        dialogue_bonus = 0.08 if ('"' in m["text"] or "“" in m["text"]) else 0.0

        cont = 0.0
        if i > 0:
            prev = token_sets[i - 1]
            cont += _jaccard(token_sets[i], prev)
        if i < len(token_sets) - 1:
            nxt = token_sets[i + 1]
            cont += _jaccard(token_sets[i], nxt)
        continuity_bonus = min(0.1, cont * 0.05)

        m["score"] = pos_weight + density + marker_bonus + dialogue_bonus + continuity_bonus

    # Section quotas for diversity
    sec_counts = {}
    for m in sentence_meta:
        sec_counts[m["section"]] = sec_counts.get(m["section"], 0) + 1

    sec_ids = list(sec_counts.keys())
    quotas = {}
    for sec_id in sec_ids:
        share = sec_counts[sec_id] / total
        quotas[sec_id] = max(1, int(round(target * share)))

    # Adjust quotas to hit target
    quota_sum = sum(quotas.values())
    while quota_sum > target:
        # reduce from largest quota
        sec_id = max(quotas, key=quotas.get)
        if quotas[sec_id] > 1:
            quotas[sec_id] -= 1
            quota_sum -= 1
        else:
            break
    while quota_sum < target:
        sec_id = max(quotas, key=lambda k: sec_counts[k])
        quotas[sec_id] += 1
        quota_sum += 1

    # Select top per section
    selected = set()
    by_section = {}
    for m in sentence_meta:
        by_section.setdefault(m["section"], []).append(m)

    for sec_id, items in by_section.items():
        items_sorted = sorted(items, key=lambda x: x["score"], reverse=True)
        for m in items_sorted[: quotas.get(sec_id, 0)]:
            selected.add(m["idx"])

    # Detailed mode: expand clusters for continuity
    if mode == "detailed":
        extra = []
        for idx in sorted(selected):
            for neighbor in (idx + 1, idx - 1):
                if 0 <= neighbor < total and neighbor not in selected:
                    if len(selected) + len(extra) < target:
                        extra.append(neighbor)
        selected.update(extra)

    # Fill remaining with global best
    if len(selected) < target:
        remaining = sorted(
            (m for m in sentence_meta if m["idx"] not in selected),
            key=lambda x: x["score"],
            reverse=True,
        )
        for m in remaining:
            if len(selected) >= target:
                break
            selected.add(m["idx"])

    chosen = [m for m in sentence_meta if m["idx"] in selected]
    chosen_sorted = sorted(chosen, key=lambda x: x["idx"])
    sentences_out = [m["text"] for m in chosen_sorted]

    # Build sections for detailed mode output
    section_map = {}
    for m in chosen_sorted:
        section_map.setdefault(m["section"], {"title": m["section_title"], "texts": []})
        section_map[m["section"]]["texts"].append(m["text"])

    sections_out = []
    if len(section_map) > 1:
        for sec_id in sorted(section_map.keys()):
            sec = section_map[sec_id]
            sections_out.append({"title": sec["title"], "text": " ".join(sec["texts"])})

    # Ensure minimum word length for normal/detailed
    if mode == "detailed":
        min_words = min(max(int(input_words * ratio_min), 700), 1200, input_words)
    else:
        min_words = min(max(int(input_words * ratio_min), 300), 600, input_words)

    def count_words(sents):
        return len(_tokenize_words(" ".join(sents)))

    if count_words(sentences_out) < min_words and len(sentences_out) < total:
        remaining = sorted(
            (m for m in sentence_meta if m["idx"] not in selected),
            key=lambda x: x["score"],
            reverse=True,
        )
        for m in remaining:
            sentences_out.append(m["text"])
            selected.add(m["idx"])
            if count_words(sentences_out) >= min_words:
                break
        # Keep original order
        sentences_out = [m["text"] for m in sorted(
            (m for m in sentence_meta if m["idx"] in selected),
            key=lambda x: x["idx"]
        )]

    return sentences_out, sections_out


def join_sentences(sentences: List[str], max_chars: int = None) -> str:
    text = " ".join(sentences).strip()
    if max_chars is None:
        return text
    return _truncate(text, max_chars)


def _jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0
