#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Entrenamiento reproducible de PyTorch BiLSTM (Inicial vs. Optimizado con Early Stopping).

Compara dos configuraciones reales sobre el corpus limpio 3A+3B (sin tocar test.csv):
  1. Configuracion Inicial (models/bilstm_initial.pt):
     embed_dim=64, hidden_dim=64, max_seq_len=100, vocab_size=12000, epochs=3,
     batch_size=128, lr=0.003, dropout=0.3, sin early stopping ni class_weight.
  2. Configuracion Optimizada (models/bilstm_classifier.pt):
     embed_dim=128, hidden_dim=128, max_seq_len=180, vocab_size=20000, batch_size=128,
     lr=1e-3, weight_decay=1e-4, dropout=0.35, CrossEntropyLoss(weight=class_weights)
     calculado unicamente en train.csv, AdamW, ReduceLROnPlateau(factor=0.5, patience=1),
     clip_grad_norm_(1.0) y Early Stopping (patience=2) sobre val_loss hasta max_epochs=6.

Exporta el log completo en reports/bilstm_training_log.json.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import random
import re
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import sklearn
import torch
import torch.nn as nn
from scipy.optimize import minimize_scalar
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.utils.class_weight import compute_class_weight
from torch.utils.data import DataLoader, TensorDataset

TOKEN_PATTERN = re.compile(r"\b\w+\b")
TORCH_CPU_THREADS = 8


@dataclass(frozen=True)
class BiLSTMExperimentConfig:
    """Configuracion estructurada de hiperparametros para entrenamiento BiLSTM."""

    name: str
    embed_dim: int
    hidden_dim: int
    max_seq_len: int
    vocab_size: int
    max_epochs: int
    batch_size: int
    learning_rate: float
    weight_decay: float
    dropout: float
    use_class_weights: bool
    use_early_stopping: bool
    early_stopping_patience: int
    use_lr_scheduler: bool
    scheduler_factor: float
    scheduler_patience: int
    clip_grad_norm: Optional[float]
    pooling_mode: str = "max"
    fc_hidden_dim: int = 32
    label_smoothing: float = 0.0
    use_temperature_scaling: bool = False


class BiLSTMTextClassifier(nn.Module):
    """Red Neuronal Recurrente Bidireccional (BiLSTM) para clasificacion binaria."""

    def __init__(
        self,
        vocab_size: int,
        embed_dim: int = 64,
        hidden_dim: int = 64,
        num_classes: int = 2,
        dropout: float = 0.3,
        pooling_mode: str = "max",
        fc_hidden_dim: int = 32,
    ) -> None:
        super().__init__()
        if vocab_size < 2:
            raise ValueError(f"vocab_size debe ser >= 2; recibido {vocab_size}")
        if pooling_mode not in ("max", "max_mean"):
            raise ValueError(f"pooling_mode no soportado: {pooling_mode}")
        self.pooling_mode = pooling_mode
        self.fc_hidden_dim = int(fc_hidden_dim)
        self.temperature: float = 1.0

        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.drop = nn.Dropout(dropout)
        self.lstm = nn.LSTM(
            input_size=embed_dim,
            hidden_size=hidden_dim,
            batch_first=True,
            bidirectional=True,
        )
        pooled_dim = hidden_dim * 4 if pooling_mode == "max_mean" else hidden_dim * 2
        self.fc1 = nn.Linear(pooled_dim, self.fc_hidden_dim)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(self.fc_hidden_dim, num_classes)

    def forward(self, token_ids: torch.Tensor) -> torch.Tensor:
        """Ejecuta embedding, BiLSTM, pooling temporal enmascarado y cabeza densa."""
        embedded = self.drop(self.embedding(token_ids))
        lstm_out, _ = self.lstm(embedded)
        non_pad_mask = (token_ids != 0).unsqueeze(-1)
        has_tokens = non_pad_mask.any(dim=1, keepdim=True)
        mask_fill = torch.tensor(-1e9, device=lstm_out.device, dtype=lstm_out.dtype)
        masked_out = torch.where(non_pad_mask | (~has_tokens), lstm_out, mask_fill)
        max_pooled = torch.max(masked_out, dim=1)[0]
        if self.pooling_mode == "max_mean":
            mask_float = non_pad_mask.to(dtype=lstm_out.dtype)
            lengths = mask_float.sum(dim=1).clamp(min=1.0)
            mean_pooled = (lstm_out * mask_float).sum(dim=1) / lengths
            pooled = torch.cat([max_pooled, mean_pooled], dim=1)
        else:
            pooled = max_pooled
        hidden = self.relu(self.fc1(self.drop(pooled)))
        return self.fc2(self.drop(hidden))


