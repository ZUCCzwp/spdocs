import { useMemo, useState } from 'react';

export const CATALOG_UPDATED_AT = "2026-12-30 10:18 UTC";
export const CATALOG_MODELS = [
  {
    "id": "muse-video",
    "name": "Muse Videos",
    "kind": "video",
    "docPath": "api-reference/muse/create",
    "priceMode": "per_task",
    "price": "4.5–25 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4"
    ],
    "durationText": "1–60s",
    "refImages": 10,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": true,
    "remark": "异步；按次；原生 720p；1–10 秒（未传默认 5 秒）；文生 / 首尾帧 / 参考图合计最多 10 张"
  },
  {
    "id": "gpt-image-2",
    "name": "Gpt Image 2",
    "kind": "image",
    "docPath": "api-reference/images/create",
    "priceMode": "per_task",
    "price": "0.8–1.829 积分/次",
    "resolutions": [
      "1k",
      "2k",
      "4k"
    ],
    "ratios": [
      "1:1",
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "2:1",
      "1:2"
    ],
    "durationText": "—",
    "refImages": 9,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "auto"
  },
  {
    "id": "muse-video-v2",
    "name": "Muse Video 2",
    "kind": "video",
    "docPath": "api-reference/muse/create-v2",
    "priceMode": "per_second",
    "price": "0.2–0.4 积分/s",
    "resolutions": [
      "720p",
      "1080p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1"
    ],
    "durationText": "3–60s (31 档)",
    "refImages": 20,
    "refVideos": 5,
    "refAudios": 5,
    "supportsFrames": true,
    "remark": "按秒；720p / 1080p；时长支持3-30,40,50,60秒（默认 10s）；文生 / 图≤20 视频≤5 音频≤5 / 首尾帧（互斥）"
  },
  {
    "id": "gpt-image-2-sync",
    "name": "Gpt Image 2 Sync",
    "kind": "image",
    "docPath": "api-reference/images/create",
    "priceMode": "per_task",
    "price": "0.375 积分/次",
    "resolutions": [
      "1k",
      "2k",
      "4k"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "2:1",
      "1:2",
      "1:1"
    ],
    "durationText": "—",
    "refImages": 9,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "auto"
  },
  {
    "id": "omni",
    "name": "Gemini Omni 1.0",
    "kind": "video",
    "docPath": "api-reference/gemini-omni/create",
    "priceMode": "per_task",
    "price": "6.3 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "3:2",
      "2:3",
      "9:16",
      "16:9",
      "1:1",
      "3:4",
      "4:3",
      "21:9"
    ],
    "durationText": "10s",
    "refImages": 7,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": true,
    "remark": "异步；固定 10s/720p；支持文生、最多 7 张参考图、首尾帧（first_image/last_image）"
  },
  {
    "id": "omni-1.2",
    "name": "Gemini Omni 1.2",
    "kind": "video",
    "docPath": "api-reference/gemini-omni/create-1.2",
    "priceMode": "per_task",
    "price": "5.5–15 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "9:16",
      "16:9"
    ],
    "durationText": "10s, 15s",
    "refImages": 7,
    "refVideos": 1,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步；固定 10s/720p；支持文生、最多 7 张参考图"
  },
  {
    "id": "seedance2.6-ac",
    "name": "Seedance 2.6按次",
    "kind": "video",
    "docPath": "api-reference/seedance/26/create-ac",
    "priceMode": "per_task",
    "price": "43 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "21:9",
      "16:9",
      "4:3",
      "1:1",
      "3:4",
      "9:16"
    ],
    "durationText": "4–30s",
    "refImages": 30,
    "refVideos": 10,
    "refAudios": 10,
    "supportsFrames": true,
    "remark": "按次；720p；时长 4–30 秒（默认 30s）；支持 30 图、10 视频、10 音频（合计最多 30 项）；支持纯音频参考"
  },
  {
    "id": "seedance2.6-flash-ac",
    "name": "Seedance 2.6 Flash按次",
    "kind": "video",
    "docPath": "api-reference/seedance/26/create-flash-ac",
    "priceMode": "per_task",
    "price": "14–25 积分/次",
    "resolutions": [
      "480p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "1:1"
    ],
    "durationText": "4–30s",
    "refImages": 10,
    "refVideos": 10,
    "refAudios": 5,
    "supportsFrames": false,
    "remark": "按次；480p, 10图5视5音频，支持4-30秒，原生过人脸，支持参考视频，参考视频需要单独计费。"
  },
  {
    "id": "seedance2.6",
    "name": "Seedance 2.6",
    "kind": "video",
    "docPath": "api-reference/seedance/26/create",
    "priceMode": "per_second",
    "price": "3.76–43.33 积分/s",
    "resolutions": [
      "720p",
      "1080p",
      "4k"
    ],
    "ratios": [
      "21:9",
      "16:9",
      "4:3",
      "1:1",
      "3:4",
      "9:16"
    ],
    "durationText": "4–30s",
    "refImages": 30,
    "refVideos": 10,
    "refAudios": 10,
    "supportsFrames": true,
    "remark": "按输出秒计费；720p/1080p/4k；时长 4–30s（带参考视频/edit 可传 -1）；图≤30 视频≤10 音频≤10（总数≤50）；支持首尾帧、reference、edit、extend"
  },
  {
    "id": "seedance2.6-flash",
    "name": "Seedance 2.6 Flash",
    "kind": "video",
    "docPath": "api-reference/seedance/26/create-flash",
    "priceMode": "per_second",
    "price": "1.4–7.66 积分/s",
    "resolutions": [
      "720p",
      "1080p"
    ],
    "ratios": [
      "21:9",
      "16:9",
      "4:3",
      "1:1",
      "3:4",
      "9:16"
    ],
    "durationText": "4–30s",
    "refImages": 10,
    "refVideos": 5,
    "refAudios": 5,
    "supportsFrames": true,
    "remark": "按输出秒计费；720p/1080p；时长 4–30s（带参考视频/edit 可传 -1）；图≤10 视频≤5 音频≤5（总数≤20）；支持首尾帧、reference、edit、extend"
  },
  {
    "id": "seedance2.0-ac",
    "name": "Seedance 2.0按次",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "per_task",
    "price": "25 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4"
    ],
    "durationText": "4–15s",
    "refImages": 9,
    "refVideos": 3,
    "refAudios": 3,
    "supportsFrames": false,
    "remark": ""
  },
  {
    "id": "gpt-image-2.5",
    "name": "Gpt Image 2.5",
    "kind": "image",
    "docPath": "api-reference/images/gpt-image-2.5",
    "priceMode": "per_task",
    "price": "0.6–1.2 积分/次",
    "resolutions": [
      "1k",
      "4k"
    ],
    "ratios": [
      "5:4",
      "1:1",
      "16:9",
      "9:16",
      "3:4",
      "3:2",
      "21:9",
      "4:5",
      "4:3",
      "2:3"
    ],
    "durationText": "—",
    "refImages": 0,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "同步文生图；按张；1K；quality 不影响单价"
  },
  {
    "id": "seedance2.5",
    "name": "Seedance 2.5",
    "kind": "video",
    "docPath": "api-reference/seedance/25/create",
    "priceMode": "per_second",
    "price": "2.5–17 积分/s",
    "resolutions": [
      "480p",
      "720p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4"
    ],
    "durationText": "5–30s",
    "refImages": 30,
    "refVideos": 10,
    "refAudios": 10,
    "supportsFrames": false,
    "remark": "参考视频不额外收费；"
  },
  {
    "id": "seedance2.5-ac",
    "name": "Seedance 2.5 720p 按次",
    "kind": "video",
    "docPath": "api-reference/seedance/25/create-720p-ac",
    "priceMode": "per_task",
    "price": "37 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "16:9",
      "9:16"
    ],
    "durationText": "4–30s",
    "refImages": 30,
    "refVideos": 10,
    "refAudios": 10,
    "supportsFrames": false,
    "remark": "满血；参考视频不另外计费；"
  },
  {
    "id": "seedance2.0-mini-ac",
    "name": "Seedance 2.0 Mini 按次",
    "kind": "video",
    "docPath": "api-reference/seedance/20/create-mini-720p",
    "priceMode": "per_task",
    "price": "15 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "9:16",
      "16:9"
    ],
    "durationText": "15s",
    "refImages": 10,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": ""
  },
  {
    "id": "sd2-720p-dl",
    "name": "Seedance 2.0 DL",
    "kind": "video",
    "docPath": "api-reference/seedance/20/create-dl",
    "priceMode": "per_task",
    "price": "10 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "21:9",
      "16:9",
      "4:3",
      "1:1",
      "3:4",
      "9:16"
    ],
    "durationText": "4–15s",
    "refImages": 9,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "固定 720p；时长固定 15s；文生 / 参考图≤10；按次计费"
  },
  {
    "id": "gpt-image-2.6",
    "name": "GPT Image 2.6",
    "kind": "image",
    "docPath": "api-reference/images/gpt-image-2.6",
    "priceMode": "per_task",
    "price": "0.11–1.2 积分/次",
    "resolutions": [
      "1k",
      "2k",
      "4k"
    ],
    "ratios": [
      "5:4",
      "1:1",
      "16:9",
      "9:16",
      "3:4",
      "3:2",
      "21:9",
      "4:5",
      "4:3",
      "2:3"
    ],
    "durationText": "—",
    "refImages": 16,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步；按张统一价"
  },
  {
    "id": "seedance2.0-fast",
    "name": "Seedance 2.0 Fast",
    "kind": "video",
    "docPath": "api-reference/seedance/20/create-fast",
    "priceMode": "per_second",
    "price": "0.6–1.2 积分/s",
    "resolutions": [
      "480p",
      "720p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4",
      "21:9"
    ],
    "durationText": "4–15s",
    "refImages": 9,
    "refVideos": 3,
    "refAudios": 3,
    "supportsFrames": false,
    "remark": "按秒；480p/720p；时长 4–15 秒；文生 / 参考图≤9 / 参考视频≤3 / 参考音频≤3；不支持首尾帧"
  },
  {
    "id": "seedance2.0-fast-ac",
    "name": "Seedance 2.0 Fast按次",
    "kind": "video",
    "docPath": "api-reference/seedance/20/create-fast-ac",
    "priceMode": "per_task",
    "price": "5 积分/次",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4",
      "21:9",
      "auto"
    ],
    "durationText": "4–15s",
    "refImages": 9,
    "refVideos": 3,
    "refAudios": 3,
    "supportsFrames": false,
    "remark": "按次；720p；时长 4–15 秒；文生 / 参考图≤9 / 参考视频≤3 / 参考音频≤3；不支持首尾帧"
  },
  {
    "id": "gpt-image-2.6-flare",
    "name": "GPT Image 2.6 Flare",
    "kind": "image",
    "docPath": "api-reference/images/gpt-image-2.6-flare",
    "priceMode": "per_task",
    "price": "0.65 积分/次",
    "resolutions": [
      "1k"
    ],
    "ratios": [
      "5:4",
      "1:1",
      "16:9",
      "9:16",
      "3:4",
      "3:2",
      "21:9",
      "4:5",
      "4:3",
      "2:3"
    ],
    "durationText": "—",
    "refImages": 16,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步；按张统一价，quality 不影响单价"
  },
  {
    "id": "minimax-h3-max",
    "name": "MiniMax H3 Max",
    "kind": "video",
    "docPath": "api-reference/minimax-h3/create",
    "priceMode": "per_second",
    "price": "0.65–1.5 积分/s",
    "resolutions": [
      "480p",
      "768p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4",
      "21:9"
    ],
    "durationText": "4–15s",
    "refImages": 9,
    "refVideos": 9,
    "refAudios": 9,
    "supportsFrames": false,
    "remark": "异步；按秒；480p/768p；文生 / 图视频音频参考合计≤9；时长 4–15s"
  },
  {
    "id": "minimax-h3",
    "name": "MiniMax H3",
    "kind": "video",
    "docPath": "api-reference/minimax-h3/create",
    "priceMode": "per_second",
    "price": "0.35–1.2 积分/s",
    "resolutions": [
      "480p",
      "768p",
      "2K"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4",
      "21:9"
    ],
    "durationText": "4–15s",
    "refImages": 9,
    "refVideos": 0,
    "refAudios": 9,
    "supportsFrames": false,
    "remark": "按秒；文生或图音频参考合计不超过 9；暂不支持参考视频；"
  },
  {
    "id": "gpt-image-2.6-sunburst",
    "name": "GPT Image 2.6 Sunburst",
    "kind": "image",
    "docPath": "api-reference/images/gpt-image-2.6-sunburst",
    "priceMode": "per_task",
    "price": "0.65 积分/次",
    "resolutions": [
      "1k"
    ],
    "ratios": [
      "5:4",
      "1:1",
      "16:9",
      "9:16",
      "3:4",
      "3:2",
      "21:9",
      "4:5",
      "4:3",
      "2:3"
    ],
    "durationText": "—",
    "refImages": 16,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步；按张统一价，quality 不影响单价"
  },
  {
    "id": "happywan-ac",
    "name": "Happy Wan 按次",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "per_task",
    "price": "40–90 积分/次",
    "resolutions": [
      "480p",
      "720p",
      "1080p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "21:9",
      "1:1",
      "auto"
    ],
    "durationText": "2–45s",
    "refImages": 50,
    "refVideos": 10,
    "refAudios": 10,
    "supportsFrames": true,
    "remark": "参考视频不加收费用"
  },
  {
    "id": "nano-banana-2",
    "name": "Nano Banana 2",
    "kind": "image",
    "docPath": "api-reference/images/nano-banana",
    "priceMode": "per_task",
    "price": "0.75 积分/次",
    "resolutions": [
      "0.5k",
      "1k",
      "2k",
      "4k"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "2:1",
      "1:2",
      "1:1"
    ],
    "durationText": "—",
    "refImages": 5,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步，按张计费"
  },
  {
    "id": "happywan",
    "name": "HappyWan",
    "kind": "video",
    "docPath": "api-reference/happywan/create",
    "priceMode": "per_second",
    "price": "1.2–3.2 积分/s",
    "resolutions": [
      "480p",
      "720p",
      "1080p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "1:1",
      "21:9",
      "adaptive"
    ],
    "durationText": "4–45s",
    "refImages": 50,
    "refVideos": 10,
    "refAudios": 10,
    "supportsFrames": true,
    "remark": "参考视频需要额外计费；总时长=参考视频时长+输出视频时长；"
  },
  {
    "id": "nano-banana-2.1",
    "name": "Nano Banana 2.1",
    "kind": "image",
    "docPath": "api-reference/images/nano-banana",
    "priceMode": "per_task",
    "price": "0.625 积分/次",
    "resolutions": [
      "2k",
      "4k",
      "1k"
    ],
    "ratios": [
      "1:1",
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "2:1",
      "1:2"
    ],
    "durationText": "—",
    "refImages": 5,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步，按张计费"
  },
  {
    "id": "nano-banana-pro",
    "name": "Nano Banana Pro",
    "kind": "image",
    "docPath": "api-reference/images/nano-banana",
    "priceMode": "per_task",
    "price": "1.125 积分/次",
    "resolutions": [
      "1k",
      "2k",
      "4k"
    ],
    "ratios": [
      "3:4",
      "2:1",
      "1:2",
      "1:1",
      "16:9",
      "9:16",
      "4:3"
    ],
    "durationText": "—",
    "refImages": 5,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步，按张计费"
  },
  {
    "id": "veo3.1-lite",
    "name": "Veo 3.1 Lite",
    "kind": "video",
    "docPath": "api-reference/veo/create",
    "priceMode": "per_task",
    "price": "2.75 积分/次",
    "resolutions": [],
    "ratios": [
      "2:3",
      "9:16",
      "16:9",
      "1:1",
      "3:4",
      "4:3",
      "21:9",
      "3:2"
    ],
    "durationText": "4s, 5s, 8s, 10s, 12s, 15s",
    "refImages": 7,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "720p；支持文生、最多 3 张参考图、首尾帧"
  },
  {
    "id": "veo3.1-lite-hd",
    "name": "Veo 3.1 Lite HD",
    "kind": "video",
    "docPath": "api-reference/veo/create",
    "priceMode": "per_task",
    "price": "3.75 积分/次",
    "resolutions": [],
    "ratios": [
      "21:9",
      "3:2",
      "2:3",
      "9:16",
      "16:9",
      "1:1",
      "3:4",
      "4:3"
    ],
    "durationText": "4s, 5s, 8s, 10s, 12s, 15s",
    "refImages": 7,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "1080p（lite-hd）；支持文生、参考图、首尾帧"
  },
  {
    "id": "nano-banana-3",
    "name": "Nano Banana 3",
    "kind": "image",
    "docPath": "api-reference/images/nano-banana-3",
    "priceMode": "per_task",
    "price": "0.7–1 积分/次",
    "resolutions": [
      "1k",
      "2k",
      "4k",
      "8k"
    ],
    "ratios": [
      "auto",
      "1:1",
      "3:2",
      "2:3",
      "4:3",
      "3:4",
      "5:4",
      "4:5",
      "16:9",
      "9:16",
      "21:9"
    ],
    "durationText": "—",
    "refImages": 14,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "支持 1K/2K/4K/8K；参考图≤14；按张计费"
  },
  {
    "id": "seedream-5.5",
    "name": "Seedream 5.5",
    "kind": "image",
    "docPath": "api-reference/images/seedream-5.5",
    "priceMode": "per_task",
    "price": "1.1–1.6 积分/次",
    "resolutions": [
      "1K",
      "2K"
    ],
    "ratios": [
      "4:3",
      "3:4",
      "3:2",
      "21:9",
      "5:4",
      "4:5",
      "1:1",
      "16:9",
      "9:16",
      "2:3"
    ],
    "durationText": "—",
    "refImages": 8,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "异步；按张；1K；文生 / 参考图最多 8 张"
  },
  {
    "id": "muse-image",
    "name": "Muse Image",
    "kind": "image",
    "docPath": "api-reference/images/muse-image",
    "priceMode": "per_task",
    "price": "0.2 积分/次",
    "resolutions": [],
    "ratios": [
      "1:1",
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "3:2",
      "2:3"
    ],
    "durationText": "—",
    "refImages": 10,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "按次；每次 1 张；文生 / 参考图最多 10 张；比例可省略"
  },
  {
    "id": "deepseek-v4.1-flash",
    "name": "DeepSeek V4.1 Flash",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "pay_as_you_go",
    "price": "0.5 积分/次",
    "resolutions": [],
    "ratios": [],
    "durationText": "—",
    "refImages": 0,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "DeepSeek V4.1 Flash 对话模型，按百万 tokens 计费（小S助手 / 画布 / OpenAPI /v1/chat/completions）"
  },
  {
    "id": "pixverse-v7",
    "name": "PixVerse V7",
    "kind": "video",
    "docPath": "api-reference/pixverse/create",
    "priceMode": "per_second",
    "price": "2.6 积分/s",
    "resolutions": [
      "720p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "1:1",
      "4:3",
      "3:4",
      "21:9",
      "3:2",
      "2:3"
    ],
    "durationText": "4–60s",
    "refImages": 30,
    "refVideos": 0,
    "refAudios": 5,
    "supportsFrames": true,
    "remark": "按次；720p；时长 3–60 秒（默认 5）；文生 / 参考图≤30 / 参考视频≤0 / 参考音频≤5；支持首尾帧（与参考素材互斥）；默认开音效"
  },
  {
    "id": "magi-2.5-ac",
    "name": "MAGI-2.5 按次",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "per_task",
    "price": "17 积分/次",
    "resolutions": [
      "1080p"
    ],
    "ratios": [
      "auto",
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "1:1",
      "21:9"
    ],
    "durationText": "4–30s",
    "refImages": 50,
    "refVideos": 10,
    "refAudios": 10,
    "supportsFrames": true,
    "remark": "提示词最长 20,000 字符；视频单段2–30s，累计≤30s]；音频≤10 [单段2–30s，累计≤30s]；"
  },
  {
    "id": "kling-4.5-ac",
    "name": "Kling 4.5 按次",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "per_task",
    "price": "12 积分/次",
    "resolutions": [
      "480p"
    ],
    "ratios": [
      "auto",
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "1:1",
      "21:9"
    ],
    "durationText": "3–45s",
    "refImages": 10,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": true,
    "remark": ""
  },
  {
    "id": "midjourney-v9",
    "name": "Midjourney v9",
    "kind": "image",
    "docPath": "api-reference/images/midjourney-v9",
    "priceMode": "per_task",
    "price": "7–11.5 积分/次",
    "resolutions": [
      "1k",
      "2k"
    ],
    "ratios": [
      "auto",
      "1:1",
      "3:2",
      "2:3",
      "4:3",
      "3:4",
      "5:4",
      "4:5",
      "16:9",
      "9:16",
      "21:9"
    ],
    "durationText": "—",
    "refImages": 5,
    "refVideos": 0,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "支持 1K/2K；参考图≤5；文生 / 混图 / 反推 / 放大 / 变体等后续动作；按次计费"
  },
  {
    "id": "magi-2",
    "name": "MAGI-2",
    "kind": "video",
    "docPath": "api-reference/magi-2/create",
    "priceMode": "per_second",
    "price": "1.5 积分/s",
    "resolutions": [
      "1080p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "1:1",
      "21:9"
    ],
    "durationText": "4–30s",
    "refImages": 10,
    "refVideos": 5,
    "refAudios": 5,
    "supportsFrames": false,
    "remark": ""
  },
  {
    "id": "video-recast",
    "name": "Video Recast",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "per_second",
    "price": "2.5–28 积分/s",
    "resolutions": [
      "480p",
      "720p",
      "1080p"
    ],
    "ratios": [],
    "durationText": "—",
    "refImages": 30,
    "refVideos": 1,
    "refAudios": 0,
    "supportsFrames": false,
    "remark": "原片复刻（标准版）；按原片实际秒数计费（预扣30s多退少补）；480p/720p/1080p；恰好1段原片视频(4–30s)+1–30张参考图；支持 object_swap / motion_transfer / creative_recast"
  },
  {
    "id": "magi-2-ac",
    "name": "MAGI-2 按次",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "per_task",
    "price": "22 积分/次",
    "resolutions": [
      "1080p"
    ],
    "ratios": [
      "16:9",
      "9:16",
      "4:3",
      "3:4",
      "1:1",
      "21:9"
    ],
    "durationText": "4–28s",
    "refImages": 10,
    "refVideos": 5,
    "refAudios": 5,
    "supportsFrames": false,
    "remark": ""
  },
  {
    "id": "seed-audio-1.5",
    "name": "Seed Audio 1.5",
    "kind": "video",
    "docPath": "api-reference/common/model-catalog",
    "priceMode": "per_second",
    "price": "0.1–0.6 积分/s",
    "resolutions": [],
    "ratios": [],
    "durationText": "—",
    "refImages": 1,
    "refVideos": 1,
    "refAudios": 6,
    "supportsFrames": false,
    "remark": "按秒计费；支持 text-reading（文本朗读，必填 voice_id，<=300 字）与 omni-dubbing（全能配音，<=10000 字，图<=1 与 音<=6/视频<=1 互斥）"
  }
];

