"""Adapters for normalizing Zotero-like exports."""

from __future__ import annotations

from typing import Any


def _as_string(value: Any) -> str:
    return value if isinstance(value, str) else ""


def _as_string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _normalize_tags(raw_tags: Any) -> list[str]:
    if not isinstance(raw_tags, list):
        return []
    tags: list[str] = []
    for tag in raw_tags:
        if isinstance(tag, str):
            tags.append(tag)
        elif isinstance(tag, dict) and isinstance(tag.get("tag"), str):
            tags.append(tag["tag"])
        elif isinstance(tag, dict) and isinstance(tag.get("name"), str):
            tags.append(tag["name"])
    return tags


def _normalize_annotation(raw_annotation: Any) -> dict[str, Any] | None:
    if isinstance(raw_annotation, str):
        text = raw_annotation
        page = None
        annotation_type = ""
    elif isinstance(raw_annotation, dict):
        text = (
            raw_annotation.get("text")
            or raw_annotation.get("annotationText")
            or raw_annotation.get("comment")
            or raw_annotation.get("note")
            or ""
        )
        page = raw_annotation.get("page") or raw_annotation.get("pageLabel")
        annotation_type = (
            raw_annotation.get("type")
            or raw_annotation.get("annotationType")
            or raw_annotation.get("kind")
            or ""
        )
    else:
        return None

    if not isinstance(text, str) or not text:
        return None

    return {
        "text": text,
        "page": page,
        "type": annotation_type if isinstance(annotation_type, str) else "",
    }


def normalize_zotero_item(raw_item: dict[str, Any]) -> dict[str, Any]:
    """Convert Zotero-ish input into the required normalized structure."""
    data = raw_item.get("data", raw_item)
    if not isinstance(data, dict):
        data = {}

    title = _as_string(data.get("title") or raw_item.get("title"))
    abstract = _as_string(
        data.get("abstract")
        or data.get("abstractNote")
        or raw_item.get("abstract")
        or raw_item.get("abstractNote")
    )

    notes = _as_string_list(raw_item.get("notes") or data.get("notes"))
    raw_annotations = raw_item.get("annotations") or data.get("annotations") or []
    annotations = [
        annotation
        for annotation in (_normalize_annotation(item) for item in raw_annotations)
        if annotation is not None
    ]
    tags = _normalize_tags(raw_item.get("tags") or data.get("tags"))

    return {
        "title": title,
        "abstract": abstract,
        "notes": notes,
        "annotations": annotations,
        "tags": tags,
    }
