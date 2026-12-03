"""Turn a plain-text style brief into a full Aesthetic profile using Claude.

    python -m roomgen aesthetic new "70s surf shack: terracotta, sage, sun-faded denim"

The output is validated against the Aesthetic schema, so it plugs straight into the
generator. Auth: `ant auth login` or ANTHROPIC_API_KEY.
"""
from __future__ import annotations

import anthropic

from .loader import aesthetics
from .models import Aesthetic

MODEL = "claude-opus-5-5"

SYSTEM = """You are the lead designer at a dorm-room design studio. Turn a short style brief into a complete, \
production-ready aesthetic profile that an image model and a product-sourcing pipeline will use.

Rules:
- Every option must work in a real US dorm: students keep the school-provided Twin XL bed, desk, dresser and \
wardrobe; no nails, no paint (unless removable), no hardwired or halogen lighting, no candles with flame. \
Headboards, focal walls and lighting must be removable/plug-in.
- Each *_options list holds clearly distinct choices (different color or pattern emphasis), so variants look \
different from each other.
- Options must be specific enough to shop for (material, color, pattern, finish), and short (one line each).
- Palette hex codes must be realistic and harmonious; include at least one base and one accent.
- `photography` describes editorial render lighting and mood; `avoid` lists negative-prompt terms.
- `id` is a short kebab-case slug.

Match the depth and format of this reference profile:
"""


def expand(brief: str, slug: str | None = None) -> Aesthetic:
    ref = aesthetics().get("coastal-calm")
    system = [{"type": "text", "text": SYSTEM + (ref.model_dump_json(indent=1) if ref else ""),
               "cache_control": {"type": "ephemeral"}}]
    user = f"Style brief: {brief}"
    if slug:
        user += f"\nUse id: {slug}"
    client = anthropic.Anthropic()
    try:
        resp = client.beta.messages.parse(
            model=MODEL,
            max_tokens=16000,
            output_config={"effort": "medium"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=system,
            messages=[{"role": "user", "content": user}],
            output_format=Aesthetic,
        )
    except anthropic.AuthenticationError:
        raise SystemExit("Claude auth failed: run `ant auth login` or set ANTHROPIC_API_KEY")
    except anthropic.RateLimitError:
        raise SystemExit("Rate limited by the Claude API; retry shortly")
    except anthropic.APIStatusError as e:
        raise SystemExit(f"Claude API error {e.status_code}: {e.message}")
    except anthropic.APIConnectionError:
        raise SystemExit("Could not reach the Claude API")
    if resp.stop_reason == "refusal":
        raise SystemExit(f"Request declined: {resp.stop_details.explanation if resp.stop_details else ''}")
    if resp.parsed_output is None:
        raise SystemExit(f"No valid aesthetic returned (stop_reason={resp.stop_reason})")
    a = resp.parsed_output
    if slug:
        a.id = slug
    return a
