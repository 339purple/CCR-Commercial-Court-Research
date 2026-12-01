# Repeated-answer fix and presentation redesign — 18 November 2026

This update supersedes the first-edition behavior and limitations recorded below where explicitly noted.

## Root cause

The first edition had only three judgments, always returned one best passage per judgment regardless of topic, and used extractive briefs because no generator was running. Unrelated questions therefore recycled the same authorities. The exported embedding model is a retriever, not a text generator.

## Implemented changes

- Hybrid ranking combines the actual legal embedder with TF-IDF terminology and name matching. It retains up to three matching passages per judgment and excludes table-of-contents noise.
- A heuristic semantic/lexical support gate returns no evidence for unsupported questions, rather than assigning unrelated judgments. It requires calibration on a larger labeled set before professional use.
- Additional conclusion context is selected from late judgment pages that share statutory references with retrieved text. Explicit conclusion sections take precedence over incidental “we hold” language. This remains a heuristic, not a verified paragraph-role classifier.
- The corpus now contains five judgments, 597 pages, and 1,311 indexed passages. Energy Watchdog uses a court-authored PDF mirrored by Legal Aware; its source URL is identified as a mirror in the README.
- A separate workspace-local Ollama answer service supplies generated answers. Qwen3 4B is the selected model; the smaller Qwen2.5 1.5B candidate was rejected after live checks exposed incorrect legal statements. The stronger model is still a general model and requires source review.
- The generator returns constrained JSON paragraphs with source-ID arrays. The server validates structure and IDs before attaching references. It includes source court, date, and citation metadata in the prompt. This validation does not establish factual entailment.
- Model-content/library/chunk-fingerprinted vector caches avoid unnecessary corpus re-encoding. A bounded in-memory answer cache includes the entire prompt, evidence, model, schema, and generation settings in its key. Cached answers are labeled in the frontend.
- Every submitted question automatically displays an inline answer and its source-page links. Editing the question clears the previous answer; cancellation and sequence checks discard late earlier responses. Enter submits; Shift+Enter adds a line.
- A new dark console provides gold accents, an editorial hero, a compact research state, real corpus metrics, recent queries, source passages, and actual retrieval/generation progress. Saved authorities, corpus imports, source dialogs, and exports are retained.
- `start.py` starts the local services without a global install or API key. Runtime/model assets live under ignored `.runtime/`; cache arrays load with pickle disabled.

## Verification evidence

- **21 automated tests passed** in `artifacts/tests-upgrade.log`, including question-specific answer caching, corpus-cache reuse, unsupported questions, distinct retrieval topics, conclusion context, imports, and HTTP boundaries.
- **11/11 task-derived retrieval probes** selected the intended judgment first over the five-case corpus. These are regression smoke checks, not held-out model accuracy. Original model weights were not retrained.
- **Five distinct live generated drafts and two unsupported-question checks passed the flow checks.** These checks do not certify all generated legal statements: manual inspection still found occasional procedural-role confusion and overbroad phrasing. The UI labels the output as a draft and links to the exact source pages.
- Live generated-answer checks are reproducible with `.venv/bin/python scripts/check_live_answers.py`; final outputs, source records, and timings are recorded in `artifacts/live-generation-final.json`.
- Browser checks cover the source reader (including citation → PDF page 95), saving/removing a test authority, Markdown notes/research export, Enter submission, unsupported questions, changing mediation → stamping with different answer text, and expanding/collapsing the full draft without losing its contents. No browser console errors were reported. Final screenshots: `artifacts/ccr-console-final.jpg` and `artifacts/ccr-answer-final.jpg`.
- Responsive checks at 375, 768, 1024, and 1440 px found no horizontal overflow and no visible button/input/select control shorter than 44 px. Seven principal text color pairs exceed 4.5:1, with minimum measured 5.01:1.
- JavaScript syntax and Python compilation checks pass. Original model export files were preserved.

