
from urllib.parse import urlsplit
import ipaddress


def extract_url_features(url):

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