def get_default_paths() -> Dict[str, Path]:
    """Calcula rutas base relativas al directorio raiz del proyecto IA."""
    project_root = Path(__file__).resolve().parent.parent
    return {
        "project_root": project_root,
        "train_csv": project_root / "data" / "train.csv",
        "val_csv": project_root / "data" / "val.csv",
        "initial_model": project_root / "models" / "bilstm_initial.pt",
        "optimized_model": project_root / "models" / "bilstm_classifier.pt",
        "training_log": project_root / "reports" / "bilstm_training_log.json",
    }


def parse_arguments() -> argparse.Namespace:
    """Configura argumentos CLI para el entrenamiento BiLSTM."""
    defaults = get_default_paths()
    parser = argparse.ArgumentParser(
        description="Entrenamiento PyTorch BiLSTM (Inicial vs. Optimizado con Early Stopping)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--train-path", type=str, default=str(defaults["train_csv"]))
    parser.add_argument("--val-path", type=str, default=str(defaults["val_csv"]))
    parser.add_argument("--initial-model-path", type=str, default=str(defaults["initial_model"]))
    parser.add_argument("--optimized-model-path", type=str, default=str(defaults["optimized_model"]))
    parser.add_argument("--training-log-path", type=str, default=str(defaults["training_log"]))
    parser.add_argument("--random-state", type=int, default=42)
    return parser.parse_args()


