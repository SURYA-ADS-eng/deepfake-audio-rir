from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


class ModelEvaluator:

    @staticmethod
    def evaluate(y_true, y_pred):

        results = {
            "accuracy": round(
                accuracy_score(y_true, y_pred), 4
            ),

            "precision": round(
                precision_score(
                    y_true,
                    y_pred,
                    zero_division=0
                ), 4
            ),

            "recall": round(
                recall_score(
                    y_true,
                    y_pred,
                    zero_division=0
                ), 4
            ),

            "f1_score": round(
                f1_score(
                    y_true,
                    y_pred,
                    zero_division=0
                ), 4
            ),

            "confusion_matrix": confusion_matrix(
                y_true,
                y_pred
            ).tolist()
        }

        return results


if __name__ == "__main__":

    actual = [0, 0, 1, 1, 1]
    predicted = [0, 1, 1, 1, 0]

    results = ModelEvaluator.evaluate(
        actual,
        predicted
    )

    print("Model Evaluation")
    print("----------------")
    
    for key, value in results.items():
        print(f"{key}: {value}")
