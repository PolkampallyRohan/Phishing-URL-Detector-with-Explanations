# Suspicious URL Detector with Explainable AI

A lightweight phishing URL detection service that combines engineered URL features with a Gradient Boosting classifier to identify suspicious URLs. For flagged URLs, a locally hosted LLM generates a clear, plain-language explanation based only on the features identified by the classifier.

The project includes both a command-line interface (CLI) and a FastAPI REST API.

---

## Features

- Gradient Boosting classifier for phishing URL detection
- Engineered URL feature extraction
- Explainable AI using a local LLM (Ollama)
- Plain-language explanations grounded in classifier evidence
- Command-line interface (CLI)
- FastAPI REST API with interactive Swagger documentation
- Model serialization using Joblib

---

## Project Structure

```text
suspicious-url-detector/
│
├── app.py
├── cli.py
├── explainer.py
├── train_model.py
├── url_features.py
├── sample_urls.csv
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
└── models/
    ├── url_classifier.joblib
    └── .gitkeep
```

---

## Installation

Clone the repository and create a virtual environment.

```bash
python -m venv venv
```

Activate it.

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

---

## Training the Model

If you want to retrain the classifier using the sample dataset:

```bash
python train_model.py
```

The trained model is saved as:

```text
models/url_classifier.joblib
```

---

## CLI Usage

Analyze a URL directly from the terminal.

```bash
python cli.py "http://paypa1-secure-login.tk/verify?id=89342"
```

Example output:

```json
{
  "url": "http://paypa1-secure-login.tk/verify?id=89342",
  "verdict": "suspicious",
  "score": 1.0,
  "top_features": [
    "free_tld_.tk",
    "credential_keywords",
    "uses_http"
  ],
  "explanation": "This URL was flagged because it uses a .tk top-level domain, communicates over HTTP instead of HTTPS, and contains credential-related terms such as 'login' and 'verify'. Together, these characteristics are commonly associated with phishing attempts."
}
```

---

## REST API

Start the API server.

```bash
uvicorn app:app --reload
```

Once running, the following endpoints are available.

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/predict` | Classify a URL |

Interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Example request:

```json
{
  "url": "http://paypa1-secure-login.tk/verify?id=89342"
}
```

Example response:

```json
{
  "url": "http://paypa1-secure-login.tk/verify?id=89342",
  "verdict": "suspicious",
  "score": 1.0,
  "top_features": [
    "free_tld_.tk",
    "credential_keywords",
    "uses_http"
  ],
  "explanation": "This URL was flagged because it uses a .tk top-level domain, communicates over HTTP instead of HTTPS, and contains credential-related terms such as 'login' and 'verify'. Together, these characteristics are commonly associated with phishing attempts."
}
```

---

## Feature Engineering

The classifier uses engineered URL features including:

- URL length
- Number of dots
- Number of hyphens
- Number of digits
- HTTP vs HTTPS
- IP address detection
- Suspicious top-level domains
- Credential-related keywords
- Long query strings
- Lookalike domain detection

These engineered features are used by the machine learning model to determine whether a URL is suspicious.

---

## Explainable AI

The machine learning model is solely responsible for classification.

The LLM **does not** determine whether a URL is safe or suspicious.

Instead, it receives only the classifier's detected evidence (such as suspicious TLDs, credential-related keywords, or HTTP usage) and converts that information into a user-friendly explanation. This keeps explanations grounded in the classifier's output rather than allowing the LLM to invent additional reasons.

The project uses a local Ollama model:

```text
llama3.2:latest
```

If Ollama is unavailable, the application automatically returns a deterministic fallback explanation.

---

## Technologies Used

- Python
- scikit-learn
- FastAPI
- Joblib
- Pandas
- Ollama
- tldextract

---

## Notes

This project is intended as a demonstration of an explainable phishing URL detection pipeline. The included dataset is intentionally small and synthetic, making it suitable for showcasing the complete workflow from feature engineering and machine learning to API deployment and grounded LLM explanations.

It is not intended to replace production-grade phishing detection systems.

---