def set_deterministic_seed(seed: int) -> None:
    """Fija semillas deterministas para Python, NumPy y PyTorch CPU."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def load_dataset_split(file_path: Path, split_name: str) -> Tuple[List[str], np.ndarray]:
    """Carga un split CSV validando columnas textuales y etiquetas binarias."""
    if not file_path.exists():
        raise FileNotFoundError(f"No se encontro el split de {split_name}: {file_path}")

    frame = pd.read_csv(file_path)
    if frame.empty:
        raise ValueError(f"El split de {split_name} esta vacio: {file_path}")

    text_col = next((col for col in ("email_text", "text", "body", "content") if col in frame.columns), None)
    if text_col is None:
        raise KeyError(f"No se encontro columna textual en {file_path}")

    label_col = next((col for col in ("label", "Category", "target", "class") if col in frame.columns), None)
    if label_col is None:
        raise KeyError(f"No se encontro columna de etiquetas en {file_path}")

    cleaned = frame.dropna(subset=[label_col]).copy()
    texts = cleaned[text_col].fillna("").astype(str).tolist()
    labels = cleaned[label_col].astype(int).to_numpy()
    print(f"[DATA] {split_name:<6} | Total: {len(labels):,} | Positivos: {int(np.sum(labels == 1)):,}")
    return texts, labels


def tokenize_text(raw_text: str, max_tokens: int) -> List[str]:
    """Tokeniza un texto en minusculas y lo trunca a max_tokens."""
    return TOKEN_PATTERN.findall(str(raw_text).lower())[:max_tokens]


def build_vocabulary(
    train_texts: Sequence[str],
    max_vocab_size: int,
    max_tokens_per_doc: int,
) -> Dict[str, int]:
    """Construye el vocabulario exclusivamente a partir de textos de entrenamiento."""
    if not train_texts:
        raise ValueError("train_texts no puede estar vacio para construir el vocabulario.")
    if max_vocab_size < 3:
        raise ValueError(f"max_vocab_size debe ser >= 3; recibido {max_vocab_size}")

    token_counter: Counter[str] = Counter()
    for email_text in train_texts:
        token_counter.update(tokenize_text(email_text, max_tokens_per_doc))

    most_common = token_counter.most_common(max_vocab_size - 2)
    vocab: Dict[str, int] = {"<pad>": 0, "<unk>": 1}
    for offset, (word, _) in enumerate(most_common):
        vocab[word] = offset + 2
    return vocab


def encode_texts(
    texts: Sequence[str],
    vocab: Dict[str, int],
    max_seq_len: int,
) -> torch.Tensor:
    """Convierte una secuencia de textos en tensor Long padded/truncado."""
    if max_seq_len <= 0:
        raise ValueError(f"max_seq_len debe ser positivo; recibido {max_seq_len}")

    encoded_rows: List[List[int]] = []
    unk_idx = vocab.get("<unk>", 1)
    pad_idx = vocab.get("<pad>", 0)

    for email_text in texts:
        tokens = tokenize_text(email_text, max_seq_len)
        token_ids = [vocab.get(tok, unk_idx) for tok in tokens]
        pad_len = max_seq_len - len(token_ids)
        if pad_len > 0:
            token_ids.extend([pad_idx] * pad_len)
        encoded_rows.append(token_ids)

    return torch.tensor(encoded_rows, dtype=torch.long)


def build_dataloader(
    texts: Sequence[str],
    labels: np.ndarray,
    vocab: Dict[str, int],
    max_seq_len: int,
    batch_size: int,
    shuffle: bool,
    seed: int,
) -> DataLoader:
    """Crea un DataLoader determinista para entrenamiento o validacion."""
    features_tensor = encode_texts(texts, vocab, max_seq_len=max_seq_len)
    labels_tensor = torch.tensor(labels, dtype=torch.long)
    dataset = TensorDataset(features_tensor, labels_tensor)
    generator = torch.Generator().manual_seed(seed) if shuffle else None
    return DataLoader(dataset, batch_size=batch_size, shuffle=shuffle, generator=generator)


def compute_balanced_class_weights(train_labels: np.ndarray) -> torch.Tensor:
    """Calcula pesos balanceados unicamente sobre las etiquetas de train.csv."""
    if len(train_labels) == 0:
        raise ValueError("train_labels esta vacio; no se pueden calcular class_weights.")
    classes = np.array([0, 1], dtype=int)
    weights = compute_class_weight(class_weight="balanced", classes=classes, y=train_labels)
    return torch.tensor(weights, dtype=torch.float32)


def train_single_epoch(
    model: BiLSTMTextClassifier,
    train_loader: DataLoader,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer,
    clip_grad_norm: Optional[float],
) -> float:
    """Ejecuta una epoca completa de entrenamiento y retorna el train_loss promedio."""
    model.train()
    total_loss = 0.0
    total_samples = 0

    for batch_inputs, batch_labels in train_loader:
        optimizer.zero_grad()
        logits = model(batch_inputs)
        loss = criterion(logits, batch_labels)
        loss.backward()
        if clip_grad_norm is not None:
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=clip_grad_norm)
        optimizer.step()

        batch_count = int(batch_labels.size(0))
        total_loss += float(loss.item()) * batch_count
        total_samples += batch_count

    return total_loss / total_samples if total_samples > 0 else 0.0


def calibrate_temperature_on_loader(
    model: BiLSTMTextClassifier,
    val_loader: DataLoader,
) -> float:
    """Ajusta el escalar de Temperature Scaling (T > 0) minimizando NLL sobre val.csv."""
    model.eval()
    logit_chunks: List[torch.Tensor] = []
    target_chunks: List[torch.Tensor] = []

    with torch.no_grad():
        for batch_inputs, batch_labels in val_loader:
            logit_chunks.append(model(batch_inputs).cpu())
            target_chunks.append(batch_labels.cpu())

    val_logits = torch.cat(logit_chunks, dim=0)
    val_targets = torch.cat(target_chunks, dim=0)

    def _nll_for_temp(temp: float) -> float:
        return float(nn.functional.cross_entropy(val_logits / float(temp), val_targets).item())

    opt_result = minimize_scalar(_nll_for_temp, bounds=(0.25, 5.0), method="bounded")
    best_temp = float(opt_result.x) if opt_result.success else 1.0
    model.temperature = round(best_temp, 6)
    return float(model.temperature)


def evaluate_on_loader(
    model: BiLSTMTextClassifier,
    val_loader: DataLoader,
    criterion: nn.Module,
    temperature: Optional[float] = None,
) -> Dict[str, Any]:
    """Evalua el modelo sobre un DataLoader de validacion y calcula metricas."""
    model.eval()
    active_temp = float(temperature if temperature is not None else getattr(model, "temperature", 1.0))
    total_loss = 0.0
    total_samples = 0
    all_probs: List[np.ndarray] = []
    all_targets: List[np.ndarray] = []

    with torch.no_grad():
        for batch_inputs, batch_labels in val_loader:
            logits = model(batch_inputs)
            loss = criterion(logits, batch_labels)
            probs = torch.softmax(logits / active_temp, dim=1)[:, 1]

            batch_count = int(batch_labels.size(0))
            total_loss += float(loss.item()) * batch_count
            total_samples += batch_count
            all_probs.append(probs.cpu().numpy())
            all_targets.append(batch_labels.cpu().numpy())

    y_true = np.concatenate(all_targets)
    y_prob = np.concatenate(all_probs)
    y_pred = (y_prob >= 0.5).astype(int)

    cm_array = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn_count, fp_count, fn_count, tp_count = (int(cell) for cell in cm_array.ravel())
    fpr_val = fp_count / (fp_count + tn_count) if (fp_count + tn_count) > 0 else 0.0

    return {
        "val_loss": round(total_loss / total_samples if total_samples > 0 else 0.0, 6),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 6),
        "precision_phishing": round(float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)), 6),
        "recall_phishing": round(float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)), 6),
        "f1_macro": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "f1_weighted": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 6),
        "fpr": round(float(fpr_val), 6),
        "confusion_matrix": {"tn": tn_count, "fp": fp_count, "fn": fn_count, "tp": tp_count},
    }


def predict_bilstm_probabilities(
    model: BiLSTMTextClassifier,
    texts: Sequence[str],
    vocab: Dict[str, int],
    max_seq_len: int,
    batch_size: int = 256,
    temperature: Optional[float] = None,
) -> np.ndarray:
    """Calcula probabilidades P(phishing) calibradas para una lista de textos usando BiLSTM."""
    if not texts:
        return np.empty(0, dtype=np.float64)

    active_temp = float(temperature if temperature is not None else getattr(model, "temperature", 1.0))
    if active_temp <= 0.0:
        raise ValueError(f"temperature debe ser positiva; recibido {active_temp}")

    model.eval()
    encoded = encode_texts(texts, vocab=vocab, max_seq_len=max_seq_len)
    loader = DataLoader(TensorDataset(encoded), batch_size=batch_size, shuffle=False)
    prob_chunks: List[np.ndarray] = []

    with torch.no_grad():
        for (batch_inputs,) in loader:
            logits = model(batch_inputs)
            probs = torch.softmax(logits / active_temp, dim=1)[:, 1]
            prob_chunks.append(probs.cpu().numpy())

    return np.concatenate(prob_chunks).astype(np.float64)


def load_bilstm_checkpoint(
    checkpoint_path: Path,
) -> Tuple[BiLSTMTextClassifier, Dict[str, int], int, Dict[str, Any]]:
    """Carga un checkpoint serializado de BiLSTM en modo inferencia CPU."""
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint BiLSTM no encontrado: {checkpoint_path}")

    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    vocab = checkpoint["vocab"]
    max_seq_len = int(checkpoint["max_seq_len"])
    model = BiLSTMTextClassifier(
        vocab_size=len(vocab),
        embed_dim=int(checkpoint["embed_dim"]),
        hidden_dim=int(checkpoint["hidden_dim"]),
        num_classes=2,
        dropout=float(checkpoint.get("dropout", 0.35)),
        pooling_mode=str(checkpoint.get("pooling_mode", "max")),
        fc_hidden_dim=int(checkpoint.get("fc_hidden_dim", 32)),
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model.temperature = float(checkpoint.get("temperature", 1.0))
    model.eval()
    return model, vocab, max_seq_len, checkpoint


def save_bilstm_checkpoint(
    model: BiLSTMTextClassifier,
    vocab: Dict[str, int],
    config: BiLSTMExperimentConfig,
    training_time_seconds: float,
    best_epoch: int,
    best_val_loss: float,
    class_weights_list: Optional[List[float]],
    output_path: Path,
) -> float:
    """Serializa el checkpoint completo de BiLSTM y retorna su tamano en MB."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "vocab": vocab,
            "max_seq_len": config.max_seq_len,
            "vocab_size": len(vocab),
            "embed_dim": config.embed_dim,
            "hidden_dim": config.hidden_dim,
            "dropout": config.dropout,
            "pooling_mode": config.pooling_mode,
            "fc_hidden_dim": config.fc_hidden_dim,
            "label_smoothing": config.label_smoothing,
            "temperature": float(getattr(model, "temperature", 1.0)),
            "config_name": config.name,
            "best_epoch": best_epoch,
            "best_val_loss": best_val_loss,
            "class_weights": class_weights_list,
            "training_time_seconds": round(training_time_seconds, 4),
        },
        output_path,
    )
    return round(output_path.stat().st_size / (1024 * 1024), 4)


