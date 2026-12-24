#!/usr/bin/env python3
"""Sync model capabilities from https://sigrunai.com/v1/model/catalog into snippets/ModelCapabilitiesTable.jsx."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
from datetime import datetime, timezone

CATALOG_URL = "https://sigrunai.com/v1/model/catalog"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_JSX = ROOT / "snippets" / "ModelCapabilitiesTable.jsx"

FALLBACK_SPEC_MODELS = {
    "seedance-20-create-dl.json": ["sd2-720p-dl"],
    "seedance-26-create-ac.json": ["seedance2.6-ac"],
    "seedance-26-create-flash-ac.json": ["seedance2.6-flash-ac"],
}

EXACT_DOC_MAP = {
    # Videos
    "muse-video": "api-reference/muse/create",
    "muse-video-v2": "api-reference/muse/create-v2",
    "omni": "api-reference/gemini-omni/create",
    "omni-1.2": "api-reference/gemini-omni/create-1.2",
    "minimax-h3": "api-reference/minimax-h3/create",
    "minimax-h3-max": "api-reference/minimax-h3/create",
    "wan3-ac": "api-reference/wan/create-ac",
    "veo3.1-lite": "api-reference/veo/create",
    "veo3.1-lite-hd": "api-reference/veo/create",
    "seedance2.0-mini-ac": "api-reference/seedance/20/create-mini-720p",
    "seedance2.0-fast": "api-reference/seedance/20/create-fast",
    "seedance2.0-fast-ac": "api-reference/seedance/20/create-fast-ac",
    "seedance2.5": "api-reference/seedance/25/create",
    "seedance2.5-ac": "api-reference/seedance/25/create-720p-ac",
    "seedance2.5-flash-ac": "api-reference/seedance/25/create-flash-ac",
    "seedance2.6": "api-reference/seedance/26/create",
    "seedance2.6-flash": "api-reference/seedance/26/create-flash",
    "seedance2.6-ac": "api-reference/seedance/26/create-ac",
    "seedance2.6-flash-ac": "api-reference/seedance/26/create-flash-ac",
    "sd2-720p-dl": "api-reference/seedance/20/create-dl",
    "happywan": "api-reference/happywan/create",
    "pixverse-v7": "api-reference/pixverse/create",
    "kling-4.0": "api-reference/kling40/create",
    "kling-4.5": "api-reference/kling45/create",
    "magi-2": "api-reference/magi-2/create",
    "grok-imagine-video": "api-reference/grok/create",
    # Images
    "gpt-image-2": "api-reference/images/create",
    "gpt-image-2-sync": "api-reference/images/create",
    "gpt-image-2.5": "api-reference/images/gpt-image-2.5",
    "gpt-image-2.6": "api-reference/images/gpt-image-2.6",
    "gpt-image-2.6-flare": "api-reference/images/gpt-image-2.6-flare",
    "gpt-image-2.6-sunburst": "api-reference/images/gpt-image-2.6-sunburst",
    "nano-banana-2": "api-reference/images/nano-banana",
    "nano-banana-2.1": "api-reference/images/nano-banana",
    "nano-banana-pro": "api-reference/images/nano-banana",
    "nano-banana-3": "api-reference/images/nano-banana-3",
    "seedream-5.5": "api-reference/images/seedream-5.5",
    "muse-image": "api-reference/images/muse-image",
    "midjourney-v9": "api-reference/images/midjourney-v9",
}


def resolve_doc_path(model_name: str, model_type: str) -> str:
    key = model_name.strip().lower()
    if key in EXACT_DOC_MAP:
        return EXACT_DOC_MAP[key]
    if key.startswith("wan3.0-prime"):
        return "api-reference/wan/create-prime"
    if key.startswith("wan3"):
        return "api-reference/wan/create"
    if key.startswith("grok"):
        return "api-reference/grok/create"
    if "image" in model_type:
        return "api-reference/images/create"
    return "api-reference/common/model-catalog"


def format_durations(durations: list[int] | None) -> str:
    if not durations:
        return "—"
    nums = sorted(set(int(x) for x in durations))
    if len(nums) == 1:
        return f"{nums[0]}s"
    if nums == list(range(nums[0], nums[-1] + 1)):
        return f"{nums[0]}–{nums[-1]}s"
    if len(nums) <= 8:
        return ", ".join(f"{n}s" for n in nums)
    return f"{nums[0]}–{nums[-1]}s ({len(nums)} 档)"


def format_price(item: dict) -> str:
    prices = []
    if (p := item.get("unit_price")) and p > 0:
        prices.append(float(p))
    for b in item.get("billings") or []:
        if (bp := b.get("unit_price")) and bp > 0:
            prices.append(float(bp))
    if not prices:
        return "—"
    lo, hi = min(prices), max(prices)
    fmt = lambda v: f"{v:g}"
    unit = "积分/s" if item.get("price_mode") == "per_second" else "积分/次"
    if abs(lo - hi) < 1e-9:
        return f"{fmt(lo)} {unit}"
    return f"{fmt(lo)}–{fmt(hi)} {unit}"


def fetch_catalog(url: str) -> list[dict]:
    out = subprocess.check_output(
        ["curl", "-sS", "-f", url],
        text=True,
        timeout=30,
    )
    data = json.loads(out)
    return data.get("data", {}).get("list", [])


def build_rows(items: list[dict]) -> list[dict]:
    rows = []
    for item in items:
        model_name = (item.get("model_name") or "").strip()
        if not model_name:
            continue
        mtype = (item.get("model_type") or "").strip().lower()
        kind = "image" if "image" in mtype else "video"
        caps = item.get("capabilities") or {}
        resolutions = caps.get("resolutions") or []
        ratios = caps.get("ratios") or []
        durations = caps.get("durations") or []
        rows.append(
            {
                "id": model_name,
                "name": (item.get("display_name") or model_name).strip(),
                "kind": kind,
                "docPath": resolve_doc_path(model_name, mtype),
                "priceMode": item.get("price_mode") or "per_task",
                "price": format_price(item),
                "resolutions": resolutions,
                "ratios": ratios,
                "durationText": format_durations(durations),
                "refImages": int(caps.get("ref_images") or 0),
                "refVideos": int(caps.get("ref_videos") or 0),
                "refAudios": int(caps.get("ref_audios") or 0),
                "supportsFrames": bool(caps.get("supports_frames")),
                "remark": (item.get("remark") or "").strip(),
            }
        )
    return rows


JSX_TEMPLATE = """import {{ useMemo, useState }} from 'react';

