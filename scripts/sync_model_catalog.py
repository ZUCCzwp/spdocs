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
    conditional_prompt = (
        (is_video and supports_frames)
        or any(mid in ("nano-banana-3", "seedream-5.5", "midjourney-v9") for mid in model_ids)
    )
    if is_video and supports_frames:
        prompt_desc = (
            "生成提示词（纯文生视频必填，仅首帧时可省略）"
            if zh
            else "Generation prompt (required for text-to-video; optional with first_image)"
        )
    elif any(mid == "nano-banana-3" for mid in model_ids):
        prompt_desc = (
            "图像生成提示词（有参考图或参考视频时可省略，最长 10000 字符）"
            if zh
            else "Image generation prompt (optional with reference image/video, max 10000 chars)"
        )
    elif any(mid == "seedream-5.5" for mid in model_ids):
        prompt_desc = (
            "图像生成提示词（文生图必填；有参考图时可省略，最长 4000 字符）"
            if zh
            else "Image generation prompt (required for text-to-image; optional with reference image, max 4000 chars)"
        )
    elif any(mid == "midjourney-v9" for mid in model_ids):
        prompt_desc = (
            "生成提示词（imagine 等多数动作需要，最长 5000 字符）"
            if zh
            else "Generation prompt (required for imagine and most actions, max 5000 chars)"
        )
    if not conditional_prompt:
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
        is_sd26_per_second = any(mid in ("seedance2.6", "seedance2.6-flash") for mid in model_ids)
        is_muse_v1 = any(mid == "muse-video" for mid in model_ids)
        is_muse_v2 = any(mid == "muse-video-v2" for mid in model_ids)
        supports_neg_prompt = any(mid in ("muse-video", "happywan", "seedance2.0-fast-ac") for mid in model_ids)
        if durations:
            is_contiguous = durations == list(range(durations[0], durations[-1] + 1))
            dur_schema: dict = {"type": "integer"}
            if is_contiguous and len(durations) > 2:
                dur_schema["minimum"] = -1 if is_sd26_per_second else durations[0]
                dur_schema["maximum"] = durations[-1]
                if is_sd26_per_second:
                    dur_schema["description"] = (
                        f"视频时长（秒），支持 {durations[0]}–{durations[-1]} 秒；默认 5；携带参考视频或 edit 时可传 -1（自动对齐首条参考视频时长）"
                        if zh
                        else f"Duration in seconds ({durations[0]}–{durations[-1]}, default 5); pass -1 with reference video or edit to match the first video's length"
                    )
                else:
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
            dur_schema["example"] = 5 if is_sd26_per_second else durations[0]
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
        if is_muse_v1 or is_muse_v2:
            props["orientation"] = {
                "type": "string",
                "enum": ["portrait", "vertical", "landscape", "horizontal"],
                "description": (
                    "可选。portrait/vertical 映射为 9:16，landscape/horizontal 映射为 16:9"
                    if zh
                    else "Optional. portrait/vertical maps to 9:16; landscape/horizontal maps to 16:9"
                ),
            }
            props["size"] = {
                "type": "string",
                "description": (
                    "可选。比例或像素尺寸（1280x720 / 1920x1080 / 720x1280 / 1080x1920）"
                    if zh
                    else "Optional. Aspect ratio or pixel size (1280x720 / 1920x1080 / 720x1280 / 1080x1920)"
                ),
            }
        if is_muse_v2:
            props["quality"] = {
                "type": "string",
                "enum": ["720p", "1080p"],
                "description": (
                    "可选。输出档位：720p（默认）或 1080p（model 以 -1080p 结尾且省略本字段时自动取 1080p）"
                    if zh
                    else "Optional. Output tier: 720p (default) or 1080p (auto-selected when model ends with -1080p)"
                ),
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
        if is_sd26_per_second:
            props["omni_reference_task_type"] = {
                "type": "string",
                "enum": ["auto", "reference", "edit", "extend"],
                "default": "auto",
                "description": (
                    "可选。参考任务类型：auto / reference / edit / extend"
                    if zh
                    else "Optional. Reference task mode: auto / reference / edit / extend"
                ),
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
        if is_muse_v1 or is_muse_v2:
            props["first_last_frame"] = {
                "type": "boolean",
                "default": False,
                "description": (
                    "可选。为 true 时将 images 前 1–2 张作为首帧、尾帧"
                    if zh
                    else "Optional. When true, treats the first 1–2 entries of images as first/last frames"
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
        if is_muse_v1:
            props["camera_movement"] = {
                "type": "string",
                "maxLength": 1000,
                "description": (
                    "可选。运镜描述，最长 1000 字符（如 zoom_in、pan_left、static）"
                    if zh
                    else "Optional. Camera movement text, max 1000 chars (e.g. zoom_in, pan_left, static)"
                ),
            }
            props["style"] = {
                "type": "string",
                "maxLength": 1000,
                "description": (
                    "可选。风格描述，最长 1000 字符（如 cinematic、anime）"
                    if zh
                    else "Optional. Style text, max 1000 chars (e.g. cinematic, anime)"
                ),
            }
        if supports_neg_prompt:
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
        is_gpt26 = any(mid.startswith("gpt-image-2.6") for mid in model_ids)
        is_gpt25 = any(mid == "gpt-image-2.5" for mid in model_ids)
        is_gpt2 = any(mid.startswith("gpt-image-2") for mid in model_ids) and not is_gpt26 and not is_gpt25
        is_nb3 = any(mid == "nano-banana-3" for mid in model_ids)
        is_seedream55 = any(mid == "seedream-5.5" for mid in model_ids)
        is_muse_img = any(mid == "muse-image" for mid in model_ids)
        is_mj = "midjourney-v9" in model_ids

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
        size_desc_zh = "ratio 别名"
        size_desc_en = "Alias of ratio"
        if is_gpt26:
            size_desc_zh = "ratio 别名；不接受像素尺寸（如 1024x1024）"
            size_desc_en = "Alias of ratio; pixel dimensions such as 1024x1024 are not accepted"
        elif is_gpt25:
            size_desc_zh = "ratio 别名；也可直接传像素尺寸（如 1024x1024），不要与 ratio 传成不同值"
            size_desc_en = "Alias of ratio; pixel dimensions such as 1024x1024 are also accepted (must match ratio if both are set)"
        elif is_muse_img:
            size_desc_zh = "ratio 别名；像素尺寸（如 1024x1024、2048x1152）会折算为对应比例"
            size_desc_en = "Alias of ratio; pixel dimensions such as 1024x1024 or 2048x1152 are mapped to the closest ratio"
        elif is_seedream55:
            size_desc_zh = "ratio 别名；图层拆分（layer=true）时不可传"
            size_desc_en = "Alias of ratio; not allowed when layer=true"
        props["size"] = {
            "type": "string",
            "description": size_desc_zh if zh else size_desc_en,
        }

        if is_gpt26:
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
        elif is_gpt2 or is_gpt25:
            props["quality"] = {
                "type": "string",
                "enum": ["auto", "low", "medium", "high"],
                "default": "auto",
                "description": (
                    "画质档位，默认 auto（gpt-image-2.5 下不改变单价）"
                    if (is_gpt25 and zh)
                    else "Quality tier, default auto (does not change unit price for gpt-image-2.5)"
                    if is_gpt25
                    else "画质档位，默认 auto"
                    if zh
                    else "Quality tier, default auto"
                ),
                "example": "medium",
            }

        if is_nb3:
            props["background"] = {
                "type": "string",
                "enum": ["auto", "opaque", "transparent"],
                "default": "auto",
                "description": (
                    "背景模式：auto / opaque / transparent（transparent 未传格式时默认按 png）"
                    if zh
                    else "Background mode: auto / opaque / transparent (defaults output_format to png when transparent)"
                ),
            }
            props["output_format"] = {
                "type": "string",
                "enum": ["png", "webp", "jpeg", "svg"],
                "description": (
                    "输出格式：png / webp / jpeg / svg（svg 输出可编辑矢量稿，不能与 layer=true 同用）"
                    if zh
                    else "Output format: png / webp / jpeg / svg (svg outputs editable vector art and cannot be combined with layer=true)"
                ),
            }
            props["layer"] = {
                "type": "boolean",
                "default": False,
                "description": (
                    "为 true 时按图层拆分交付，按实际返回张数结算"
                    if zh
                    else "When true, delivers stacked layers and settles by actual returned image count"
                ),
            }
            props["layer_max_count"] = {
                "type": "integer",
                "minimum": 1,
                "maximum": 6,
                "default": 4,
                "description": (
                    "仅 layer=true 时生效。图层上限 1–6，默认 4"
                    if zh
                    else "Only applies when layer=true. Layer limit 1–6, default 4"
                ),
            }
            props["videos"] = {
                "type": "array",
                "items": {"type": "string", "format": "uri"},
                "maxItems": 1,
                "description": (
                    "参考视频公网 URL，仅支持 1 个；与 images 互斥，传入后生成 1 张图"
                    if zh
                    else "Reference video public URL, max 1; mutually exclusive with images and outputs 1 image"
                ),
            }

        if is_seedream55:
            props["layer"] = {
                "type": "boolean",
                "default": False,
                "description": (
                    "默认 false。为 true 时按图层拆分交付（须恰好传 1 张参考图，且不可传 ratio/size）"
                    if zh
                    else "Default false. When true, splits the single reference image into layers (ratio/size disallowed)"
                ),
            }
            props["layer_max_count"] = {
                "type": "integer",
                "minimum": 2,
                "maximum": 30,
                "description": (
                    "仅 layer=true 时生效。图层上限 2–30；传了按该值预扣，不传默认 8 层并先预扣 1 张单价"
                    if zh
                    else "Only applies when layer=true. Layer limit 2–30; pre-holds this count when set, otherwise defaults to 8 layers with 1-image pre-hold"
                ),
            }

        if is_muse_img:
            props["style"] = {
                "type": "string",
                "maxLength": 1000,
                "description": (
                    "风格描述，例如 photorealistic、anime、cinematic，最长 1000 字符"
                    if zh
                    else "Style text such as photorealistic, anime, or cinematic (max 1000 chars)"
                ),
            }
            props["negative_prompt"] = {
                "type": "string",
                "maxLength": 1000,
                "description": (
                    "不希望出现的内容，例如 watermark, text，最长 1000 字符"
                    if zh
                    else "Content to avoid, e.g. watermark, text (max 1000 chars)"
                ),
            }

        if max_img > 0:
            img_desc = (
                f"参考图 URL 数组，最多 {max_img} 张"
                if zh
                else f"Reference image URLs, max {max_img}"
            )
            if is_nb3:
                img_desc = (
                    f"参考图公网 URL，最多 {max_img} 张；蒙版编辑时第 1 张原图、第 2 张同尺寸黑白蒙版；与 videos 互斥"
                    if zh
                    else f"Reference image public URLs, max {max_img}; for mask edits pass [source, mask]; mutually exclusive with videos"
                )
            elif is_seedream55:
                img_desc = (
                    f"参考图公网 URL，最多 {max_img} 张；layer=true 时须恰好 1 张"
                    if zh
                    else f"Reference image public URLs, max {max_img}; exactly 1 required when layer=true"
                )
            props["images"] = {
                "type": "array",
                "items": {"type": "string", "format": "uri"},
                "maxItems": max_img,
                "description": img_desc,
            }

        if is_mj:
            props["image"] = {
                "type": "string",
                "format": "uri",
                "description": (
                    "单张参考图 URL（如 describe）"
                    if zh
                    else "Single reference image URL (e.g. describe)"
                ),
            }
            props["response_format"] = {
                "type": "string",
                "enum": ["url", "b64_json"],
                "default": "url",
                "description": (
                    "返回格式：url（默认）或 b64_json"
                    if zh
                    else "Response format: url (default) or b64_json"
                ),
            }
            props["operation"] = {
                "type": "string",
                "description": (
                    "Midjourney 动作名，默认 imagine（支持 blend / describe / upscale / variation / reroll / change / remix 等）"
                    if zh
                    else "Midjourney action, default imagine (blend / describe / upscale / variation / reroll / change / remix, etc.)"
                ),
                "example": "imagine",
            }
            props["stylize"] = {"type": "integer", "description": "风格化强度" if zh else "Stylize value"}
            props["chaos"] = {"type": "integer", "description": "多样性参数" if zh else "Chaos value"}
            props["weird"] = {"type": "integer", "description": "奇异性参数" if zh else "Weirdness value"}
            props["stop"] = {"type": "integer", "description": "提前停止百分比" if zh else "Stop percentage"}
            props["seed"] = {"type": "integer", "description": "随机种子" if zh else "Random seed"}
            props["raw"] = {"type": "boolean", "description": "raw 风格开关" if zh else "Raw mode flag"}
            props["hd"] = {
                "type": "boolean",
                "description": "高清开关（勿与 4K 同用）" if zh else "HD flag (do not combine with 4K)",
            }
            props["tile"] = {"type": "boolean", "description": "无缝纹样开关" if zh else "Tile pattern flag"}
            props["no"] = {"type": "string", "description": "排除元素" if zh else "Negative terms"}
            props["negative_prompt"] = {
                "type": "string",
                "description": "排除元素（no 别名）" if zh else "Negative terms (alias of no)",
            }
            props["iw"] = {"type": "number", "description": "参考图权重" if zh else "Image weight"}
            props["sref"] = {"type": "string", "description": "风格参考" if zh else "Style reference"}
            props["sw"] = {"type": "integer", "description": "风格参考权重" if zh else "Style weight"}
            props["dref"] = {
                "type": "array",
                "items": {"type": "string"},
                "description": "深度参考数组" if zh else "Depth reference list",
            }
            props["dw"] = {"type": "number", "description": "深度参考权重" if zh else "Depth weight"}
            props["personalize"] = {
                "type": "object",
                "description": (
                    '个性化配置，如 {"profiles":["..."]}'
                    if zh
                    else 'Personalization config, e.g. {"profiles":["..."]}'
                ),
            }
            props["task_id"] = {
                "type": "string",
                "description": (
                    "后续动作父任务 ID（本平台 task_id 或 result.mj_task_id）"
                    if zh
                    else "Parent task ID for follow-up actions (platform task_id or result.mj_task_id)"
                ),
            }
            props["index"] = {
                "type": "integer",
                "minimum": 1,
                "maximum": 4,
                "description": (
                    "后续动作候选序号 1–4（upscale / variation / 部分 change）"
                    if zh
                    else "Candidate index 1–4 for upscale / variation / change"
                ),
            }
            props["custom_id"] = {
                "type": "string",
                "description": (
                    "来自查询结果 result.buttons[].custom_id"
                    if zh
                    else "Button custom_id from result.buttons[].custom_id"
                ),
            }
            props["action"] = {
                "type": "string",
                "enum": ["UPSCALE", "VARIATION", "REROLL"],
                "description": "change 专用动作" if zh else "Action for change operation",
            }
            props["content"] = {
                "type": "string",
                "description": (
                    "simple_change 专用，如 {mj_task_id} U1"
                    if zh
                    else "For simple_change, e.g. {mj_task_id} U1"
                ),
            }
            props["zoom_ratio"] = {
                "type": "number",
                "description": "modal 自定义缩放比例" if zh else "Custom zoom ratio for modal",
            }
            props["mask"] = {
                "type": "string",
                "description": (
                    "modal 局部重绘蒙版（同尺寸 PNG Base64 / data URI）"
                    if zh
                    else "Inpainting mask for modal (PNG Base64 / data URI)"
                ),
            }
            props["mask_url"] = {
                "type": "string",
                "format": "uri",
                "description": "modal 局部重绘蒙版 URL" if zh else "Inpainting mask URL for modal",
            }
            props["enable_remix"] = {
                "type": "boolean",
                "description": "remix 时允许改提示词" if zh else "Allow prompt editing during remix",
            }

        fixed_n_one = is_gpt25 or is_gpt26 or is_seedream55 or is_muse_img or is_mj
        n_desc = "生成数量，仅支持 1" if (fixed_n_one and zh) else "Number of images (fixed at 1)" if fixed_n_one else "生成数量" if zh else "Number of images"
        if is_nb3:
            n_desc = "生成数量（图层拆分必须为 1）" if zh else "Number of images (must be 1 when layer=true)"
        props["n"] = {
            "type": "integer",
            "minimum": 1,
            "maximum": 1 if fixed_n_one else 4,
            "default": 1,
            "description": n_desc,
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
