import json
from os import environ


def load_service_tokens() -> dict[str, str]:
    """Load the credentials issued to project backends."""
    tokens = json.loads(environ.get("INKISLE_AGENT_SERVICE_TOKENS", "{}"))
    if not isinstance(tokens, dict) or any(
        not isinstance(token, str) or not token.isascii() or len(token) < 32
        for token in tokens.values()
    ):
        raise ValueError("Agent service tokens must be a JSON object with strong ASCII tokens")
    if "local-studio" in tokens or len(set(tokens.values())) != len(tokens):
        raise ValueError(
            "Agent projects must use distinct tokens and cannot use the Studio identity"
        )
    return tokens
