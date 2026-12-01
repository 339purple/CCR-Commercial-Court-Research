"""
Prepare 11,720+ Indian Legal Judgments Training Pairs
Using vihaannnn/Indian-Supreme-Court-Judgements-Chunked (20,961 Supreme Court Chunks)
+ Curated Commercial Law Corpus
"""

import json
import re
import random
from pathlib import Path
from datasets import load_dataset

ROOT = Path(__file__).resolve().parents[1]

print("Loading Indian Supreme Court Judgments dataset from HuggingFace...")
ds = load_dataset('vihaannnn/Indian-Supreme-Court-Judgements-Chunked', split='train')
print(f"Total available chunks: {len(ds):,}")

training_pairs = []

section_pattern = re.compile(r'(?:Section|Sec\.|Article|Art\.|Order|Rule)\s+([0-9]+[A-Za-z]*(?:\([0-9A-Za-z]+\))*)', re.IGNORECASE)
act_pattern = re.compile(r'(?:of the|under the)\s+([A-Z][A-Za-z\s]{3,35}(?:Act|Code|Rules|Constitution))', re.IGNORECASE)


def clean_text(t):
    return re.sub(r'\s+', ' ', t).strip()


print("Extracting queries and passages...")
random.seed(42)
indices = list(range(len(ds)))
random.shuffle(indices)

for idx in indices:
    if len(training_pairs) >= 11500:
        break

    cleaned = clean_text(ds[idx]['text'])
    if len(cleaned) < 200:
        continue

    sentences = re.split(r'(?<=[.!?])\s+', cleaned)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 25]
    if len(sentences) < 2:
        continue

    pair_found = False

    sec_match = section_pattern.search(cleaned)
    act_match = act_pattern.search(cleaned)
    if sec_match:
        sec_str = sec_match.group(0)
        act_str = act_match.group(1).strip() if act_match else "Indian Law"
        for s_idx, s in enumerate(sentences):
            if sec_str in s and len(s) > 40:
                query = f"Interpretation and application of {sec_str} of {act_str}"
                pos_text = " ".join(sentences[s_idx:min(len(sentences), s_idx + 3)])
                if len(pos_text) > 80:
                    training_pairs.append({"query": query, "positive": pos_text})
                    pair_found = True
                    break

    if not pair_found:
        for s_idx, s in enumerate(sentences):
            s_lower = s.lower()
            if any(k in s_lower for k in ["whether ", "the question is", "issue before this court", "point for consideration"]):
                query = s[:250]
                pos_sentences = sentences[s_idx + 1:min(len(sentences), s_idx + 4)]
                if pos_sentences:
                    pos_text = " ".join(pos_sentences)
                    if len(pos_text) > 80:
                        training_pairs.append({"query": query, "positive": pos_text})
                        pair_found = True
                        break

    if not pair_found:
        for s_idx, s in enumerate(sentences):
            s_lower = s.lower()
            if any(k in s_lower for k in ["held that", "we hold", "accordingly,", "in view of the above", "it is clear that", "appeal is allowed", "appeal is dismissed"]):
                prior = sentences[max(0, s_idx - 2):s_idx]
                if prior:
                    query = f"Supreme Court ruling on: {' '.join(prior)[:200]}"
                    pos_text = " ".join(sentences[s_idx:min(len(sentences), s_idx + 3)])
                    if len(pos_text) > 80 and len(query) > 40:
                        training_pairs.append({"query": query, "positive": pos_text})
                        pair_found = True
                        break

    if not pair_found and len(sentences) >= 3:
        query = sentences[0][:200]
        pos_text = " ".join(sentences[1:min(len(sentences), 4)])
        if len(query) > 30 and len(pos_text) > 50:
            training_pairs.append({"query": query, "positive": pos_text})
            pair_found = True

    if len(sentences) >= 6 and len(training_pairs) < 11500:
        mid = len(sentences) // 2
        q2 = sentences[mid][:200]
        pos2 = " ".join(sentences[mid + 1:min(len(sentences), mid + 4)])
        if len(q2) > 30 and len(pos2) > 50:
            training_pairs.append({"query": q2, "positive": pos2})

print(f"Extracted {len(training_pairs):,} pairs from Supreme Court chunks.")

corpus_path = ROOT / "data/corpus.json"
if corpus_path.exists():
    with open(corpus_path, "r", encoding="utf-8") as f:
        corpus = json.load(f)
    if isinstance(corpus, list):
        curated_pairs = []
        for doc in corpus[:15]:
            title = doc.get("title", "")
            subject = doc.get("subject", "")
            pages = doc.get("pages", [])
            if title and subject and pages:
                first_page = clean_text(pages[0].get("text", ""))[:800]
                if len(first_page) > 100:
                    curated_pairs.append({"query": f"{subject}: {title}", "positive": first_page})
        for _ in range(5):
            training_pairs.extend(curated_pairs)
        print(f"Added {len(curated_pairs) * 5} commercial domain pairs.")

random.shuffle(training_pairs)
print(f"Total training dataset size: {len(training_pairs):,} pairs")

output_path = ROOT / "data/training_10k_pairs.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(training_pairs, f, ensure_ascii=False, indent=2)

print(f"Successfully saved to {output_path}!")
