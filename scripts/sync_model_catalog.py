#!/usr/bin/env python3
"""Sync model capabilities from https://sigrunai.com/v1/model/catalog into snippets/ModelCapabilitiesTable.jsx."""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
from datetime import datetime, timezone

CATALOG_URL = "https://sigrunai.com/v1/model/catalog"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_JSX = ROOT / "snippets" / "ModelCapabilitiesTable.jsx"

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
                  <td className="py-2 px-3 text-zinc-700 dark:text-zinc-300">{{m.resolutions?.length ? m.resolutions.join(' / ') : '—'}}</td>
                  {{isVideo && <td className="py-2 px-3 whitespace-nowrap text-zinc-700 dark:text-zinc-300">{{m.durationText || '—'}}</td>}}
                  <td className="py-2 px-3 text-zinc-700 dark:text-zinc-300">{{m.ratios?.length ? m.ratios.join(' / ') : '—'}}</td>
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
    print(f"Wrote {len(rows)} models to {OUT_JSX}")


if __name__ == "__main__":
    main()
