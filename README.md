# CCR · Commercial Court Research Intelligence (SIH1701)

A 100% local, privacy-first semantic search and Retrieval-Augmented Generation (RAG) engine for **Indian Commercial Courts and High Courts** (Smart India Hackathon — Ministry of Law & Justice, Problem Statement **SIH1701**).

- **1,000 Indian Judgments Indexed** (`2,354` searchable passages across the Supreme Court of India and 26 High Courts)
- **Fine-Tuned Legal Embedder (`indian_legal_embedder`)** — `all-MiniLM-L6-v2` fine-tuned on **11,720 Supreme Court & Commercial Law pairs** (included in this repository)
- **Local Answer Generation via Ollama (`qwen3:8b`)** — *NOT pushed to Git due to ~5.2 GB size; follow the install step below*
- **Clean Light Editorial Console** — hybrid retrieval, inline cited answers with clickable PDF page references, saved authorities, corpus JSON import, and Markdown export

---

## Prerequisites & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/339purple/CCR-Commercial-Court-Research.git
cd CCR-Commercial-Court-Research
```

### 2. Install Python Dependencies (Python 3.10+ / 3.13 tested)

Create a virtual environment (recommended) and install dependencies:

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

> **Note:** On CPU-only machines you can install PyTorch CPU wheels first to keep the download small:
> ```bash
> pip install torch --index-url https://download.pytorch.org/whl/cpu
> pip install -r requirements.txt
> ```

### 3. Install Ollama & `qwen3:8b` (Required for AI Answer Generation)

The generative answer model (**Qwen3 8B**, ~5.2 GB) is **not bundled in this repository**—only the fine-tuned 384-dimensional legal embedding model (`indian_legal_embedder/`) is included.

1. Download and install **Ollama**: <https://ollama.com/download>
2. Pull the required Qwen3 8B model:

```bash
ollama pull qwen3:8b
```

3. Verify Ollama sees the model:

```bash
ollama list
```

> **Alternative / Extractive Fallback:** You can switch to any other local Ollama model (e.g. `qwen3:4b`) by setting `CCR_LLM_MODEL`:
> ```bash
> # PowerShell
> $env:CCR_LLM_MODEL="qwen3:4b"
> python start.py
> ```
> If Ollama is not running, CCR automatically falls back to **extractive passage mode** so semantic search and source inspection still work completely offline.

---

## Running CCR

### Windows (One-Click or Terminal)

Double-click [`run_ccr.bat`](run_ccr.bat) or run:

```powershell
python launch.py
```

### Terminal / Linux / macOS

```bash
python start.py
```

Then open **<http://127.0.0.1:8766>** in your browser.

`start.py` will automatically detect and start `ollama serve` if needed, load `indian_legal_embedder`, index `data/corpus.json` (caching embeddings in `.cache/`), and bind the local server on `127.0.0.1:8766`.

---

## Architecture Overview

CCR uses a **Two-Model Separation of Concerns**:

1. **Model 1 — Fine-Tuned Dense Retriever (`indian_legal_embedder/`)**
   - Base model: `sentence-transformers/all-MiniLM-L6-v2` (384-d, 22.7M params)
   - Fine-tuned with `MultipleNegativesRankingLoss` on **11,720 Indian legal query–passage pairs** extracted from 20,961 Supreme Court chunks (`vihaannnn/Indian-Supreme-Court-Judgements-Chunked`) + commercial law landmarks
   - Benchmark results (10 commercial law queries vs 5 distractors each): **100% Top-1 Accuracy**, **64.6%** avg match vs **10.4%** distractor similarity (**+54.2% semantic gap**)
   - Combined with TF-IDF lexical matching (`0.72 * semantic + 0.28 * lexical`) and a dual-threshold abstention gate so non-legal queries are rejected instead of hallucinating

2. **Model 2 — Local Answer Synthesizer (`qwen3:8b` via Ollama)**
   - Receives only retrieved numbered PDF excerpts and metadata
   - Constrained JSON schema outputs grounded paragraphs strictly mapped to source IDs (`[1]`, `[2]`, ...)

---

## Retraining & Evaluation (Optional)

All scripts to reproduce the 11,720-pair dataset and model fine-tuning are in [`training/`](training/):

```bash
pip install datasets accelerate
python training/prepare_10k_dataset.py   # Extracts 11,720+ query-passage pairs
python training/train_10k_model.py       # Fine-tunes into indian_legal_embedder/
python training/evaluate_model.py        # Runs the 10-query retrieval benchmark
```

See [`training/TRAINING_GUIDE.md`](training/TRAINING_GUIDE.md) for full details.

---

## Corpus Management

- Pre-loaded with **1,000 judgments** in `data/corpus.json` (`2,354` indexed chunks).
- Expand or customize via **Judgment library -> Download JSON template -> Import judgments** (up to 2,000 judgments total, 8 MB per import).
- Corpus expansion helper scripts live in [`scripts/`](scripts/).

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover hybrid retrieval quality, abstention on out-of-domain queries, source citation validation, atomic corpus import persistence, HTTP security boundaries, and launcher behavior.
