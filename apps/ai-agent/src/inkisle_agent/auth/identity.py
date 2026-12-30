import re
from hmac import compare_digest
from os import environ

from langgraph_sdk import Auth

from inkisle_agent.config import load_service_tokens

PROJECT_ID = re.compile(rb"[a-z0-9][a-z0-9-]{0,63}")
ACTOR_ID = re.compile(rb"[A-Za-z0-9][A-Za-z0-9_.:@-]{0,127}")
SERVICE_TOKENS = load_service_tokens()
LOCAL_STUDIO = environ.get("INKISLE_AGENT_LOCAL_STUDIO") == "true"


def authenticate_request(headers: dict[bytes, bytes]) -> Auth.types.MinimalUserDict:
    """Bind the backend's asserted actor to the project that owns its token."""
    authorization = headers.get(b"authorization", b"")
    project = headers.get(b"x-inkisle-project", b"")
    actor = headers.get(b"x-inkisle-actor", b"")
    if LOCAL_STUDIO and not (authorization or project or actor):
        return {"identity": "local-studio/preview", "is_authenticated": True}

    scheme, _, token = authorization.partition(b" ")
    if scheme.lower() == b"bearer" and PROJECT_ID.fullmatch(project) and ACTOR_ID.fullmatch(actor):
        project_id = project.decode("ascii")
        expected = SERVICE_TOKENS.get(project_id)
        if expected and compare_digest(token, expected.encode("ascii")):
            return {"identity": f"{project_id}/{actor.decode('ascii')}", "is_authenticated": True}

    raise Auth.exceptions.HTTPException(status_code=401, detail="Invalid Agent credentials")
