"""Small typed HTTP client for the image metadata example."""
from __future__ import annotations

import json
import os
import time
import base64
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


@dataclass(frozen=True)
class ImageMetadataRequest:
    image: str


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc/v1", api_key: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = None if body is None else json.dumps(body).encode()
        for attempt in range(4):
            req = Request(self.base_url + path, data=payload, method=method,
                          headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"})
            try:
                with urlopen(req, timeout=30) as response:
                    status, raw = response.status, response.read()
            except HTTPError as exc:
                status, raw = exc.code, exc.read()
            except URLError as exc:
                raise InfraiError("TRANSPORT", str(exc.reason), 0) from exc
            try:
                envelope = json.loads(raw.decode())
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise InfraiError("INVALID_RESPONSE", "non-JSON response", status) from exc
            if envelope.get("ok"):
                return envelope.get("data") or {}
            if status == 429 and attempt < 3:
                retry_after = envelope.get("metadata", {}).get("retry_after", 0.5)
                time.sleep(float(retry_after) if retry_after else 2 ** attempt)
                continue
            error = envelope.get("error") or {}
            raise InfraiError(error.get("code", "REQUEST_FAILED"), error, status)
        raise InfraiError("REQUEST_FAILED", "retry limit reached", 429)

    def image_metadata(self, request: ImageMetadataRequest) -> dict[str, Any]:
        if request.image.startswith(("http://", "https://")):
            with urlopen(request.image, timeout=30) as response:
                image = {"base64": base64.b64encode(response.read()).decode("ascii")}
        else:
            image = {"image_id": request.image}
        return self._request("POST", "/image/metadata", {"image": image})

    def create_bucket(self, name: str) -> dict[str, Any]:
        return self._request("POST", "/storage/bucket/create", {"name": name})

    def list_objects(self, bucket: str) -> list[dict[str, Any]]:
        data = self._request("GET", f"/storage/object/list/{bucket}")
        return list(data.get("items", []))
