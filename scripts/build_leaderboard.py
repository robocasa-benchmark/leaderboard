"""
Aggregate submissions/non_agentic/*.json and submissions/agentic/*.json into Jekyll data for robocasa-web (leaderboard.html).

By default, if ../robocasa-web exists (sibling of this repo), writes:
  robocasa-web/_data/robocasa365_leaderboard.yml
Otherwise writes:
  website/robocasa365_leaderboard.yml
Use --output PATH to override.

`updated_at` in the YAML is the UTC calendar date when this script runs (sync/build time),
not the latest submission JSON `date` field.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from weighted_overall import compute_overall_success

# Static copy on the site (see leaderboard.html "How we evaluate").
BENCHMARK_META = {
    "benchmark_name": "Multi-Task Learning",
    "metric_label": "Average task success rate",
    "evaluation_split": "Pretrain scenes",
    "benchmark_tasks": 50,
    "split_counts": {
        "atomic_seen": 18,
        "composite_seen": 16,
        "composite_unseen": 16,
    },
}

REPO_ROOT = Path(__file__).resolve().parents[1]
ICONS_DIR = REPO_ROOT / "icons"
ICON_EXTENSIONS = (".png", ".svg", ".jpg", ".jpeg", ".webp")

SUBMISSION_MD_BASE_URL = "https://github.com/robocasa-benchmark/leaderboard/blob/main/submissions_md"
SUBMISSION_URL_OVERRIDES = {
    "GR00T N1.6": "https://github.com/robocasa-benchmark/leaderboard/blob/main/submissions_md/gr00t_n1.6_2026_05_14.md",
}


def _default_output_path(repo_root: Path) -> Path:
    sibling = repo_root.parent / "robocasa-web" / "_data" / "robocasa365_leaderboard.yml"
    if sibling.parent.is_dir():
        return sibling
    return repo_root / "website" / "robocasa365_leaderboard.yml"


def _load_existing_policies(out_path: Path) -> list[dict[str, Any]]:
    if not out_path.exists():
        return []
    try:
        with out_path.open("r", encoding="utf-8") as f:
            payload = yaml.safe_load(f) or {}
    except Exception:
        return []
    policies = payload.get("policies", [])
    return policies if isinstance(policies, list) else []


def _real_value(value: Any) -> str | None:
    """A usable identity value: present and not an "N/A" placeholder."""
    if not value:
        return None
    text = str(value)
    if text.strip().upper() in {"N/A", "NA"}:
        return None
    return text


def _candidate_keys(policy: dict[str, Any]) -> list[tuple[str, str]]:
    """Identity keys for a row, most specific first. "N/A" placeholders are skipped."""
    keys = []
    for field in ("checkpoint_url", "code_url", "name"):
        value = _real_value(policy.get(field))
        if value:
            keys.append((field, value))
    return keys


def _shared_url_keys(policies: list[dict[str, Any]]) -> set[tuple[str, str]]:
    """URL keys carried by more than one row, e.g. one harness run with two models."""
    seen: dict[tuple[str, str], int] = {}
    for policy in policies:
        for key in _candidate_keys(policy):
            if key[0] != "name":
                seen[key] = seen.get(key, 0) + 1
    return {key for key, count in seen.items() if count > 1}


def _policy_match_key(
    policy: dict[str, Any], shared: set[tuple[str, str]] = frozenset()
) -> tuple[str, str] | None:
    """
    Match generated rows to existing rows by stable identity.

    Preference order:
      1) checkpoint_url
      2) code_url
      3) name (fallback for legacy rows)

    "N/A" placeholders are skipped: closed-source submissions share them, and a
    shared key would merge two different models into one row. A real URL that
    several rows share (`shared`) is skipped for the same reason.
    """
    for key in _candidate_keys(policy):
        if key not in shared:
            return key
    return None


def _merge_existing_fields(
    generated: dict[str, Any], existing: dict[str, Any]
) -> dict[str, Any]:
    """
    Keep metadata from existing rows (e.g. notes/flags) while letting generated
    values win for freshly computed fields.

    Presentation fields (name / short_name / color) are owned by the
    existing robocasa-web YAML when a matching row is present.
    """
    merged = dict(generated)
    preserve_existing_keys = {"name", "short_name", "color"}

    for key, value in existing.items():
        # type comes from the submission folder, never from a stale site row.
        if key in ("family", "type"):
            continue
        if key not in merged:
            merged[key] = value
        elif merged[key] is None and value is not None:
            merged[key] = value
        elif key in preserve_existing_keys and value not in (None, ""):
            merged[key] = value
    return merged


def _policy_row(data: dict, rank: int) -> dict:
    name = data["model_name"]

    a = float(data["atomic_seen_success"])
    cs = float(data["composite_seen_success"])
    cu = float(data["composite_unseen_success"])
    overall = compute_overall_success(a, cs, cu)
    training_cfg = data.get("training_config", {})
    if not isinstance(training_cfg, dict):
        training_cfg = {}

    training_config_out: dict[str, Any] = {}
    if training_cfg.get("batch_size") is not None:
        training_config_out["batch_size"] = int(training_cfg["batch_size"])
    if training_cfg.get("num_training_steps") is not None:
        num_training_steps = int(training_cfg["num_training_steps"])
        training_config_out["num_training_steps"] = num_training_steps
        training_config_out["num_training_steps_display"] = f"{num_training_steps:,}"

    submission_url = SUBMISSION_URL_OVERRIDES.get(
        data["model_name"],
        f"{SUBMISSION_MD_BASE_URL}/{Path(data['_submission_filename']).stem}.md",
    )

    wandb = data.get("wandb")
    submitter = data.get("submitter")
    row: dict[str, Any] = {
        "rank": rank,
        "name": name,
        "short_name": name,
        "model_type": data.get("model_type"),
        "color": "#64748b",
        "score": overall,
        "atomic_seen": a,
        "composite_seen": cs,
        "composite_unseen": cu,
        "training_config": training_config_out,
        "submission_url": submission_url,
        "code_url": data.get("code_url"),
        "checkpoint_url": data.get("checkpoint_url"),
        "open_source": data.get("open_source", "yes"),
    }
    if data.get("_submission_type") == "agentic":
        # The site filters on `type`; the badge reads "Agent + <base policy type>".
        row["type"] = "agentic"
        model_type = data.get("model_type")
        row["model_type"] = f"Agent + {model_type}" if model_type and model_type not in ("Agent", "Other") else "Agent"
        # The model driving the agent (e.g. the planner LLM) and its reasoning effort.
        for src, dst in (("agent_model", "agent"), ("agent_effort", "agent_effort")):
            if _real_value(data.get(src)):
                row[dst] = data[src]
    if submitter:
        row["submitter"] = submitter
    if data.get("submitter_url"):
        row["submitter_url"] = data["submitter_url"]
    icon = _icon_filename(data["_submission_filename"])
    if icon:
        row["icon"] = icon
        accent = _accent_from_icon(icon)
        if accent:
            row["accent"] = accent
    if wandb:
        row["wandb"] = wandb
    return row


def _icon_filename(submission_filename: str) -> str | None:
    """Icon convention: icons/<submission-json-basename>.<png|svg|jpg|jpeg|webp>."""
    stem = Path(submission_filename).stem
    for ext in ICON_EXTENSIONS:
        if (ICONS_DIR / f"{stem}{ext}").exists():
            return f"{stem}{ext}"
    return None


def _accent_from_icon(icon_filename: str) -> str | None:
    """Derive the accent color from the icon.

    Picks the dominant saturated color; a mostly monochrome mark gets a dark
    neutral. SVGs are read from their fill colors.
    """
    if icon_filename.endswith(".svg"):
        return _accent_from_svg(icon_filename)
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        src = Image.open(ICONS_DIR / icon_filename).convert("RGBA")
    except OSError:
        return None
    white = Image.new("RGBA", src.size, (255, 255, 255, 255))
    im = Image.alpha_composite(white, src).convert("RGB")
    im.thumbnail((64, 64))
    im = im.convert("P", palette=Image.ADAPTIVE, colors=16).convert("RGB")

    from collections import Counter

    best = None  # (saturation-weighted count, (r, g, b))
    dark = 0
    total = 0
    for (r, g, b), n in Counter(im.getdata()).items():
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 242 and mn > 235:  # background / near-white
            continue
        total += n
        sat = mx - mn
        if mx < 90 and sat < 40:
            dark += n
        if sat >= 40:
            weight = sat * n
            if best is None or weight > best[0]:
                best = (weight, (r, g, b))
    if total == 0:
        return None
    if best is None or dark / total > 0.7:
        return "#111111"
    r, g, b = best[1]
    return f"#{r:02x}{g:02x}{b:02x}"


_SVG_COLOR_RE = re.compile(
    r'(?:fill|stop-color)\s*[:=]\s*["\']?\s*'
    r"(#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgb\(\s*[^)]*\))",
    re.IGNORECASE,
)


def _svg_colors(text: str) -> list[tuple[int, int, int]]:
    """Colors from fill / stop-color, as attributes or CSS (hex or rgb(), ints or %)."""
    colors = []
    for value in _SVG_COLOR_RE.findall(text):
        if value.startswith("#"):
            h = value[1:]
            if len(h) == 3:
                h = "".join(c * 2 for c in h)
            colors.append(tuple(int(h[i : i + 2], 16) for i in (0, 2, 4)))
            continue
        parts = [p.strip() for p in value[value.index("(") + 1 : -1].split(",")]
        if len(parts) != 3:
            continue
        try:
            rgb = tuple(
                round(float(p[:-1]) * 2.55) if p.endswith("%") else round(float(p))
                for p in parts
            )
        except ValueError:
            continue
        colors.append(tuple(max(0, min(255, c)) for c in rgb))
    return colors


def _accent_from_svg(icon_filename: str) -> str | None:
    """Pick the most saturated color an SVG icon paints with."""
    try:
        text = (ICONS_DIR / icon_filename).read_text(encoding="utf-8")
    except OSError:
        return None
    best = None  # (saturation, (r, g, b))
    for r, g, b in _svg_colors(text):
        if min(r, g, b) > 235:  # white / background
            continue
        sat = max(r, g, b) - min(r, g, b)
        if best is None or sat > best[0]:
            best = (sat, (r, g, b))
    if best is None:
        return None
    if best[0] < 40:  # monochrome mark
        return "#111111"
    r, g, b = best[1]
    return f"#{r:02x}{g:02x}{b:02x}"


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output YAML path (default: sibling robocasa-web/_data/... or website/...)",
    )
    args = parser.parse_args()
    out_path = args.output or _default_output_path(repo_root)
    existing_policies = [p for p in _load_existing_policies(out_path) if isinstance(p, dict)]

    rows: list[dict] = []

    # Both submission types are ranked together on one leaderboard.
    for submission_type in ("non_agentic", "agentic"):
        for file_path in sorted((repo_root / "submissions" / submission_type).glob("*.json")):
            data = json.loads(file_path.read_text(encoding="utf-8"))
            data["_submission_filename"] = file_path.name
            data["_submission_type"] = submission_type
            rows.append(data)

    def _sort_key(row: dict) -> float:
        return compute_overall_success(
            float(row["atomic_seen_success"]),
            float(row["composite_seen_success"]),
            float(row["composite_unseen_success"]),
        )

    rows.sort(key=_sort_key, reverse=True)

    generated_policies = [_policy_row(data, rank) for rank, data in enumerate(rows, start=1)]

    shared = _shared_url_keys(existing_policies) | _shared_url_keys(generated_policies)
    existing_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for policy in existing_policies:
        key = _policy_match_key(policy, shared)
        if key is not None:
            existing_by_key[key] = policy

    policies: list[dict] = []
    for policy in generated_policies:
        key = _policy_match_key(policy, shared)
        existing = existing_by_key.get(key) if key is not None else None
        if existing is not None:
            policies.append(_merge_existing_fields(policy, existing))
        else:
            policies.append(policy)

    # When the YAML was generated (sync / local build), not max submission date.
    updated_at = datetime.now(timezone.utc).strftime("%m/%d/%Y")

    payload = {
        "updated_at": updated_at,
        **BENCHMARK_META,
        "policies": policies,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        # Quote date so YAML parsers don't treat it as a date literal.
        f.write(f'updated_at: "{updated_at}"\n')
        yaml.dump(
            {k: v for k, v in payload.items() if k != "updated_at"},
            f,
            allow_unicode=True,
            default_flow_style=False,
            sort_keys=False,
            width=120,
        )

    print(f"Wrote {len(policies)} policies to {out_path}")


if __name__ == "__main__":
    main()
