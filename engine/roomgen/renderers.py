"""Image backends. Choose one with --render.

- none:      write prompts only (default; free, use for review and batch planning)
- openai:    OpenAI Images API (gpt-image-1). With a base image it uses /images/edits,
             so the room's geometry stays fixed while the styling changes.
- replicate: any Replicate image model. FLUX 1.1 Pro by default; with a base image
             it switches to a FLUX depth/canny control model so the geometry stays fixed.

Keys come from the environment: OPENAI_API_KEY, REPLICATE_API_TOKEN.
"""
from __future__ import annotations

import base64
import os
import time
from pathlib import Path

import requests


class Renderer:
    name = "none"

    def render(self, prompt: str, negative: str, out_path: Path, reference: Path | None = None) -> Path | None:
        return None


class OpenAIRenderer(Renderer):
    name = "openai"

    def __init__(self, model: str = "gpt-image-1", size: str = "1536x1024", quality: str = "high"):
        self.key = os.environ.get("OPENAI_API_KEY") or _missing("OPENAI_API_KEY")
        self.model, self.size, self.quality = model, size, quality

    def render(self, prompt, negative, out_path, reference=None):
        full = f"{prompt}\nAvoid: {negative}"
        headers = {"Authorization": f"Bearer {self.key}"}
        if reference and reference.exists():
            with reference.open("rb") as fh:
                r = requests.post("https://api.openai.com/v1/images/edits", headers=headers, timeout=600,
                                  data={"model": self.model, "prompt": full, "size": self.size, "quality": self.quality},
                                  files={"image": (reference.name, fh, "image/png")})
        else:
            r = requests.post("https://api.openai.com/v1/images/generations", headers=headers, timeout=600,
                              json={"model": self.model, "prompt": full, "size": self.size, "quality": self.quality, "n": 1})
        r.raise_for_status()
        out_path.write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))
        return out_path


class ReplicateRenderer(Renderer):
    name = "replicate"

    def __init__(self, model: str | None = None, control_model: str | None = None):
        self.token = os.environ.get("REPLICATE_API_TOKEN") or _missing("REPLICATE_API_TOKEN")
        self.model = model or os.environ.get("REPLICATE_MODEL", "black-forest-labs/flux-1.1-pro")
        self.control_model = control_model or os.environ.get("REPLICATE_CONTROL_MODEL", "black-forest-labs/flux-depth-pro")

    def render(self, prompt, negative, out_path, reference=None):
        headers = {"Authorization": f"Bearer {self.token}", "Prefer": "wait"}
        if reference and reference.exists():
            model = self.control_model
            data_uri = "data:image/png;base64," + base64.b64encode(reference.read_bytes()).decode()
            inp = {"prompt": prompt, "control_image": data_uri, "output_format": "png"}
        else:
            model = self.model
            inp = {"prompt": prompt, "aspect_ratio": "3:2", "output_format": "png", "safety_tolerance": 2}
        r = requests.post(f"https://api.replicate.com/v1/models/{model}/predictions", headers=headers,
                          json={"input": inp}, timeout=600)
        r.raise_for_status()
        pred = r.json()
        while pred.get("status") not in ("succeeded", "failed", "canceled"):
            time.sleep(2)
            pred = requests.get(pred["urls"]["get"], headers=headers, timeout=60).json()
        if pred["status"] != "succeeded":
            raise RuntimeError(f"Replicate prediction {pred['status']}: {pred.get('error')}")
        url = pred["output"][0] if isinstance(pred["output"], list) else pred["output"]
        out_path.write_bytes(requests.get(url, timeout=120).content)
        return out_path


def _missing(var: str):
    raise SystemExit(f"Set {var} to use this renderer")


def get(name: str) -> Renderer:
    return {"none": Renderer, "openai": OpenAIRenderer, "replicate": ReplicateRenderer}[name]()