export const CATALOG_UPDATED_AT = __UPDATED_AT__;
export const CATALOG_MODELS = __CATALOG_JSON__;

export function ModelCapabilitiesTable({{ locale = 'zh' }}) {{
  const zh = locale !== 'en';
  const [tab, setTab] = useState('video');
  const [query, setQuery] = useState('');

  const counts = useMemo(() => {{
    let video = 0;
    let image = 0;
    for (const m of CATALOG_MODELS) {{
      if (m.kind === 'image') image += 1;
      else video += 1;
    }}
    return {{ video, image }};
  }}, []);

  const filtered = useMemo(() => {{
    const q = query.trim().toLowerCase();
    return CATALOG_MODELS.filter((m) => {{
      if (m.kind !== tab) return false;
      if (!q) return true;
      const hay = [
        m.id,
        m.name,
        m.remark,
        m.durationText,
        ...(m.resolutions || []),
        ...(m.ratios || []),
      ]
        .join(' ')
        .toLowerCase();
      return hay.includes(q);
    }});
  }}, [tab, query]);

  const prefix = zh ? '/zh' : '/en';

  return (
    <div className="my-4 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="inline-flex rounded-lg border border-zinc-200 dark:border-zinc-800 p-1 bg-zinc-50 dark:bg-zinc-900">
          <button
            type="button"
            onClick={{() => setTab('video')}}
            className={{`px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${{
              tab === 'video'
                ? 'bg-white dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100 shadow-sm'
                : 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'
            }}`}}
          >
            {{zh ? `视频模型 (${{counts.video}})` : `Video Models (${{counts.video}})`}}
          </button>
          <button
            type="button"
            onClick={{() => setTab('image')}}
            className={{`px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${{
              tab === 'image'
                ? 'bg-white dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100 shadow-sm'
                : 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'
            }}`}}
          >
            {{zh ? `图片模型 (${{counts.image}})` : `Image Models (${{counts.image}})`}}
          </button>
        </div>

        <input
          type="search"
          value={{query}}
          onChange={{(e) => setQuery(e.target.value)}}
          placeholder={{zh ? '搜索模型 ID、分辨率、说明…' : 'Search model ID, resolution, notes…'}}
          className="w-full sm:w-72 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-3 py-1.5 text-sm text-zinc-900 dark:text-zinc-100 placeholder-zinc-400 focus:outline-none focus:ring-2 focus:ring-emerald-500/40"
        />
      </div>

      <div className="overflow-x-auto rounded-xl border border-zinc-200 dark:border-zinc-800">
        <table className="w-full text-left text-sm border-collapse">
          <thead className="bg-zinc-50 dark:bg-zinc-900/70 text-zinc-600 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
            <tr>
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{{zh ? '模型 ID' : 'Model ID'}}</th>
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{{zh ? '分辨率' : 'Resolution'}}</th>
              {{tab === 'video' && (
                <th className="py-2.5 px-3 font-medium whitespace-nowrap">{{zh ? '时长' : 'Duration'}}</th>
              )}}
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{{zh ? '比例' : 'Ratios'}}</th>
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{{zh ? '素材上限' : 'Ref Limits'}}</th>
              {{tab === 'video' && (
                <th className="py-2.5 px-3 font-medium whitespace-nowrap">{{zh ? '首尾帧' : 'Frames'}}</th>
              )}}
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{{zh ? '参考单价（积分）' : 'Unit Price (Credits)'}}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-200 dark:divide-zinc-800">
            {{filtered.length === 0 ? (
              <tr>
                <td
                  colSpan={{tab === 'video' ? 7 : 5}}
                  className="py-8 text-center text-zinc-500 dark:text-zinc-400"
                >
                  {{zh ? '没有匹配的模型' : 'No matching models'}}
                </td>
              </tr>
            ) : (
              filtered.map((m) => {{
                const refs = [];
                if (m.refImages > 0) refs.push(zh ? `图 ≤ ${{m.refImages}}` : `Img ≤ ${{m.refImages}}`);
                if (tab === 'video' && m.refVideos > 0) refs.push(zh ? `视 ≤ ${{m.refVideos}}` : `Vid ≤ ${{m.refVideos}}`);
                if (tab === 'video' && m.refAudios > 0) refs.push(zh ? `音 ≤ ${{m.refAudios}}` : `Aud ≤ ${{m.refAudios}}`);
                const refText = refs.length ? refs.join(' / ') : (zh ? '不支持' : 'None');
                const priceText = zh
                  ? m.price
                  : m.price.replace('积分/次', 'credits/task').replace('积分/s', 'credits/s');

                return (
                  <tr key={{m.id}} className="hover:bg-zinc-50/70 dark:hover:bg-zinc-900/40">
                    <td className="py-2.5 px-3 align-top">
                      <a
                        href={{`${{prefix}}/${{m.docPath}}`}}
                        className="font-mono text-xs font-semibold text-emerald-600 dark:text-emerald-400 hover:underline"
                      >
                        {{m.id}}
                      </a>
                      {{m.name && m.name !== m.id && (
                        <div className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">{{m.name}}</div>
                      )}}
                    </td>
                    <td className="py-2.5 px-3 align-top text-xs text-zinc-700 dark:text-zinc-300">
                      {{m.resolutions && m.resolutions.length ? m.resolutions.join(' / ') : '—'}}
                    </td>
                    {{tab === 'video' && (
                      <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap text-zinc-700 dark:text-zinc-300">
                        {{m.durationText || '—'}}
                      </td>
                    )}}
                    <td className="py-2.5 px-3 align-top text-xs text-zinc-700 dark:text-zinc-300">
                      {{m.ratios && m.ratios.length ? m.ratios.join(' / ') : '—'}}
                    </td>
                    <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap text-zinc-700 dark:text-zinc-300">
                      {{refText}}
                    </td>
                    {{tab === 'video' && (
                      <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap text-zinc-700 dark:text-zinc-300">
                        {{m.supportsFrames ? (zh ? '支持' : 'Yes') : (zh ? '不支持' : 'No')}}
                      </td>
                    )}}
                    <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap font-mono text-zinc-700 dark:text-zinc-300">
                      {{priceText}}
                    </td>
                  </tr>
                );
              }})
            )}}
          </tbody>
        </table>
      </div>

      <div className="text-xs text-zinc-500 dark:text-zinc-400">
        {{zh
          ? `数据来源：/v1/model/catalog（同步时间：${{CATALOG_UPDATED_AT}}）。参考单价单位为平台「积分」（非人民币）；若账户配置了专属价格，实际扣费以接口返回的 cost 为准。点击模型 ID 可跳转至对应接口文档。`
          : `Source: /v1/model/catalog (synced at ${{CATALOG_UPDATED_AT}}). Unit prices are in platform Credits (not CNY); actual billing follows the cost field returned by the API. Click any Model ID to open its API reference.`}}
      </div>
    </div>
  );
}}

