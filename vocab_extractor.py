# -*- coding: utf-8 -*-
# vocab_extractor.py (config-driven version)
import argparse
import csv
from collections import defaultdict
import spacy
from spacy.matcher import Matcher
import nltk
from nltk.corpus import wordnet as wn
import re

# ================ CONFIGURATION ====================
CONFIG = {
    "FILTER": {
        "allowed_pos": [],  # De trong = lay tat ca POS (VERB, ADJ, NOUN, ADV...)
        "min_phrase_length": 2,       # Chi lay cum tu co it nhat 2 tu
        "remove_duplicates": True,    # bo trung lap
        "exclude_stopwords": True,    # bo stopwords (khi loc word)
    },
    "INCLUDE": {
        "single_words": False,        # TAT tu don - chi lay cum tu
        "phrasal_verbs": True,        # lay phrasal verbs (look up, go over)
        "verb_prep": True,            # lay cum VERB + PREP + NOUN (focus on, deal with)
        "collocations": True,         # lay collocations (adj+noun, noun+noun)
        "noun_phrases": True,         # lay noun phrases dai
    },
    "DEFINITION": {
        "use_wordnet": True,          # co tra nghia WordNet
    }
}
# ===================================================

# Tự tải WordNet nếu thiếu
try:
    wn.synsets("test")
except:
    nltk.download("wordnet", quiet=True)
    nltk.download("omw-1.4", quiet=True)

def get_definition(term: str, wn_pos=None) -> str:
    if not CONFIG["DEFINITION"]["use_wordnet"]:
        return ""
    if not term:
        return ""
    syns = wn.synsets(term.replace(" ", "_"), pos=wn_pos) if wn_pos else wn.synsets(term.replace(" ", "_"))
    if not syns and " " in term:
        syns = wn.synsets(term.split()[0])
    if syns:
        gloss = syns[0].definition()
        return gloss[:200]
    return ""

def to_wn_pos(spacy_pos: str):
    return {
        "NOUN": wn.NOUN,
        "VERB": wn.VERB,
        "ADJ": wn.ADJ,
        "ADV": wn.ADV,
    }.get(spacy_pos, None)

def extract_phrasal_verbs(doc):
    phrases = set()
    for tok in doc:
        if tok.pos_ == "VERB":
            for child in tok.children:
                if child.dep_ == "prt" and child.pos_ == "PART":
                    phrases.add(f"{tok.lemma_.lower()} {child.text.lower()}")
    return phrases

def extract_verb_prep_phrases(doc):
    results = set()
    for tok in doc:
        if tok.pos_ == "VERB":
            for prep in [c for c in tok.children if c.dep_ == "prep"]:
                pobj = next((c for c in prep.children if c.dep_ == "pobj" and c.pos_ in ("NOUN", "PROPN")), None)
                if pobj:
                    phrase = f"{tok.lemma_.lower()} {prep.text.lower()} {pobj.lemma_.lower()}"
                    results.add(phrase)
    return results

def extract_collocation_patterns(nlp, doc):
    matcher = Matcher(nlp.vocab)
    matcher.add("ADJ_NOUN", [[{"POS": "ADJ"}, {"POS": "NOUN"}]])
    matcher.add("NOUN_NOUN", [[{"POS": "NOUN"}, {"POS": "NOUN"}]])
    matcher.add("VERB_NOUN", [[{"POS": "VERB"}, {"POS": "NOUN"}]])  # thêm pattern
    spans = matcher(doc)
    phrases = defaultdict(set)
    for match_id, start, end in spans:
        label = nlp.vocab.strings[match_id]
        text = " ".join(doc[start:end].text.lower().split())
        phrases[label].add(text)
    return phrases

def extract_words(doc):
    words = {}
    for t in doc:
        if not t.is_alpha:
            continue
        if CONFIG["FILTER"]["exclude_stopwords"] and t.is_stop:
            continue
        key = t.lemma_.lower()
        if key not in words or t.pos_ in ("NOUN", "VERB", "ADJ", "ADV"):
            words[key] = t.pos_
    return words

