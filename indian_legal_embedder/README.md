---
tags:
- sentence-transformers
- sentence-similarity
- feature-extraction
- dense
- generated_from_trainer
- dataset_size:11720
- loss:MultipleNegativesRankingLoss
base_model: sentence-transformers/all-MiniLM-L6-v2
widget:
- source_sentence: OF 2024 [Arising out of SLP (Civil) No.
  sentences:
  - 10359 of 2023] CIVIL APPEAL NO. OF 2024 [Arising out of SLP (Civil) No.
  - Article 9 disqualifies a person from acquiring citizenship under Articles 5, 6
    or 8
  - 31567/2023) Civil Appeal No. _______ /2024 (Arising out of SLP (C) No. 20560/2023)
    Civil Appeal No.
- source_sentence: Alaluddin), acquitted accused no.
  sentences:
  - 16146/2023) Civil Appeal No. _______ /2024 (Arising out of SLP (C) No. 19130/2023)
    Civil Appeal No.
  - _______ /2024 (Arising out of SLP (C) No. 19128-19129/2023) Civil Appeal No. _______
    /2024 (Arising out of
  - Abdul Kadir), Criminal Appeal No. 1637 of 2021 Page 16 of 23acquitted accused
    no.
- source_sentence: 1968-1969/2023) Civil Appeal No.
  sentences:
  - _______ /2024 (Arising out of SLP (C) No. 2586-2587/2023) Civil Appeal No. _______
    /2024 (Arising out
  - 18369 of 2023] CIVIL APPEAL NO. OF 2024 [Arising out of SLP (Civil) No. 22215
    of 2023] SLP (Civil) No.
  - RAGHURAJ REDDY AND OTHERS …RESPONDENT(S) WITH CIVIL APPEAL NO(S). OF 2024 (Arising
    out of SLP(Civil) No(s).
- source_sentence: _______ /2024 (Arising out of SLP(C) No.
  sentences:
  - 48155/2023) Civil Appeal No. _______ /2024 (Arising out of SLP(C) No. 52730/2023)
    Civil Appeal No.
  - _______ /2024 (Arising out of SLP (C) No. 615-616/2023) Civil Appeal No. _______
    /2024 (Arising out of SLP (C) No.
  - In the latter case, it would have been mandatory, but in the form as mentioned
    in Rule 36(3)
- source_sentence: Interpretation and application of Section 47 of Indian Law
  sentences:
  - 8 AIR 1966 SC 424 9 (1975) 3 SCC 185 10 Order dated 05.02.2016. 11 Order dated
    03.10.2016. 12 Judgment dated 15.09.2017.
  - _______ /2024 (Arising out of SLP (C) No. 3155-3156/2023) Civil Appeal No. _______
    /2024 (Arising out of SLP (C) No.
  - Having considered the application of Section 47 CPC, as above, let us now turn
    to
pipeline_tag: sentence-similarity
library_name: sentence-transformers
---

# SentenceTransformer based on sentence-transformers/all-MiniLM-L6-v2

This is a [sentence-transformers](https://www.SBERT.net) model finetuned from [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). It maps inputs to a 384-dimensional dense vector space and can be used for semantic textual similarity, semantic search, paraphrase mining, classification, clustering, and more.

## Model Details

### Model Description
- **Model Type:** Sentence Transformer
- **Base model:** [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) <!-- at revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 -->
- **Maximum Sequence Length:** 256 tokens
- **Output Dimensionality:** 384 dimensions
- **Similarity Function:** Cosine Similarity
- **Supported Modality:** Text
<!-- - **Training Dataset:** Unknown -->
<!-- - **Language:** Unknown -->
<!-- - **License:** Unknown -->

### Model Sources

- **Documentation:** [Sentence Transformers Documentation](https://sbert.net)
- **Repository:** [Sentence Transformers on GitHub](https://github.com/huggingface/sentence-transformers)
- **Hugging Face:** [Sentence Transformers on Hugging Face](https://huggingface.co/models?library=sentence-transformers)

### Full Model Architecture

```
SentenceTransformer(
  (0): Transformer({'transformer_task': 'feature-extraction', 'modality_config': {'text': {'method': 'forward', 'method_output_name': 'last_hidden_state'}}, 'module_output_name': 'token_embeddings', 'architecture': 'BertModel'})
  (1): Pooling({'embedding_dimension': 384, 'pooling_mode': 'mean', 'include_prompt': True})
  (2): Normalize({'module_input_name': 'sentence_embedding', 'module_output_name': 'sentence_embedding'})
)
```

## Usage

### Direct Usage (Sentence Transformers)

First install the Sentence Transformers library:

```bash
pip install -U sentence-transformers
```
Then you can load this model and run inference.
```python
from sentence_transformers import SentenceTransformer

# Download from the 🤗 Hub
model = SentenceTransformer("sentence_transformers_model_id")
# Run inference
sentences = [
    'Interpretation and application of Section 47 of Indian Law',
    'Having considered the application of Section 47 CPC, as above, let us now turn to',
    '8 AIR 1966 SC 424 9 (1975) 3 SCC 185 10 Order dated 05.02.2016. 11 Order dated 03.10.2016. 12 Judgment dated 15.09.2017.',
]
embeddings = model.encode(sentences)
print(embeddings.shape)
# [3, 384]

# Get the similarity scores for the embeddings
similarities = model.similarity(embeddings, embeddings)
print(similarities)
# tensor([[ 1.0000,  0.5970, -0.0305],
#         [ 0.5970,  1.0000,  0.0533],
#         [-0.0305,  0.0533,  1.0000]])
```

<!--
### Downstream Usage (Sentence Transformers)

You can finetune this model on your own dataset.

<details><summary>Click to expand</summary>

</details>
-->

<!--
### Out-of-Scope Use

*List how the model may foreseeably be misused and address what users ought not to do with the model.*
-->

<!--
## Bias, Risks and Limitations

*What are the known or foreseeable issues stemming from this model? You could also flag here known failure cases or weaknesses of the model.*
-->

<!--
### Recommendations

*What are recommendations with respect to the foreseeable issues? For example, filtering explicit content.*
-->

## Training Details

### Training Dataset

#### Unnamed Dataset

* Size: 11,720 training samples
* Columns: <code>anchor</code> and <code>positive</code>
* Approximate statistics based on the first 100 samples:
  |          | anchor                                                                            | positive                                                                            |
  |:---------|:----------------------------------------------------------------------------------|:------------------------------------------------------------------------------------|
  | type     | string                                                                            | string                                                                              |
  | modality | text                                                                              | text                                                                                |
  | details  | <ul><li>min: 10 tokens</li><li>mean: 23.7 tokens</li><li>max: 56 tokens</li></ul> | <ul><li>min: 24 tokens</li><li>mean: 78.72 tokens</li><li>max: 207 tokens</li></ul> |
* Samples:
  | anchor                                                                                                                                                                                    | positive                                                                                                                                                                                                                                                                                                                                                           |
  |:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
  | <code>Interpretation and application of Section 5 of Indian Law</code>                                                                                                                    | <code>It will also be open for him to apply to the Central Government for the exercise of power under sub-section (1A) of Section 5 of the 1955 Act of relaxation of the period of twelve months provided in clause (f) of sub-section (1) Section 5 of the 1955 Act. (Abhay S Oka) ...…………………………….J. (Augustine George Masih) New Delhi; October 18, 2024.</code> |
  | <code>Thereafter, by a registered sale deed dated 13th September, 1991, Dennis Torry had sold the subject plots of land to Ashutosh Shewalkar on behalf of the applicant company.</code>  | <code>Consequently, the SDO directed that the land sold by Dennis Torry should be mutated in the name of M/s Shewalkar Developers Ltd. through Ashutosh Shewalkar, resident of</code>                                                                                                                                                                              |
  | <code>The Investigating Officer(PW-13) collected two letters(Exhibit PW-12/C and PW-12/D) purportedly written by the accused appellant from the employer namely Sanjiv Jain(PW-8).</code> | <code>Specimen Pad(Exhibit PW-13/O) of the employer was also collected and seized vide memorandum(Exhibit P-13/N). The prosecution alleges that the accused appellant fled away from the crime scene. Efforts were made to trace him out without any success and thus proceedings under Section 82 and Section 83 of the Code</code>                               |
* Loss: [<code>MultipleNegativesRankingLoss</code>](https://sbert.net/docs/package_reference/sentence_transformer/losses.html#multiplenegativesrankingloss) with these parameters:
  ```json
  {
      "scale": 20.0,
      "similarity_fct": "cos_sim",
      "gather_across_devices": false,
      "directions": [
          "query_to_doc"
      ],
      "partition_mode": "joint",
      "hardness_mode": null,
      "hardness_strength": 0.0
  }
  ```

### Training Hyperparameters
#### Non-Default Hyperparameters

- `per_device_train_batch_size`: 32
- `num_train_epochs`: 1
- `learning_rate`: 2e-05
- `warmup_steps`: 0.1

#### All Hyperparameters
<details><summary>Click to expand</summary>

- `per_device_train_batch_size`: 32
- `num_train_epochs`: 1
- `max_steps`: -1
- `learning_rate`: 2e-05
- `lr_scheduler_type`: linear
- `lr_scheduler_kwargs`: None
- `warmup_steps`: 0.1
- `optim`: adamw_torch_fused
- `optim_args`: None
- `weight_decay`: 0.0
- `adam_beta1`: 0.9
- `adam_beta2`: 0.999
- `adam_epsilon`: 1e-08
- `optim_target_modules`: None
- `gradient_accumulation_steps`: 1
- `average_tokens_across_devices`: True
- `max_grad_norm`: 1.0
- `label_smoothing_factor`: 0.0
- `bf16`: False
- `fp16`: False
- `bf16_full_eval`: False
- `fp16_full_eval`: False
- `tf32`: None
- `activation_checkpointing`: False
- `activation_checkpointing_kwargs`: None
- `gradient_checkpointing`: False
- `gradient_checkpointing_kwargs`: None
- `torch_compile`: False
- `torch_compile_backend`: None
- `torch_compile_mode`: None
- `use_liger_kernel`: False
- `liger_kernel_config`: None
- `use_cache`: False
- `neftune_noise_alpha`: None
- `torch_empty_cache_steps`: None
- `auto_find_batch_size`: False
- `log_on_each_node`: True
- `logging_nan_inf_filter`: True
- `include_num_input_tokens_seen`: no
- `log_level`: passive
- `log_level_replica`: warning
- `disable_tqdm`: False
- `project`: huggingface
- `trackio_space_id`: None
- `trackio_bucket_id`: None
- `trackio_static_space_id`: None
- `per_device_eval_batch_size`: 8
- `prediction_loss_only`: True
- `eval_on_start`: False
- `eval_do_concat_batches`: True
- `eval_use_gather_object`: False
- `eval_accumulation_steps`: None
- `include_for_metrics`: []
- `batch_eval_metrics`: False
- `save_only_model`: False
- `save_on_each_node`: False
- `enable_jit_checkpoint`: False
- `push_to_hub`: False
- `hub_private_repo`: None
- `hub_model_id`: None
- `hub_strategy`: every_save
- `hub_always_push`: False
- `hub_revision`: None
- `load_best_model_at_end`: False
- `ignore_data_skip`: False
- `restore_callback_states_from_checkpoint`: False
- `full_determinism`: False
- `seed`: 42
- `data_seed`: None
- `use_cpu`: False
- `accelerator_config`: {'split_batches': False, 'dispatch_batches': None, 'even_batches': True, 'use_seedable_sampler': True, 'non_blocking': False, 'gradient_accumulation_kwargs': None}
- `parallelism_config`: None
- `dataloader_drop_last`: False
- `dataloader_num_workers`: 0
- `dataloader_pin_memory`: True
- `dataloader_persistent_workers`: False
- `dataloader_prefetch_factor`: None
- `dataloader_multiprocessing_context`: None
- `dataloader_in_order`: True
- `remove_unused_columns`: True
- `label_names`: None
- `train_sampling_strategy`: random
- `length_column_name`: length
- `ddp_find_unused_parameters`: None
- `ddp_bucket_cap_mb`: None
- `ddp_broadcast_buffers`: False
- `ddp_static_graph`: None
- `ddp_backend`: None
- `ddp_timeout`: 1800
- `fsdp`: None
- `fsdp_config`: None
- `deepspeed`: None
- `debug`: []
- `skip_memory_metrics`: True
- `do_predict`: False
- `resume_from_checkpoint`: None
- `local_rank`: -1
- `prompts`: None
- `batch_sampler`: batch_sampler
- `multi_dataset_batch_sampler`: proportional
- `router_mapping`: {}
- `learning_rate_mapping`: {}
- `warmup_ratio`: None

</details>

### Training Logs
| Epoch  | Step | Training Loss |
|:------:|:----:|:-------------:|
| 0.0681 | 25   | 2.0899        |
| 0.1362 | 50   | 1.6564        |
| 0.2044 | 75   | 1.3624        |
| 0.2725 | 100  | 1.3857        |
| 0.3406 | 125  | 1.1973        |
| 0.4087 | 150  | 1.3223        |
| 0.4768 | 175  | 1.3009        |
| 0.5450 | 200  | 1.3318        |
| 0.6131 | 225  | 1.2210        |
| 0.6812 | 250  | 1.0777        |
| 0.7493 | 275  | 1.3056        |
| 0.8174 | 300  | 1.3300        |
| 0.8856 | 325  | 1.1507        |
| 0.9537 | 350  | 1.2484        |


### Training Time
- **Training**: 20.8 minutes

### Framework Versions
- Python: 3.13.3
- Sentence Transformers: 6.3.0
- Transformers: 5.23.0
- PyTorch: 2.15.0+cpu
- Accelerate: 1.15.0
- Datasets: 5.2.0
- Tokenizers: 0.23.3

## Additional Resources

- [Training and Finetuning Embedding Models with Sentence Transformers](https://huggingface.co/blog/train-sentence-transformers): the end-to-end guide for training or finetuning Sentence Transformer models.
- [Introduction to Matryoshka Embedding Models](https://huggingface.co/blog/matryoshka): variable-size embeddings that can be truncated with minimal quality loss.
- [Binary and Scalar Embedding Quantization for Significantly Faster & Cheaper Retrieval](https://huggingface.co/blog/embedding-quantization): post-training compression of embedding vectors.
- [Multimodal Embedding & Reranker Models with Sentence Transformers](https://huggingface.co/blog/multimodal-sentence-transformers): use text, image, audio, and video models through the same API.
- [Training and Finetuning Multimodal Embedding & Reranker Models with Sentence Transformers](https://huggingface.co/blog/train-multimodal-sentence-transformers): train multimodal embedding models, with a Visual Document Retrieval walkthrough.

## Citation

### BibTeX

#### Sentence Transformers
```bibtex
@inproceedings{reimers-2019-sentence-bert,
    title = "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks",
    author = "Reimers, Nils and Gurevych, Iryna",
    booktitle = "Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing",
    month = "11",
    year = "2019",
    publisher = "Association for Computational Linguistics",
    url = "https://arxiv.org/abs/1908.10084",
}
```

#### MultipleNegativesRankingLoss
```bibtex
@misc{oord2019representationlearningcontrastivepredictive,
      title={Representation Learning with Contrastive Predictive Coding},
      author={Aaron van den Oord and Yazhe Li and Oriol Vinyals},
      year={2019},
      eprint={1807.03748},
      archivePrefix={arXiv},
      primaryClass={cs.LG},
      url={https://arxiv.org/abs/1807.03748},
}
```

<!--
## Glossary

*Clearly define terms in order to be accessible across audiences.*
-->

<!--
## Model Card Authors

*Lists the people who create the model card, providing recognition and accountability for the detailed work that goes into its construction.*
-->

<!--
## Model Card Contact

*Provides a way for people who have updates to the Model Card, suggestions, or questions, to contact the Model Card authors.*
-->