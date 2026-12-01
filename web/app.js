'use strict';
const $ = id => document.getElementById(id);
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const state = {cases: [], results: [], saved: [], lastRequest: null, brief: null, busy: false, sequence: 0, history: [], controller: null};
try { const stored = JSON.parse(localStorage.getItem('ccr-saved') || '[]'); if (Array.isArray(stored)) state.saved = stored.filter(r => typeof r.id === 'string' && typeof r.text === 'string'); } catch { /* Browser storage may be disabled. */ }
async function api(path, body) {
  const response = await fetch(path, body === undefined ? {} : {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'The request failed. Please try again.');
  return data;
}
function message(id, text = '', error = false) { $(id).textContent = text; $(id).classList.toggle('error', error); }
function safeURL(raw) { try { const url = new URL(raw); return url.protocol === 'https:' ? url.href : ''; } catch { return ''; } }
function formatDate(raw) { const d = new Date(`${raw}T12:00:00`); return isNaN(d) ? raw : d.toLocaleDateString('en-IN', {day: '2-digit', month: 'short', year: 'numeric'}); }
function initialResult(c) { return {...c, page: c.pages[0].page, text: c.pages[0].text, score: null}; }
function cards(target, records, emptyText = 'No authorities match these filters. Try a broader court, subject, or date range.') {
  const container = $(target); container.replaceChildren();
  if (!records.length) { const empty = document.createElement('div'); empty.className = 'empty'; empty.textContent = emptyText; container.append(empty); return; }
  records.forEach((r, index) => {
    const saved = state.saved.some(s => s.id === r.id);
    const card = document.createElement('article'); card.className = 'case-card';
    card.innerHTML = `<div class="case-meta"><span class="court-tag">${escapeHTML(r.court)}</span><span>·</span><span>${escapeHTML(formatDate(r.date))}</span><span>·</span><span>${escapeHTML(r.citation)}</span></div><h3><button class="open-case">${escapeHTML(r.title)}</button></h3><p class="case-excerpt">${escapeHTML(r.text)}</p><div class="case-bottom"><span class="subject-pill">${escapeHTML(r.subject)}</span><div class="case-actions">${r.score == null ? '<span class="similarity">SOURCE JUDGMENT</span>' : `<span class="similarity" title="Cosine similarity, not legal confidence">Similarity ${r.score.toFixed(3)}</span>`}<button class="save-case ${saved ? 'saved' : ''}" aria-pressed="${saved}">${saved ? '✓ Saved' : '＋ Save'}</button><button class="read-case">Read source ↗</button></div></div>`;
    card.querySelector('.open-case').onclick = card.querySelector('.read-case').onclick = () => readCase(r);
    card.querySelector('.save-case').onclick = () => toggleSaved(r);
    if (r.matches?.length > 1) {
      const detail = document.createElement('details'); detail.className = 'passage-matches';
      detail.innerHTML = `<summary>${r.matches.length} matching passages in this judgment</summary>`;
      r.matches.forEach(match => {
        const section = document.createElement('div'); section.className = 'passage-match';
        section.innerHTML = `<span class="tiny-label">PDF PAGE ${escapeHTML(match.page)}</span><p>${escapeHTML(match.text)}</p><button>Read full page ↗</button>`;
        section.querySelector('button').onclick = () => readCase({...r, ...match}); detail.append(section);
      });
      card.append(detail);
    }
    container.append(card);
  });
}
function renderAll() {
  cards('results', state.results);
  cards('library-results', state.cases.map(initialResult));
  cards('saved-results', state.saved, 'Your collection is empty. Save an authority from your research results to keep its passage here.');
  $('saved-count').textContent = state.saved.length;
  $('export-saved').disabled = !state.saved.length;
}
function toggleSaved(record) {
  const existing = state.saved.findIndex(r => r.id === record.id);
  const next = [...state.saved];
  if (existing >= 0) next.splice(existing, 1); else { const {pages, ...snapshot} = record; next.push(snapshot); }
  try { localStorage.setItem('ccr-saved', JSON.stringify(next)); }
  catch { message('search-message', 'Browser storage is unavailable. This authority could not be saved.', true); return; }
  state.saved = next; renderAll();
}
function showView(view) {
  for (const name of ['research', 'saved', 'library']) $(`${name}-view`).hidden = view !== name;
  document.querySelectorAll('[data-view]').forEach(b => { b.classList.toggle('active', b.dataset.view === view); if (b.dataset.view === view) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); });
  $('page-name').textContent = {research: 'Research desk', saved: 'Saved authorities', library: 'Judgment library'}[view];
}
document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => showView(b.dataset.view));
function fillStatus(status) {
  $('engine-label').textContent = 'Hybrid retrieval ready';
  $('stat-cases').textContent = status.cases; $('stat-passages').textContent = status.passages.toLocaleString(); $('stat-generator').textContent = status.generator_ready ? 'Local AI' : status.generator ? 'Starting' : 'Extractive';
  $('engine-detail').textContent = `${status.dimensions} dimensions · ${status.passages} passages`;
  $('corpus-label').textContent = `${status.cases} judgments · ${status.passages} passages`;
  for (const key of ['court', 'subject']) {
    const selected = $(key).value;
    $(key).replaceChildren(new Option(key === 'court' ? 'All courts' : 'All subjects', ''));
    status[key === 'court' ? 'courts' : 'subjects'].forEach(value => $(key).add(new Option(value, value)));
    $(key).value = selected;
  }
  $('brief-hint').textContent = status.generator_ready ? 'Local AI answers with traceable source references.' : status.generator ? 'Answer model is starting. Source search is available.' : 'Extracted evidence, with source references. No generator configured.';
}
function pipeline(stage) {
  ['retrieve','rank','answer'].forEach((name,index) => $(`step-${name}`).classList.toggle('done',index < stage));
}
function renderAnswer(brief, request) {
  state.brief = {...brief, query: request.query};
  $('answer-panel').hidden = false;
  $('answer-content').className = 'answer-content';
  $('answer-content').replaceChildren();
  const paragraphs = brief.answer.split(/\n\n+/);
  const lead = document.createElement('p'); lead.textContent = paragraphs[0]; $('answer-content').append(lead);
  if (paragraphs.length > 1) {
    const detail = document.createElement('details'); detail.className = 'full-draft';
    const summary = document.createElement('summary'); summary.textContent = 'Read the full draft';
    const remainder = document.createElement('div'); remainder.textContent = paragraphs.slice(1).join('\n\n');
    detail.append(summary, remainder); $('answer-content').append(detail);
  }
  $('answer-title').textContent = brief.mode === 'generated' ? 'The research answer.' : brief.mode === 'unavailable' ? 'This needs more evidence.' : 'What the sources say.';
  $('answer-badge').textContent = brief.mode === 'generated' ? (brief.cached ? 'LOCAL AI · CACHED' : 'LOCAL AI DRAFT') : brief.mode === 'unavailable' ? 'NOT COVERED' : 'SOURCE EXTRACTS';
  $('answer-note').textContent = brief.mode === 'generated' ? 'AI draft · Check every claim against the linked source pages.' : brief.mode === 'unavailable' ? 'No answer was invented from unrelated judgments.' : 'Verbatim retrieved text · The answer generator is not configured.';
  $('answer-sources').replaceChildren();
  brief.sources.forEach((source,index) => {
    const button = document.createElement('button'); button.className = 'answer-source'; button.textContent = `[${index+1}] ${source.title} · p. ${source.page}`; button.onclick = () => readCase(source); $('answer-sources').append(button);
  });
  $('answer-export').disabled = false; $('brief-button').disabled = !brief.sources.length;
  pipeline(brief.sources.length ? 3 : 0);
  $('generation-detail').textContent = brief.mode === 'generated' ? (brief.cached ? 'Cached local answer · same evidence' : 'Local answer ready · sources linked') : brief.mode === 'unavailable' ? 'Insufficient corpus support' : 'Extractive evidence ready';
}
async function generateAnswer(request, sequence, signal) {
  try {
    const response = await fetch('/api/brief', {method:'POST', headers:{'Content-Type':'application/json'},body:JSON.stringify(request),signal});
    const brief = await response.json();
    if (!response.ok) throw new Error(brief.error || 'Answer generation failed.');
    if (sequence !== state.sequence) return;
    renderAnswer(brief, request);
  } catch(error) {
    if (error.name === 'AbortError' || sequence !== state.sequence) return;
    $('answer-content').className = 'answer-content'; $('answer-content').textContent = error.message;
    $('answer-title').textContent = 'Sources ready. Answer unavailable.'; $('answer-badge').textContent = 'ENGINE ERROR';
    $('answer-note').textContent = 'The retrieved authorities remain available below.'; $('generation-detail').textContent = 'Generation failed · see sources';
  }
}
async function search(event) {
  event?.preventDefault();
  const query = $('query').value.trim();
  if (!query) { $('query').focus(); return; }
  state.controller?.abort(); state.controller = new AbortController();
  const sequence = ++state.sequence; const {signal} = state.controller;
  const body = {query}; for (const key of ['court','subject','after','before']) body[key] = $(key).value;
  state.busy = true; state.lastRequest = null; state.brief = null;
  $('research-view').classList.add('has-research');
  $('answer-panel').hidden = false; $('answer-question').textContent = query;
  $('answer-content').className = 'answer-content pending'; $('answer-content').textContent = 'Searching by meaning and legal terminology…';
  $('answer-title').textContent = 'Connecting the evidence.'; $('answer-badge').textContent = 'RETRIEVING'; $('answer-sources').replaceChildren();
  $('answer-export').disabled = true; $('brief-button').disabled = true; $('search-button').disabled = true; $('search-button').textContent = 'Searching…';
  $('results').setAttribute('aria-busy', 'true'); pipeline(0);
  message('search-message');
  try {
    const response = await fetch('/api/search',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Search failed.');
    if (sequence !== state.sequence) return;
    state.results = data.results; state.lastRequest = body; cards('results', state.results, 'No sufficiently relevant passages were found. This question may be outside the indexed collection.');
    $('results-title').textContent = `${data.results.length} ${data.results.length === 1 ? 'authority' : 'authorities'} retrieved`;
    $('result-meta').textContent = `HYBRID SEARCH · ${data.elapsed_ms} MS`;
    $('retrieval-detail').textContent = `${data.elapsed_ms} ms · hybrid matching`;
    $('ranking-detail').textContent = `${data.evidence?.length || data.results.length} passages · ${data.results.length} judgments`;
    state.history = [query, ...state.history.filter(q => q !== query)].slice(0, 5);
    $('recent-queries').replaceChildren();
    state.history.forEach(q => { const button = document.createElement('button'); button.className = 'recent-query'; button.textContent = q; button.title = q; button.onclick = () => { $('query').value = q; search(); }; $('recent-queries').append(button); });
    if (!data.results.length) {
      renderAnswer({mode:'unavailable',answer:'I could not find enough relevant evidence for this question in the indexed judgments. Try a covered commercial-law topic, broaden your filters, or import the relevant judgments. Questions outside this collection will not receive an invented legal answer.',sources:[]}, body);
    } else {
      pipeline(2); $('answer-badge').textContent = 'READING SOURCES'; $('answer-content').textContent = 'Reading the retrieved passages and composing your answer locally…'; $('generation-detail').textContent = 'Local model is reading the evidence…';
      generateAnswer(body, sequence, signal);
    }
  } catch (error) {
    if (error.name === 'AbortError' || sequence !== state.sequence) return;
    state.results = []; cards('results', [], 'Search did not complete. Correct the issue above and try again.'); message('search-message', error.message, true);
    $('answer-content').className = 'answer-content'; $('answer-content').textContent = error.message; $('answer-badge').textContent = 'SEARCH ERROR';
  } finally {
    if (sequence === state.sequence) { state.busy = false; $('search-button').disabled = false; $('search-button').innerHTML = '<span>Research</span><span aria-hidden="true">↗</span>'; $('results').removeAttribute('aria-busy'); }
  }
}
$('search-form').onsubmit = search;
$('query').addEventListener('keydown', event => { if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) { event.preventDefault(); search(); } });
document.querySelectorAll('[data-query]').forEach(b => b.onclick = () => { $('query').value = b.dataset.query; search(); });
function invalidateBrief() { state.controller?.abort(); state.sequence++; state.lastRequest = null; state.brief = null; $('brief-button').disabled = true; $('answer-export').disabled = true; $('answer-panel').hidden = true; $('search-button').disabled = false; $('search-button').innerHTML = '<span>Research</span><span aria-hidden="true">↗</span>'; }
for (const id of ['query', 'court', 'subject', 'after', 'before']) $(id).addEventListener('input', invalidateBrief);
$('reset-filters').onclick = () => { for (const key of ['court','subject','after','before']) $(key).value = ''; invalidateBrief(); message('search-message', 'Filters cleared. Run your search to refresh the results.'); };