## Remaining boundaries

Five judgments do not cover all commercial law, all Indian law, or general knowledge. The relevance gate and conclusion selection can misclassify passages. A generative model can misstate rules even with valid references; human review and a held-out legal evaluation remain necessary. Subsequent treatment is not automatically tracked. Local CPU generation is slower than retrieval, especially for an uncached answer. Physical-device and screen-reader tests, OCR, production hosting/security architecture, and broad-corpus evaluation remain unperformed.

---

# First-edition audit record (historical)

# CCR audit and implementation record

Date: 18 November 2026. Scope: every supplied project artifact, the new local application, and targeted end-to-end verification.

## What was actually supplied

The workspace initially contained only `indian_legal_embedder-20261118T154642Z-1-001/` and its ZIP. There was no frontend, backend, corpus, repository history, training script, evaluation dataset, API, or test suite to inspect or repair. The user did not know another project path. The new app was therefore built here around the supplied export. No claim is made about an unavailable previous frontend.

The model configuration, SentenceTransformer modules, tokenizer, pooling, normalization, model card, and weights were inspected or loaded. All ten exported files were compared against the ZIP and match byte-for-byte. Original artifacts were not edited or retrained.

## Findings and disposition

| Priority | Finding | Disposition |
| --- | --- | --- |
| High | An embedding model alone cannot provide a complete semantic-search/RAG product. No corpus or application was supplied. | Added local retrieval API, three official judgments, research frontend, source reader, imports, and evidence export. |
| High | No held-out benchmark, training-data provenance, leakage check, court/language coverage study, or independent legal evaluation was supplied. The model card reports 78 pairs and falling training loss only. | Documented and surfaced. Nine smoke probes added; independent evaluation remains required. |
| High | The retriever can confuse a quoted argument or superseded judgment with the deciding court's holding. Case similarity does not establish current law. | Full PDF page context and provenance exposed; similarity is not labeled confidence. No current-law or automatic holding claim. Legal role classification and subsequent-treatment checks remain absent. |
| High | Exact-entity retrieval is imperfect: the NN Global overruling probe ranks Patil Automation above Interplay. | Recorded openly in the evaluation; not patched with a query-specific rule or hidden by changing the probe. A larger relevance-labeled benchmark should precede hybrid retrieval/reranking or retraining. |
| Medium | Long judgment inputs would exceed the 256-token model limit. | Token-aware overlapping 210-token chunks, normalization, page references, and explicit overlong-question rejection. Tested that every indexed input fits. |
| Medium | No generative model was supplied. Embeddings must not be presented as generated answers. | Default brief is explicitly extractive. Optional fixed-loopback Ollama RAG adapter added; source IDs validated. Live generation remains unverified. |
| Medium | Dense retrieval always ranks something, including unrelated queries. There is no calibrated relevance/abstention threshold. | Results are presented as ranked candidates for inspection, with no legal-confidence claim. Extractive briefs preserve source text; generation remains a draft. Calibrated abstention is still needed for a professional deployment. |
| Medium | Corpus import could corrupt existing data or permit script/link injection. | Strict schema/date/size checks, duplicate rejection, HTTPS links, text escaping, indexing before atomic replacement, no fetch of imported URLs. Failure/duplicate persistence tests pass. |
| Medium | A local HTTP service can be attacked by hostile web pages or DNS rebinding. | Loopback binding, explicit local Host allowlist, same-origin POST checks, JSON content type, body limits, static-file allowlist, CSP, and nosniff. Route-level regression tests added. |
| Medium | The app has no production hosting, authentication, access control, audit logging, load isolation, encrypted corpus storage, or concurrent-process coordination. | Intentionally local, single-process prototype. Public deployment requires a separate production architecture. |
| Low | The model card contains placeholder loading instructions and does not establish training-data licensing. | Project README provides a correct local loading/run path. Export retained unchanged; licensing/provenance must be resolved before distribution. |

