"""Evaluate the fine-tuned Indian Legal Embedder on the 10-query commercial law benchmark."""

from pathlib import Path
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / 'indian_legal_embedder'

model = SentenceTransformer(str(MODEL_DIR), local_files_only=True)
print(f'Model loaded from {MODEL_DIR}.')

eval_pairs = [
    (
        'Section 12A pre-institution mediation mandatory commercial suit',
        'Section 12A of the Commercial Courts Act 2015 is mandatory. A suit filed without exhausting mediation must be rejected under Order VII Rule 11 CPC'
    ),
    (
        'Order XIII-A CPC summary judgment no real prospect of defending',
        'Under Order XIII-A Rule 3 the applicant must establish that the opposing party has no real prospect of succeeding on the claim or successfully defending the claim'
    ),
    (
        'arbitration agreement unstamped stamp duty Section 11 NN Global',
        'Non-stamping is a curable defect. It does not render the arbitration agreement void ab initio. The issue is decided by the arbitral tribunal under Section 16'
    ),
    (
        '120 days written statement commercial suit forfeiture',
        'Under Order VIII Rule 1 CPC as amended by Commercial Courts Act the 120-day outer limit is ironclad. The right of the defendant to file a written statement stands forfeited automatically'
    ),
    (
        'earnest money forfeiture actual damage Section 74 Contract Act',
        'Section 74 of the Contract Act governs forfeiture of earnest money. Where damage can be proved actual loss must be established; forfeiture without actual loss is unlawful'
    ),
    (
        'Section 14 IBC moratorium Section 138 cheque bounce NI Act',
        'Section 14 moratorium stays Section 138 proceedings against the corporate debtor but natural person directors remain liable under Section 141'
    ),
    (
        'unilateral appointment sole arbitrator Section 12 independence',
        'A party having interest in the dispute cannot unilaterally appoint a sole arbitrator. Such nomination violates Section 12 neutrality'
    ),
    (
        'commercial dispute immovable property Section 2 agricultural',
        'Immovable property must be actually and presently used exclusively in trade or commerce. Future intended commercial use does not qualify under Section 2'
    ),
    (
        'force majeure frustration Section 56 commercial hardship price escalation',
        'Commercial hardship or price escalation making performance onerous does not frustrate a contract under Section 56. Only physical or legal impossibility counts'
    ),
    (
        'patent illegality Section 34 arbitral award reappreciation evidence',
        'Patent illegality under Section 34 cannot be used to reappreciate arbitral evidence. The construction of contract is within the arbitrators sole jurisdiction'
    ),
]

distractors = [
    'Criminal offence under IPC Section 302 murder culpable homicide',
    'Income tax deduction under Section 80C for insurance premiums',
    'Motor vehicle accident compensation under MACT tribunal',
    'Matrimonial dispute divorce maintenance Section 125 CrPC',
    'Property mutation land revenue records patwari tehsildar',
]

correct_count = 0
total = len(eval_pairs)
all_correct_scores = []
all_distractor_scores = []

print()
print('=' * 70)
print('  EVALUATION RESULTS - Indian Legal Embedder (Fine-Tuned MiniLM)')
print('=' * 70)

for query, correct_answer in eval_pairs:
    all_candidates = [correct_answer] + distractors

    q_emb = model.encode(query, normalize_embeddings=True)
    c_embs = model.encode(all_candidates, normalize_embeddings=True)

    sims = cos_sim(q_emb, c_embs)[0].numpy()
    top_idx = int(np.argmax(sims))
    correct_score = float(sims[0]) * 100
    distractor_scores = [float(sims[j]) * 100 for j in range(1, len(distractors) + 1)]
    avg_distractor = sum(distractor_scores) / len(distractor_scores)

    is_correct = (top_idx == 0)
    if is_correct:
        correct_count += 1

    all_correct_scores.append(correct_score)
    all_distractor_scores.extend(distractor_scores)

    status = 'CORRECT' if is_correct else 'WRONG  '
    print(f'[{status}] {query[:55]}...')
    print(f'          Legal match: {correct_score:.1f}%  |  Avg irrelevant: {avg_distractor:.1f}%  |  Gap: +{correct_score - avg_distractor:.1f}%')
    print()

accuracy = (correct_count / total) * 100
avg_legal_sim = sum(all_correct_scores) / len(all_correct_scores)
avg_irrel_sim = sum(all_distractor_scores) / len(all_distractor_scores)

print('=' * 70)
print(f'  TOP-1 ACCURACY    : {correct_count}/{total} = {accuracy:.1f}%')
print(f'  Avg Legal Sim     : {avg_legal_sim:.1f}%  (how well it matches correct answers)')
print(f'  Avg Distractor Sim: {avg_irrel_sim:.1f}%  (similarity to irrelevant text)')
print(f'  Semantic Gap      : +{avg_legal_sim - avg_irrel_sim:.1f}%  (larger = better discrimination)')
print('=' * 70)