function readCase(result) {
  const current = state.cases.find(c => c.id === result.id);
  if (!current) { message('search-message', 'This saved source is absent from the current corpus. Import it to read the full context.', true); showView('research'); return; }
  const content = $('reader-content');
  content.innerHTML = `<div class="dialog-body"><div class="case-meta"><span class="court-tag">${escapeHTML(current.court)}</span><span>${escapeHTML(formatDate(current.date))}</span></div><h2>${escapeHTML(current.title)}</h2><p>${escapeHTML(current.citation)}</p><p class="notice">Full PDF page context. This text may include submissions, prior judgments, or superseded propositions. Subsequent treatment is not checked.</p><div class="reader-controls"><label for="reader-page">PDF page </label><select id="reader-page"></select><a id="original-source" target="_blank" rel="noopener noreferrer">Open official / supplied PDF ↗</a></div><div id="page-text" class="page-text"></div></div>`;
  const select = $('reader-page'); current.pages.forEach(p => select.add(new Option(`Page ${p.page}`, p.page)));
  select.value = current.pages.some(p => p.page === result.page) ? result.page : current.pages[0].page;
  const link = $('original-source'); const url = safeURL(current.source_url);
  if (url) link.href = url; else link.hidden = true;
  function updatePage() {
    const page = current.pages.find(p => p.page === Number(select.value)); $('page-text').textContent = page.text;
    if (url) { const source = new URL(url); source.hash = `page=${page.page}`; link.href = source.href; }
  }
  select.onchange = updatePage; updatePage();
  if (!$('reader').open) $('reader').showModal();
}
for (const [close, dialog] of [['close-reader','reader'],['close-brief','brief-dialog'],['close-about','about-dialog']]) $(close).onclick = () => $(dialog).close();
$('about-button').onclick = () => $('about-dialog').showModal();
$('brief-button').onclick = () => {
  if (!state.brief) return;
  const brief = state.brief;
  $('brief-mode').textContent = brief.mode === 'generated' ? 'LOCAL AI DRAFT · Verify each claim against the cited source pages.' : 'SOURCE EXTRACTS · Verbatim evidence, not a generated legal opinion.';
  $('brief-content').textContent = brief.answer; $('brief-sources').replaceChildren();
  brief.sources.forEach((r,i) => { const button = document.createElement('button'); button.textContent = `[${i+1}] ${r.title} · PDF page ${r.page}`; button.onclick = () => readCase(r); $('brief-sources').append(button); });
  $('export-brief').disabled = false; $('brief-dialog').showModal();
};