## Frontend concept

An editorial research desk instead of a generic chatbot or marketing landing page. Design-maxing produced institutional navy `#1E3A5F`, restrained gold `#A16207`, EB Garamond headings and Lato body text. The implemented reading surface is warm ivory. Generated rules are retained in `design-system/ccr/MASTER.md`.

The workflow is question → metadata filters → ranked authorities → full source page → saved evidence → export. Research, Saved authorities, and Judgment library are separate views. Import is keyboard accessible; native dialogs provide modal focus behavior and Escape dismissal. Focus outlines and reduced-motion support are included. All visible button/input/select action heights measured at mobile were at least 44 pixels. Seven principal text/background pairs meet 4.5:1 contrast (minimum measured 4.54:1); this is not an exhaustive WCAG certification.

## Verification

- **16 automated tests passed**; complete output in `artifacts/tests.log`.
- Actual supplied model loads on CPU, outputs finite 384-dimensional unit vectors, and indexes 660 passages from 289 PDF pages.
- **8/9 case-level smoke probes ranked the intended judgment first; MRR 0.9444.** Three judgments only; queries are task-derived and may resemble training examples. This is not held-out accuracy, paragraph relevance evaluation, or a production benchmark. Details in `artifacts/retrieval-evaluation.json`.
- Tests cover input limits, strict dates, filters, empty results, normalization, chunk bounds, exact extractive references, mocked generator request construction, invalid source references, import persistence, duplicate rejection, and preservation on indexing failure.
- HTTP tests cover static routes/status, valid search routing, malformed JSON, wrong media type, empty requests, cross-origin rejection, hostile Host rejection, and blocked source-file traversal/disclosure.
- JavaScript syntax check passed with `node --check web/app.js`; Python modules compile.
- Browser-verified: semantic search for mediation and stamping, saving, persistence after reload, source opening at PDF page 109, extracted brief with clickable references, successful Markdown brief download, JSON template download, invalid corpus upload rejection, and empty date-filter results with brief disabled.
- Responsive DOM checks at **375, 768, 1024, 1440 px** found no horizontal overflow. Mobile and desktop screenshots inspected and saved under `artifacts/`. Browser viewport overrides reset afterward.
- Live server and served HTML/CSS/JS fetched successfully after restart. Search for stamping objections resolves to Interplay, PDF page 109.
- Browser-exported brief and JSON template were read back from disk and confirmed nonempty/parseable.

## Evidence and sources

Original-source metadata is preserved with each judgment in `data/corpus.json`:

- [Patil Automation, official Supreme Court PDF](https://api.sci.gov.in/supremecourt/2021/21877/21877_2021_7_1501_37324_Judgement_17-Aug-2022.pdf)
- [Interplay, official Supreme Court PDF](https://api.sci.gov.in/supremecourt/2022/40099/40099_2022_1_1501_49105_Judgement_13-Dec-2023.pdf)
- [Perkins Eastman, official Supreme Court PDF](https://api.sci.gov.in/supremecourt/2019/27558/27558_2019_6_1501_18525_Judgement_26-Nov-2019.pdf)
- [SentenceTransformer API: local loading and normalized embeddings](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html)

## Not verified / next production requirements

No live Ollama model was installed or run. Mock tests establish adapter behavior, not generated answer quality. No model retraining, held-out comparative benchmark against base MiniLM, multilingual evaluation, bulk-corpus load test, physical-phone test, screen-reader test, formal penetration test, OCR, current-law validation, or public deployment was performed. The original training dataset was unavailable. Google Fonts requires network access; fonts fall back locally when offline.

Before professional legal use: obtain a licensed/provenance-tracked corpus with broad coverage, separate training and held-out test sets, assess paragraph-level relevance and out-of-domain abstention, evaluate case-name/citation matching and hybrid reranking, preserve paragraph IDs, track treatment by later judgments, and have legal professionals review generated answers against complete sources.
