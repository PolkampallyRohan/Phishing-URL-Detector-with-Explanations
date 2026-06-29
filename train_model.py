import os

import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

from url_features import FEATURE_NAMES, feature_vector


DATA_PATH = "sample_urls.csv"
MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "url_classifier.joblib")


def main():
    df = pd.read_csv(DATA_PATH)

    X = df["url"].apply(feature_vector).tolist()
    y = df["label"].tolist()

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.3,
        random_state=42,
        stratify=y,
    )

    model = GradientBoostingClassifier(random_state=42)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("Model evaluation:")
    print(classification_report(y_test, predictions, target_names=["safe", "suspicious"]))

    os.makedirs(MODEL_DIR, exist_ok=True)

    artifact = {
        "model": model,
        "feature_names": FEATURE_NAMES,
    }

    joblib.dump(artifact, MODEL_PATH)
    print(f"Saved model to {MODEL_PATH}")


if __name__ == "__main__":
    main()