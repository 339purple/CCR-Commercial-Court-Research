# CCR workflow and source map

## Frontend to backend
- Browser loads `web/index.html`, `web/app.css` (light editorial theme), and `web/app.js` from the Python server.
- `web/app.js` `boot()` requests `GET /api/status` and `GET /api/cases`.
- `search()` posts query and filters (`court`, `subject`, `after`, `before`) to `POST /api/search`.
- `Handler.do_POST()` in `server.py` validates input and calls `Engine.search()`.
- `generateAnswer()` posts to `POST /api/brief`.
- `Engine.brief()` retrieves grounded evidence and calls local Ollama `/api/chat` using **`qwen3:8b`** (configurable via `CCR_LLM_MODEL`).
- The backend validates structured JSON paragraphs and numeric source IDs before rendering clickable PDF page references.

## Indexing and retrieval
- Judgment corpus lives in `data/corpus.json` (1,000 Indian Supreme Court & High Court judgments, 2,354 indexed passages).
- `Engine.index()` creates up to 210-token chunks with stride 170 (40-token overlap).
- `indian_legal_embedder` (fine-tuned `all-MiniLM-L6-v2` on 11,720 Indian legal pairs) encodes each chunk into 384 normalized dimensions, cached as NumPy arrays in `.cache/`.
- `Engine.search()` computes hybrid rank: `0.72 * semantic + 0.28 * lexical / best_eligible_lexical`.
- Heuristic relevance gates (`semantic < 0.43` or `lexical < 0.035`) reject unsupported/non-legal questions instead of recycling unrelated judgments.

## Local LLM Generation
- The embedding model retrieves evidence; `qwen3:8b` via Ollama synthesizes concise, source-grounded answers.
- `qwen3:8b` is installed externally via `ollama pull qwen3:8b` and is not committed to Git.
- If Ollama is unavailable, CCR gracefully degrades to returning labeled verbatim source extracts.
