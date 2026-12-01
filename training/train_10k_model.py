"""
Fine-tune MiniLM-L6-v2 on 11,720+ Indian Supreme Court + Commercial Court Judgments
Loss: MultipleNegativesRankingLoss (Contrastive Learning)
"""

import os
import sys
import json
import time
from pathlib import Path
import torch
from datasets import Dataset
from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
from sentence_transformers.losses import MultipleNegativesRankingLoss

ROOT = Path(__file__).resolve().parents[1]

print("=" * 70)
print("  TRAINING INDIAN LEGAL EMBEDDER ON 11,720+ JUDGMENT PAIRS")
print("  Base Model: sentence-transformers/all-MiniLM-L6-v2")
print("=" * 70)

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Device: {device.upper()} (CPU Cores: {os.cpu_count()})")

data_file = ROOT / "data/training_10k_pairs.json"
if not data_file.exists():
    print(f"Error: {data_file} not found! Run python training/prepare_10k_dataset.py first.")
    sys.exit(1)

with open(data_file, "r", encoding="utf-8") as f:
    raw_pairs = json.load(f)

print(f"Loaded {len(raw_pairs):,} legal training pairs.")

train_data = Dataset.from_list([
    {"anchor": p["query"], "positive": p["positive"]}
    for p in raw_pairs
])

BASE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
OUTPUT_DIR = ROOT / "indian_legal_embedder"
CHECKPOINT_DIR = ROOT / "artifacts/checkpoints_10k"

print(f"Loading base model: {BASE_MODEL}...")
model = SentenceTransformer(BASE_MODEL)
model.max_seq_length = 256

loss = MultipleNegativesRankingLoss(model)

batch_size = 32
num_epochs = 1
total_steps = len(train_data) // batch_size

args = SentenceTransformerTrainingArguments(
    output_dir=str(CHECKPOINT_DIR),
    num_train_epochs=num_epochs,
    per_device_train_batch_size=batch_size,
    learning_rate=2e-5,
    warmup_ratio=0.1,
    fp16=(device == "cuda"),
    bf16=False,
    logging_steps=25,
    save_strategy="no",
    report_to="none",
)

trainer = SentenceTransformerTrainer(
    model=model,
    args=args,
    train_dataset=train_data,
    loss=loss,
)

print("Starting training now...")
start_time = time.time()
trainer.train()
elapsed = time.time() - start_time

print(f"\n[OK] Training completed in {elapsed:.1f} seconds ({elapsed/60:.2f} minutes)!")
os.makedirs(OUTPUT_DIR, exist_ok=True)
model.save(str(OUTPUT_DIR))
print(f"[OK] Model saved successfully in {OUTPUT_DIR}/")
