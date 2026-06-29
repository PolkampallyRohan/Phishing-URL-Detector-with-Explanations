import json
import ollama


FEATURE_DESCRIPTIONS = {
    "lookalike_domain": "The domain imitates a well-known brand using small spelling changes.",
    "free_tld_.tk": "The URL uses a .tk domain, which is free and commonly abused in suspicious links.",
    "free_tld_.ml": "The URL uses a .ml domain, which is often abused in suspicious links.",
    "free_tld_.ga": "The URL uses a .ga domain, which is often abused in suspicious links.",
    "free_tld_.cf": "The URL uses a .cf domain, which is often abused in suspicious links.",
    "free_tld_.gq": "The URL uses a .gq domain, which is often abused in suspicious links.",
    "free_tld_.xyz": "The URL uses a .xyz domain, which is commonly seen in suspicious links.",
    "free_tld_.top": "The URL uses a .top domain, which is commonly seen in suspicious links.",
    "free_tld_.click": "The URL uses a .click domain, which is commonly seen in suspicious links.",
    "credential_keywords": "The URL contains credential-related words detected by the classifier, such as login, verify, secure, account, or password.",
    "uses_http": "The website uses HTTP instead of HTTPS, so information sent to the site is not encrypted in transit.",
    "ip_address": "The URL uses an IP address instead of a normal domain name.",
    "long_query": "The URL contains an unusually long query string.",
}


def generate_explanation(url: str, verdict: str, top_features: list[str], metadata: dict) -> str:
    """
    Generate a user-friendly explanation grounded only in the classifier output.
    """

    if verdict == "safe":
        return "This URL does not show strong indicators commonly associated with phishing based on the features analyzed."

    feature_text = []

    if "lookalike_domain" in top_features:
        feature_text.append(
            f"The domain appears to imitate a well-known brand ({metadata.get('matched_brand')})."
        )

    if any(f.startswith("free_tld_") for f in top_features):
        feature_text.append(
            f"The URL uses the '.{metadata['tld']}' top-level domain."
        )

    if "credential_keywords" in top_features:
        detected = ", ".join(metadata["keyword_hits"])
        feature_text.append(
            f"The URL contains these credential-related words: {detected}."
        )

    if "uses_http" in top_features:
        feature_text.append(
            "The website uses HTTP instead of HTTPS, so information sent to the site is not encrypted in transit."
        )

    if "ip_address" in top_features:
        feature_text.append(
            "The URL uses an IP address instead of a normal domain name."
        )

    if "long_query" in top_features:
        feature_text.append(
            "The URL contains an unusually long query string."
        )

    prompt = f"""
You are a cybersecurity assistant.

Explain in plain English why this URL was flagged.

Rules:
- ONLY use the supplied evidence.
- Do NOT invent reasons.
- Do NOT invent keywords.
- Only mention keywords listed in the evidence.
- Do NOT mention machine learning.
- Use calm professional language.
- Write 2-4 sentences.
- Make it understandable for non-technical users.
- Do not say HTTP encrypts data. HTTP means the connection is not encrypted.

URL:
{url}

Evidence:
The following observations were produced by the URL classifier.

{chr(10).join(feature_text)}
"""

    try:
        response = ollama.chat(
            model="llama3.2:latest",
            messages=[{"role": "user", "content": prompt}],
        )

        return response["message"]["content"].strip()

    except Exception:
        return (
            "This URL was flagged because it contains several characteristics that "
            "are commonly associated with phishing websites."
        )