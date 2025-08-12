from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay
from sklearn.model_selection import cross_val_score
import matplotlib.pyplot as plt

def evaluate_model(model, X_test, y_test, X, y, y_pred):
    report = classification_report(y_test, y_pred, target_names=['tidak disiram', 'siram'], output_dict=True)
    cv = cross_val_score(model, X, y, cv=5, scoring='f1_macro')
    cm = confusion_matrix(y_test, y_pred)
    
    print("🔍 EVALUASI RANDOM FOREST:")
    print(f"Accuracy         : {report['accuracy']:.4f}")
    print(f"Precision (siram): {report['siram']['precision']:.4f}")
    print(f"Recall (siram)   : {report['siram']['recall']:.4f}")
    print(f"F1-score (siram) : {report['siram']['f1-score']:.4f}")
    print(f"Macro F1-score   : {report['macro avg']['f1-score']:.4f}")
    print(f"CrossVal F1 Macro: {cv.mean():.4f}")
    
    ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=['tidak disiram', 'siram']).plot()
    plt.title("Confusion Matrix - Random Forest Penyiraman")
    plt.show()