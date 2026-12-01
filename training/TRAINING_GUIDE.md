# SIH 2024 (SIH1701): Model Training Guide & Technical Report
## Indian Commercial Court Semantic Embedding & Retrieval Model

This guide documents the fine-tuned legal embedding model for **CCR — Commercial Court Research Intelligence** (Problem Statement SIH1701, Ministry of Law & Justice, Govt. of India).

---

### 1. Dataset Details (11,720 Legal Pairs)

The model was fine-tuned on **11,720 query–precedent pairs** constructed from:
1. **Supreme Court of India Corpus:** 20,961 indexed judgment chunks (`vihaannnn/Indian-Supreme-Court-Judgements-Chunked`).
2. **Statutory Interpretation Tasks:** Definitions and rulings under Commercial Courts Act 2015, Arbitration and Conciliation Act 1996, Insolvency and Bankruptcy Code 2016, and Civil Procedure Code (CPC).
3. **Curated Commercial Landmark Seed:** Anchored on key precedents (*Patil Automation*, *Vidya Drolia*, *Perkins Eastman*, *Energy Watchdog*, *NN Global*).

---

### 2. Base Model & Training Configuration

* **Base Model:** `sentence-transformers/all-MiniLM-L6-v2` (22.7M parameters, 384 dimensions)
* **Training Objective:** `MultipleNegativesRankingLoss` (In-batch contrastive learning)
* **Batch Size:** 32 (31 hard in-batch negatives per sample)
* **Total Training Samples:** 11,720 pairs
* **Update Steps:** 367 steps
* **Training Loss:** 2.090 -> 1.078 (Epoch average: 1.352)

---

### 3. Benchmark Results

Evaluated across 10 commercial court legal queries with 5 distractor precedents each:

* **Top-1 Accuracy:** **100.0% (10/10)**
* **Average Relevant Case Similarity:** **64.6%**
* **Average Irrelevant Distractor Similarity:** **10.4%**
* **Semantic Discrimination Gap:** **+54.2%**

---

### 4. Running Training / Evaluation Yourself

```bash
pip install datasets accelerate
python training/prepare_10k_dataset.py
python training/train_10k_model.py
python training/evaluate_model.py
```
