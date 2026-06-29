import re
from urllib.parse import urlparse

import tldextract


BRAND_DOMAINS = {
    "paypal": "paypal.com",
    "google": "google.com",
    "facebook": "facebook.com",
    "microsoft": "microsoft.com",
    "apple": "apple.com",
    "amazon": "amazon.com",
    "netflix": "netflix.com",
    "bankofamerica": "bankofamerica.com",
    "chase": "chase.com",
}

SUSPICIOUS_TLDS = {"tk", "ml", "ga", "cf", "gq", "xyz", "top", "click"}
CREDENTIAL_KEYWORDS = {
    "login", "secure", "verify", "account", "password", "signin",
    "banking", "update", "confirm", "wallet", "auth"
}


def levenshtein_distance(a: str, b: str) -> int:
    """Small edit-distance helper for detecting lookalike domains."""
    if a == b:
        return 0

    previous = list(range(len(b) + 1))

    for i, char_a in enumerate(a, start=1):
        current = [i]
        for j, char_b in enumerate(b, start=1):
            insert = current[j - 1] + 1
            delete = previous[j] + 1
            replace = previous[j - 1] + (char_a != char_b)
            current.append(min(insert, delete, replace))
        previous = current

    return previous[-1]


def normalize_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        return "http://" + url
    return url


def extract_url_features(url: str) -> dict:
    normalized = normalize_url(url)
    parsed = urlparse(normalized)
    extracted = tldextract.extract(normalized)

    domain = extracted.domain.lower()
    suffix = extracted.suffix.lower()
    registered_domain = f"{domain}.{suffix}" if suffix else domain
    full_url = normalized.lower()
    hostname = parsed.netloc.lower()

    keyword_hits = [kw for kw in CREDENTIAL_KEYWORDS if kw in full_url]

    lookalike_domain = False
    matched_brand = None

    for brand, real_domain in BRAND_DOMAINS.items():
        real_name = real_domain.split(".")[0]

        if registered_domain == real_domain:
            continue

        domain_without_digits = domain.replace("1", "l").replace("0", "o")
        distance = levenshtein_distance(domain_without_digits, real_name)

        if brand in domain or distance <= 1:
            lookalike_domain = True
            matched_brand = real_domain
            break

    features = {
        "url_length": len(full_url),
        "num_dots": full_url.count("."),
        "num_hyphens": full_url.count("-"),
        "num_digits": sum(char.isdigit() for char in full_url),
        "has_ip_address": int(bool(re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", hostname))),
        "uses_http": int(parsed.scheme == "http"),
        "has_at_symbol": int("@" in full_url),
        "has_double_slash_redirect": int("//" in parsed.path),
        "has_suspicious_tld": int(suffix in SUSPICIOUS_TLDS),
        "has_credential_keywords": int(len(keyword_hits) > 0),
        "is_lookalike_domain": int(lookalike_domain),
        "has_long_query": int(len(parsed.query) > 40),
    }

    metadata = {
        "registered_domain": registered_domain,
        "tld": suffix,
        "keyword_hits": sorted(keyword_hits),
        "matched_brand": matched_brand,
    }

    return {
        "features": features,
        "metadata": metadata,
    }


def feature_vector(url: str) -> list:
    extracted = extract_url_features(url)
    features = extracted["features"]
    return [
        features["url_length"],
        features["num_dots"],
        features["num_hyphens"],
        features["num_digits"],
        features["has_ip_address"],
        features["uses_http"],
        features["has_at_symbol"],
        features["has_double_slash_redirect"],
        features["has_suspicious_tld"],
        features["has_credential_keywords"],
        features["is_lookalike_domain"],
        features["has_long_query"],
    ]


FEATURE_NAMES = [
    "url_length",
    "num_dots",
    "num_hyphens",
    "num_digits",
    "has_ip_address",
    "uses_http",
    "has_at_symbol",
    "has_double_slash_redirect",
    "has_suspicious_tld",
    "has_credential_keywords",
    "is_lookalike_domain",
    "has_long_query",
]