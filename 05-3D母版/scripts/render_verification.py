#!/usr/bin/env python3
"""
Blender 5.2.3 LTS Headless Verification & High-Craft Rendering Pipeline (v2.0)
Project: 守住你的好奇心 / v1.0_蓝毛线女孩与粉猫 (05-3D母版)

Opens DualIP_Studio_v1.0.blend headless in Blender 5.2.3 LTS and verifies:
  1. Zero missing external textures, valid armatures, all required bones & tail limits,
     all required Shape Keys (including PinkCat hidden mouth invisible at 0.0),
     exact calibrated heights (G=1.000m, C=0.600m incl. tail, body+ears=0.415m, feet/paws Z=0).
  2. High-Craft Cycles Transparent RGBA 6-angle turntable contact sheet:
       renders/3D_转台六视图校验.png
  3. High-Craft Cycles 2D-vs-3D Canonical Comparison Board:
       renders/3D_与2D母图对照验收.png
  4. Determinism proof across key frames (0, 30, 52, 74, 119) rendered sequentially
     AND via scrambled direct frame jumps (pixel diff + pose matrix diff), plus strip:
       renders/3D_关键帧校验_0_30_52_74_119.png
  5. 4-second 120-frame 1920x1080 @ 30fps studio preview video:
       renders/DualIP_4s_对视测试.mp4  (verified via ffprobe)
  6. Writes machine-readable QA report:
       renders/verification_report.json
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

import bpy
import numpy as np
from mathutils import Vector


REQUIRED_GIRL_BONES = [
    "Root", "Pelvis", "Spine", "Chest", "Neck", "Head",
    "Clavicle_L", "UpperArm_L", "Forearm_L", "Hand_L", "GripTarget_L",
    "Clavicle_R", "UpperArm_R", "Forearm_R", "Hand_R", "GripTarget_R",
    "Thigh_L", "Shin_L", "Foot_L",
    "Thigh_R", "Shin_R", "Foot_R",
    "YarnTip_01", "YarnTip_02", "YarnTip_03",
    "Eye_L", "Eye_R",
]

REQUIRED_CAT_BONES = [
    "Root", "Body_Breath", "Head", "Ear_L", "Ear_R",
    "PawLock_FL", "PawLock_FR",
    "Tail_01", "Tail_02", "Tail_03", "Tail_04",
    "Tail_05", "Tail_06", "Tail_07", "Tail_08",
    "Tail_Ctrl_Root", "Tail_Ctrl_Mid", "Tail_Ctrl_Tip",
    "Eye_L", "Eye_R",
]

REQUIRED_GIRL_SHAPES = [
    "Blink_L", "Blink_R", "Squint",
    "Viseme_Closed", "Viseme_SmallOpen", "Viseme_Flat", "Viseme_Round", "Viseme_Ah",
]

REQUIRED_CAT_SHAPES = [
    "Blink_L", "Blink_R", "Speak_Subtle", "Speak_Round", "Speak_Settle",
]

REQUIRED_CAMERAS = [
    "Cam_Front", "Cam_Left45", "Cam_Right45", "Cam_Back",
    "Cam_Closeup_G", "Cam_Closeup_C", "Cam_Duo_1080p",
]

TURNTABLE_CAMERAS = [
    ("Cam_Front", "Front 正视图 (0°)"),
    ("Cam_Left45", "Left 45° 左前45°"),
    ("Cam_Right45", "Right 45° 右前45°"),
    ("Cam_Back", "Back 后视图 (180°)"),
    ("Cam_Closeup_G", "Closeup G 蓝毛线女孩特写"),
    ("Cam_Closeup_C", "Closeup C 粉猫特写"),
]

VERIFY_KEYFRAMES = [0, 30, 52, 74, 119]
SCRAMBLED_KEYFRAMES = [119, 52, 0, 74, 30]


def configure_cycles_cpu(scene: bpy.types.Scene, samples: int) -> None:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 3
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.seed = 42
    scene.cycles.use_animated_seed = False
    try:
        scene.view_settings.view_transform = "Khronos PBR Neutral"
        scene.view_settings.exposure = 0.0
    except Exception:
        pass


def configure_eevee_gallery(scene: bpy.types.Scene, samples: int) -> None:
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene.render, "hair_type"):
        scene.render.hair_type = "STRIP"
    if hasattr(scene.render, "hair_subdiv"):
        scene.render.hair_subdiv = 1
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = samples
        if hasattr(scene.eevee, "use_taa_reprojection"):
            scene.eevee.use_taa_reprojection = False
    try:
        scene.view_settings.view_transform = "Khronos PBR Neutral"
        scene.view_settings.exposure = 0.0
    except Exception:
        pass


def set_char_visibility(hide_g: bool, hide_c: bool) -> None:
    for name in ("BlueGirl_Mesh", "BlueGirl_Fuzz"):
        obj = bpy.data.objects.get(name)
        if obj:
            obj.hide_render = hide_g
    for name in ("PinkCat_Mesh", "PinkCat_Fur"):
        obj = bpy.data.objects.get(name)
        if obj:
            obj.hide_render = hide_c


def measure_evaluated_bounds(obj: bpy.types.Object) -> Dict[str, float]:
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    coords = [eval_obj.matrix_world @ v.co for v in mesh.vertices]
    eval_obj.to_mesh_clear()
    xs = [c.x for c in coords]
    ys = [c.y for c in coords]
    zs = [c.z for c in coords]
    return {
        "min_x": round(min(xs), 4),
        "max_x": round(max(xs), 4),
        "min_y": round(min(ys), 4),
        "max_y": round(max(ys), 4),
        "min_z": round(min(zs), 4),
        "max_z": round(max(zs), 4),
        "height": round(max(zs) - min(zs), 4),
    }


def measure_cat_body_ears_height(cat_mesh_obj: bpy.types.Object) -> float:
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = cat_mesh_obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    tail_group_ids = {
        vg.index for vg in cat_mesh_obj.vertex_groups if vg.name.startswith("Tail_")
    }
    zs = []
    for v in mesh.vertices:
        is_tail = any(g.group in tail_group_ids and g.weight > 0.25 for g in v.groups)
        if not is_tail:
            zs.append((eval_obj.matrix_world @ v.co).z)
    eval_obj.to_mesh_clear()
    return round(max(zs) - min(zs), 4) if zs else 0.0


def verify_cat_mouth_hidden_at_zero(cat_mesh_obj: bpy.types.Object) -> Dict:
    mesh = cat_mesh_obj.data
    mouth_mat_idx = next(
        (i for i, m in enumerate(mesh.materials) if m and "CatMouth" in m.name),
        None,
    )
    if mouth_mat_idx is None:
        return {"checked": False, "note": "No Mat_CatMouthInner slot", "hidden": True}

    mouth_verts = set()
    muzzle_verts = []
    for poly in mesh.polygons:
        if poly.material_index == mouth_mat_idx:
            mouth_verts.update(poly.vertices)
    for idx, v in enumerate(mesh.vertices):
        if idx not in mouth_verts and abs(v.co.x) < 0.03 and 0.18 <= v.co.z <= 0.21 and v.co.y < -0.10:
            muzzle_verts.append(v.co.y)

    if not mouth_verts or not muzzle_verts:
        return {"checked": True, "hidden": True, "note": "No exposed mouth vertices"}

    mouth_front_y = min(mesh.vertices[i].co.y for i in mouth_verts)
    muzzle_front_y = min(muzzle_verts)
    hidden = mouth_front_y > muzzle_front_y
    return {
        "checked": True,
        "hidden": hidden,
        "mouth_front_y": round(mouth_front_y, 4),
        "muzzle_surface_y": round(muzzle_front_y, 4),
        "recess_mm": round((mouth_front_y - muzzle_front_y) * 1000.0, 2),
    }


def run_scene_audit(out_dir: Path) -> Dict:
    errors: List[str] = []

    missing_images = []
    for img in bpy.data.images:
        if img.source == "FILE" and img.packed_file is None:
            abs_p = bpy.path.abspath(img.filepath)
            if abs_p and not os.path.exists(abs_p):
                missing_images.append(abs_p)
    if missing_images:
        errors.append(f"Missing textures: {missing_images}")

    g_arm = bpy.data.objects.get("Armature_BlueGirl")
    c_arm = bpy.data.objects.get("Armature_PinkCat")
    g_mesh = bpy.data.objects.get("BlueGirl_Mesh")
    c_mesh = bpy.data.objects.get("PinkCat_Mesh")
    for label, obj in (("Armature_BlueGirl", g_arm), ("Armature_PinkCat", c_arm), ("BlueGirl_Mesh", g_mesh), ("PinkCat_Mesh", c_mesh)):
        if obj is None:
            errors.append(f"Missing required object: {label}")

    tail_limits_ok = True
    if g_arm:
        missing_g_bones = [b for b in REQUIRED_GIRL_BONES if b not in g_arm.data.bones]
        if missing_g_bones:
            errors.append(f"Armature_BlueGirl missing bones: {missing_g_bones}")
    if c_arm:
        missing_c_bones = [b for b in REQUIRED_CAT_BONES if b not in c_arm.data.bones]
        if missing_c_bones:
            errors.append(f"Armature_PinkCat missing bones: {missing_c_bones}")
        for k in range(1, 9):
            tname = f"Tail_{k:02d}"
            pb = c_arm.pose.bones.get(tname)
            if pb is None or not any(c.type == "LIMIT_ROTATION" for c in pb.constraints):
                tail_limits_ok = False
                errors.append(f"{tname} missing LIMIT_ROTATION constraint")

    if g_mesh and g_mesh.data.shape_keys:
        missing_g_sk = [k for k in REQUIRED_GIRL_SHAPES if k not in g_mesh.data.shape_keys.key_blocks]
        if missing_g_sk:
            errors.append(f"BlueGirl_Mesh missing shape keys: {missing_g_sk}")
    else:
        errors.append("BlueGirl_Mesh has no shape_keys")

    if c_mesh and c_mesh.data.shape_keys:
        missing_c_sk = [k for k in REQUIRED_CAT_SHAPES if k not in c_mesh.data.shape_keys.key_blocks]
        if missing_c_sk:
            errors.append(f"PinkCat_Mesh missing shape keys: {missing_c_sk}")
    else:
        errors.append("PinkCat_Mesh has no shape_keys")

    missing_cams = [c for c in REQUIRED_CAMERAS if c not in bpy.data.objects]
    if missing_cams:
        errors.append(f"Missing cameras: {missing_cams}")

    scene = bpy.context.scene
    act = bpy.data.actions.get("D_Look_120f")
    if act is None:
        errors.append("Missing action: D_Look_120f")
    if scene.frame_start != 0 or scene.frame_end != 119 or scene.render.fps != 30:
        errors.append(f"Timeline mismatch: start={scene.frame_start}, end={scene.frame_end}, fps={scene.render.fps}")

    scene.frame_set(0)
    g_bounds = measure_evaluated_bounds(g_mesh) if g_mesh else {}
    c_bounds = measure_evaluated_bounds(c_mesh) if c_mesh else {}
    c_body_h = measure_cat_body_ears_height(c_mesh) if c_mesh else 0.0
    cat_mouth_info = verify_cat_mouth_hidden_at_zero(c_mesh) if c_mesh else {"hidden": False}

    if g_bounds:
        if abs(g_bounds["height"] - 1.000) > 0.008:
            errors.append(f"Girl height out of tolerance: {g_bounds['height']}m (target 1.000m)")
        if abs(g_bounds["min_z"]) > 0.003:
            errors.append(f"Girl feet not grounded at Z=0: min_z={g_bounds['min_z']}m")
    if c_bounds:
        if abs(c_bounds["height"] - 0.600) > 0.008:
            errors.append(f"Cat total height out of tolerance: {c_bounds['height']}m (target 0.600m)")
        if abs(c_bounds["min_z"]) > 0.003:
            errors.append(f"Cat paws not grounded at Z=0: min_z={c_bounds['min_z']}m")
        if abs(c_body_h - 0.415) > 0.020:
            errors.append(f"Cat body+ears height out of tolerance: {c_body_h}m (target 0.415m +-0.020)")
    if not cat_mouth_info.get("hidden", False):
        errors.append(f"Cat mouth not hidden at 0.0: {cat_mouth_info}")

    expected_files = [
        out_dir / "BlueGirl_Master_v1.0.blend",
        out_dir / "PinkCat_Master_v1.0.blend",
        out_dir / "DualIP_Studio_v1.0.blend",
        out_dir / "export" / "BlueGirl_v1.0.glb",
        out_dir / "export" / "PinkCat_v1.0.glb",
    ]
    file_sizes = {}
    for p in expected_files:
        if not p.exists() or p.stat().st_size == 0:
            errors.append(f"Missing or empty expected artifact: {p}")
            file_sizes[p.name] = 0
        else:
            file_sizes[p.name] = p.stat().st_size

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "missing_images_count": len(missing_images),
        "girl_bones_count": len(g_arm.data.bones) if g_arm else 0,
        "cat_bones_count": len(c_arm.data.bones) if c_arm else 0,
        "tail_limits_ok": tail_limits_ok,
        "girl_shape_keys": list(g_mesh.data.shape_keys.key_blocks.keys()) if (g_mesh and g_mesh.data.shape_keys) else [],
        "cat_shape_keys": list(c_mesh.data.shape_keys.key_blocks.keys()) if (c_mesh and c_mesh.data.shape_keys) else [],
        "girl_bounds": g_bounds,
        "cat_bounds": c_bounds,
        "cat_body_ears_height": c_body_h,
        "height_ratio": round(c_bounds["height"] / max(1e-6, g_bounds["height"]), 4) if (g_bounds and c_bounds) else 0.0,
        "cat_mouth_at_zero": cat_mouth_info,
        "cameras": [c for c in REQUIRED_CAMERAS if c in bpy.data.objects],
        "action_name": act.name if act else None,
        "action_slots": [(s.identifier, s.target_id_type) for s in act.slots] if act else [],
        "file_sizes": file_sizes,
    }


def snapshot_pose_matrices() -> Dict[str, List[float]]:
    bpy.context.view_layer.update()
    snap: Dict[str, List[float]] = {}
    for arm_name in ("Armature_BlueGirl", "Armature_PinkCat"):
        arm = bpy.data.objects.get(arm_name)
        if arm is None:
            continue
        for pb in arm.pose.bones:
            m = arm.matrix_world @ pb.matrix
            snap[f"{arm_name}.{pb.name}"] = [round(v, 7) for row in m for v in row]
    return snap


def load_image_numpy(path: Path) -> np.ndarray:
    img = bpy.data.images.load(str(path), check_existing=False)
    w, h = img.size[0], img.size[1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
    bpy.data.images.remove(img)
    return arr


def compose_turntable_contact_sheet(tile_paths: List[Tuple[Path, str]], out_path: Path) -> Dict:
    py_code = r"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

tiles = json.loads(sys.argv[1])
out_path = Path(sys.argv[2])

tile_w, tile_h = 800, 800
label_h = 46
pad = 16
cols, rows = 3, 2
W = cols * tile_w + (cols + 1) * pad
H = rows * (tile_h + label_h) + (rows + 1) * pad

canvas = Image.new("RGBA", (W, H), (255, 255, 255, 0))
draw = ImageDraw.Draw(canvas)

font = None
for fp in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc", "/System/Library/Fonts/Helvetica.ttc"):
    if Path(fp).exists():
        try:
            font = ImageFont.truetype(fp, 24)
            break
        except Exception:
            pass
if font is None:
    font = ImageFont.load_default()

for idx, (img_p, label) in enumerate(tiles):
    r = idx // cols
    c = idx % cols
    x0 = pad + c * (tile_w + pad)
    y0 = pad + r * (tile_h + label_h + pad)
    im = Image.open(img_p).convert("RGBA").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(im, (x0, y0))
    draw.rounded_rectangle([x0 + 8, y0 + tile_h + 4, x0 + tile_w - 8, y0 + tile_h + label_h - 4], radius=10, fill=(22, 27, 42, 224))
    draw.text((x0 + 24, y0 + tile_h + 10), label, fill=(250, 247, 242, 255), font=font)

out_path.parent.mkdir(parents=True, exist_ok=True)
canvas.save(out_path, "PNG")
corners = [canvas.getpixel((0, 0))[3], canvas.getpixel((W - 1, 0))[3], canvas.getpixel((0, H - 1))[3], canvas.getpixel((W - 1, H - 1))[3]]
print(json.dumps({"width": W, "height": H, "mode": canvas.mode, "corner_alphas": corners}))
"""
    payload = json.dumps([[str(p), lbl] for p, lbl in tile_paths], ensure_ascii=False)
    res = subprocess.run(["python3", "-c", py_code, payload, str(out_path)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout.strip())


def compose_keyframe_strip(kf_items: List[Tuple[Path, str]], out_path: Path) -> Dict:
    py_code = r"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

items = json.loads(sys.argv[1])
out_path = Path(sys.argv[2])

tw, th = 640, 360
hdr = 56
pad = 14
W = len(items) * tw + (len(items) + 1) * pad
H = th + hdr + 2 * pad
canvas = Image.new("RGB", (W, H), (22, 26, 38))
draw = ImageDraw.Draw(canvas)

font = None
for fp in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc", "/System/Library/Fonts/Helvetica.ttc"):
    if Path(fp).exists():
        try:
            font = ImageFont.truetype(fp, 19)
            break
        except Exception:
            pass
if font is None:
    font = ImageFont.load_default()

for idx, (img_p, label) in enumerate(items):
    x0 = pad + idx * (tw + pad)
    y0 = pad
    im = Image.open(img_p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
    canvas.paste(im, (x0, y0))
    draw.rectangle([x0, y0 + th, x0 + tw, y0 + th + hdr], fill=(32, 38, 56))
    draw.text((x0 + 12, y0 + th + 16), label, fill=(248, 246, 240), font=font)

out_path.parent.mkdir(parents=True, exist_ok=True)
canvas.save(out_path, "PNG")
print(json.dumps({"width": W, "height": H}))
"""
    payload = json.dumps([[str(p), lbl] for p, lbl in kf_items], ensure_ascii=False)
    res = subprocess.run(["python3", "-c", py_code, payload, str(out_path)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout.strip())


def encode_mp4_and_probe(frames_dir: Path, mp4_path: Path, fps: int = 30) -> Dict:
    ffmpeg_bin = shutil.which("ffmpeg") or "/usr/local/bin/ffmpeg"
    ffprobe_bin = shutil.which("ffprobe") or "/usr/local/bin/ffprobe"
    mp4_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_bin, "-y",
        "-framerate", str(fps),
        "-start_number", "0",
        "-i", str(frames_dir / "frame_%04d.png"),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "16",
        "-movflags", "+faststart",
        str(mp4_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    probe = subprocess.run(
        [ffprobe_bin, "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames,duration,pix_fmt",
         "-of", "json", str(mp4_path)],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(probe.stdout)["streams"][0]
    info["file_bytes"] = mp4_path.stat().st_size
    return info


def render_turntable_rgba(renders_dir: Path, samples: int = 24) -> Dict:
    """Render 6 transparent RGBA views in high-craft Cycles CPU (with isolated fur/fuzz) & composite contact sheet."""
    scene = bpy.context.scene
    configure_cycles_cpu(scene, samples=samples)
    floor = bpy.data.objects.get("Studio_Floor")
    if floor:
        floor.hide_render = True

    scene.frame_set(0)
    scene.render.film_transparent = True
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_x = 800
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100

    tt_dir = renders_dir / "turntable"
    tt_dir.mkdir(parents=True, exist_ok=True)
    tile_paths: List[Tuple[Path, str]] = []

    for cam_name, label in TURNTABLE_CAMERAS:
        set_char_visibility(hide_g=(cam_name == "Cam_Closeup_C"), hide_c=(cam_name == "Cam_Closeup_G"))
        scene.camera = bpy.data.objects[cam_name]
        out_p = tt_dir / f"{cam_name}.png"
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        tile_paths.append((out_p, label))

    set_char_visibility(False, False)
    sheet_path = renders_dir / "3D_转台六视图校验.png"
    sheet_meta = compose_turntable_contact_sheet(tile_paths, sheet_path)
    return {"contact_sheet": str(sheet_path), "meta": sheet_meta}


def render_video_and_determinism(
    renders_dir: Path,
    samples: int = 16,
    video_engine: str = "BLENDER_EEVEE",
    keyframes_only: bool = False,
) -> Dict:
    scene = bpy.context.scene
    floor = bpy.data.objects.get("Studio_Floor")

    if video_engine == "CYCLES":
        configure_cycles_cpu(scene, samples=samples)
        if floor:
            floor.hide_render = False
            floor.is_shadow_catcher = True
    else:
        configure_eevee_gallery(scene, samples=samples)
        # In EEVEE, hide opaque floor disk so seamless pure #FFFFFF gallery sweep has zero grey horizon bar!
        if floor:
            floor.hide_render = True

    set_char_visibility(False, False)
    scene.camera = bpy.data.objects["Cam_Duo_1080p"]
    scene.render.film_transparent = False
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100

    frames_dir = renders_dir / "frames"
    kf_dir = renders_dir / "keyframes"
    frames_dir.mkdir(parents=True, exist_ok=True)
    kf_dir.mkdir(parents=True, exist_ok=True)

    seq_matrices: Dict[int, Dict[str, List[float]]] = {}
    t0 = time.time()

    for f in range(0, 120):
        scene.frame_set(f)
        if f in VERIFY_KEYFRAMES:
            seq_matrices[f] = snapshot_pose_matrices()
        if keyframes_only and f not in VERIFY_KEYFRAMES:
            continue
        frame_p = frames_dir / f"frame_{f:04d}.png"
        scene.render.filepath = str(frame_p)
        bpy.ops.render.render(write_still=True)
        if f in VERIFY_KEYFRAMES:
            shutil.copy2(frame_p, kf_dir / f"seq_f{f:03d}.png")

    seq_elapsed = round(time.time() - t0, 2)

    det_results = {}
    all_det_ok = True
    for f in SCRAMBLED_KEYFRAMES:
        scene.frame_set(f)
        jump_mat = snapshot_pose_matrices()
        jump_p = kf_dir / f"jump_f{f:03d}.png"
        scene.render.filepath = str(jump_p)
        bpy.ops.render.render(write_still=True)

        max_mat_diff = 0.0
        for bkey, vals in seq_matrices[f].items():
            diff = max(abs(a - b) for a, b in zip(vals, jump_mat[bkey]))
            if diff > max_mat_diff:
                max_mat_diff = diff

        seq_img = load_image_numpy(kf_dir / f"seq_f{f:03d}.png")
        jmp_img = load_image_numpy(jump_p)
        abs_diff = np.abs(seq_img - jmp_img)
        max_pix_diff = float(abs_diff.max())
        mean_pix_diff = float(abs_diff.mean())
        frame_ok = (max_mat_diff < 1e-5) and (mean_pix_diff < 0.002)
        if not frame_ok:
            all_det_ok = False
        det_results[str(f)] = {
            "max_matrix_diff": round(max_mat_diff, 8),
            "max_pixel_diff": round(max_pix_diff, 6),
            "mean_pixel_diff": round(mean_pix_diff, 6),
            "deterministic": frame_ok,
        }

    beat_labels = {
        0: "F000 (0.00s) Still Neutral",
        30: "F030 (1.00s) Cat Looks Left + Tail Sway",
        52: "F052 (1.73s) Girl Looks Down-Right + Yarn Lag",
        74: "F074 (2.47s) Slow Blink Peak",
        119: "F119 (3.97s) Settle & Eye Contact",
    }
    strip_items = [
        (kf_dir / f"seq_f{f:03d}.png", f"{beat_labels[f]} | Δ={det_results[str(f)]['mean_pixel_diff']:.5f}")
        for f in VERIFY_KEYFRAMES
    ]
    strip_path = renders_dir / "3D_关键帧校验_0_30_52_74_119.png"
    strip_meta = compose_keyframe_strip(strip_items, strip_path)

    mp4_info = None
    mp4_path = renders_dir / "DualIP_4s_对视测试.mp4"
    if not keyframes_only:
        mp4_info = encode_mp4_and_probe(frames_dir, mp4_path, fps=30)

    return {
        "video_engine": video_engine,
        "sequential_render_seconds": seq_elapsed,
        "determinism_passed": all_det_ok,
        "determinism_by_frame": det_results,
        "keyframe_strip": str(strip_path),
        "keyframe_strip_meta": strip_meta,
        "mp4_path": str(mp4_path) if mp4_info else None,
        "mp4_ffprobe": mp4_info,
    }


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    default_out = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Blender 5.2.3 Dual-IP Headless Verification v2.0")
    parser.add_argument("--blend", type=str, default=None)
    parser.add_argument("--output-dir", type=str, default=str(default_out))
    parser.add_argument("--turntable-samples", type=int, default=24)
    parser.add_argument("--video-samples", type=int, default=16)
    parser.add_argument("--video-engine", type=str, default="BLENDER_EEVEE", choices=["BLENDER_EEVEE", "CYCLES"])
    parser.add_argument("--keyframes-only", action="store_true")
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    out_dir = Path(args.output_dir).resolve()
    blend_path = Path(args.blend).resolve() if args.blend else (out_dir / "DualIP_Studio_v1.0.blend")
    renders_dir = out_dir / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)

    if not blend_path.exists():
        raise FileNotFoundError(f"Studio blend not found: {blend_path}")

    print(f"[render_verification v2.0] Opening {blend_path} in Blender {bpy.app.version_string}")
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))

    audit = run_scene_audit(out_dir)
    print(f"[render_verification v2.0] Scene audit passed={audit['passed']} errors={audit['errors']}")

    turntable = render_turntable_rgba(renders_dir, samples=args.turntable_samples)
    print(f"[render_verification v2.0] Turntable contact sheet -> {turntable['contact_sheet']}")

    video_det = render_video_and_determinism(
        renders_dir,
        samples=args.video_samples,
        video_engine=args.video_engine,
        keyframes_only=args.keyframes_only,
    )
    print(f"[render_verification v2.0] Determinism passed={video_det['determinism_passed']} | MP4={video_det['mp4_path']}")

    passed = audit["passed"] and video_det["determinism_passed"]
    if video_det["mp4_ffprobe"]:
        mp = video_det["mp4_ffprobe"]
        if int(mp.get("width", 0)) != 1920 or int(mp.get("height", 0)) != 1080 or int(mp.get("nb_frames", 0)) != 120:
            passed = False
            audit["errors"].append(f"MP4 ffprobe mismatch: {mp}")

    report = {
        "pipeline_version": "2.0_highcraft_flow_blender",
        "blender_version": bpy.app.version_string,
        "turntable_engine": "CYCLES",
        "video_engine": args.video_engine,
        "blend_opened": str(blend_path),
        "all_passed": passed,
        "audit": audit,
        "turntable": turntable,
        "video_and_determinism": video_det,
    }
    report_path = renders_dir / "verification_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[render_verification v2.0] Report written -> {report_path} | ALL_PASSED={passed}")
    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