def _run_training_epochs(
    model: BiLSTMTextClassifier,
    train_loader: DataLoader,
    val_loader: DataLoader,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer,
    scheduler: Optional[torch.optim.lr_scheduler.ReduceLROnPlateau],
    config: BiLSTMExperimentConfig,
) -> Tuple[List[Dict[str, Any]], int, float, Optional[Dict[str, torch.Tensor]], bool]:
    """Ejecuta el bucle por epocas con early stopping y retorna historial y mejor estado."""
    epoch_history: List[Dict[str, Any]] = []
    best_val_loss = float("inf")
    best_epoch = config.max_epochs
    best_state_dict: Optional[Dict[str, torch.Tensor]] = None
    epochs_no_improve = 0
    stopped_early = False

    for epoch in range(1, config.max_epochs + 1):
        epoch_start = time.perf_counter()
        current_lr = float(optimizer.param_groups[0]["lr"])
        train_loss = train_single_epoch(model, train_loader, criterion, optimizer, config.clip_grad_norm)
        val_eval = evaluate_on_loader(model, val_loader, criterion)
        epoch_elapsed = time.perf_counter() - epoch_start

        if scheduler is not None:
            scheduler.step(val_eval["val_loss"])

        is_best = val_eval["val_loss"] < best_val_loss
        if is_best:
            best_val_loss = val_eval["val_loss"]
            best_epoch = epoch
            epochs_no_improve = 0
            best_state_dict = copy.deepcopy(model.state_dict())
        else:
            epochs_no_improve += 1

        epoch_history.append({
            "epoch": epoch,
            "lr": round(current_lr, 8),
            "train_loss": round(train_loss, 6),
            "val_loss": val_eval["val_loss"],
            "val_acc": val_eval["accuracy"],
            "val_f1_macro": val_eval["f1_macro"],
            "val_roc_auc": val_eval["roc_auc"],
            "val_precision_phishing": val_eval["precision_phishing"],
            "val_recall_phishing": val_eval["recall_phishing"],
            "epoch_time_sec": round(epoch_elapsed, 4),
            "is_best_val_loss": is_best,
        })
        print(
            f"  Epoca {epoch}/{config.max_epochs} | lr={current_lr:.6f} | "
            f"train_loss={train_loss:.4f} | val_loss={val_eval['val_loss']:.4f} | "
            f"val_acc={val_eval['accuracy']:.4f} | val_f1={val_eval['f1_macro']:.4f} | "
            f"val_auc={val_eval['roc_auc']:.4f} | {epoch_elapsed:.2f}s"
        )

        if config.use_early_stopping and epochs_no_improve >= config.early_stopping_patience:
            stopped_early = True
            print(f"  [EARLY STOPPING] Detenido en epoca {epoch} (mejor epoca={best_epoch}, val_loss={best_val_loss:.6f})")
            break

    return epoch_history, best_epoch, best_val_loss, best_state_dict, stopped_early