function download(filename, text, type = 'text/markdown') {
  const url = URL.createObjectURL(new Blob([text], {type})); const a = document.createElement('a'); a.href = url; a.download = filename; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function authorityNote(r, i) { return `[${i+1}] ${r.title}\n${r.court} · ${r.date} · ${r.citation}\nPDF page ${r.page}\n${r.source_url}\n\n${r.text}`; }
$('export-saved').onclick = () => download('ccr-saved-authorities.md', '# Saved authorities\n\nVerify full context and subsequent treatment before relying.\n\n' + state.saved.map(authorityNote).join('\n\n---\n\n'));
$('export-brief').onclick = () => { if (state.brief) download('ccr-evidence-brief.md', `# Evidence brief\n\nQuestion: ${state.brief.query}\n\nMode: ${state.brief.mode}. Research draft; verify source context and subsequent treatment.\n\n${state.brief.answer}\n\n## Sources\n\n${state.brief.sources.map(authorityNote).join('\n\n')}`); };
$('answer-export').onclick = () => $('export-brief').click();
$('download-template').onclick = () => download('ccr-corpus-template.json', JSON.stringify([{id:'your-unique-case-id', title:'Full case title', court:'Court name', date:'2024-01-01', subject:'Arbitration', citation:'Verified citation or case number', source_url:'https://example.org/replace-with-judgment.pdf', pages:[{page:1,text:'Replace with the actual text of PDF page 1.'}]}], null, 2), 'application/json');
$('import-button').onclick = () => $('corpus-file').click();
$('corpus-file').onchange = async event => {
  const file = event.target.files[0]; if (!file) return;
  message('import-message', 'Validating and indexing judgments. Existing judgments are preserved…');
  event.target.disabled = true; $('import-button').disabled = true;
  try {
    if (file.size > 7_900_000) throw new Error('File exceeds the 8 MB import limit. Split it into smaller files.');
    const cases = JSON.parse(await file.text());
    const status = await api('/api/import', cases); state.cases = await api('/api/cases'); fillStatus(status); invalidateBrief(); renderAll();
    message('import-message', `${cases.length} judgments imported and persisted. The library now contains ${status.cases} judgments.`);
  } catch (error) { message('import-message', error.message, true); }
  finally { event.target.value = ''; event.target.disabled = false; $('import-button').disabled = false; }
};
async function boot() {
  try {
    const [status, cases] = await Promise.all([api('/api/status'), api('/api/cases')]);
    state.cases = cases; state.results = cases.map(initialResult); fillStatus(status); renderAll();
  } catch (error) { $('engine-label').textContent = 'Engine unavailable'; $('engine-detail').textContent = 'Start server.py and refresh'; message('search-message', error.message, true); $('corpus-label').textContent = 'Corpus unavailable'; }
}
boot();
