from urllib.parse import urlsplit
import ipaddress


def extract_url_features(url: str) -> dict:
    """
    Extracts the exact 7 numerical features expected by qr_sentinel_model.pkl
    and build_dataset.py. DO NOT alter keys or order without retraining the model.
    """
    # Prepare URL for analysis
    url = url.strip()
    parsed = urlsplit(
        url if "://" in url else "//" + url
    )

    domain = parsed.hostname or ""

    # Check whether domain is an IP address
    try:
        ipaddress.ip_address(domain)
        has_ip = 1
    except ValueError:
        has_ip = 0

    # Check suspicious keywords
    suspicious_words = [
        "login",
        "verify",
        "update",
        "secure",
        "account",
        "password"
    ]

    has_suspicious_words = int(
        any(word in url.lower()
            for word in suspicious_words)
    )

    # Extract URL features
    features = {
        "url_length": len(url),
        "https": int(parsed.scheme.lower() == "https"),
        "has_ip_address": has_ip,
        "has_at_symbol": int("@" in parsed.netloc),
        "domain_hyphen_count": domain.count("-"),
        "subdomain_count": max(
            0, len(domain.split(".")) - 2
        ),
        "has_suspicious_words": has_suspicious_words
    }

    return features


def extract_readable_features(url: str) -> dict:
    """
    Formats the extracted URL signals into clean booleans and UI-friendly keys
    matching the Frontend/Backend JSON API contract.
    """
    raw = extract_url_features(url)

    return {
        "has_https": bool(raw["https"]),
        "url_length": raw["url_length"],
        "has_ip": bool(raw["has_ip_address"]),
        "has_at_symbol": bool(raw["has_at_symbol"]),
        "domain_hyphen_count": raw["domain_hyphen_count"],
        "subdomain_count": raw["subdomain_count"],
        "suspicious_keywords": bool(raw["has_suspicious_words"])
    }