def run_bilstm_experiment(
    config: BiLSTMExperimentConfig,
    train_texts: Sequence[str],
    train_labels: np.ndarray,
    val_texts: Sequence[str],
    val_labels: np.ndarray,
    output_model_path: Path,
    seed: int,
) -> Dict[str, Any]:
    """Ejecuta un experimento completo BiLSTM y registra historial epoca por epoca."""
    set_deterministic_seed(seed)
    print(f"\n[BiLSTM - {config.name}] Construyendo vocabulario (max={config.vocab_size:,}, len={config.max_seq_len})...")
    vocab = build_vocabulary(train_texts, max_vocab_size=config.vocab_size, max_tokens_per_doc=config.max_seq_len)

    train_loader = build_dataloader(
        train_texts, train_labels, vocab, config.max_seq_len, config.batch_size, shuffle=True, seed=seed
    )
    val_loader = build_dataloader(
        val_texts, val_labels, vocab, config.max_seq_len, batch_size=256, shuffle=False, seed=seed
    )

    class_weights_tensor: Optional[torch.Tensor] = (
        compute_balanced_class_weights(train_labels) if config.use_class_weights else None
    )
    class_weights_list: Optional[List[float]] = (
        [round(float(w), 6) for w in class_weights_tensor.tolist()]
        if class_weights_tensor is not None
        else None
    )

    model = BiLSTMTextClassifier(
        vocab_size=len(vocab),
        embed_dim=config.embed_dim,
        hidden_dim=config.hidden_dim,
        num_classes=2,
        dropout=config.dropout,
        pooling_mode=config.pooling_mode,
        fc_hidden_dim=config.fc_hidden_dim,
    )
    criterion = nn.CrossEntropyLoss(weight=class_weights_tensor, label_smoothing=config.label_smoothing)
    optimizer = torch.optim.AdamW(model.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay)
    scheduler = (
        torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode="min", factor=config.scheduler_factor, patience=config.scheduler_patience
        )
        if config.use_lr_scheduler
        else None
    )

    train_start = time.perf_counter()
    epoch_history, best_epoch, best_val_loss, best_state_dict, stopped_early = _run_training_epochs(
        model, train_loader, val_loader, criterion, optimizer, scheduler, config
    )
    total_training_time = time.perf_counter() - train_start

    if config.use_early_stopping and best_state_dict is not None:
        model.load_state_dict(best_state_dict)
    else:
        best_epoch = len(epoch_history)
        best_val_loss = epoch_history[-1]["val_loss"]

    calibrated_temp = 1.0
    if config.use_temperature_scaling:
        calibrated_temp = calibrate_temperature_on_loader(model, val_loader)
        print(f"  [TEMP SCALING] Temperatura optima en val.csv: T={calibrated_temp:.6f}")
    model.temperature = float(calibrated_temp)

    final_val_eval = evaluate_on_loader(model, val_loader, criterion, temperature=calibrated_temp)
    model_size_mb = save_bilstm_checkpoint(
        model=model,
        vocab=vocab,
        config=config,
        training_time_seconds=total_training_time,
        best_epoch=best_epoch,
        best_val_loss=best_val_loss,
        class_weights_list=class_weights_list,
        output_path=output_model_path,
    )
    print(f"  [SAVED] {output_model_path} ({model_size_mb:.4f} MB) | Tiempo total={total_training_time:.2f}s")

    return {
        "config": asdict(config),
        "actual_vocab_size": len(vocab),
        "class_weights": class_weights_list,
        "temperature": calibrated_temp,
        "training_time_seconds": round(total_training_time, 4),
        "epochs_run": len(epoch_history),
        "best_epoch": best_epoch,
        "best_val_loss": round(best_val_loss, 6),
        "stopped_early": stopped_early,
        "model_size_mb": model_size_mb,
        "model_path": str(output_model_path),
        "epoch_history": epoch_history,
        "final_val_metrics": final_val_eval,
    }


