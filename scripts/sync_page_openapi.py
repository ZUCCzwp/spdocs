#!/usr/bin/env python3
"""Generate per-page OpenAPI specs so shared create endpoints match each model page.

Mintlify playground prefill and schema examples come from the bound OpenAPI
operation. POST /v1/images and POST /v1/videos are shared, so each create page
gets a copy of the language spec whose request example and curl match that page.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CREATE_OPENAPI = re.compile(
    r"^openapi:\s*'(?P<spec>[^']+) (?P<method>POST) (?P<path>/v1/(?:images|videos))'\s*$",
    re.M,
)
CURL_BLOCK = re.compile(r"<RequestExample>\s*```bash curl\n(?P<curl>.*?)```", re.S)
CURL_DATA = re.compile(r"--data '(?P<body>\{.*\})'\s*$", re.S)
TITLE = re.compile(r"^title:\s*'(?P<title>.*)'\s*$", re.M)
DESCRIPTION = re.compile(r"^description:\s*'(?P<description>.*)'\s*$", re.M)


def page_spec_path(mdx_path: Path) -> Path:
    rel = mdx_path.relative_to(ROOT)
    slug = "-".join(rel.with_suffix("").parts[2:])
    return ROOT / rel.parts[0] / "api-reference" / "specs" / f"{slug}.json"


def source_spec_path(lang: str) -> Path:
    return ROOT / lang / "api-reference" / "openapi.json"


def parse_page(mdx_path: Path) -> dict:
    text = mdx_path.read_text()
    openapi = CREATE_OPENAPI.search(text)
    if not openapi:
        raise ValueError(f"{mdx_path}: missing create openapi frontmatter")
    curl_match = CURL_BLOCK.search(text)
    if not curl_match:
        raise ValueError(f"{mdx_path}: missing RequestExample curl")
    curl = curl_match.group("curl").rstrip() + "\n"
    data_match = CURL_DATA.search(curl)
    if not data_match:
        raise ValueError(f"{mdx_path}: missing curl --data JSON")
    body = json.loads(data_match.group("body"))
    title_match = TITLE.search(text)
    description_match = DESCRIPTION.search(text)
    return {
        "text": text,
        "method": openapi.group("method").lower(),
        "path": openapi.group("path"),
        "curl": curl,
        "body": body,
        "title": title_match.group("title") if title_match else None,
        "description": description_match.group("description") if description_match else None,
        "spec_path": page_spec_path(mdx_path),
    }


def schema_name_for_path(path: str) -> str:
    return "ImageCreateRequest" if path == "/v1/images" else "VideoCreateRequest"


def build_page_spec(source: dict, page: dict) -> dict:
    spec = copy.deepcopy(source)
    operation = spec["paths"][page["path"]][page["method"]]
    if page["title"]:
        operation["summary"] = page["title"]
    if page["description"]:
        operation["description"] = page["description"]
    content = operation["requestBody"]["content"]["application/json"]
    example_name = str(page["body"]["model"]).replace(".", "_")
    content["examples"] = {
        example_name: {
            "summary": page["body"]["model"],
            "value": page["body"],
        }
    }
    operation["x-codeSamples"] = [
        {
            "lang": "bash",
            "label": "curl",
            "source": page["curl"].rstrip("\n"),
        }
    ]
    schema = spec["components"]["schemas"][schema_name_for_path(page["path"])]
    schema["properties"]["model"]["example"] = page["body"]["model"]
    return spec


def rewrite_frontmatter(mdx_path: Path, page: dict) -> None:
    rel_spec = page["spec_path"].relative_to(ROOT).as_posix()
    new_line = f"openapi: '{rel_spec} POST {page['path']}'"
    updated, count = CREATE_OPENAPI.subn(new_line, page["text"], count=1)
    if count != 1:
        raise ValueError(f"{mdx_path}: failed to rewrite openapi frontmatter")
    if updated != page["text"]:
        mdx_path.write_text(updated)


def iter_create_pages() -> list[Path]:
    pages = []
    for lang in ("zh", "en"):
        for path in sorted((ROOT / lang / "api-reference").rglob("*.mdx")):
            text = path.read_text()
            if CREATE_OPENAPI.search(text):
                pages.append(path)
    return pages


def main() -> None:
    sources = {
        "zh": json.loads(source_spec_path("zh").read_text()),
        "en": json.loads(source_spec_path("en").read_text()),
    }
    written = []
    for mdx_path in iter_create_pages():
        lang = mdx_path.relative_to(ROOT).parts[0]
        page = parse_page(mdx_path)
        spec = build_page_spec(sources[lang], page)
        page["spec_path"].parent.mkdir(parents=True, exist_ok=True)
        page["spec_path"].write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n")
        rewrite_frontmatter(mdx_path, page)
        written.append(page["spec_path"].relative_to(ROOT).as_posix())
    print(f"wrote {len(written)} page specs")
    for item in written:
        print(item)


if __name__ == "__main__":
    main()
