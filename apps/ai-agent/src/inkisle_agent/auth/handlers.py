from langgraph_sdk import Auth

from inkisle_agent.auth.identity import authenticate_request
from inkisle_agent.auth.policies import authorize_thread, reject_operation

auth = Auth()


@auth.authenticate
async def authenticate(headers: dict[bytes, bytes]) -> Auth.types.MinimalUserDict:
    return authenticate_request(headers)


@auth.on
async def reject_unconfigured_resource(
    ctx: Auth.types.AuthContext, value: dict[str, object]
) -> None:
    reject_operation()


@auth.on.threads
async def authorize_threads(
    ctx: Auth.types.AuthContext, value: Auth.types.on.threads.value
) -> dict[str, str]:
    return authorize_thread(ctx, value)


@auth.on.assistants
async def authorize_assistants(
    ctx: Auth.types.AuthContext, value: Auth.types.on.assistants.value
) -> None:
    # Deployment-registered assistants are shared. Callers cannot change their definitions.
    if ctx.action not in {"read", "search"}:
        reject_operation()
