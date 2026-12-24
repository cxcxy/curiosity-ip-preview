#!/usr/bin/env python3
"""Reusable authoritative manifest.json + IP母版验收总览.html builder.

Scans the entire IP母版/v1.0_蓝毛线女孩与粉猫/ directory (00 through 07),
computes real pixel dimensions, RGBA/alpha corner checks, content bounding boxes,
3D/video/Flow 500+500 library stats, writes root `manifest.json`, and builds the
zero-dependency interactive master QA dashboard `IP母版验收总览.html`.

Safe to re-run at any time as workers add new 2D, 3D, or Flow 500x2 assets:
    python3 IP母版/v1.0_蓝毛线女孩与粉猫/06-程序与AI视频接口/rebuild_manifest_and_dashboard.py
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
VIDEO_EXTS = {".mp4", ".mov", ".webm"}
MODEL_EXTS = {".glb", ".gltf", ".blend", ".obj", ".fbx"}
DOC_EXTS = {".md", ".txt"}
DATA_EXTS = {".json", ".csv"}
SCRIPT_EXTS = {".py", ".ts", ".tsx", ".js"}
HTML_EXTS = {".html", ".htm"}

CATEGORY_META = [
    ("00-基准源图", "base", "00 基准源图", "Canonical Anchor, Lossless Split, Zero-Halo RGBA & Calibration"),
    ("01-蓝毛线女孩", "girl", "01 蓝毛线女孩", "6-Views, Expressions/Gaze/5 Visemes & High-Freq Poses"),
    ("02-粉猫", "cat", "02 粉猫", "6-Views, Deadpan/Gaze/Male-Voice Speaking & High-Freq Poses"),
    ("03-双人同框与互动", "duo", "03 双人互动", "Strict 60% Ratio Duo Keyframes (16:9 & 1:1)"),
    ("04-主页头像与品牌视觉", "homepage", "04 主页品牌", "Optical Circular Avatars (108-32px) & 3 Neutral Gallery Banners"),
    ("05-3D母版", "3d", "05 3D母版", "Blender 5.2.3 LTS Rigs, GLB Exports & Deterministic Renders"),
    ("06-程序与AI视频接口", "api", "06 程序接口", "Remotion/HyperFrames Spec, AI Video Guide & Motion JSON"),
    ("07-Flow多维度500素材库", "flow", "07 Flow 500×2", "Google Flow 500 Girl + 500 Cat Multi-Dimensional Asset Library"),
]

PALETTE = [
    {"id": "G_blue_main", "role": "G 蓝毛线主色", "hex": "#0150E6", "rgb": [1, 80, 230]},
    {"id": "G_blue_hi", "role": "G 蓝毛线亮部", "hex": "#1975FC", "rgb": [25, 117, 252]},
    {"id": "G_blue_dark", "role": "G 蓝毛线暗部", "hex": "#002083", "rgb": [0, 32, 131]},
    {"id": "G_skin", "role": "G 哑光素瓷肤", "hex": "#F6C4AE", "rgb": [246, 196, 174]},
    {"id": "G_blush", "role": "G 柔桃微腮红", "hex": "#EAA38D", "rgb": [234, 163, 141]},
    {"id": "G_iris", "role": "G 冷感蓝虹膜", "hex": "#6994C9", "rgb": [105, 148, 201]},
    {"id": "C_pink_main", "role": "C 粉猫长绒主色", "hex": "#FC4DA2", "rgb": [252, 77, 162]},
    {"id": "C_pink_hi", "role": "C 粉猫毛尖亮部", "hex": "#FD98CF", "rgb": [253, 152, 207]},
    {"id": "C_pink_dark", "role": "C 粉猫深层阴影", "hex": "#CF1E63", "rgb": [207, 30, 99]},
    {"id": "C_muzzle", "role": "C 月牙嘴套(仅正面)", "hex": "#FCE0EB", "rgb": [252, 224, 235]},
    {"id": "BG_white", "role": "中性影棚纯白", "hex": "#FFFFFF", "rgb": [255, 255, 255]},
    {"id": "BG_paper", "role": "暖纸编辑白", "hex": "#FAF7F2", "rgb": [250, 247, 242]},
    {"id": "BG_navy", "role": "深夜墨蓝底", "hex": "#101525", "rgb": [16, 21, 37]},
]

ANCHORS = {
    "coordinateSystem": "Top-left (0,0), x right, y down, px on canonical 1254x1254 centered canvas (cx=627, ground_y=1139).",
    "girl": {
        "srcCanvas": [1254, 1254],
        "footCenter": [627, 1139],
        "measuredBounds": {"x": 336, "y": 158, "w": 583, "h": 982, "groundY": 1139},
        "originalDuoBounds": {"x": 165, "y": 158, "w": 583, "h": 982, "groundY": 1139},
        "structural": {
            "S1_crownTop": [616, 158],
            "S2_strayYarnRoot": [802, 232],
            "S3_strayYarnTip": [896, 229],
            "S4_headLeft": [336, 445],
            "S5_headRight": [918, 445],
            "S6_chin": [606, 677],
            "S7_leftFingertip": [452, 888],
            "S8_rightFingertip": [774, 888],
            "S9_leftBootSole": [582, 1139],
            "S10_rightBootSole": [648, 1139],
        },
        "expression": {
            "E1_leftEyeOuter": [446, 558],
            "E2_leftPupil": [521, 571],
            "E3_leftEyeInner": [560, 565],
            "E4_rightEyeInner": [652, 564],
            "E5_rightPupil": [692, 569],
            "E6_rightEyeOuter": [755, 554],
            "E7_noseTip": [609, 585],
            "E8_mouthCenter": [606, 614],
        },
    },
    "cat": {
        "srcCanvas": [1254, 1254],
        "footCenter": [627, 1139],
        "measuredBounds": {"x": 423, "y": 547, "w": 409, "h": 593, "bodyEarTopY": 730, "bodyEarHeight": 409, "groundY": 1139},
        "originalDuoBounds": {"x": 666, "y": 546, "w": 409, "h": 593, "groundY": 1138},
        "structural": {
            "S1_tailArchTop": [616, 547],
            "S2_tailLeftExtreme": [479, 662],
            "S3_tailTipBottom": [513, 728],
            "S4_tailRootCenterBack": [649, 766],
            "S5_leftEarTip": [531, 747],
            "S6_rightEarTip": [730, 749],
            "S7_bodyLeft": [423, 955],
            "S8_bodyRight": [831, 955],
            "S9_leftPawSole": [575, 1139],
            "S10_rightPawSole": [688, 1139],
        },
        "expression": {
            "E1_leftEyeCenter": [586, 878],
            "E2_leftPupil": [588, 882],
            "E3_rightEyeCenter": [685, 878],
            "E4_rightPupil": [682, 882],
            "E5_muzzleBottom": [635, 986],
            "E6_hiddenMouthAnchor": [635, 932],
        },
    },
}


def inspect_image(path: Path, fast_header_only: bool = False) -> Dict[str, Any]:
    """Compute real pixel dimensions, RGBA mode, corner alpha, and non-bg content bounding box.

    When fast_header_only=True (used for full-bleed non-RGBA Flow 500x2 scene renders),
    reads real PNG/JPEG header size & mode without decoding multi-megapixel RGB buffers.
    """
    info: Dict[str, Any] = {}
    try:
        with Image.open(path) as im:
            w, h = im.size
            mode = im.mode
            has_alpha = mode in ("RGBA", "LA") or (mode == "P" and "transparency" in im.info)
            info["width"] = int(w)
            info["height"] = int(h)
            info["mode"] = mode
            info["hasAlpha"] = bool(has_alpha)
            info["meets1024"] = bool(max(w, h) >= 1024)

            if fast_header_only and not has_alpha:
                info["whiteBgDetected"] = False
                info["bounds"] = {"x": 0, "y": 0, "w": int(w), "h": int(h), "groundY": int(h - 1)}
                return info

            if has_alpha:
                rgba = im.convert("RGBA")
                arr = np.asarray(rgba)
                a = arr[:, :, 3]
                corners = [int(a[0, 0]), int(a[0, w - 1]), int(a[h - 1, 0]), int(a[h - 1, w - 1])]
                info["cornersTransparent"] = all(c == 0 for c in corners)
                info["cornerAlphas"] = corners
                ys, xs = np.where(a > 10)
                if len(xs) > 0:
                    x0, x1 = int(xs.min()), int(xs.max())
                    y0, y1 = int(ys.min()), int(ys.max())
                    info["bounds"] = {
                        "x": x0,
                        "y": y0,
                        "w": x1 - x0 + 1,
                        "h": y1 - y0 + 1,
                        "groundY": y1,
                    }
                    info["opaqueCoverage"] = round(float((a > 10).mean()), 4)
                else:
                    info["bounds"] = None
                    info["opaqueCoverage"] = 0.0
            else:
                rgb = np.asarray(im.convert("RGB"))
                # Check if predominantly pure white background to estimate content bbox
                corners_rgb = [rgb[0, 0], rgb[0, w - 1], rgb[h - 1, 0], rgb[h - 1, w - 1]]
                white_corners = all(int(c.min()) >= 248 for c in corners_rgb)
                info["whiteBgDetected"] = white_corners
                if white_corners:
                    non_white = (rgb < 248).any(axis=2)
                    ys, xs = np.where(non_white)
                    if len(xs) > 0:
                        x0, x1 = int(xs.min()), int(xs.max())
                        y0, y1 = int(ys.min()), int(ys.max())
                        info["bounds"] = {
                            "x": x0,
                            "y": y0,
                            "w": x1 - x0 + 1,
                            "h": y1 - y0 + 1,
                            "groundY": y1,
                        }
                    else:
                        info["bounds"] = None
                else:
                    info["bounds"] = {"x": 0, "y": 0, "w": int(w), "h": int(h), "groundY": int(h - 1)}
    except Exception as exc:
        info["inspectError"] = str(exc)
    return info


def classify_kind(ext: str) -> str:
    if ext in IMAGE_EXTS:
        return "image"
    if ext in VIDEO_EXTS:
        return "video"
    if ext in MODEL_EXTS:
        return "model3d"
    if ext in HTML_EXTS:
        return "html"
    if ext in DATA_EXTS:
        return "data"
    if ext in SCRIPT_EXTS:
        return "script"
    if ext in DOC_EXTS:
        return "doc"
    return "other"


def inspect_flow_library(root: Path) -> Dict[str, Any]:
    """Read Flow 500+500 specs and count generated media if available."""
    flow_dir = root / "07-Flow多维度500素材库"
    specs_dir = flow_dir / "specs"
    gen_dir = flow_dir / "generated"
    preview_html = flow_dir / "preview" / "Flow千图素材库浏览器.html"

    info: Dict[str, Any] = {
        "girlPlanned": 0,
        "catPlanned": 0,
        "girlDimensions": [],
        "catDimensions": [],
        "girlGeneratedCount": 0,
        "catGeneratedCount": 0,
        "girlGeneratedVideos": 0,
        "catGeneratedVideos": 0,
        "hasPreviewDashboard": preview_html.exists(),
        "previewPath": "07-Flow多维度500素材库/preview/Flow千图素材库浏览器.html" if preview_html.exists() else None,
        "progressLedger": None,
    }

    for key, fname in [
        ("girl", "蓝毛线女孩-500多维度素材规划.json"),
        ("cat", "粉猫-500多维度素材规划.json"),
    ]:
        p = specs_dir / fname
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                items = data if isinstance(data, list) else data.get("items", data.get("entries", []))
                info[f"{key}Planned"] = len(items)
                dims: Dict[str, Dict[str, Any]] = {}
                for it in items:
                    dc = it.get("dimension_code", "D??")
                    dn = it.get("dimension_name", "")
                    if dc not in dims:
                        dims[dc] = {"code": dc, "name": dn, "count": 0, "media_type": it.get("media_type", "image")}
                    dims[dc]["count"] += 1
                info[f"{key}Dimensions"] = [dims[k] for k in sorted(dims.keys())]
            except Exception as exc:
                info[f"{key}SpecError"] = str(exc)

    for key in ("girl", "cat"):
        gpath = gen_dir / key
        if gpath.exists():
            imgs = 0
            vids = 0
            for f in gpath.rglob("*"):
                if f.is_file() and not f.name.startswith("."):
                    e = f.suffix.lower()
                    if e in IMAGE_EXTS:
                        imgs += 1
                    elif e in VIDEO_EXTS:
                        vids += 1
            info[f"{key}GeneratedCount"] = imgs
            info[f"{key}GeneratedVideos"] = vids

    ledger = gen_dir / "flow_progress.json"
    if ledger.exists():
        try:
            raw_ledger = json.loads(ledger.read_text(encoding="utf-8"))
            info["progressLedger"] = {
                "path": "07-Flow多维度500素材库/generated/flow_progress.json",
                "schema_version": raw_ledger.get("schema_version"),
                "updated_at": raw_ledger.get("updated_at"),
                "stats": raw_ledger.get("stats"),
                "itemCount": len(raw_ledger.get("items", [])),
            }
        except Exception:
            pass

    return info


def scan_workspace(root: Path) -> Dict[str, Any]:
    """Scan all folders 00..07 + root docs and construct complete manifest dict."""
    cat_by_folder = {folder: (key, title, desc) for folder, key, title, desc in CATEGORY_META}
    assets: List[Dict[str, Any]] = []
    cat_stats: Dict[str, Dict[str, Any]] = {}
    for folder, key, title, desc in CATEGORY_META:
        cat_stats[key] = {
            "key": key,
            "folder": folder,
            "title": title,
            "description": desc,
            "totalFiles": 0,
            "images": 0,
            "rgbaCutouts": 0,
            "meets1024": 0,
            "videos": 0,
            "models3d": 0,
            "docsAndData": 0,
        }

    # Include root spec markdown files
    root_docs = []
    for f in sorted(root.iterdir()):
        if f.is_file() and not f.name.startswith(".") and f.name not in ("manifest.json", "IP母版验收总览.html"):
            st = f.stat()
            root_docs.append({
                "name": f.name,
                "path": f.name,
                "kind": classify_kind(f.suffix.lower()),
                "bytes": st.st_size,
            })

    idx = 0
    ignored_intermediate_frames = 0
    for folder, key, title, desc in CATEGORY_META:
        fdir = root / folder
        if not fdir.exists():
            continue
        for p in sorted(fdir.rglob("*")):
            if not p.is_file() or p.name.startswith("."):
                continue
            # Skip Blender auto-backups, gitignored raw/ and intermediate 3D debug frames (frames/, keyframes/, turntable/)
            if p.suffix.lower() in (".blend1", ".blend2", ".pyc") or "__pycache__" in p.parts:
                continue
            rel = p.relative_to(root).as_posix()
            if (
                "/renders/frames/" in f"/{rel}"
                or "/renders/keyframes/" in f"/{rel}"
                or "/renders/turntable/" in f"/{rel}"
                or "/05-3D母版/raw/" in f"/{rel}"
                or "/05-3D母版/textures/" in f"/{rel}"
            ):
                ignored_intermediate_frames += 1
                continue
            sub_parts = p.relative_to(fdir).parts
            subcat = sub_parts[0] if len(sub_parts) > 1 else "根目录"
            ext = p.suffix.lower()
            kind = classify_kind(ext)
            st = p.stat()
            idx += 1

            entry: Dict[str, Any] = {
                "id": f"A-{idx:04d}",
                "category": key,
                "categoryFolder": folder,
                "subcategory": subcat,
                "name": p.name,
                "stem": p.stem,
                "path": rel,
                "ext": ext,
                "kind": kind,
                "bytes": int(st.st_size),
                "mtime": dt.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
            }

            cs = cat_stats[key]
            cs["totalFiles"] += 1

            if kind == "image":
                cs["images"] += 1
                img_info = inspect_image(p, fast_header_only=(key == "flow"))
                entry.update(img_info)
                is_rgba = bool(img_info.get("hasAlpha", False))
                is_shadow = "阴影" in p.name or "shadow" in p.name.lower()
                is_subtile = "/renders/turntable/" in f"/{rel}"
                is_overview = any(tok in p.name for tok in ("总览", "质检", "标尺", "标定", "对比", "转台", "关键帧校验"))
                entry["isRgbaCutout"] = is_rgba and not is_shadow
                entry["isShadowLayer"] = is_shadow
                entry["isSubtile"] = is_subtile
                entry["isOverviewSheet"] = is_overview
                if entry["isRgbaCutout"]:
                    cs["rgbaCutouts"] += 1
                if img_info.get("meets1024"):
                    cs["meets1024"] += 1
            elif kind == "video":
                cs["videos"] += 1
            elif kind == "model3d":
                cs["models3d"] += 1
            else:
                cs["docsAndData"] += 1

            assets.append(entry)

    flow_info = inspect_flow_library(root)

    # Aggregate QA summary
    img_assets = [a for a in assets if a["kind"] == "image"]
    rgba_assets = [a for a in img_assets if a.get("isRgbaCutout")]
    rgba_corner_pass = [a for a in rgba_assets if a.get("cornersTransparent")]
    non_shadow_imgs = [a for a in img_assets if not a.get("isShadowLayer") and not a.get("isSubtile")]
    hi_res_pass = [a for a in non_shadow_imgs if a.get("meets1024")]

    manifest: Dict[str, Any] = {
        "schemaVersion": "1.0.0",
        "assetVersion": "v1.0-blue-pink",
        "projectName": "守住你的好奇心 · 蓝毛线女孩（G）+ 粉猫（C）双 IP 母版",
        "generatedAt": dt.datetime.now().isoformat(timespec="seconds"),
        "rootDir": "IP母版/v1.0_蓝毛线女孩与粉猫",
        "canonicalAnchor": "00-基准源图/00-双人原始母图-1254.png",
        "rootDocs": root_docs,
        "invariants": {
            "girlHeightPx": 982,
            "catTotalHeightPx": 593,
            "catEarHeightPx": 409,
            "measuredRatio": 0.6039,
            "targetRatio": 0.60,
            "ratioTolerance": 0.02,
            "groundLineY": 1139,
            "srcCanvas": [1254, 1254],
            "stage1080p": {"girlHeight": 600, "catRestHeight": 360, "catEarHeight": 248, "groundY": 795},
            "noHorizontalFlip": True,
            "girlNoHair": True,
            "girlStrayYarnSide": "character_left_top (screen_right in front, screen_left in back)",
            "girlVisemes": ["closed", "slight_open", "wide_flat", "round_small", "fv_contact"],
            "catVoiceGender": "male",
            "catMouthDefault": "mouthless",
            "catTailRoot": "center_back_between_ears",
            "catTailFrontCurl": "arches_right_hangs_left",
            "catBackMuzzle": "none_solid_pink_fur",
        },
        "anchors": ANCHORS,
        "palette": PALETTE,
        "summary": {
            "totalFiles": len(assets),
            "totalImages": len(img_assets),
            "rgbaCutouts": len(rgba_assets),
            "rgbaCornersPass": len(rgba_corner_pass),
            "imagesMeet1024": len(hi_res_pass),
            "imagesNonShadow": len(non_shadow_imgs),
            "totalVideos": sum(1 for a in assets if a["kind"] == "video"),
            "totalModels3d": sum(1 for a in assets if a["kind"] == "model3d"),
            "ignoredIntermediate3dFrames": ignored_intermediate_frames,
            "flowPlannedTotal": flow_info["girlPlanned"] + flow_info["catPlanned"],
            "flowGeneratedTotal": flow_info["girlGeneratedCount"] + flow_info["catGeneratedCount"] + flow_info["girlGeneratedVideos"] + flow_info["catGeneratedVideos"],
        },
        "categories": list(cat_stats.values()),
        "flowLibrary": flow_info,
        "assets": assets,
    }
    return manifest


def build_dashboard_html(manifest: Dict[str, Any]) -> str:
    """Render zero-dependency standalone interactive QA dashboard HTML with embedded manifest data."""
    payload = json.dumps(manifest, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>守住你的好奇心 · IP 母版验收总览（v1.0 蓝毛线女孩 &amp; 粉猫）</title>
  <style>
    :root {{
      --paper: #FAF7F2;
      --surface: #FFFFFF;
      --ink: #171A24;
      --muted: #61687A;
      --line: #E6E1D8;
      --cobalt: #0150E6;
      --cobalt-soft: rgba(1, 80, 230, 0.10);
      --pink: #FC4DA2;
      --pink-soft: rgba(252, 77, 162, 0.10);
      --pass: #118A4E;
      --pass-bg: #E7F7EE;
      --warn: #B76E00;
      --warn-bg: #FFF4DE;
      --qa-bg: #FFFFFF;
      --qa-ink: #181B24;
      --radius-lg: 18px;
      --radius-md: 12px;
      --shadow: 0 10px 28px rgba(16, 21, 37, 0.06);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font: 14px/1.55 -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", system-ui, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--cobalt); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}

    /* Top Sticky Bar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 40;
      background: rgba(250, 247, 242, 0.92);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--line);
    }}
    .topbar-inner {{
      max-width: 1420px;
      margin: 0 auto;
      padding: 14px 22px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .brand-mark {{
      display: flex;
      gap: 4px;
      align-items: center;
    }}
    .brand-mark i {{
      display: block;
      height: 22px;
      border-radius: 4px;
    }}
    .brand h1 {{
      margin: 0;
      font-size: 18px;
      font-weight: 700;
      letter-spacing: -0.015em;
    }}
    .brand .ver {{
      font-size: 11.5px;
      color: var(--muted);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    .top-controls {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }}
    .bg-switcher {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: var(--surface);
      padding: 3px;
      border-radius: 999px;
      border: 1px solid var(--line);
    }}
    .bg-switcher button {{
      border: 0;
      background: transparent;
      color: var(--muted);
      font: 500 12px/1 inherit;
      padding: 6px 11px;
      border-radius: 999px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .bg-switcher button.active {{
      background: var(--ink);
      color: #fff;
    }}
    .bg-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      border: 1px solid rgba(0, 0, 0, 0.22);
      display: inline-block;
    }}
    .ruler-toggle {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 12px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid var(--line);
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
      user-select: none;
    }}
    .ruler-toggle input {{ accent-color: var(--cobalt); margin: 0; }}
    .quick-links {{
      display: inline-flex;
      gap: 8px;
    }}
    .qlink {{
      padding: 6px 12px;
      border-radius: 999px;
      background: var(--cobalt-soft);
      color: var(--cobalt);
      font-size: 12px;
      font-weight: 600;
    }}
    .qlink.pink {{
      background: var(--pink-soft);
      color: #C41A6D;
    }}

    /* Main Container */
    .wrap {{
      max-width: 1420px;
      margin: 0 auto;
      padding: 20px 22px 72px;
    }}

    /* KPI Strip */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }}
    @media (max-width: 1120px) {{ .kpi-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
    @media (max-width: 640px) {{ .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
    .kpi {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 14px 16px;
      box-shadow: var(--shadow);
    }}
    .kpi .k-label {{
      font-size: 11.5px;
      color: var(--muted);
      margin-bottom: 4px;
    }}
    .kpi .k-val {{
      font-size: 22px;
      font-weight: 750;
      font-variant-numeric: tabular-nums;
      letter-spacing: -0.02em;
    }}
    .kpi .k-sub {{
      font-size: 11.5px;
      color: var(--muted);
      margin-top: 3px;
    }}
    .badge-pass {{
      display: inline-block;
      padding: 2px 7px;
      border-radius: 999px;
      background: var(--pass-bg);
      color: var(--pass);
      font-size: 11px;
      font-weight: 650;
    }}
    .badge-warn {{
      display: inline-block;
      padding: 2px 7px;
      border-radius: 999px;
      background: var(--warn-bg);
      color: var(--warn);
      font-size: 11px;
      font-weight: 650;
    }}

    /* Interactive 60% Ratio Lab (Collapsible) */
    .lab-card {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--radius-lg);
      padding: 18px 20px;
      margin-bottom: 18px;
      box-shadow: var(--shadow);
    }}
    .lab-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      margin-bottom: 14px;
    }}
    .lab-head h2 {{ margin: 0; font-size: 16px; }}
    .lab-body {{
      display: grid;
      grid-template-columns: minmax(0, 1.35fr) minmax(280px, 0.65fr);
      gap: 18px;
      align-items: stretch;
    }}
    @media (max-width: 940px) {{ .lab-body {{ grid-template-columns: 1fr; }} }}
    .ratio-stage {{
      position: relative;
      height: 360px;
      border-radius: 14px;
      overflow: hidden;
      border: 1px solid var(--line);
      background: var(--qa-bg);
      transition: background 0.15s ease;
    }}
    .ratio-stage.checker {{
      background-image:
        linear-gradient(45deg, #d5d8e0 25%, transparent 25%),
        linear-gradient(-45deg, #d5d8e0 25%, transparent 25%),
        linear-gradient(45deg, transparent 75%, #d5d8e0 75%),
        linear-gradient(-45deg, transparent 75%, #d5d8e0 75%);
      background-size: 18px 18px;
      background-position: 0 0, 0 9px, 9px -9px, -9px 0;
      background-color: #f3f5f8;
    }}
    .stage-actor {{
      position: absolute;
      pointer-events: none;
    }}
    .stage-actor img {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
    }}
    .rline {{
      position: absolute;
      left: 0; right: 0;
      pointer-events: none;
      border-top: 1.5px dashed;
    }}
    .rline span {{
      position: absolute;
      right: 10px;
      top: -19px;
      font: 600 10.5px/1.3 ui-monospace, SFMono-Regular, Menlo, monospace;
      padding: 2px 6px;
      border-radius: 4px;
      color: #fff;
    }}
    .lab-info {{
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      background: var(--paper);
      border-radius: 14px;
      padding: 16px;
      border: 1px solid var(--line);
    }}
    .lab-info h3 {{ margin: 0 0 6px; font-size: 14px; }}
    .inv-list {{
      margin: 0;
      padding: 0;
      list-style: none;
      font-size: 12.5px;
      color: var(--muted);
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .inv-list strong {{ color: var(--ink); }}
    .palette-mini {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 8px;
    }}
    .p-chip {{
      width: 24px;
      height: 24px;
      border-radius: 7px;
      border: 1px solid rgba(0, 0, 0, 0.14);
      cursor: pointer;
    }}

    /* Category Tabs & Search */
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
    }}
    .tabs {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .tab {{
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--ink);
      font: 500 12.5px/1 inherit;
      padding: 8px 13px;
      border-radius: 999px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.15s ease;
    }}
    .tab:hover {{ border-color: var(--cobalt); }}
    .tab.active {{
      background: var(--cobalt);
      border-color: var(--cobalt);
      color: #fff;
    }}
    .tab .cnt {{
      font-size: 11px;
      opacity: 0.78;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    .filters {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }}
    .search-box {{
      border: 1px solid var(--line);
      background: var(--surface);
      border-radius: 999px;
      padding: 7px 14px;
      font: inherit;
      font-size: 13px;
      width: 240px;
      outline: none;
    }}
    .search-box:focus {{ border-color: var(--cobalt); }}
    .fchip {{
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--muted);
      font: 500 12px/1 inherit;
      padding: 7px 11px;
      border-radius: 999px;
      cursor: pointer;
    }}
    .fchip.active {{
      background: var(--ink);
      color: #fff;
      border-color: var(--ink);
    }}

    /* Flow Banner Card (shown in Flow tab) */
    .flow-summary {{
      display: none;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 18px 20px;
      margin-bottom: 16px;
    }}
    .flow-summary.visible {{ display: block; }}
    .flow-dims {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
      gap: 8px;
      margin-top: 12px;
    }}
    .fdim {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 8px 10px;
      font-size: 12px;
      display: flex;
      justify-content: space-between;
      gap: 6px;
    }}

    /* Asset Grid */
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 16px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 16px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: var(--shadow);
      transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    .card:hover {{ transform: translateY(-2px); border-color: rgba(1, 80, 230, 0.35); }}
    .thumb {{
      position: relative;
      height: 215px;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      cursor: zoom-in;
      background: #F4F5F8;
      border-bottom: 1px solid var(--line);
    }}
    .thumb.rgba-surface {{
      background: var(--qa-bg);
    }}
    .thumb.rgba-surface.checker {{
      background-image:
        linear-gradient(45deg, #d5d8e0 25%, transparent 25%),
        linear-gradient(-45deg, #d5d8e0 25%, transparent 25%),
        linear-gradient(45deg, transparent 75%, #d5d8e0 75%),
        linear-gradient(-45deg, transparent 75%, #d5d8e0 75%);
      background-size: 16px 16px;
      background-position: 0 0, 0 8px, 8px -8px, -8px 0;
      background-color: #f4f5f8;
    }}
    .thumb img, .thumb video {{
      max-width: 100%;
      max-height: 100%;
      object-fit: contain;
      display: block;
    }}
    .thumb-file-icon {{
      text-align: center;
      padding: 20px;
      color: var(--muted);
    }}
    .thumb-file-icon .ext {{
      display: inline-block;
      padding: 6px 14px;
      border-radius: 10px;
      background: var(--paper);
      border: 1px solid var(--line);
      font: 700 16px/1 ui-monospace, SFMono-Regular, Menlo, monospace;
      color: var(--cobalt);
      margin-bottom: 8px;
    }}
    .card-ruler {{
      position: absolute;
      inset: 0;
      pointer-events: none;
      display: none;
    }}
    body.show-ruler .card-ruler {{ display: block; }}
    .card-ruler .l-top {{ position: absolute; left: 0; right: 0; top: 12.6%; border-top: 1px dashed rgba(1, 80, 230, 0.85); }}
    .card-ruler .l-60 {{ position: absolute; left: 0; right: 0; top: 43.6%; border-top: 1.5px dashed rgba(252, 77, 162, 0.92); }}
    .card-ruler .l-gnd {{ position: absolute; left: 0; right: 0; top: 90.8%; border-top: 1.5px solid rgba(252, 77, 162, 0.85); }}
    .card-ruler .l-tag {{
      position: absolute;
      right: 6px;
      top: 43.6%;
      transform: translateY(-100%);
      background: rgba(252, 77, 162, 0.9);
      color: #fff;
      font: 700 9.5px/1.3 ui-monospace, SFMono-Regular, Menlo, monospace;
      padding: 1px 5px;
      border-radius: 3px;
    }}
    .card-body {{
      padding: 12px 14px 14px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      flex: 1;
    }}
    .card-title {{
      font-size: 13px;
      font-weight: 650;
      word-break: break-all;
      line-height: 1.35;
    }}
    .card-path {{
      font-size: 11px;
      color: var(--muted);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      word-break: break-all;
    }}
    .badges {{
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      margin-top: auto;
      padding-top: 4px;
    }}
    .tag {{
      font-size: 10.5px;
      padding: 2px 7px;
      border-radius: 6px;
      background: var(--paper);
      border: 1px solid var(--line);
      color: var(--muted);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    .tag.rgba {{ background: var(--cobalt-soft); color: var(--cobalt); border-color: transparent; font-weight: 650; }}
    .tag.pass {{ background: var(--pass-bg); color: var(--pass); border-color: transparent; font-weight: 650; }}
    .tag.pink {{ background: var(--pink-soft); color: #C2186A; border-color: transparent; font-weight: 650; }}

    .empty {{
      text-align: center;
      padding: 54px 20px;
      color: var(--muted);
      background: var(--surface);
      border-radius: 16px;
      border: 1px dashed var(--line);
    }}

    /* Lightbox */
    .lightbox {{
      position: fixed;
      inset: 0;
      z-index: 100;
      background: rgba(12, 15, 24, 0.86);
      backdrop-filter: blur(8px);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }}
    .lightbox.open {{ display: flex; }}
    .lb-box {{
      width: min(1220px, 100%);
      max-height: 92vh;
      background: var(--surface);
      border-radius: 18px;
      overflow: hidden;
      display: grid;
      grid-template-columns: minmax(0, 1.6fr) minmax(270px, 0.65fr);
      box-shadow: 0 28px 80px rgba(0, 0, 0, 0.45);
    }}
    @media (max-width: 900px) {{ .lb-box {{ grid-template-columns: 1fr; overflow-y: auto; }} }}
    .lb-stage {{
      position: relative;
      min-height: 480px;
      max-height: 82vh;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: auto;
      background: var(--qa-bg);
      padding: 18px;
    }}
    .lb-stage.checker {{
      background-image:
        linear-gradient(45deg, #d5d8e0 25%, transparent 25%),
        linear-gradient(-45deg, #d5d8e0 25%, transparent 25%),
        linear-gradient(45deg, transparent 75%, #d5d8e0 75%),
        linear-gradient(-45deg, transparent 75%, #d5d8e0 75%);
      background-size: 20px 20px;
      background-position: 0 0, 0 10px, 10px -10px, -10px 0;
      background-color: #f4f5f8;
    }}
    .lb-media-wrap {{
      position: relative;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: transform 0.15s ease;
    }}
    .lb-media-wrap img, .lb-media-wrap video {{
      max-width: 100%;
      max-height: 76vh;
      display: block;
    }}
    .lb-ruler {{
      position: absolute;
      inset: 0;
      pointer-events: none;
      display: none;
    }}
    .lb-ruler.on {{ display: block; }}
    .lb-ruler .rl {{ position: absolute; left: 0; right: 0; border-top: 1.5px dashed; }}
    .lb-ruler .rl span {{
      position: absolute; left: 6px; top: -18px;
      font: 700 10.5px/1.3 ui-monospace, SFMono-Regular, Menlo, monospace;
      color: #fff; padding: 1px 6px; border-radius: 4px;
    }}
    .lb-side {{
      padding: 20px;
      border-left: 1px solid var(--line);
      display: flex;
      flex-direction: column;
      gap: 12px;
      overflow-y: auto;
    }}
    .lb-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
    }}
    .lb-head h3 {{ margin: 0; font-size: 16px; word-break: break-all; }}
    .lb-close {{
      border: 1px solid var(--line);
      background: var(--paper);
      width: 32px; height: 32px;
      border-radius: 999px;
      cursor: pointer;
      font-size: 16px;
      flex-shrink: 0;
    }}
    .lb-kv {{
      margin: 0;
      display: grid;
      grid-template-columns: 96px minmax(0, 1fr);
      gap: 6px 10px;
      font-size: 12.5px;
    }}
    .lb-kv dt {{ color: var(--muted); }}
    .lb-kv dd {{ margin: 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; word-break: break-all; }}
    .lb-actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: auto;
      padding-top: 10px;
      border-top: 1px solid var(--line);
    }}
    .lb-btn {{
      border: 1px solid var(--line);
      background: var(--paper);
      color: var(--ink);
      font: 500 12px/1 inherit;
      padding: 8px 12px;
      border-radius: 999px;
      cursor: pointer;
    }}
    .lb-btn.primary {{ background: var(--cobalt); color: #fff; border-color: var(--cobalt); }}

    .toast {{
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%) translateY(16px);
      background: #101525;
      color: #fff;
      padding: 8px 16px;
      border-radius: 999px;
      font-size: 12.5px;
      opacity: 0;
      pointer-events: none;
      transition: all 0.2s ease;
      z-index: 200;
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}
  </style>
</head>
<body>
  <div class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <span class="brand-mark">
          <i style="width:8px;background:#0150E6"></i>
          <i style="width:6px;background:#FC4DA2"></i>
        </span>
        <div>
          <h1>守住你的好奇心 · IP 母版验收总览</h1>
          <div class="ver" id="metaVer">v1.0-blue-pink</div>
        </div>
      </div>

      <div class="top-controls">
        <div class="bg-switcher" id="bgSwitcher" role="group" aria-label="RGBA 透明图三底质检切换">
          <button data-bg="#FFFFFF" class="active"><span class="bg-dot" style="background:#FFFFFF"></span>白底 #FFFFFF</button>
          <button data-bg="#808080"><span class="bg-dot" style="background:#808080"></span>中灰 #808080</button>
          <button data-bg="#14161D"><span class="bg-dot" style="background:#14161D"></span>深底 #14161D</button>
          <button data-bg="checker"><span class="bg-dot" style="background:repeating-conic-gradient(#ccc 0 25%,#fff 0 50%) 50%/8px 8px"></span>棋盘格</button>
        </div>
        <label class="ruler-toggle">
          <input type="checkbox" id="toggleRuler">
          60% 比例标尺叠加
        </label>
        <div class="quick-links" id="quickLinks"></div>
      </div>
    </div>
  </div>

  <main class="wrap">
    <section class="kpi-grid" id="kpiGrid"></section>

    <section class="lab-card" id="ratioLabCard">
      <div class="lab-head">
        <h2>实时三底抠图 &amp; 60% 同框比例标尺校准台（实时读取 00-基准源图 RGBA）</h2>
        <div style="display:flex;gap:10px;align-items:center;font-size:12.5px;color:var(--muted);">
          <label>女孩缩放高度：<strong id="labGirlPx" style="color:var(--ink)">270px</strong>
            <input type="range" id="labScale" min="180" max="310" value="270" style="vertical-align:middle;accent-color:#0150E6;">
          </label>
          <span class="badge-pass" id="labRatioBadge">粉猫 / 女孩 = 60.0% PASS</span>
        </div>
      </div>
      <div class="lab-body">
        <div class="ratio-stage" id="ratioStage">
          <div class="stage-actor" id="labGirl">
            <img src="00-基准源图/G-正面接触阴影.png" alt="G shadow">
            <img src="00-基准源图/G-正面基准-RGBA.png" alt="G RGBA">
          </div>
          <div class="stage-actor" id="labCat">
            <img src="00-基准源图/C-正面接触阴影.png" alt="C shadow">
            <img src="00-基准源图/C-正面基准-RGBA.png" alt="C RGBA">
          </div>
          <div class="rline" id="rlGirlTop" style="border-color:#0150E6"><span style="background:#0150E6">100% 女孩头顶</span></div>
          <div class="rline" id="rlCatTop" style="border-color:#FC4DA2"><span style="background:#FC4DA2">60.0% 粉猫问号尾顶</span></div>
          <div class="rline" id="rlCatEar" style="border-color:#CF1E63"><span style="background:#CF1E63">41.6% 粉猫耳顶</span></div>
          <div class="rline" id="rlGround" style="border-color:#118A4E;border-top-style:solid;"><span style="background:#118A4E">0% 脚底/爪底锁线</span></div>
        </div>
        <div class="lab-info">
          <div>
            <h3>母版锁定铁律（v1.0 Canonical Lock）</h3>
            <ul class="inv-list">
              <li><strong>唯一源头：</strong>00-双人原始母图-1254.png（实测 593 / 982 = 60.4%）</li>
              <li><strong>蓝毛线女孩 (G)：</strong>无发无刘海 · 蓝线头在角色左上方头顶 · 5 克制口型</li>
              <li><strong>粉猫 (C)：</strong>男生/男声已确认 · 默认无嘴 · 背面全粉毛无白嘴套 · 问号尾根居中后方、正视尾尖向左</li>
              <li><strong>严禁水平翻转：</strong>no_horizontal_flip（换位只平移或切真视角）</li>
            </ul>
          </div>
          <div>
            <div style="font-size:12px;font-weight:650;margin-bottom:4px;">官方 13 色板（点击复制 HEX）</div>
            <div class="palette-mini" id="paletteMini"></div>
          </div>
        </div>
      </div>
    </section>

    <section class="toolbar">
      <div class="tabs" id="catTabs"></div>
      <div class="filters">
        <input type="search" class="search-box" id="searchInput" placeholder="搜索文件名、路径、规格...">
        <button class="fchip" id="fRgba">仅 RGBA 透明图</button>
        <button class="fchip" id="fOverview">总览 / 质检图</button>
        <button class="fchip" id="fMedia">仅图片 &amp; 视频</button>
      </div>
    </section>

    <section class="flow-summary" id="flowSummary"></section>
    <section class="grid" id="assetGrid"></section>
  </main>

  <div class="lightbox" id="lightbox">
    <div class="lb-box">
      <div class="lb-stage" id="lbStage">
        <div class="lb-media-wrap" id="lbMediaWrap">
          <div class="lb-ruler" id="lbRuler">
            <div class="rl" style="top:12.6%;border-color:#0150E6"><span style="background:#0150E6">100% 基准顶</span></div>
            <div class="rl" style="top:43.6%;border-color:#FC4DA2"><span style="background:#FC4DA2">60% 高度线</span></div>
            <div class="rl" style="top:90.8%;border-color:#118A4E;border-top-style:solid;"><span style="background:#118A4E">Ground 锁线</span></div>
          </div>
        </div>
      </div>
      <div class="lb-side">
        <div class="lb-head">
          <h3 id="lbTitle">资产预览</h3>
          <button class="lb-close" id="lbClose" title="关闭 (Esc)">✕</button>
        </div>
        <div class="badges" id="lbBadges"></div>
        <dl class="lb-kv" id="lbKv"></dl>
        <div class="lb-actions">
          <button class="lb-btn" id="lbPrev">← 上一项</button>
          <button class="lb-btn" id="lbNext">下一项 →</button>
          <button class="lb-btn" id="lbZoom">缩放 1× / 2×</button>
          <button class="lb-btn" id="lbToggleRuler">60% 标尺</button>
          <a class="lb-btn primary" id="lbOpenRaw" href="#" target="_blank">打开原文件</a>
        </div>
      </div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const MANIFEST = {payload};

    let currentBg = "#FFFFFF";
    let currentCat = "all";
    let onlyRgba = false;
    let onlyOverview = false;
    let onlyMedia = false;
    let searchTerm = "";
    let filteredAssets = [];
    let renderLimit = 120;
    let lbIndex = -1;
    let lbZoomed = false;

    const toastEl = document.getElementById("toast");
    let toastTimer = null;
    function showToast(msg) {{
      toastEl.textContent = msg;
      toastEl.classList.add("show");
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => toastEl.classList.remove("show"), 1800);
    }}

    function fmtBytes(n) {{
      if (n < 1024) return n + " B";
      if (n < 1048576) return (n / 1024).toFixed(1) + " KB";
      return (n / 1048576).toFixed(2) + " MB";
    }}

    function applyQaBg(bg) {{
      currentBg = bg;
      const isChecker = bg === "checker";
      document.documentElement.style.setProperty("--qa-bg", isChecker ? "#F4F5F8" : bg);
      document.querySelectorAll(".rgba-surface, #ratioStage, #lbStage").forEach((el) => {{
        el.classList.toggle("checker", isChecker);
      }});
      // Adjust contact shadow opacity on dark bg
      const shOp = bg === "#14161D" ? "0.42" : bg === "#808080" ? "0.75" : "0.92";
      document.querySelectorAll("#labGirl img:first-child, #labCat img:first-child").forEach((im) => {{
        im.style.opacity = shOp;
      }});
    }}

    function layoutRatioLab(girlH) {{
      const stageH = 360;
      const groundY = 326;
      const catH = girlH * 0.60;
      const catEarH = girlH * 0.416;
      const scaleG = girlH / 982;
      const scaleC = catH / 593;

      const stageW = document.getElementById("ratioStage").clientWidth || 720;
      const gFootX = stageW * 0.36;
      const cFootX = stageW * 0.64;

      const labG = document.getElementById("labGirl");
      const sizeG = 1254 * scaleG;
      labG.style.width = sizeG + "px";
      labG.style.height = sizeG + "px";
      labG.style.left = (gFootX - 627 * scaleG) + "px";
      labG.style.top = (groundY - 1139 * scaleG) + "px";

      const labC = document.getElementById("labCat");
      const sizeC = 1254 * scaleC;
      labC.style.width = sizeC + "px";
      labC.style.height = sizeC + "px";
      labC.style.left = (cFootX - 627 * scaleC) + "px";
      labC.style.top = (groundY - 1139 * scaleC) + "px";

      document.getElementById("rlGirlTop").style.top = (groundY - girlH) + "px";
      document.getElementById("rlCatTop").style.top = (groundY - catH) + "px";
      document.getElementById("rlCatEar").style.top = (groundY - catEarH) + "px";
      document.getElementById("rlGround").style.top = groundY + "px";
      document.getElementById("labGirlPx").textContent = `${{Math.round(girlH)}}px (粉猫 ${{Math.round(catH)}}px)`;
    }}

    function initChrome() {{
      document.getElementById("metaVer").textContent = `${{MANIFEST.assetVersion}} · 更新于 ${{MANIFEST.generatedAt}} · manifest.json 同步`;

      const ql = document.getElementById("quickLinks");
      const links = [
        {{ label: "头像与主页预览 ↗", href: "04-主页头像与品牌视觉/头像与主页预览.html", cls: "" }},
        {{ label: "manifest.json ↗", href: "manifest.json", cls: "" }},
      ];
      if (MANIFEST.flowLibrary && MANIFEST.flowLibrary.hasPreviewDashboard) {{
        links.unshift({{ label: "Flow 千图浏览器 ↗", href: MANIFEST.flowLibrary.previewPath, cls: "pink" }});
      }}
      ql.innerHTML = links.map((l) => `<a class="qlink ${{l.cls}}" href="${{l.href}}" target="_blank">${{l.label}}</a>`).join("");

      const s = MANIFEST.summary;
      const fl = MANIFEST.flowLibrary || {{}};
      const kpis = [
        {{ label: "已收录总资产", val: s.totalFiles, sub: `图片 ${{s.totalImages}} · 视频 ${{s.totalVideos}} · 3D ${{s.totalModels3d}}` }},
        {{ label: "RGBA 零白边透明图", val: s.rgbaCutouts, sub: `<span class="${{s.rgbaCornersPass === s.rgbaCutouts ? 'badge-pass' : 'badge-warn'}}">四角全透明 ${{s.rgbaCornersPass}}/${{s.rgbaCutouts}}</span>` }},
        {{ label: "高清规格 ≥1024px", val: `${{s.imagesMeet1024}}/${{s.imagesNonShadow}}`, sub: `<span class="${{s.imagesMeet1024 === s.imagesNonShadow ? 'badge-pass' : 'badge-warn'}}">分辨率质检</span>` }},
        {{ label: "同框身高锁比", val: "60.4%", sub: `实测 593/982 · 目标 60%±2%` }},
        {{ label: "Flow 500×2 规划", val: `${{fl.girlPlanned || 0}} + ${{fl.catPlanned || 0}}`, sub: `目标 500 女孩 + 500 粉猫` }},
        {{ label: "Flow 已落盘实图/视频", val: s.flowGeneratedTotal, sub: `G:${{(fl.girlGeneratedCount||0)+(fl.girlGeneratedVideos||0)}} · C:${{(fl.catGeneratedCount||0)+(fl.catGeneratedVideos||0)}}` }},
      ];
      document.getElementById("kpiGrid").innerHTML = kpis.map((k) => `
        <div class="kpi">
          <div class="k-label">${{k.label}}</div>
          <div class="k-val">${{k.val}}</div>
          <div class="k-sub">${{k.sub}}</div>
        </div>
      `).join("");

      // Mini palette
      document.getElementById("paletteMini").innerHTML = MANIFEST.palette.map((p) =>
        `<span class="p-chip" style="background:${{p.hex}}" title="${{p.role}} ${{p.hex}}" data-hex="${{p.hex}}" data-role="${{p.role}}"></span>`
      ).join("");
      document.querySelectorAll(".p-chip").forEach((el) => {{
        el.addEventListener("click", () => {{
          if (navigator.clipboard) navigator.clipboard.writeText(el.dataset.hex).catch(() => {{}});
          showToast(`已复制 ${{el.dataset.hex}}（${{el.dataset.role}}）`);
        }});
      }});

      // Category tabs
      const tabsEl = document.getElementById("catTabs");
      const tabItems = [{{ key: "all", title: "全部资产", count: MANIFEST.assets.length }}].concat(
        MANIFEST.categories.map((c) => ({{ key: c.key, title: c.title, count: c.totalFiles }}))
      );
      tabsEl.innerHTML = tabItems.map((t) =>
        `<button class="tab ${{t.key === currentCat ? 'active' : ''}}" data-cat="${{t.key}}">${{t.title}}<span class="cnt">${{t.count}}</span></button>`
      ).join("");
      tabsEl.querySelectorAll(".tab").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          tabsEl.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          currentCat = btn.dataset.cat;
          renderLimit = 120;
          renderGrid();
        }});
      }});

      // Flow summary panel
      const fs = document.getElementById("flowSummary");
      const gDims = (fl.girlDimensions || []).map((d) => `<div class="fdim"><span><strong>${{d.code}}</strong> ${{d.name}}</span><span>${{d.count}}</span></div>`).join("");
      const cDims = (fl.catDimensions || []).map((d) => `<div class="fdim"><span><strong>${{d.code}}</strong> ${{d.name}}</span><span>${{d.count}}</span></div>`).join("");
      fs.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
          <div>
            <strong>Google Flow 500 + 500 多维度素材库实时同步状态</strong>
            <div style="font-size:12.5px;color:var(--muted);margin-top:2px;">
              规划条目：女孩 ${{fl.girlPlanned || 0}} 条 / 粉猫 ${{fl.catPlanned || 0}} 条 · 已生成实图/视频：女孩 ${{(fl.girlGeneratedCount||0)+(fl.girlGeneratedVideos||0)}} / 粉猫 ${{(fl.catGeneratedCount||0)+(fl.catGeneratedVideos||0)}}
            </div>
          </div>
          ${{fl.hasPreviewDashboard ? `<a class="qlink pink" href="${{fl.previewPath}}" target="_blank">打开 Flow 千图素材库浏览器 ↗</a>` : '<span class="badge-warn">等待 flow-architect 落盘预览页</span>'}}
        </div>
        ${{(gDims || cDims) ? `<div style="margin-top:12px;font-size:12px;font-weight:650;color:var(--cobalt)">蓝毛线女孩 10 维度</div><div class="flow-dims">${{gDims}}</div><div style="margin-top:12px;font-size:12px;font-weight:650;color:#C2186A">粉猫 10 维度</div><div class="flow-dims">${{cDims}}</div>` : ''}}
      `;
    }}

    function renderGrid() {{
      const fs = document.getElementById("flowSummary");
      fs.classList.toggle("visible", currentCat === "flow");

      const q = searchTerm.trim().toLowerCase();
      filteredAssets = MANIFEST.assets.filter((a) => {{
        if (currentCat !== "all" && a.category !== currentCat) return false;
        if (onlyRgba && !a.isRgbaCutout) return false;
        if (onlyOverview && !a.isOverviewSheet) return false;
        if (onlyMedia && a.kind !== "image" && a.kind !== "video") return false;
        if (q && !(a.name.toLowerCase().includes(q) || a.path.toLowerCase().includes(q) || a.subcategory.toLowerCase().includes(q))) return false;
        return true;
      }});

      const grid = document.getElementById("assetGrid");
      if (!filteredAssets.length) {{
        grid.innerHTML = `<div class="empty" style="grid-column:1/-1">当前筛选条件下暂无资产（其他并行轨道资产落盘后，重新运行 <code>rebuild_manifest_and_dashboard.py</code> 即可自动汇总）。</div>`;
        return;
      }}

      const slice = filteredAssets.slice(0, renderLimit);
      let cardsHtml = slice.map((a, idx) => {{
        let mediaHtml = "";
        const isRgbaSurface = a.kind === "image" && (a.hasAlpha || a.isRgbaCutout || a.isShadowLayer);
        if (a.kind === "image") {{
          mediaHtml = `<img src="${{encodeURI(a.path)}}" alt="${{a.name}}" loading="lazy">`;
        }} else if (a.kind === "video") {{
          mediaHtml = `<video src="${{encodeURI(a.path)}}" muted loop playsinline preload="metadata" onmouseover="this.play()" onmouseout="this.pause()"></video>`;
        }} else {{
          mediaHtml = `<div class="thumb-file-icon"><div class="ext">${{a.ext.replace('.', '').toUpperCase() || 'FILE'}}</div><div style="font-size:12px">${{a.subcategory}}</div></div>`;
        }}

        const badges = [];
        if (a.width && a.height) badges.push(`<span class="tag">${{a.width}}×${{a.height}}</span>`);
        if (a.isRgbaCutout) badges.push(`<span class="tag rgba">RGBA</span>`);
        if (a.isRgbaCutout && a.cornersTransparent) badges.push(`<span class="tag pass">角α=0</span>`);
        if (a.kind === "image" && a.meets1024 && !a.isShadowLayer) badges.push(`<span class="tag pass">≥1024</span>`);
        if (a.isOverviewSheet) badges.push(`<span class="tag pink">质检/总览</span>`);
        if (a.kind === "video") badges.push(`<span class="tag pink">VIDEO</span>`);
        if (a.kind === "model3d") badges.push(`<span class="tag rgba">3D</span>`);
        badges.push(`<span class="tag">${{fmtBytes(a.bytes)}}</span>`);

        return `
          <article class="card">
            <div class="thumb ${{isRgbaSurface ? 'rgba-surface' : ''}} ${{isRgbaSurface && currentBg === 'checker' ? 'checker' : ''}}" data-idx="${{idx}}">
              ${{mediaHtml}}
              ${{a.kind === 'image' ? '<div class="card-ruler"><div class="l-top"></div><div class="l-60"></div><div class="l-gnd"></div><span class="l-tag">60%</span></div>' : ''}}
            </div>
            <div class="card-body">
              <div class="card-title">${{a.name}}</div>
              <div class="card-path">${{a.categoryFolder}} / ${{a.subcategory}}</div>
              <div class="badges">${{badges.join("")}}</div>
            </div>
          </article>
        `;
      }}).join("");

      if (filteredAssets.length > renderLimit) {{
        const rem = filteredAssets.length - renderLimit;
        cardsHtml += `<div style="grid-column:1/-1;text-align:center;padding:18px 0;">
          <button class="lb-btn primary" id="btnLoadMore" style="padding:10px 24px;font-size:13px;">已显示 ${{renderLimit}} / ${{filteredAssets.length}} 项 · 加载更多 (+120，剩余 ${{rem}})</button>
          <button class="lb-btn" id="btnLoadAll" style="margin-left:8px;padding:10px 18px;font-size:13px;">全部展开</button>
        </div>`;
      }}
      grid.innerHTML = cardsHtml;

      const moreBtn = document.getElementById("btnLoadMore");
      if (moreBtn) moreBtn.addEventListener("click", () => {{ renderLimit += 120; renderGrid(); }});
      const allBtn = document.getElementById("btnLoadAll");
      if (allBtn) allBtn.addEventListener("click", () => {{ renderLimit = filteredAssets.length; renderGrid(); }});

      grid.querySelectorAll(".thumb").forEach((el) => {{
        el.addEventListener("click", () => openLightbox(Number(el.dataset.idx)));
      }});
    }}

    function openLightbox(idx) {{
      if (idx < 0 || idx >= filteredAssets.length) return;
      lbIndex = idx;
      lbZoomed = false;
      const a = filteredAssets[idx];
      const lb = document.getElementById("lightbox");
      const wrap = document.getElementById("lbMediaWrap");
      wrap.style.transform = "scale(1)";

      const ruler = document.getElementById("lbRuler");
      Array.from(wrap.children).forEach((ch) => {{ if (ch !== ruler) ch.remove(); }});

      if (a.kind === "image") {{
        const img = document.createElement("img");
        img.src = encodeURI(a.path);
        img.alt = a.name;
        wrap.insertBefore(img, ruler);
      }} else if (a.kind === "video") {{
        const vid = document.createElement("video");
        vid.src = encodeURI(a.path);
        vid.controls = true;
        vid.autoplay = true;
        vid.loop = true;
        wrap.insertBefore(vid, ruler);
      }} else {{
        const box = document.createElement("div");
        box.style.padding = "40px";
        box.style.textAlign = "center";
        box.innerHTML = `<div style="font-size:32px;font-weight:700;color:#0150E6;margin-bottom:8px;">${{a.ext.toUpperCase()}}</div><div>${{a.path}}</div>`;
        wrap.insertBefore(box, ruler);
      }}

      document.getElementById("lbTitle").textContent = a.name;
      document.getElementById("lbOpenRaw").href = encodeURI(a.path);
      const b = a.bounds ? `x=${{a.bounds.x}}..${{a.bounds.x+a.bounds.w-1}}, y=${{a.bounds.y}}..${{a.bounds.y+a.bounds.h-1}} (${{a.bounds.w}}×${{a.bounds.h}})` : "—";
      document.getElementById("lbKv").innerHTML = `
        <dt>分类目录</dt><dd>${{a.categoryFolder}} / ${{a.subcategory}}</dd>
        <dt>相对路径</dt><dd>${{a.path}}</dd>
        <dt>文件类型</dt><dd>${{a.kind}} (${{a.ext}})</dd>
        <dt>像素尺寸</dt><dd>${{a.width ? a.width + ' × ' + a.height + ' px' : '—'}}</dd>
        <dt>色彩模式</dt><dd>${{a.mode || '—'}} ${{a.hasAlpha ? '(含透明通道)' : ''}}</dd>
        <dt>四角透明</dt><dd>${{a.hasAlpha ? (a.cornersTransparent ? 'PASS (4角 α=0)' : 'CHECK ' + JSON.stringify(a.cornerAlphas)) : '非透明图'}}</dd>
        <dt>主体外框</dt><dd>${{b}}</dd>
        <dt>地面锁线 Y</dt><dd>${{a.bounds && a.bounds.groundY !== undefined ? a.bounds.groundY + ' px' : '—'}}</dd>
        <dt>文件大小</dt><dd>${{fmtBytes(a.bytes)}}</dd>
        <dt>更新时间</dt><dd>${{a.mtime}}</dd>
      `;
      lb.classList.add("open");
    }}

    // Bind Controls
    document.querySelectorAll("#bgSwitcher button").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll("#bgSwitcher button").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        applyQaBg(btn.dataset.bg);
      }});
    }});
    document.getElementById("toggleRuler").addEventListener("change", (e) => {{
      document.body.classList.toggle("show-ruler", e.target.checked);
      document.getElementById("lbRuler").classList.toggle("on", e.target.checked);
    }});
    document.getElementById("labScale").addEventListener("input", (e) => layoutRatioLab(Number(e.target.value)));
    document.getElementById("searchInput").addEventListener("input", (e) => {{ searchTerm = e.target.value; renderGrid(); }});
    document.getElementById("fRgba").addEventListener("click", (e) => {{ onlyRgba = !onlyRgba; e.target.classList.toggle("active", onlyRgba); renderGrid(); }});
    document.getElementById("fOverview").addEventListener("click", (e) => {{ onlyOverview = !onlyOverview; e.target.classList.toggle("active", onlyOverview); renderGrid(); }});
    document.getElementById("fMedia").addEventListener("click", (e) => {{ onlyMedia = !onlyMedia; e.target.classList.toggle("active", onlyMedia); renderGrid(); }});

    document.getElementById("lbClose").addEventListener("click", () => document.getElementById("lightbox").classList.remove("open"));
    document.getElementById("lightbox").addEventListener("click", (e) => {{ if (e.target.id === "lightbox") e.target.classList.remove("open"); }});
    document.getElementById("lbPrev").addEventListener("click", () => openLightbox((lbIndex - 1 + filteredAssets.length) % filteredAssets.length));
    document.getElementById("lbNext").addEventListener("click", () => openLightbox((lbIndex + 1) % filteredAssets.length));
    document.getElementById("lbZoom").addEventListener("click", () => {{
      lbZoomed = !lbZoomed;
      document.getElementById("lbMediaWrap").style.transform = lbZoomed ? "scale(1.85)" : "scale(1)";
    }});
    document.getElementById("lbToggleRuler").addEventListener("click", () => {{
      document.getElementById("lbRuler").classList.toggle("on");
    }});
    document.addEventListener("keydown", (e) => {{
      if (!document.getElementById("lightbox").classList.contains("open")) return;
      if (e.key === "Escape") document.getElementById("lightbox").classList.remove("open");
      if (e.key === "ArrowLeft") openLightbox((lbIndex - 1 + filteredAssets.length) % filteredAssets.length);
      if (e.key === "ArrowRight") openLightbox((lbIndex + 1) % filteredAssets.length);
    }});
    window.addEventListener("resize", () => layoutRatioLab(Number(document.getElementById("labScale").value)));

    initChrome();
    renderGrid();
    applyQaBg("#FFFFFF");
    requestAnimationFrame(() => layoutRatioLab(270));
  </script>
</body>
</html>
"""


def main() -> None:
    manifest = scan_workspace(ROOT)
    manifest_path = ROOT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    dashboard_path = ROOT / "IP母版验收总览.html"
    dashboard_path.write_text(build_dashboard_html(manifest), encoding="utf-8")

    s = manifest["summary"]
    fl = manifest["flowLibrary"]
    print(f"[Manifest] Wrote {manifest_path} ({s['totalFiles']} files, {s['totalImages']} images, {s['rgbaCutouts']} RGBA cutouts)")
    print(f"[Flow] Planned={fl['girlPlanned']}+{fl['catPlanned']}, Generated={s['flowGeneratedTotal']}")
    print(f"[Dashboard] Wrote {dashboard_path}")


if __name__ == "__main__":
    main()
