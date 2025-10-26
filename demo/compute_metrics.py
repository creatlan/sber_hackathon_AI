import pandas as pd
from collections import Counter

def preprocess_series(series):
    """Подготовка данных"""
    return series.fillna('').str.split(r'\s*,\s*', regex=True).apply(lambda xs: [x for x in xs if x])

def compute_confusion_cell(true_cell, pred_cell):
    """Подсчёт True Positive, False Positive, False Negative для сэмпла"""
    pred_counter = Counter(pred_cell)
    true_counter = Counter(true_cell)
    
    TP = sum((pred_counter & true_counter).values())
    FP = sum((pred_counter - true_counter).values())
    FN = sum((true_counter - pred_counter).values())
    
    return TP, FP, FN

def computate_confusion_confusion_series(true_series, pred_series):
    """Подсчёт True Positive, False Positive, False Negative для ряда сэмплов"""
    TP = 0
    FP = 0
    FN = 0
    for true_cell, pred_cell in zip(true_series, pred_series):
        TP_cell, FP_cell, FN_cell = compute_confusion_cell(true_cell, pred_cell)
        TP += TP_cell
        FP += FP_cell
        FN += FN_cell
    return TP, FP, FN

def compute_precision_recall_f1(TP, FP, FN):
    """Подсчёт итоговых метрик"""
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

    metrics = {
        "True_Positive": TP,
        "False_Positive": FP,
        "False_Negative": FN,
        "Precision": precision,
        "Recall": recall,
        "f1-score": f1
    }
    
    return metrics

def compute_metrics_pipeline(true_series, pred_series):
    """Итоговый пайплайн оценки"""

    if isinstance(true_series, pd.Series):
        true_series = preprocess_series(true_series)
    if isinstance(pred_series, pd.Series):
        pred_series = preprocess_series(pred_series)
    
    TP, FP, FN = computate_confusion_confusion_series(true_series, pred_series)

    metrics = compute_precision_recall_f1(TP, FP, FN)

    return metrics