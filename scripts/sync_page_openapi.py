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
        "lang": mdx_path.relative_to(ROOT).parts[0],
        "slug": page_spec_path(mdx_path).stem,
        "text": text,
        "method": openapi.group("method").lower(),
        "path": openapi.group("path"),
        "curl": curl,
        "body": body,
        "title": title_match.group("title") if title_match else None,
        "description": description_match.group("description") if description_match else None,
        "spec_path": page_spec_path(mdx_path),
    }


MUSE_V2_FIELD_DESCRIPTIONS = {
    "zh": {
        "model": "muse-video-v2（或别名 muse-video-2 / muse-videos-2 / muse-videos-v2，及显式分辨率名 muse-video-v2-720p / muse-video-v2-1080p）",
        "prompt": "生成描述，不能为空",
        "duration": "仅支持 5、6、7、8、9、10、15、20、30、40、50、60 秒；默认 10；字符串亦可（如 \"15\"）",
        "seconds": "duration 别名",
        "aspect_ratio": "16:9 / 9:16 / 1:1 / 4:3 / 3:4 / 21:9",
        "ratio": "aspect_ratio 别名",
        "orientation": "portrait / vertical 为 9:16，landscape / horizontal 为 16:9",
        "size": "比例，或 1280x720 / 1920x1080 / 720x1280 / 1080x1920",
        "resolution": "720p（默认，可写 720）或 1080p（可写 1080）；model 以 -1080p 结尾且省略本字段时自动取 1080p",
        "first_image": "首帧 URL（公网 https://）；与参考素材互斥",
        "first_image_url": "first_image 别名",
        "last_image": "尾帧 URL（公网 https://）；必须同时有首帧",
        "last_image_url": "last_image 别名；必须同时有首帧",
        "first_last_frame": "为 true 时将 images 前 1～2 张作为首帧、尾帧（与参考素材互斥）",
        "images": "参考图 URL，最多 20 张；与首尾帧互斥",
        "reference_images": "images 别名，最多 20 张",
        "image_urls": "images 别名，最多 20 张",
        "reference_image_urls": "images 别名，最多 20 张",
        "videos": "参考视频 URL，最多 5 段；与首尾帧互斥",
        "reference_videos": "videos 别名，最多 5 段",
        "video_urls": "videos 别名，最多 5 段",
        "audios": "参考音频 URL，最多 5 段；与首尾帧互斥",
        "reference_audios": "audios 别名，最多 5 段",
        "smart_queue": "为 true 时，近期成功率过低会先保持 queued，恢复后再提交（最长约 2 小时）",
    },
    "en": {
        "model": "muse-video-v2 (or aliases muse-video-2 / muse-videos-2 / muse-videos-v2, or explicit tier names muse-video-v2-720p / muse-video-v2-1080p)",
        "prompt": "Generation prompt (non-empty)",
        "duration": "One of 5, 6, 7, 8, 9, 10, 15, 20, 30, 40, 50, 60 seconds; default 10; string values such as \"15\" are accepted",
        "seconds": "Alias of duration",
        "aspect_ratio": "16:9 / 9:16 / 1:1 / 4:3 / 3:4 / 21:9",
        "ratio": "Alias of aspect_ratio",
        "orientation": "portrait / vertical -> 9:16; landscape / horizontal -> 16:9",
        "size": "Aspect ratio, or 1280x720 / 1920x1080 / 720x1280 / 1080x1920",
        "resolution": "720p (default, or 720) or 1080p (or 1080); defaults to 1080p when omitted and model ends with -1080p",
        "first_image": "First-frame public https:// URL; mutually exclusive with reference media",
        "first_image_url": "Alias of first_image",
        "last_image": "Last-frame public https:// URL; requires first_image",
        "last_image_url": "Alias of last_image; requires first_image",
        "first_last_frame": "When true, the first 1–2 images are used as first and last frames (mutually exclusive with references)",
        "images": "Reference image URLs, max 20; mutually exclusive with first/last frames",
        "reference_images": "Alias of images, max 20",
        "image_urls": "Alias of images, max 20",
        "reference_image_urls": "Alias of images, max 20",
        "videos": "Reference video URLs, max 5; mutually exclusive with first/last frames",
        "reference_videos": "Alias of videos, max 5",
        "video_urls": "Alias of videos, max 5",
        "audios": "Reference audio URLs, max 5; mutually exclusive with first/last frames",
        "reference_audios": "Alias of audios, max 5",
        "smart_queue": "When true, a very low recent success rate keeps the task queued until recovery (up to about 2 hours)",
    },
}


def tailor_muse_v2_schema(schema: dict, lang: str) -> None:
    """Restrict muse-create-v2 VideoCreateRequest to fields actually supported by muse-video-v2."""
    uri_array = {"type": "array", "items": {"type": "string", "format": "uri"}}
    int_or_str = {"oneOf": [{"type": "integer"}, {"type": "string"}]}
    templates = {
        "model": {"type": "string", "example": "muse-video-v2"},
        "prompt": {"type": "string"},
        "duration": copy.deepcopy(int_or_str),
        "seconds": copy.deepcopy(int_or_str),
        "aspect_ratio": {"type": "string"},
        "ratio": {"type": "string"},
        "orientation": {"type": "string"},
        "size": {"type": "string"},
        "resolution": {"type": "string"},
        "first_image": {"type": "string", "format": "uri"},
        "first_image_url": {"type": "string", "format": "uri"},
        "last_image": {"type": "string", "format": "uri"},
        "last_image_url": {"type": "string", "format": "uri"},
        "first_last_frame": {"type": "boolean"},
        "images": copy.deepcopy(uri_array),
        "reference_images": copy.deepcopy(uri_array),
        "image_urls": copy.deepcopy(uri_array),
        "reference_image_urls": copy.deepcopy(uri_array),
        "videos": copy.deepcopy(uri_array),
        "reference_videos": copy.deepcopy(uri_array),
        "video_urls": copy.deepcopy(uri_array),
        "audios": copy.deepcopy(uri_array),
        "reference_audios": copy.deepcopy(uri_array),
        "smart_queue": {"type": "boolean", "default": False},
    }
    descriptions = MUSE_V2_FIELD_DESCRIPTIONS[lang]
    props = {}
    for key, prop in templates.items():
        prop["description"] = descriptions[key]
        props[key] = prop
    schema["required"] = ["model", "prompt"]
    schema["properties"] = props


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
    if page.get("slug") == "muse-create-v2":
        tailor_muse_v2_schema(schema, page["lang"])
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