def build_initial_config() -> BiLSTMExperimentConfig:
    """Retorna la configuracion Inicial de BiLSTM."""
    return BiLSTMExperimentConfig(
        name="initial",
        embed_dim=64,
        hidden_dim=64,
        max_seq_len=100,
        vocab_size=12000,
        max_epochs=3,
        batch_size=128,
        learning_rate=0.003,
        weight_decay=1e-4,
        dropout=0.3,
        use_class_weights=False,
        use_early_stopping=False,
        early_stopping_patience=0,
        use_lr_scheduler=False,
        scheduler_factor=1.0,
        scheduler_patience=0,
        clip_grad_norm=None,
    )


def build_optimized_config() -> BiLSTMExperimentConfig:
    """Retorna la configuracion Optimizada v2 de BiLSTM con Max+Mean Pooling y Temperature Scaling."""
    return BiLSTMExperimentConfig(
        name="optimized_v2",
        embed_dim=96,
        hidden_dim=96,
        max_seq_len=256,
        vocab_size=20000,
        max_epochs=5,
        batch_size=128,
        learning_rate=1.5e-3,
        weight_decay=1e-4,
        dropout=0.35,
        use_class_weights=True,
        use_early_stopping=True,
        early_stopping_patience=2,
        use_lr_scheduler=True,
        scheduler_factor=0.5,
        scheduler_patience=1,
        clip_grad_norm=1.0,
        pooling_mode="max_mean",
        fc_hidden_dim=64,
        label_smoothing=0.03,
        use_temperature_scaling=True,
    )


