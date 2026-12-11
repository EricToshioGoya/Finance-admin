"""Secret tokens (session identifiers, reset links): only their hash is stored (SEC-02, SEC-06)."""

import hashlib
import hmac


def hash_token(token: str) -> str:
    """SHA-256 is enough: tokens are 256-bit random values, not guessable passwords."""
    return hashlib.sha256(token.encode()).hexdigest()


def tokens_match(token: str, stored_hash: str) -> bool:
    return hmac.compare_digest(hash_token(token), stored_hash)
