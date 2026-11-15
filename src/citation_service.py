import json
import os
import time
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import Any, Dict, List


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


@dataclass(frozen=True)
class Citation:
    title: str
    url: str
    note: str


def dedupe_citations(items: List[Citation]) -> List[Citation]:
    """Keep the first citation for each canonical URL."""
    seen = set()
    result = []
    for item in items:
        key = item.url.rstrip("/").lower()
        if key not in seen:
            seen.add(key)
            result.append(item)
    return result


class InfraiClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = "https://api.infrai.cc"

    def _post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        body = json.dumps(payload).encode()
        for attempt in range(4):
            req = urllib.request.Request(
                self.base_url + path,
                data=body,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as response:
                    status, raw, headers = response.status, response.read(), response.headers
            except urllib.error.HTTPError as exc:
                status, raw, headers = exc.code, exc.read(), exc.headers
            except urllib.error.URLError:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
                continue
            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                raise InfraiError(envelope.get("error", {}).get("code", "REQUEST_FAILED"), envelope.get("error"), status)
            if status == 429 and attempt < 3:
                delay = int(headers.get("Retry-After", 2 ** attempt))
                time.sleep(delay)
                continue
            return envelope["data"]
        raise RuntimeError("request retries exhausted")

    def embed(self, text: str) -> List[float]:
        from openai import OpenAI
        client = OpenAI(api_key=self.api_key, base_url="https://api.infrai.cc/v1")
        return client.embeddings.create(input=text, model="text-embedding-3-small").data[0].embedding

    def collect(self, note: str, citations: List[Citation]) -> List[Citation]:
        unique = dedupe_citations(citations)
        if not unique:
            return []
        self.embed(note)
        return unique

