---
title: Music Genre Classification with Deep Learning
tech: [Python, PyTorch, torchaudio, Hugging Face Transformers, Audio Spectrogram Transformer, Wav2Vec2, MERT, CRNN, FastAPI, librosa, scikit-learn, Weights & Biases]
link: https://YOUR_PROJECT_DEMO_URL
github: https://github.com/VishalLa/dl-genAI-project
report: REPORT_DOWNLOAD_URL
year: 2026
---

## Overview

This project experiments with deep-learning systems for classifying music tracks into 10 genres: blues, classical, country, disco, hip-hop, jazz, metal, pop, reggae, and rock. It includes audio preprocessing and augmentation, custom and pretrained model families, song-level evaluation, an AST/Wav2Vec2 ensemble, and a FastAPI endpoint for audio prediction.

## Problem it solves

Music genre labeling is subjective and time-consuming to do by hand. A genre classifier can provide a consistent first-pass label from an audio track. This project explores how different audio representations and neural architectures perform on the same multi-class task, and combines complementary transformer models so inference can use the evidence from multiple chunks and model checkpoints.

## Key features

- **10-genre audio classification:** Predicts one genre from an audio recording and can return class probabilities and confidence information.
- **Four model approaches:** Compares a custom convolutional recurrent neural network (CRNN), Audio Spectrogram Transformer (AST), Wav2Vec2, and MERT-based classifiers.
- **Stem-aware dataset pipeline:** Works with bass, drums, vocals, and other stems, in either flattened per-stem examples or grouped four-stem examples.
- **Audio preprocessing:** Converts audio to mono, resamples to each model's expected rate, applies a high-pass filter, segments tracks into fixed-length chunks, pads short final chunks, and normalizes signal level.
- **Environmental-noise augmentation:** Uses ESC-50 environmental recordings to add noise at sampled signal-to-noise ratios, helping train models on less pristine audio.
- **Log-Mel spectrogram features:** Produces model-ready time-frequency inputs for AST and CRNN experiments. AST inputs use 128 Mel bins and 1024 time frames for the configured 10.24-second chunks.
- **Song-level validation:** Keeps chunks from the same song together when splitting stem data, reducing leakage between train and validation sets; supports stratified cross-validation for model experiments.
- **Transformer fine-tuning:** Reuses pretrained audio models and trains a genre-specific classification head, with staged freezing/unfreezing and layer-aware optimization in training utilities.
- **AST and Wav2Vec2 ensemble inference:** Averages checkpoint probabilities within each model family, blends AST and Wav2Vec2 predictions, then aggregates chunk predictions to a track-level result.
- **Prediction API:** FastAPI accepts an uploaded audio file at `/predict` and returns the prediction pipeline's structured result.
- **Experiments and reporting:** Training code logs losses, accuracy, timing, and model checkpoints; Weights & Biases integration is used in training utilities, and the project report summarizes the methodology and results.

## Data and preprocessing

The project works with a 10-genre music collection containing roughly 100 songs per genre. The stem data represents each song using four separated WAV tracks: bass, drums, vocals, and other. The repository also uses ESC-50 environmental audio clips as a source of background-noise augmentation.

Preprocessing is tailored to each model family rather than forcing every architecture to consume the same tensor:

1. Load audio and convert multichannel samples to mono.
2. Resample to the model's expected rate (16 kHz for AST/Wav2Vec2 paths and 24 kHz for the MERT path in its training configuration; the CRNN path prepares spectrogram images at its own configured rate).
3. Apply a Butterworth high-pass filter to reduce very low-frequency noise.
4. Divide longer recordings into fixed-duration chunks. The AST stem path uses 10.24-second chunks; other pipelines configure their own chunk sizes.
5. Pad the last chunk as needed, normalize its RMS level, and optionally mix in an ESC-50 noise event at a sampled SNR.
6. Extract either raw waveform features for waveform encoders or log-Mel spectrograms for spectrogram-based models.

For the stem-aware AST path, `pre_compute_stem_dataset.py` can save reusable spectrogram tensors to disk. `stem_dataset.py` can also construct stem-level or grouped stem examples and apply spectrogram masking during training. Precomputation trades storage for faster repeated training and makes clean/augmented and flattened/grouped variants available for comparison.

## Model architectures and modules