export function ModelLimitsCard({{ model, models, locale = 'zh' }}) {{
  const zh = locale !== 'en';
  const wanted = useMemo(() => {{
    const list = Array.isArray(models) ? models : model ? [model] : [];
    return list.map((s) => String(s).trim().toLowerCase()).filter(Boolean);
  }}, [model, models]);

  const matched = useMemo(
    () => CATALOG_MODELS.filter((m) => wanted.includes(m.id.toLowerCase())),
    [wanted],
  );

  if (matched.length === 0) return null;
  const isVideo = matched.some((m) => m.kind === 'video');

  return (
    <div className="my-4 rounded-xl border border-zinc-200 dark:border-zinc-800 overflow-hidden">
      <div className="flex items-center justify-between px-3 py-2 bg-zinc-50 dark:bg-zinc-900/70 border-b border-zinc-200 dark:border-zinc-800 text-xs text-zinc-600 dark:text-zinc-400">
        <span className="font-medium text-zinc-800 dark:text-zinc-200">
          {{zh ? '当前线上参数限制与参考单价（实时同步自 /v1/model/catalog）' : 'Live Parameter Limits & Unit Price (synced from /v1/model/catalog)'}}
        </span>
        <span>{{CATALOG_UPDATED_AT}}</span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs border-collapse">
          <thead className="bg-zinc-50/60 dark:bg-zinc-900/40 text-zinc-500 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
            <tr>
              <th className="py-2 px-3 font-medium whitespace-nowrap">{{zh ? '模型 ID' : 'Model ID'}}</th>
              <th className="py-2 px-3 font-medium whitespace-nowrap">{{zh ? '分辨率' : 'Resolution'}}</th>
              {{isVideo && <th className="py-2 px-3 font-medium whitespace-nowrap">{{zh ? '时长' : 'Duration'}}</th>}}
              <th className="py-2 px-3 font-medium whitespace-nowrap">{{zh ? '比例' : 'Ratios'}}</th>
              <th className="py-2 px-3 font-medium whitespace-nowrap">{{zh ? '素材上限' : 'Ref Limits'}}</th>
              {{isVideo && <th className="py-2 px-3 font-medium whitespace-nowrap">{{zh ? '首尾帧' : 'Frames'}}</th>}}
              <th className="py-2 px-3 font-medium whitespace-nowrap">{{zh ? '参考单价（积分）' : 'Unit Price (Credits)'}}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-200 dark:divide-zinc-800">
            {{matched.map((m) => {{
              const refs = [];
              if (m.refImages > 0) refs.push(zh ? `图 ≤ ${{m.refImages}}` : `Img ≤ ${{m.refImages}}`);
              if (m.kind === 'video' && m.refVideos > 0) refs.push(zh ? `视 ≤ ${{m.refVideos}}` : `Vid ≤ ${{m.refVideos}}`);
              if (m.kind === 'video' && m.refAudios > 0) refs.push(zh ? `音 ≤ ${{m.refAudios}}` : `Aud ≤ ${{m.refAudios}}`);
              const refText = refs.length ? refs.join(' / ') : (zh ? '不支持' : 'None');
              const priceText = zh
                ? m.price
                : m.price.replace('积分/次', 'credits/task').replace('积分/s', 'credits/s');
              return (
                <tr key={{m.id}}>
                  <td className="py-2 px-3 font-mono font-semibold text-zinc-900 dark:text-zinc-100 whitespace-nowrap">{{m.id}}</td>
                  <td className="py-2 px-3 text-zinc-700 dark:text-zinc-300">
                    {{m.resolutions?.length ? (
                      <div className="flex flex-wrap gap-1 min-w-[72px]">
                        {{m.resolutions.map((r) => (
                          <span key={{r}} className="inline-block px-1.5 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 font-mono whitespace-nowrap">{{r}}</span>
                        ))}}
                      </div>
                    ) : '—'}}
                  </td>
                  {{isVideo && <td className="py-2 px-3 whitespace-nowrap text-zinc-700 dark:text-zinc-300">{{m.durationText || '—'}}</td>}}
                  <td className="py-2 px-3 text-zinc-700 dark:text-zinc-300">
                    {{m.ratios?.length ? (
                      <div className="flex flex-wrap gap-1 min-w-[160px]">
                        {{m.ratios.map((r) => (
                          <span key={{r}} className="inline-block px-1.5 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 font-mono whitespace-nowrap">{{r}}</span>
                        ))}}
                      </div>
                    ) : '—'}}
                  </td>
                  <td className="py-2 px-3 whitespace-nowrap text-zinc-700 dark:text-zinc-300">{{refText}}</td>
                  {{isVideo && <td className="py-2 px-3 whitespace-nowrap text-zinc-700 dark:text-zinc-300">{{m.supportsFrames ? (zh ? '支持' : 'Yes') : (zh ? '不支持' : 'No')}}</td>}}
                  <td className="py-2 px-3 whitespace-nowrap font-mono text-zinc-700 dark:text-zinc-300">{{priceText}}</td>
                </tr>
              );
            }})}}
          </tbody>
        </table>
      </div>
    </div>
  );
}}
"""


def _union_ordered(lists: list[list]) -> list:
    seen = set()
    out = []
    for lst in lists:
        for v in lst or []:
            key = str(v).lower()
            if key not in seen:
                seen.add(key)
                out.append(v)
    return out


def _build_tailored_request_schema(
    matched: list[dict],
    is_video: bool,
    zh: bool,
) -> tuple[dict, dict, list[str]]:
    model_ids = [m["model_name"] for m in matched]
    caps_list = [m.get("capabilities") or {} for m in matched]
    resolutions = _union_ordered([c.get("resolutions") for c in caps_list])
    ratios = _union_ordered([c.get("ratios") for c in caps_list])
    durations = sorted(set(int(d) for c in caps_list for d in (c.get("durations") or [])))
    max_img = max((int(c.get("ref_images") or 0) for c in caps_list), default=0)
    max_vid = max((int(c.get("ref_videos") or 0) for c in caps_list), default=0)
    max_aud = max((int(c.get("ref_audios") or 0) for c in caps_list), default=0)
    supports_frames = any(bool(c.get("supports_frames")) for c in caps_list)

    price_parts = [f"`{m['model_name']}`: {format_price(m)}" for m in matched]
    if not zh:
        price_parts = [
            p.replace("积分/次", "credits/task").replace("积分/s", "credits/s")
            for p in price_parts
        ]
    price_note = "；".join(price_parts) if zh else "; ".join(price_parts)

    props: dict = {}
    props["model"] = {
        "type": "string",
        "enum": model_ids,
        "description": (
            f"模型 ID。参考单价：{price_note}" if zh else f"Model ID. Live unit price: {price_note}"
        ),
        "example": model_ids[0],
    }

    prompt_desc = "生成提示词" if zh else "Generation prompt"
    required = ["model"]
    if is_video and supports_frames:
        prompt_desc = (
            "生成提示词（纯文生视频必填，仅首帧时可省略）"
            if zh
            else "Generation prompt (required for text-to-video; optional with first_image)"
        )
    else:
        required.append("prompt")
    props["prompt"] = {
        "type": "string",
        "description": prompt_desc,
        "example": (
            "海边日落，镜头缓慢推进，金色阳光洒在海面上"
            if (is_video and zh)
            else "Sunset over the ocean, slow camera push-in, golden light"
            if is_video
            else "极简产品静物，白色背景，柔光"
            if zh
            else "Minimal product still life, white background, soft light"
        ),
    }

    if is_video:
        if durations:
            is_contiguous = durations == list(range(durations[0], durations[-1] + 1))
            dur_schema: dict = {"type": "integer"}
            if is_contiguous and len(durations) > 2:
                dur_schema["minimum"] = durations[0]
                dur_schema["maximum"] = durations[-1]
                dur_schema["description"] = (
                    f"视频时长（秒），支持 {durations[0]}–{durations[-1]} 秒"
                    if zh
                    else f"Duration in seconds ({durations[0]}–{durations[-1]})"
                )
            else:
                dur_schema["enum"] = durations
                dur_schema["description"] = (
                    f"视频时长（秒），支持 {', '.join(str(x) for x in durations)} 秒"
                    if zh
                    else f"Duration in seconds ({', '.join(str(x) for x in durations)})"
                )
            dur_schema["example"] = durations[0]
            props["duration"] = dur_schema
        if ratios:
            props["aspect_ratio"] = {
                "type": "string",
                "enum": ratios,
                "description": (
                    f"画面比例，支持 {' / '.join(ratios)}"
                    if zh
                    else f"Aspect ratio ({' / '.join(ratios)})"
                ),
                "example": "16:9" if "16:9" in ratios else ratios[0],
            }
        if resolutions:
            props["resolution"] = {
                "type": "string",
                "enum": resolutions,
                "description": (
                    f"分辨率，支持 {' / '.join(resolutions)}"
                    if zh
                    else f"Resolution ({' / '.join(resolutions)})"
                ),
                "example": resolutions[0],
            }
        if supports_frames:
            props["first_image"] = {
                "type": "string",
                "format": "uri",
                "description": "首帧图片公网 https:// URL" if zh else "First-frame public https:// URL",
            }
            props["last_image"] = {
                "type": "string",
                "format": "uri",
                "description": (
                    "尾帧图片公网 https:// URL（需同时传入 first_image）"
                    if zh
                    else "Last-frame public https:// URL (requires first_image)"
                ),
            }
        if max_img > 0:
            props["images"] = {
                "type": "array",
                "items": {"type": "string", "format": "uri"},
                "maxItems": max_img,
                "description": (
                    f"参考图 URL 数组，最多 {max_img} 张"
                    if zh
                    else f"Reference image URLs, max {max_img}"
                ),
            }
        if max_vid > 0:
            props["videos"] = {
                "type": "array",
                "items": {"type": "string", "format": "uri"},
                "maxItems": max_vid,
                "description": (
                    f"参考视频 URL 数组，最多 {max_vid} 个"
                    if zh
                    else f"Reference video URLs, max {max_vid}"
                ),
            }
        if max_aud > 0:
            props["audios"] = {
                "type": "array",
                "items": {"type": "string", "format": "uri"},
                "maxItems": max_aud,
                "description": (
                    f"参考音频 URL 数组，最多 {max_aud} 段"
                    if zh
                    else f"Reference audio URLs, max {max_aud}"
                ),
            }
        props["negative_prompt"] = {
            "type": "string",
            "description": "可选。不希望出现的内容" if zh else "Optional content to avoid",
        }
        props["smart_queue"] = {
            "type": "boolean",
            "default": False,
            "description": (
                "可选。为 true 时近期成功率过低会先保持 queued 等待恢复后提交"
                if zh
                else "Optional. Keep queued during low success rate and submit after recovery"
            ),
        }
        example: dict = {
            "model": model_ids[0],
            "prompt": props["prompt"]["example"],
        }
        if "duration" in props:
            example["duration"] = props["duration"]["example"]
        if "aspect_ratio" in props:
            example["aspect_ratio"] = props["aspect_ratio"]["example"]
        if "resolution" in props:
            example["resolution"] = props["resolution"]["example"]
    else:
        if resolutions:
            props["resolution"] = {
                "type": "string",
                "enum": resolutions,
                "description": (
                    f"分辨率，支持 {' / '.join(resolutions)}"
                    if zh
                    else f"Resolution ({' / '.join(resolutions)})"
                ),
                "example": resolutions[0],
            }
        if ratios:
            props["ratio"] = {
                "type": "string",
                "enum": ratios,
                "description": (
                    f"画面比例，支持 {' / '.join(ratios)}"
                    if zh
                    else f"Aspect ratio ({' / '.join(ratios)})"
                ),
                "example": "1:1" if "1:1" in ratios else ratios[0],
            }
        if any(mid.startswith("gpt-image-2.6") for mid in model_ids):
            props["quality"] = {
                "type": "string",
                "enum": ["auto", "low", "medium", "high", "xhigh", "max"],
                "default": "auto",
                "description": "画质档位，默认 auto" if zh else "Quality tier, default auto",
                "example": "medium",
            }
            props["output_format"] = {
                "type": "string",
                "enum": ["png", "jpeg", "webp", "svg", "gif"],
                "description": (
                    "输出格式（jpg 按 jpeg 处理；svg/gif 不能带参考图，gif 比例仅支持 auto 或省略）"
                    if zh
                    else "Output format (svg/gif do not accept reference images; gif ratio must be omitted or auto)"
                ),
            }
            props["size"] = {
                "type": "string",
                "description": (
                    "ratio 别名；不接受像素尺寸（如 1024x1024）"
                    if zh
                    else "Alias of ratio; pixel dimensions such as 1024x1024 are not accepted"
                ),
            }
        elif any(mid.startswith("gpt-image-2") for mid in model_ids):
            props["quality"] = {
                "type": "string",
                "enum": ["low", "medium", "high"],
                "description": "画质档位" if zh else "Quality tier",
                "example": "medium",
            }
            props["output_format"] = {
                "type": "string",
                "enum": ["png", "jpeg", "webp"],
                "description": "输出图片格式" if zh else "Output image format",
            }
        if max_img > 0:
            props["images"] = {
                "type": "array",
                "items": {"type": "string", "format": "uri"},
                "maxItems": max_img,
                "description": (
                    f"参考图 URL 数组，最多 {max_img} 张"
                    if zh
                    else f"Reference image URLs, max {max_img}"
                ),
            }
        if "midjourney-v9" in model_ids:
            props["operation"] = {
                "type": "string",
                "description": (
                    "Midjourney 动作名，默认 imagine（支持 blend / describe / upscale / variation / reroll / remix 等）"
                    if zh
                    else "Midjourney action, default imagine"
                ),
                "example": "imagine",
            }
            props["stylize"] = {"type": "integer", "description": "风格化强度" if zh else "Stylize value"}
            props["chaos"] = {"type": "integer", "description": "多样性参数" if zh else "Chaos value"}
            props["seed"] = {"type": "integer", "description": "随机种子" if zh else "Random seed"}
            props["no"] = {"type": "string", "description": "排除元素" if zh else "Negative terms"}
        props["n"] = {
            "type": "integer",
            "minimum": 1,
            "maximum": 4,
            "default": 1,
            "description": "生成数量" if zh else "Number of images",
        }
        props["smart_queue"] = {
            "type": "boolean",
            "default": False,
            "description": (
                "可选。为 true 时近期成功率过低会先保持 queued 等待恢复后提交"
                if zh
                else "Optional. Keep queued during low success rate and submit after recovery"
            ),
        }
        example = {
            "model": model_ids[0],
            "prompt": props["prompt"]["example"],
        }
        if "ratio" in props:
            example["ratio"] = props["ratio"]["example"]
        if "resolution" in props:
            example["resolution"] = props["resolution"]["example"]

    schema = {
        "type": "object",
        "required": required,
        "properties": props,
    }
    return schema, example, model_ids


def _extract_card_models(mdx_text: str) -> list[str]:
    m_single = re.search(r'<ModelLimitsCard[^>]*\bmodel="([^"]+)"', mdx_text)
    if m_single:
        return [m_single.group(1).strip()]
    m_multi = re.search(r"<ModelLimitsCard[^>]*\bmodels=\{\[([^\]]+)\]\}", mdx_text)
    if m_multi:
        return [s.strip().strip('"').strip("'") for s in m_multi.group(1).split(",") if s.strip()]
    return []


def sync_per_model_specs(items: list[dict], updated_at: str) -> int:
    by_id = {(x.get("model_name") or "").strip().lower(): x for x in items if x.get("model_name")}
    zh_base = json.loads((ROOT / "zh" / "api-reference" / "openapi.json").read_text(encoding="utf-8"))
    en_base = json.loads((ROOT / "en" / "api-reference" / "openapi.json").read_text(encoding="utf-8"))

    spec_map: dict[str, tuple[str, list[str]]] = {}
    for mdx in sorted((ROOT / "zh" / "api-reference").rglob("*.mdx")):
        txt = mdx.read_text(encoding="utf-8")
        oa = re.search(r"openapi:\s*'zh/api-reference/specs/([^']+\.json)\s+POST\s+(/v1/(?:videos|images))'", txt)
        if not oa:
            continue
        spec_name, path = oa.group(1), oa.group(2)
        models = _extract_card_models(txt) or FALLBACK_SPEC_MODELS.get(spec_name, [])
        if models:
            spec_map[spec_name] = (path, models)

    written = 0
    for spec_name, (path, model_ids) in sorted(spec_map.items()):
        matched = [by_id[mid.lower()] for mid in model_ids if mid.lower() in by_id]
        if not matched:
            continue
        is_video = path == "/v1/videos"
        req_schema_name = "VideoCreateRequest" if is_video else "ImageCreateRequest"

        for locale, base in (("zh", zh_base), ("en", en_base)):
            spec_path = ROOT / locale / "api-reference" / "specs" / spec_name
            if not spec_path.exists():
                continue
            zh = locale == "zh"
            req_schema, example, ids = _build_tailored_request_schema(matched, is_video, zh)
            base_op = json.loads(json.dumps(base["paths"][path]["post"]))
            ids_label = ", ".join(ids)
            base_op["summary"] = (
                f"创建 {ids_label} {'视频' if is_video else '图片'}任务"
                if zh
                else f"Create {ids_label} {'video' if is_video else 'image'} task"
            )
            base_op["description"] = (
                f"仅展示 `{ids_label}` 实际支持的请求参数与线上限制（同步自 `/v1/model/catalog`，时间：{updated_at}）。"
                if zh
                else f"Shows only fields and live limits supported by `{ids_label}` (synced from `/v1/model/catalog` at {updated_at})."
            )
            base_op["requestBody"] = {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {"$ref": f"#/components/schemas/{req_schema_name}"},
                        "example": example,
                    }
                },
            }

            keep_schemas = {
                req_schema_name: req_schema,
            }
            for sname in ("TaskResult", "TaskQueryData", "TaskQueryResponse", "PlatformError"):
                if sname in base["components"]["schemas"]:
                    keep_schemas[sname] = base["components"]["schemas"][sname]

            tailored = {
                "openapi": base["openapi"],
                "info": base["info"],
                "servers": base["servers"],
                "security": base["security"],
                "paths": {
                    path: {
                        "post": base_op,
                    }
                },
                "components": {
                    "securitySchemes": base["components"]["securitySchemes"],
                    "schemas": keep_schemas,
                },
            }
            spec_path.write_text(json.dumps(tailored, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written += 1
    return written


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=CATALOG_URL)
    args = parser.parse_args()

    items = fetch_catalog(args.url)
    rows = build_rows(items)
    updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    content = (
        JSX_TEMPLATE.replace("{{", "{")
        .replace("}}", "}")
        .replace("__UPDATED_AT__", json.dumps(updated_at))
        .replace("__CATALOG_JSON__", json.dumps(rows, ensure_ascii=False, indent=2))
    )
    OUT_JSX.write_text(content, encoding="utf-8")
    specs_written = sync_per_model_specs(items, updated_at)
    print(f"Wrote {len(rows)} models to {OUT_JSX} and {specs_written} tailored specs")


if __name__ == "__main__":
    main()