export function ModelCapabilitiesTable({ locale = 'zh' }) {
  const zh = locale !== 'en';
  const [tab, setTab] = useState('video');
  const [query, setQuery] = useState('');

  const counts = useMemo(() => {
    let video = 0;
    let image = 0;
    for (const m of CATALOG_MODELS) {
      if (m.kind === 'image') image += 1;
      else video += 1;
    }
    return { video, image };
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return CATALOG_MODELS.filter((m) => {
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
    });
  }, [tab, query]);

  const prefix = zh ? '/zh' : '/en';

  return (
    <div className="my-4 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="inline-flex rounded-lg border border-zinc-200 dark:border-zinc-800 p-1 bg-zinc-50 dark:bg-zinc-900">
          <button
            type="button"
            onClick={() => setTab('video')}
            className={`px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${
              tab === 'video'
                ? 'bg-white dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100 shadow-sm'
                : 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'
            }`}
          >
            {zh ? `视频模型 (${counts.video})` : `Video Models (${counts.video})`}
          </button>
          <button
            type="button"
            onClick={() => setTab('image')}
            className={`px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${
              tab === 'image'
                ? 'bg-white dark:bg-zinc-800 text-zinc-900 dark:text-zinc-100 shadow-sm'
                : 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'
            }`}
          >
            {zh ? `图片模型 (${counts.image})` : `Image Models (${counts.image})`}
          </button>
        </div>

        <input
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={zh ? '搜索模型 ID、分辨率、说明…' : 'Search model ID, resolution, notes…'}
          className="w-full sm:w-72 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-3 py-1.5 text-sm text-zinc-900 dark:text-zinc-100 placeholder-zinc-400 focus:outline-none focus:ring-2 focus:ring-emerald-500/40"
        />
      </div>

      <div className="overflow-x-auto rounded-xl border border-zinc-200 dark:border-zinc-800">
        <table className="w-full text-left text-sm border-collapse">
          <thead className="bg-zinc-50 dark:bg-zinc-900/70 text-zinc-600 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
            <tr>
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{zh ? '模型 ID' : 'Model ID'}</th>
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{zh ? '分辨率' : 'Resolution'}</th>
              {tab === 'video' && (
                <th className="py-2.5 px-3 font-medium whitespace-nowrap">{zh ? '时长' : 'Duration'}</th>
              )}
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{zh ? '比例' : 'Ratios'}</th>
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{zh ? '素材上限' : 'Ref Limits'}</th>
              {tab === 'video' && (
                <th className="py-2.5 px-3 font-medium whitespace-nowrap">{zh ? '首尾帧' : 'Frames'}</th>
              )}
              <th className="py-2.5 px-3 font-medium whitespace-nowrap">{zh ? '参考单价（积分）' : 'Unit Price (Credits)'}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-200 dark:divide-zinc-800">
            {filtered.length === 0 ? (
              <tr>
                <td
                  colSpan={tab === 'video' ? 7 : 5}
                  className="py-8 text-center text-zinc-500 dark:text-zinc-400"
                >
                  {zh ? '没有匹配的模型' : 'No matching models'}
                </td>
              </tr>
            ) : (
              filtered.map((m) => {
                const refs = [];
                if (m.refImages > 0) refs.push(zh ? `图 ≤ ${m.refImages}` : `Img ≤ ${m.refImages}`);
                if (tab === 'video' && m.refVideos > 0) refs.push(zh ? `视 ≤ ${m.refVideos}` : `Vid ≤ ${m.refVideos}`);
                if (tab === 'video' && m.refAudios > 0) refs.push(zh ? `音 ≤ ${m.refAudios}` : `Aud ≤ ${m.refAudios}`);
                const refText = refs.length ? refs.join(' / ') : (zh ? '不支持' : 'None');
                const priceText = zh
                  ? m.price
                  : m.price.replace('积分/次', 'credits/task').replace('积分/s', 'credits/s');

                return (
                  <tr key={m.id} className="hover:bg-zinc-50/70 dark:hover:bg-zinc-900/40">
                    <td className="py-2.5 px-3 align-top">
                      <a
                        href={`${prefix}/${m.docPath}`}
                        className="font-mono text-xs font-semibold text-emerald-600 dark:text-emerald-400 hover:underline"
                      >
                        {m.id}
                      </a>
                      {m.name && m.name !== m.id && (
                        <div className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">{m.name}</div>
                      )}
                    </td>
                    <td className="py-2.5 px-3 align-top text-xs text-zinc-700 dark:text-zinc-300">
                      {m.resolutions && m.resolutions.length ? m.resolutions.join(' / ') : '—'}
                    </td>
                    {tab === 'video' && (
                      <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap text-zinc-700 dark:text-zinc-300">
                        {m.durationText || '—'}
                      </td>
                    )}
                    <td className="py-2.5 px-3 align-top text-xs text-zinc-700 dark:text-zinc-300">
                      {m.ratios && m.ratios.length ? m.ratios.join(' / ') : '—'}
                    </td>
                    <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap text-zinc-700 dark:text-zinc-300">
                      {refText}
                    </td>
                    {tab === 'video' && (
                      <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap text-zinc-700 dark:text-zinc-300">
                        {m.supportsFrames ? (zh ? '支持' : 'Yes') : (zh ? '不支持' : 'No')}
                      </td>
                    )}
                    <td className="py-2.5 px-3 align-top text-xs whitespace-nowrap font-mono text-zinc-700 dark:text-zinc-300">
                      {priceText}
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      <div className="text-xs text-zinc-500 dark:text-zinc-400">
        {zh
          ? `数据来源：/v1/model/catalog（同步时间：${CATALOG_UPDATED_AT}）。参考单价单位为平台「积分」（非人民币）；若账户配置了专属价格，实际扣费以接口返回的 cost 为准。点击模型 ID 可跳转至对应接口文档。`
          : `Source: /v1/model/catalog (synced at ${CATALOG_UPDATED_AT}). Unit prices are in platform Credits (not CNY); actual billing follows the cost field returned by the API. Click any Model ID to open its API reference.`}
      </div>
    </div>
  );
}

export function ModelLimitsCard({ model, models, locale = 'zh' }) {
  const zh = locale !== 'en';
  const wanted = useMemo(() => {
    const list = Array.isArray(models) ? models : model ? [model] : [];
    return list.map((s) => String(s).trim().toLowerCase()).filter(Boolean);
  }, [model, models]);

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
          {zh ? '当前线上参数限制与参考单价（实时同步自 /v1/model/catalog）' : 'Live Parameter Limits & Unit Price (synced from /v1/model/catalog)'}
        </span>
        <span>{CATALOG_UPDATED_AT}</span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs border-collapse">
          <thead className="bg-zinc-50/60 dark:bg-zinc-900/40 text-zinc-500 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
            <tr>
              <th className="py-2 px-3 font-medium whitespace-nowrap">{zh ? '模型 ID' : 'Model ID'}</th>
              <th className="py-2 px-3 font-medium whitespace-nowrap">{zh ? '分辨率' : 'Resolution'}</th>
              {isVideo && <th className="py-2 px-3 font-medium whitespace-nowrap">{zh ? '时长' : 'Duration'}</th>}
              <th className="py-2 px-3 font-medium whitespace-nowrap">{zh ? '比例' : 'Ratios'}</th>
              <th className="py-2 px-3 font-medium whitespace-nowrap">{zh ? '素材上限' : 'Ref Limits'}</th>
              {isVideo && <th className="py-2 px-3 font-medium whitespace-nowrap">{zh ? '首尾帧' : 'Frames'}</th>}
              <th className="py-2 px-3 font-medium whitespace-nowrap">{zh ? '参考单价（积分）' : 'Unit Price (Credits)'}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-200 dark:divide-zinc-800">
            {matched.map((m) => {
              const refs = [];
              if (m.refImages > 0) refs.push(zh ? `图 ≤ ${m.refImages}` : `Img ≤ ${m.refImages}`);
              if (m.kind === 'video' && m.refVideos > 0) refs.push(zh ? `视 ≤ ${m.refVideos}` : `Vid ≤ ${m.refVideos}`);
              if (m.kind === 'video' && m.refAudios > 0) refs.push(zh ? `音 ≤ ${m.refAudios}` : `Aud ≤ ${m.refAudios}`);
              const refText = refs.length ? refs.join(' / ') : (zh ? '不支持' : 'None');
              const priceText = zh
                ? m.price
                : m.price.replace('积分/次', 'credits/task').replace('积分/s', 'credits/s');
              return (
                <tr key={m.id}>
                  <td className="py-2 px-3 font-mono font-semibold text-zinc-900 dark:text-zinc-100 whitespace-nowrap">{m.id}</td>
                  <td className="py-2 px-3 text-zinc-700 dark:text-zinc-300">
                    {m.resolutions?.length ? (
                      <div className="flex flex-wrap gap-1 min-w-[72px]">
                        {m.resolutions.map((r) => (
                          <span key={r} className="inline-block px-1.5 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 font-mono whitespace-nowrap">{r}</span>
                        ))}
                      </div>
                    ) : '—'}
                  </td>
                  {isVideo && <td className="py-2 px-3 whitespace-nowrap text-zinc-700 dark:text-zinc-300">{m.durationText || '—'}</td>}
                  <td className="py-2 px-3 text-zinc-700 dark:text-zinc-300">
                    {m.ratios?.length ? (
                      <div className="flex flex-wrap gap-1 min-w-[160px]">
                        {m.ratios.map((r) => (
                          <span key={r} className="inline-block px-1.5 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 font-mono whitespace-nowrap">{r}</span>
                        ))}
                      </div>
                    ) : '—'}
                  </td>
                  <td className="py-2 px-3 whitespace-nowrap text-zinc-700 dark:text-zinc-300">{refText}</td>
                  {isVideo && <td className="py-2 px-3 whitespace-nowrap text-zinc-700 dark:text-zinc-300">{m.supportsFrames ? (zh ? '支持' : 'Yes') : (zh ? '不支持' : 'No')}</td>}
                  <td className="py-2 px-3 whitespace-nowrap font-mono text-zinc-700 dark:text-zinc-300">{priceText}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
