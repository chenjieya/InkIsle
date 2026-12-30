from langgraph_sdk import Auth

OWNER_KEY = "inkisle_owner"


def reject_operation() -> None:
    raise Auth.exceptions.HTTPException(status_code=403, detail="Agent operation is not allowed")


def authorize_thread(
    ctx: Auth.types.AuthContext, value: Auth.types.on.threads.value
) -> dict[str, str]:
    owner_filter = {OWNER_KEY: ctx.user.identity}
    if ctx.action in {"create", "update"}:
        metadata = value.get("metadata")
        if metadata is None:
            value["metadata"] = owner_filter.copy()
        else:
            metadata.update(owner_filter)
    if ctx.action == "create_run" and not value.get("thread_id"):
        reject_operation()
    return owner_filter