def build_comparison_summary(
    initial_result: Dict[str, Any],
    optimized_result: Dict[str, Any],
) -> Dict[str, Any]:
    """Compara metricas Inicial vs. Optimizado sobre val.csv."""
    init_val = initial_result["final_val_metrics"]
    opt_val = optimized_result["final_val_metrics"]
    return {
        "evaluation_split": "data/val.csv",
        "initial_val_metrics": init_val,
        "optimized_val_metrics": opt_val,
        "deltas_optimized_minus_initial": {
            "val_acc": round(opt_val["accuracy"] - init_val["accuracy"], 6),
            "val_f1_macro": round(opt_val["f1_macro"] - init_val["f1_macro"], 6),
            "val_roc_auc": round(opt_val["roc_auc"] - init_val["roc_auc"], 6),
            "val_recall_phishing": round(opt_val["recall_phishing"] - init_val["recall_phishing"], 6),
            "val_precision_phishing": round(opt_val["precision_phishing"] - init_val["precision_phishing"], 6),
            "val_loss": round(opt_val["val_loss"] - init_val["val_loss"], 6),
        },
        "winner_by_f1_macro": (
            "optimized" if opt_val["f1_macro"] >= init_val["f1_macro"] else "initial"
        ),
    }


def collect_environment_metadata() -> Tuple[Dict[str, Any], Dict[str, str]]:
    """Recopila metadatos de hardware CPU y versiones exactas de librerias."""
    hardware = {
        "device": "cpu",
        "cpu_count": int(os.cpu_count() or 0),
        "torch_num_threads": int(torch.get_num_threads()),
        "cuda_available": bool(torch.cuda.is_available()),
        "platform": platform.platform(),
    }
    versions = {
        "python": sys.version.split()[0],
        "torch": torch.__version__,
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scikit_learn": sklearn.__version__,
    }
    return hardware, versions


