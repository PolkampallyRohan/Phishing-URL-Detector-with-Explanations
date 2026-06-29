import argparse
import json
import os

import joblib

from explainer import generate_explanation
from url_features import extract_url_features, feature_vector


MODEL_PATH = os.path.join("models", "url_classifier.joblib")


def get_top_features(feature_details: dict) -> list[str]:
    features = feature_details["features"]
    metadata = feature_details["metadata"]

    top_features = []

    if features["is_lookalike_domain"]:
        top_features.append("lookalike_domain")

    if features["has_suspicious_tld"]:
        top_features.append(f"free_tld_.{metadata['tld']}")

    if features["has_credential_keywords"]:
        top_features.append("credential_keywords")

    if features["uses_http"]:
        top_features.append("uses_http")

    if features["has_ip_address"]:
        top_features.append("ip_address")

    if features["has_long_query"]:
        top_features.append("long_query")

    return top_features


def predict_url(url: str) -> dict:
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Model not found. Run `python train_model.py` first."
        )

    artifact = joblib.load(MODEL_PATH)
    model = artifact["model"]

    vector = [feature_vector(url)]

    suspicious_probability = model.predict_proba(vector)[0][1]
    verdict = "suspicious" if suspicious_probability >= 0.5 else "safe"

    feature_details = extract_url_features(url)

    if verdict == "suspicious":
        top_features = get_top_features(feature_details)
    else:
        top_features = []

    explanation = generate_explanation(
        url=url,
        verdict=verdict,
        top_features=top_features,
        metadata=feature_details["metadata"],
    )

    return {
        "url": url,
        "verdict": verdict,
        "score": round(float(suspicious_probability), 2),
        "top_features": top_features,
        "explanation": explanation,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Classify a URL as safe or suspicious."
    )
    parser.add_argument("url", help="URL to classify")

    args = parser.parse_args()
    result = predict_url(args.url)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()