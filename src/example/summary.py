"""Builds the request an app would send to a model, using only pinned values.

No network call is made here. A real app would pass `request` to its model client.
"""
from aipins.pins import load_manifest, load_prompt


def build_request(ticket_text: str) -> dict:
    manifest = load_manifest()
    model = manifest["models"]["summarizer"]
    return {
        "model": model["id"],
        "system": load_prompt("summarize"),
        "user": ticket_text,
    }