def main() -> None:
    """Orquesta entrenamiento Inicial vs. Optimizado v2 de BiLSTM y exporta log JSON."""
    torch.set_num_threads(TORCH_CPU_THREADS)
    args = parse_arguments()
    train_path = Path(args.train_path).resolve()
    val_path = Path(args.val_path).resolve()
    initial_model_path = Path(args.initial_model_path).resolve()
    optimized_model_path = Path(args.optimized_model_path).resolve()
    training_log_path = Path(args.training_log_path).resolve()

    print("\n" + "=" * 80)
    print("ENTRENAMIENTO PYTORCH BILSTM (INICIAL VS. OPTIMIZADO CON EARLY STOPPING)")
    print("=" * 80)

    train_texts, train_labels = load_dataset_split(train_path, "Train")
    val_texts, val_labels = load_dataset_split(val_path, "Val")

    initial_cfg = build_initial_config()
    optimized_cfg = build_optimized_config()

    initial_result = run_bilstm_experiment(
        config=initial_cfg,
        train_texts=train_texts,
        train_labels=train_labels,
        val_texts=val_texts,
        val_labels=val_labels,
        output_model_path=initial_model_path,
        seed=args.random_state,
    )

    optimized_result = run_bilstm_experiment(
        config=optimized_cfg,
        train_texts=train_texts,
        train_labels=train_labels,
        val_texts=val_texts,
        val_labels=val_labels,
        output_model_path=optimized_model_path,
        seed=args.random_state,
    )

    hardware_info, versions_info = collect_environment_metadata()
    comparison = build_comparison_summary(initial_result, optimized_result)

    log_payload: Dict[str, Any] = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "random_state": args.random_state,
            "train_samples": len(train_labels),
            "val_samples": len(val_labels),
        },
        "hardware": hardware_info,
        "versions": versions_info,
        "hyperparameters": {
            "initial": initial_result["config"],
            "optimized": optimized_result["config"],
        },
        "initial_training": initial_result,
        "optimized_training": optimized_result,
        "comparison_val": comparison,
    }

    training_log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(training_log_path, "w", encoding="utf-8") as log_handle:
        json.dump(log_payload, log_handle, indent=2, ensure_ascii=False)
    print(f"\n[JSON] Log de entrenamiento BiLSTM guardado en: {training_log_path}")

    init_v = initial_result["final_val_metrics"]
    opt_v = optimized_result["final_val_metrics"]
    print("\n" + "=" * 84)
    print("COMPARACION INICIAL VS. OPTIMIZADO EN DATA/VAL.CSV")
    print("=" * 84)
    print(
        f"Inicial    ({initial_result['training_time_seconds']:.2f}s) -> "
        f"Acc: {init_v['accuracy']:.6f} | F1-Macro: {init_v['f1_macro']:.6f} | "
        f"ROC-AUC: {init_v['roc_auc']:.6f} | ValLoss: {init_v['val_loss']:.6f}"
    )
    print(
        f"Optimizado ({optimized_result['training_time_seconds']:.2f}s, best_epoch={optimized_result['best_epoch']}) -> "
        f"Acc: {opt_v['accuracy']:.6f} | F1-Macro: {opt_v['f1_macro']:.6f} | "
        f"ROC-AUC: {opt_v['roc_auc']:.6f} | ValLoss: {opt_v['val_loss']:.6f}"
    )
    print("=" * 84 + "\n")


if __name__ == "__main__":
    main()
