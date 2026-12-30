import json
import os
import unittest
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

AGENT_URL = os.environ.get("INKISLE_AGENT_URL", "http://127.0.0.1:4311").rstrip("/")
SERVICE_TOKENS = json.loads(os.environ.get("INKISLE_AGENT_SERVICE_TOKENS", "{}"))
HTTP = build_opener(ProxyHandler({}))


def credentials(project: str, actor: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {SERVICE_TOKENS[project]}",
        "X-InkIsle-Project": project,
        "X-InkIsle-Actor": actor,
    }


def request(
    method: str, path: str, headers: dict[str, str], payload: dict[str, object] | None = None
) -> dict[str, object]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        f"{AGENT_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json", **headers},
        method=method,
    )
    with HTTP.open(request, timeout=20) as response:
        return json.loads(response.read() or "{}")


class AgentServerTest(unittest.TestCase):
    def test_health_and_resume(self) -> None:
        request("GET", "/ok", {})
        project = next(iter(SERVICE_TOKENS), None)
        headers = credentials(project, "test:owner") if project else {}
        thread = request("POST", "/threads", headers, {})
        thread_path = f"/threads/{thread['thread_id']}"
        self.addCleanup(request, "DELETE", thread_path, headers)

        paused = request(
            "POST",
            f"{thread_path}/runs/wait",
            headers,
            {"assistant_id": "health", "input": {"pause_for_check": True}},
        )
        self.assertTrue(paused["__interrupt__"], paused)
        saved = request("GET", f"{thread_path}/state", headers)
        self.assertIn("await_confirmation", saved["next"])

        resumed = request(
            "POST",
            f"{thread_path}/runs/wait",
            headers,
            {"assistant_id": "health", "command": {"resume": True}},
        )
        self.assertEqual(resumed["status"], "ok")
        self.assertIs(resumed["resumed"], True)

    @unittest.skipUnless(SERVICE_TOKENS, "Configure service tokens on an isolated Agent Server")
    def test_threads_are_scoped_to_project_and_actor(self) -> None:
        project = next(iter(SERVICE_TOKENS))
        owner = credentials(project, "test:owner")
        thread = request("POST", "/threads", owner, {"metadata": {"inkisle_owner": "forged"}})
        thread_path = f"/threads/{thread['thread_id']}"
        self.addCleanup(request, "DELETE", thread_path, owner)
        request("GET", thread_path, owner)

        other_callers = [credentials(project, "test:other")]
        other_callers.extend(
            credentials(other_project, "test:owner")
            for other_project in SERVICE_TOKENS
            if other_project != project
        )
        for caller in other_callers:
            with self.assertRaises(HTTPError) as error:
                request("GET", thread_path, caller)
            with error.exception as denied:
                self.assertIn(denied.code, {403, 404})
            with self.assertRaises(HTTPError) as error:
                request("POST", f"{thread_path}/runs", caller, {"assistant_id": "health"})
            with error.exception as denied:
                self.assertIn(denied.code, {403, 404})

        with self.assertRaises(HTTPError) as error:
            request("GET", thread_path, {**owner, "Authorization": "Bearer invalid"})
        with error.exception as denied:
            self.assertEqual(denied.code, 401)
