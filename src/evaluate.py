"""
Evaluation module for model performance analysis.
"""
import pandas as pd
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report, roc_curve, auc
)
import matplotlib.pyplot as plt
import seaborn as sns


class ModelEvaluator:
    """Evaluate model performance with various metrics."""
    
    def __init__(self, y_true, y_pred, y_pred_proba=None):
        self.y_true = y_true
        self.y_pred = y_pred
        self.y_pred_proba = y_pred_proba
    
    def get_metrics(self):
        """Calculate all evaluation metrics."""
        metrics = {
            'accuracy': accuracy_score(self.y_true, self.y_pred),
            'precision': precision_score(self.y_true, self.y_pred),
            'recall': recall_score(self.y_true, self.y_pred),
            'f1_score': f1_score(self.y_true, self.y_pred),
            'confusion_matrix': confusion_matrix(self.y_true, self.y_pred),
        }
        
        if self.y_pred_proba is not None:
            metrics['roc_auc'] = roc_auc_score(self.y_true, self.y_pred_proba)
        
        return metrics
    
    def print_report(self):
        """Print detailed classification report."""
        print("\nDetailed Classification Report:")
        print(classification_report(self.y_true, self.y_pred, 
                                  target_names=['Non-Fraud', 'Fraud']))
    
    def plot_confusion_matrix(self, figsize=(8, 6)):
        """Plot confusion matrix."""
        cm = confusion_matrix(self.y_true, self.y_pred)
        plt.figure(figsize=figsize)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=['Non-Fraud', 'Fraud'],
                   yticklabels=['Non-Fraud', 'Fraud'])
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        return plt
    
    def plot_roc_curve(self, figsize=(8, 6)):
        """Plot ROC curve."""
        if self.y_pred_proba is None:
            print("ROC curve requires probability predictions")
            return None
        
        fpr, tpr, _ = roc_curve(self.y_true, self.y_pred_proba)
        roc_auc = auc(fpr, tpr)
        
        plt.figure(figsize=figsize)
        plt.plot(fpr, tpr, color='darkorange', lw=2, 
                label=f'ROC curve (AUC = {roc_auc:.3f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curve')
        plt.legend(loc="lower right")
        plt.tight_layout()
        return plt


def compare_models(results_dict):
    """Compare multiple models side by side."""
    comparison_df = pd.DataFrame({
        model_name: {
            'Accuracy': results['accuracy'],
            'Precision': results['precision'],
            'Recall': results['recall'],
            'F1-Score': results['f1_score']
        }
        for model_name, results in results_dict.items()
    }).T
    
    print("\nModel Comparison:")
    print(comparison_df.round(4))
    
    return comparison_df


if __name__ == "__main__":
    from train import main as train_main
    
    best_model, scaler, encoders, results, best_model_name = train_main()
    print("\n" + "="*80)
    print("EVALUATION COMPLETE")
    print("="*80)