| Model/module | Architecture and role |
| --- | --- |
| `CRNN_model/crnn.py` | Custom spectrogram classifier: convolutional layers learn local time-frequency patterns, a bidirectional LSTM models sequence context, and multi-head attention weights informative parts before the genre classification head. `attention.py`, `dataset.py`, and `modelpipeline.py` provide attention, image loading, and training/evaluation support. |
| `ast/ast_model.py` | Fine-tunes the pretrained `MIT/ast-finetuned-audioset-10-10-0.4593` Audio Spectrogram Transformer on log-Mel spectrograms, replacing its output head for the project's 10 genres. `ast_dataset.py` loads precomputed tensors; `pre_compute_spec.py` creates spectrogram inputs; `utils.py` and `cross_validation_pipeline.py` implement training, evaluation, and fold experiments. |
| `steams/ast_models/` | The current stem implementation is in `stem_dataset.py` and `pre_compute_stem_dataset.py`: it handles song discovery, resampling, filtering, chunking, ESC-50 noise mixing, cached AST tensors, and grouped/flattened input modes. The separate `grouped.py` and `flattented.py` files are empty placeholders in this repository snapshot. |
| `wav2vec2/wav2vec2_model.py` | Fine-tunes pretrained `facebook/wav2vec2-base` on audio waveforms. A genre classifier operates on pooled contextual representations; attention-mask-weighted pooling avoids counting padded waveform positions as real audio. Dataset and cross-validation utilities handle chunk loading and evaluation. |
| `MERT/mert_model.py` | Uses a pretrained MERT audio representation model with a trainable genre head. Its implementation can aggregate selected hidden layers and pool chunk representations; `mert_dataset.py`, `modelpipeline.py`, and `predict_pipeline.py` handle data preparation, training, and inference experiments. |
| `ensemble/model_arch/` | Provides model constructors used to load AST and Wav2Vec2 checkpoints for the combined inference pipeline. |
| `ensemble/prediction_pipeline.py` | Loads checkpoint ensembles, preprocesses an audio file once into fixed chunks, obtains per-chunk predictions from AST and Wav2Vec2, calibrates probabilities with temperature, blends model-family outputs, and aggregates them into a song-level prediction. |
| `ensemble/handler.py` and `ensemble/main.py` | The handler adapts uploaded bytes or a base64 payload to the prediction pipeline. The FastAPI application loads the ensemble at startup and exposes the prediction endpoint. |
| `helper/` and `main.py` | Shared dataset/configuration helpers and a local batch-prediction entry point for applying the ensemble to a test CSV and writing predictions to a CSV file. |

## Training and evaluation strategy

The project uses supervised multi-class classification with cross-entropy-style objectives and evaluates both chunk predictions and song-level predictions. Where a track becomes multiple chunks, song IDs are used to group those chunks for data partitioning and to combine their predictions later. Stratified folds help compare models while maintaining genre representation across validation splits.

Transformer experiments start from audio models pretrained on larger datasets and adapt their classification layers to the target genres. Training utilities support staged fine-tuning: train a new head first, unfreeze selected backbone layers later, then optionally fine-tune the full model with smaller learning rates. The code also includes regularization and optimization techniques such as dropout, weight decay, learning-rate scheduling, early stopping/checkpoint selection, class-aware sampling, MixUp, gradient clipping, and mixed precision where configured.

The custom CRNN provides a from-scratch comparison point. It combines convolutional pattern extraction with recurrent temporal modeling and self-attention, while the transformer models use pretrained representations to capture longer-range structure. ESC-50 noise, waveform augmentation, and SpecAugment-style time/frequency masking are used in selected pipelines to study robustness.

The included project report records a best validation accuracy of 93.00% and macro F1-score of 0.839. It describes transformer-based architectures as outperforming the custom CRNN in the reported experiments. These are report results for the evaluated setup, not a guarantee for arbitrary audio or data splits.

## Ensemble and inference flow

1. `ensemble/main.py` constructs AST and Wav2Vec2 model factories and loads the checkpoint paths listed in `modelpaths.json`.
2. `PredictionPipeline` loads an audio track, converts it to mono, resamples it to 16 kHz, applies the high-pass filter, divides it into 10.24-second chunks, and normalizes each chunk.
3. AST receives feature-extractor spectrogram tensors; Wav2Vec2 receives waveform tensors with padding masks.
4. Each checkpoint produces probabilities. Probabilities are averaged over checkpoints belonging to the same model family.
5. AST and Wav2Vec2 probabilities are temperature-adjusted and blended. If no explicit ratio is provided, the code derives family weights from the number of loaded checkpoints.
6. Chunk probabilities are averaged for the final soft-vote genre and confidence. A hard vote over chunk predictions is returned as a diagnostic, along with the ranked class probabilities and ensemble weights.

The FastAPI layer reads the uploaded file bytes, forwards inference options such as mode, temperature, and verbose output to `EndpointHandler`, and returns the structured prediction. The model ensemble is loaded once at service startup so requests can reuse it.

## Challenges and what I learned

- **Choosing the right audio representation:** Raw waveform encoders and spectrogram transformers learn from different input formats, so preprocessing must match model expectations and sample rates.
- **Avoiding train/validation leakage:** Splitting chunks independently can put parts of one song on both sides of evaluation. Grouping by song gives a more realistic estimate of generalization to unseen tracks.
- **Handling track length variation:** Fixed-size model inputs require chunking and padding, while song-level predictions need a deliberate method to combine chunk-level evidence.
- **Improving noisy-audio robustness:** ESC-50 augmentation requires level-aware mixing; controlling signal-to-noise ratio makes the added noise interpretable and prevents it from overwhelming the music.
- **Balancing precomputation and flexibility:** Cached spectrograms speed up repeated AST training, while on-the-fly waveform processing preserves the ability to vary augmentation.
- **Comparing models fairly:** A custom CRNN and pretrained audio transformers have different capacity and training costs. Consistent song-level splits and comparable metrics are important when interpreting results.
- **Combining model predictions:** The ensemble averages probabilities rather than simply trusting one checkpoint or one chunk, and exposes hard-vote diagnostics and per-class probabilities for inspection.
- **Serving large models:** Loading checkpoints once at API startup avoids repeated model initialization per upload and makes the prediction endpoint easier to integrate with a client.

## Project links

- **Source repository:** [dl-genAI-project](https://github.com/VishalLa/dl-genAI-project)
- **Download project report:** [Download the full report](REPORT_DOWNLOAD_URL)

Replace `REPORT_DOWNLOAD_URL` in both the frontmatter and report link with the public URL where you host the PDF.