def clean_text(text: str) -> str:
    """
    Làm sạch đoạn text tiếng Anh trước khi xử lý NLP.
    """
    # Xoá markdown & tiêu đề
    text = re.sub(r"\*{1,3}(.*?)\*{1,3}", r"\1", text)  # bỏ **bold**
    text = re.sub(r"#+\s*", "", text)                   # bỏ heading
    text = re.sub(r"-{2,}", " ", text)                  # bỏ ----
    text = re.sub(r"`{3}.*?`{3}", " ", text, flags=re.DOTALL)  # bỏ code block
    text = re.sub(r"`([^`]*)`", r"\1", text)            # bỏ inline code

    # Xoá emoji & ký tự không chữ
    text = re.sub(r"[^\w\s.,!?'-]", " ", text)

    # Xoá URL, email
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"\S+@\S+", " ", text)

    # Chuẩn hoá khoảng trắng
    text = re.sub(r"\s+", " ", text).strip()

    return text

def main():
    parser = argparse.ArgumentParser(description="Extract English words & phrases with flexible config.")
    parser.add_argument("input", help="input text file (UTF-8)")
    parser.add_argument("output", help="output CSV file")
    args = parser.parse_args()

    nlp = spacy.load("en_core_web_sm", disable=["ner"])
    nlp.enable_pipe("senter")
    with open(args.input, "r", encoding="utf-8") as f:
        # text = f.read()
        raw_text = f.read()

    # 💧 Làm sạch văn bản
    text = clean_text(raw_text)

    doc = nlp(text)

    rows = []

    # ----- Words -----
    if CONFIG["INCLUDE"]["single_words"]:
        words = extract_words(doc)
        for w, pos in sorted(words.items()):
            allowed = CONFIG["FILTER"].get("allowed_pos", [])
            if allowed and pos not in allowed:
                continue
            wn_pos = to_wn_pos(pos)
            definition = get_definition(w, wn_pos)
            rows.append([w, "word", pos, w, definition])

    # ----- Phrasal Verbs -----
    if CONFIG["INCLUDE"]["phrasal_verbs"]:
        for p in sorted(extract_phrasal_verbs(doc)):
            rows.append([p, "phrasal_verb", "VERB+PART", p, get_definition(p)])

    # ----- Verb + Prep + Noun -----
    if CONFIG["INCLUDE"]["verb_prep"]:
        for p in sorted(extract_verb_prep_phrases(doc)):
            rows.append([p, "verb_prep", "VERB+ADP+NOUN", p, get_definition(p)])

    # ----- Collocations -----
    if CONFIG["INCLUDE"]["collocations"]:
        colls = extract_collocation_patterns(nlp, doc)
        for label, items in colls.items():
            for p in sorted(items):
                rows.append([p, "collocation", label, p, get_definition(p)])

    # ----- Noun phrases -----
    if CONFIG["INCLUDE"]["noun_phrases"]:
        noun_chunks = {chunk.text.lower().strip() for chunk in doc.noun_chunks}
        for p in sorted(noun_chunks):
            rows.append([p, "noun_phrase", "NOUN CHUNK", p, get_definition(p)])

    # ----- Filters -----
    if CONFIG["FILTER"]["min_phrase_length"] > 1:
        rows = [r for r in rows if len(r[0].split()) >= CONFIG["FILTER"]["min_phrase_length"]]

    if CONFIG["FILTER"]["remove_duplicates"]:
        seen = set()
        filtered = []
        for r in rows:
            if r[0].lower() not in seen:
                seen.add(r[0].lower())
                filtered.append(r)
        rows = filtered

    # ----- Write CSV -----
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "type", "pos/structure", "lemma", "definition"])
        writer.writerows(rows)

    print(f"✅ Done. Wrote {len(rows)} rows -> {args.output}")

if __name__ == "__main__":
    main()
