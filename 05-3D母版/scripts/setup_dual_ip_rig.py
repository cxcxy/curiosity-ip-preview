#!/usr/bin/env python3
"""
Blender 5.2.3 LTS Dual-IP High-Craft Master Pipeline (v2.0)
Project: 守住你的好奇心 / v1.0_蓝毛线女孩与粉猫 (05-3D母版)

V2.0 Major Upgrades (Google Flow 3D Blueprint + Blender 5.2.3 Native Craft):
  1. Pure High-Key Gallery White Studio (#FFFFFF) + Cycles Apple M1 Metal GPU
     + OpenImageDenoise + Khronos PBR Neutral + Shadow Catcher floor (zero grey horizon line!).
  2. BlueGirl (G, 1.000m):
     - Multi-cord parallel ribbons (5-7 tightly packed 3-ply twisted cobalt wool cords per ribbon)
       with real helical geometry + continuous cord UV mapped to 1K 3-ply yarn albedo/bump
       + subtle micro-fuzz wool halo, matching canonical Front/Side/Back/Top-Down Flow blueprints.
     - Sculpted smooth matte porcelain designer-toy head with recessed eye sockets,
       front-planar UV mapped to 2K delit porcelain face texture (soft peach blush, feathered brows,
       delicate double-lid fold, rosy button nose, subtle lip tint) + subtle creamy SSS.
     - Large expressive glossy 3D almond eyes: curved sclera with top-lid ambient gradient,
       concave multi-tone blue iris (1K iris map), sleek tapered winged black upper eyeliner ribbon
       with outer lash flicks, delicate lower lash rim, and seamless skin-matched blinking lids.
     - Criss-cross ribbon yarn tulip mini-dress, smooth tapered porcelain doll arms & hands,
       straight slender legs, and vertical cable-knit ribbed cobalt ankle boots grounded at Z=0.
  3. PinkCat (C, 0.600m incl. tail, 0.415m body+ears):
     - Exact calibrated plush oblate core + 4 cute 3-toed pink bean paws + smooth-rimmed triangular
       ears with recessed satin-pink inner concha + thick lush 3D-arched (?) question-mark tail.
     - High-density (~160k strands) Blender 5.2 Geometry Nodes combed silky plush fur groom
       (`PinkCat_FurGN`) placed AFTER Armature: mathematically radial-combed front sunburst &
       downward-flowing Persian plush flanks/back, rest-pose deterministic clumping/curl,
       exact front-only symmetrical pearlescent white crescent halo (#FCE0EB) around vivid
       magenta-pink eye-mask (#FF2B8C), 100% solid hot-pink back/tail, shaded with Principled Hair BSDF.
     - Crisp flat-topped deadpan pure-white D-shaped eyes with sharp narrow vertical black slit
       pupils + catchlight, strictly mouthless at 0.0 (hidden recessed mouth for M1-M3 male speech).
  4. Full 100% QA contract preserved:
     - 27 Girl bones + 8 Shape Keys; 22 Cat bones (8 tail bones w/ LIMIT_ROTATION) + 5 Shape Keys;
     - 7 named studio cameras; Blender 5.2 Slotted Action `D_Look_120f` (0..119 @ 30fps);
     - Packed textures, clean lightweight GLB exports (Curves excluded automatically by glTF).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


# ---------------------------------------------------------------------------
# Measured Canonical Invariants & Palette
# ---------------------------------------------------------------------------

GIRL_TARGET_HEIGHT = 1.000     # meters
CAT_TARGET_HEIGHT = 0.600      # meters (including question-mark tail)
CAT_BODY_EARS_HEIGHT = 0.415   # meters (paws to ear tips)

DUO_GIRL_POS = Vector((-0.235, 0.000, 0.000))
DUO_CAT_POS = Vector((0.245, 0.010, 0.000))

DEFAULT_TEX_DIR = Path("/Users/chenxu/Desktop/My/守住你的好奇心/IP母版/v1.0_蓝毛线女孩与粉猫/05-3D母版/textures")

PALETTE = {
    "blue_yarn": "#0150E6",
    "blue_yarn_hi": "#247EFF",
    "blue_yarn_dark": "#001B70",
    "skin": "#F7C9B3",
    "blush": "#EE9D84",
    "iris": "#6994C9",
    "sclera": "#FDFCFA",
    "eyeliner": "#0E1016",
    "brow": "#BE8B72",
    "lip": "#CC7A6B",
    "mouth_inner": "#7A3434",
    "pink_fur": "#FC4DA2",
    "pink_fur_vivid": "#FA2A8D",
    "pink_fur_hi": "#FFA8D6",
    "pink_fur_dark": "#C81960",
    "pink_ear_inner": "#FF7BC1",
    "pink_paw": "#FE52A4",
    "muzzle": "#FFF0F7",
    "cat_pupil": "#0B0B10",
    "cat_mouth_inner": "#A8245E",
    "studio_bg": "#FFFFFF",
}

GIRL_SHAPE_KEYS = [
    "Blink_L",
    "Blink_R",
    "Squint",
    "Viseme_Closed",
    "Viseme_SmallOpen",
    "Viseme_Flat",
    "Viseme_Round",
    "Viseme_Ah",
]

CAT_SHAPE_KEYS = [
    "Blink_L",
    "Blink_R",
    "Speak_Subtle",
    "Speak_Round",
    "Speak_Settle",
]

STUDIO_CAMERAS = [
    "Cam_Front",
    "Cam_Left45",
    "Cam_Right45",
    "Cam_Back",
    "Cam_Closeup_G",
    "Cam_Closeup_C",
    "Cam_Duo_1080p",
]

# Measured Cat 8-bone question-mark tail centerline (9 points: P0..P8)
# Rooted center-back behind ears, rising smoothly up-and-right (+X, +Y),
# arching thickly across top (core Z=0.556 + fur -> outer silhouette 0.600m),
# curling gracefully forward-left (-X) to a plump hanging plush tip.
CAT_TAIL_POINTS = [
    Vector((0.002, 0.068, 0.322)),
    Vector((0.028, 0.092, 0.378)),
    Vector((0.056, 0.106, 0.436)),
    Vector((0.058, 0.102, 0.498)),
    Vector((0.022, 0.084, 0.544)),
    Vector((-0.036, 0.056, 0.556)),
    Vector((-0.086, 0.026, 0.530)),
    Vector((-0.112, 0.002, 0.482)),
    Vector((-0.104, -0.008, 0.434)),
]

# Girl 3-bone stray blue yarn tip centerline on character left-top head (+X, screen-right in front view)
GIRL_YARN_TIP_POINTS = [
    Vector((0.186, 0.005, 0.908)),
    Vector((0.228, -0.004, 0.922)),
    Vector((0.262, -0.010, 0.908)),
    Vector((0.286, -0.014, 0.938)),
]


# ---------------------------------------------------------------------------
# Color & Blender 5.x Safe Helpers
# ---------------------------------------------------------------------------

def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(hex_str: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    r = srgb_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def lerp_rgba(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float], t: float) -> Tuple[float, float, float, float]:
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0 + 1e-8)))
    return t * t * (3.0 - 2.0 * t)


def detect_preferred_render_engine(prefer_cycles: bool = True) -> str:
    """Detect render engine via subclass inspection (Blender 5.x compliant)."""
    enum_ids = [
        item.identifier
        for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    ]
    subclasses = [
        getattr(cls, "bl_idname", "")
        for cls in bpy.types.RenderEngine.__subclasses__()
        if getattr(cls, "bl_idname", "")
    ]
    available = list(dict.fromkeys(enum_ids + subclasses))
    order = ("CYCLES", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if prefer_cycles else ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES")
    for cand in order:
        if cand in available:
            return cand
    return available[0]


def enable_cycles_metal_gpu() -> bool:
    """Enable Apple Silicon Metal GPU for Cycles if available."""
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs is None:
        return False
    cp = prefs.preferences
    try:
        cp.compute_device_type = "METAL"
        cp.refresh_devices()
        gpu_found = False
        for d in cp.devices:
            if d.type == "METAL":
                d.use = True
                gpu_found = True
            else:
                d.use = False
        return gpu_found
    except Exception:
        return False


def get_principled_bsdf(mat: bpy.types.Material) -> bpy.types.ShaderNode:
    nt = mat.node_tree
    if nt is None:
        raise RuntimeError(f"Material {mat.name} has no node_tree in Blender 5.x")
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out is None:
            out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return bsdf


def set_bsdf_input(bsdf: bpy.types.ShaderNode, name: str, value) -> None:
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value


def get_or_create_material(name: str) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    return mat


def load_packed_image(tex_dir: Path, filename: str, colorspace: str = "sRGB") -> Optional[bpy.types.Image]:
    p = tex_dir / filename
    if not p.exists():
        return None
    img = bpy.data.images.load(str(p), check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    try:
        img.pack()
    except Exception:
        pass
    return img


def create_calibrated_materials(tex_dir: Path = DEFAULT_TEX_DIR) -> Dict[str, bpy.types.Material]:
    """Create high-craft packed-texture + physically based materials for BlueGirl & PinkCat."""
    mats: Dict[str, bpy.types.Material] = {}

    img_yarn_col = load_packed_image(tex_dir, "yarn_3ply_albedo_1k.png", "sRGB")
    img_yarn_bmp = load_packed_image(tex_dir, "yarn_3ply_bump_1k.png", "Non-Color")
    img_boot_bmp = load_packed_image(tex_dir, "boot_knit_bump_1k.png", "Non-Color")
    img_face_col = load_packed_image(tex_dir, "girl_face_albedo_2k.png", "sRGB")
    img_iris_col = load_packed_image(tex_dir, "girl_iris_1k.png", "sRGB")

    # 1. Cobalt Blue 3-Ply Spun Wool Yarn (#0150E6) with rich AO ribbon depth + velvet wool sheen
    m_yarn = get_or_create_material("Mat_BlueYarn")
    nt = m_yarn.node_tree
    bsdf = get_principled_bsdf(m_yarn)
    set_bsdf_input(bsdf, "Metallic", 0.0)
    set_bsdf_input(bsdf, "Roughness", 0.86)
    set_bsdf_input(bsdf, "Specular IOR Level", 0.22)
    set_bsdf_input(bsdf, "Sheen Weight", 0.32)
    set_bsdf_input(bsdf, "Sheen Roughness", 0.52)
    set_bsdf_input(bsdf, "Sheen Tint", hex_to_rgba(PALETTE["blue_yarn_hi"]))

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-860, 0)

    if img_yarn_col is not None and img_yarn_bmp is not None:
        tex_c = nt.nodes.new("ShaderNodeTexImage")
        tex_c.image = img_yarn_col
        tex_c.location = (-560, 220)
        hsv_y = nt.nodes.new("ShaderNodeHueSaturation")
        hsv_y.inputs["Saturation"].default_value = 1.18
        hsv_y.inputs["Value"].default_value = 0.68
        hsv_y.location = (-320, 220)

        tex_b = nt.nodes.new("ShaderNodeTexImage")
        tex_b.image = img_yarn_bmp
        tex_b.location = (-560, -120)

        noise_w = nt.nodes.new("ShaderNodeTexNoise")
        noise_w.inputs["Scale"].default_value = 180.0
        noise_w.inputs["Detail"].default_value = 8.0
        noise_w.inputs["Roughness"].default_value = 0.7
        noise_w.location = (-560, -380)

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 2
        ao.only_local = True
        ao.inputs["Distance"].default_value = 0.065
        ao.location = (-320, 420)

        ao_pow = nt.nodes.new("ShaderNodeMath")
        ao_pow.operation = "POWER"
        ao_pow.inputs[1].default_value = 1.55
        ao_pow.location = (-160, 420)

        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.82
        mix_ao.location = (0, 220)

        mix_b = nt.nodes.new("ShaderNodeMath")
        mix_b.operation = "MULTIPLY_ADD"
        mix_b.inputs[1].default_value = 0.85
        mix_b.location = (-260, -160)

        mul_n = nt.nodes.new("ShaderNodeMath")
        mul_n.operation = "MULTIPLY"
        mul_n.inputs[1].default_value = 0.15
        mul_n.location = (-360, -320)

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.72
        bump.inputs["Distance"].default_value = 0.0040
        bump.location = (-60, -140)

        nt.links.new(tc.outputs["UV"], tex_c.inputs["Vector"])
        nt.links.new(tc.outputs["UV"], tex_b.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], noise_w.inputs["Vector"])
        nt.links.new(tex_c.outputs["Color"], hsv_y.inputs["Color"])
        nt.links.new(hsv_y.outputs["Color"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["AO"], ao_pow.inputs[0])
        nt.links.new(ao_pow.outputs["Value"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

        nt.links.new(noise_w.outputs["Fac"], mul_n.inputs[0])
        nt.links.new(tex_b.outputs["Color"], mix_b.inputs[0])
        nt.links.new(mul_n.outputs["Value"], mix_b.inputs[2])
        nt.links.new(mix_b.outputs["Value"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        set_bsdf_input(bsdf, "Base Color", hex_to_rgba(PALETTE["blue_yarn"]))
    mats["blue_yarn"] = m_yarn

    # 1b. Rich Deep-Cobalt Twisted-Yarn Shadow Core behind yarn ribbons (textured so deep crevices never look flat!)
    m_ycore = get_or_create_material("Mat_BlueYarnCore")
    nt_yc = m_ycore.node_tree
    bsdf_yc = get_principled_bsdf(m_ycore)
    set_bsdf_input(bsdf_yc, "Base Color", hex_to_rgba("#002898"))
    set_bsdf_input(bsdf_yc, "Roughness", 0.90)
    set_bsdf_input(bsdf_yc, "Specular IOR Level", 0.14)
    set_bsdf_input(bsdf_yc, "Sheen Weight", 0.35)
    set_bsdf_input(bsdf_yc, "Sheen Tint", hex_to_rgba(PALETTE["blue_yarn_hi"]))
    if img_yarn_bmp is not None:
        tc_yc = nt_yc.nodes.new("ShaderNodeTexCoord")
        mp_yc = nt_yc.nodes.new("ShaderNodeMapping")
        mp_yc.inputs["Scale"].default_value = (12.0, 12.0, 12.0)
        tb_yc = nt_yc.nodes.new("ShaderNodeTexImage")
        tb_yc.image = img_yarn_bmp
        tb_yc.projection = "BOX"
        tb_yc.projection_blend = 0.25
        bmp_yc = nt_yc.nodes.new("ShaderNodeBump")
        bmp_yc.inputs["Strength"].default_value = 0.85
        bmp_yc.inputs["Distance"].default_value = 0.004
        nt_yc.links.new(tc_yc.outputs["Object"], mp_yc.inputs["Vector"])
        nt_yc.links.new(mp_yc.outputs["Vector"], tb_yc.inputs["Vector"])
        nt_yc.links.new(tb_yc.outputs["Color"], bmp_yc.inputs["Height"])
        nt_yc.links.new(bmp_yc.outputs["Normal"], bsdf_yc.inputs["Normal"])
        if img_yarn_col is not None:
            tcol_yc = nt_yc.nodes.new("ShaderNodeTexImage")
            tcol_yc.image = img_yarn_col
            tcol_yc.projection = "BOX"
            tcol_yc.projection_blend = 0.25
            hsv_yc = nt_yc.nodes.new("ShaderNodeHueSaturation")
            hsv_yc.inputs["Saturation"].default_value = 1.15
            hsv_yc.inputs["Value"].default_value = 0.44
            nt_yc.links.new(mp_yc.outputs["Vector"], tcol_yc.inputs["Vector"])
            nt_yc.links.new(tcol_yc.outputs["Color"], hsv_yc.inputs["Color"])
            nt_yc.links.new(hsv_yc.outputs["Color"], bsdf_yc.inputs["Base Color"])
    mats["blue_yarn_core"] = m_ycore

    # 1c. Chunky Vertical Cable-Knit Cobalt Ankle Boots (matching rich cobalt yarn saturation!)
    m_boot = get_or_create_material("Mat_BlueKnitBoot")
    nt_b = m_boot.node_tree
    bsdf_b = get_principled_bsdf(m_boot)
    set_bsdf_input(bsdf_b, "Base Color", hex_to_rgba("#003CC8"))
    set_bsdf_input(bsdf_b, "Roughness", 0.84)
    set_bsdf_input(bsdf_b, "Specular IOR Level", 0.20)
    set_bsdf_input(bsdf_b, "Sheen Weight", 0.35)
    set_bsdf_input(bsdf_b, "Sheen Tint", hex_to_rgba(PALETTE["blue_yarn_hi"]))
    if img_boot_bmp is not None:
        tc_bt = nt_b.nodes.new("ShaderNodeTexCoord")
        tb_bt = nt_b.nodes.new("ShaderNodeTexImage")
        tb_bt.image = img_boot_bmp
        mix_bt = nt_b.nodes.new("ShaderNodeMix")
        mix_bt.data_type = "RGBA"
        mix_bt.inputs["A"].default_value = hex_to_rgba("#001A72")
        mix_bt.inputs["B"].default_value = hex_to_rgba("#044BE0")
        bmp_bt = nt_b.nodes.new("ShaderNodeBump")
        bmp_bt.inputs["Strength"].default_value = 0.88
        bmp_bt.inputs["Distance"].default_value = 0.0038
        nt_b.links.new(tc_bt.outputs["UV"], tb_bt.inputs["Vector"])
        nt_b.links.new(tb_bt.outputs["Color"], mix_bt.inputs["Factor"])
        nt_b.links.new(mix_bt.outputs["Result"], bsdf_b.inputs["Base Color"])
        nt_b.links.new(tb_bt.outputs["Color"], bmp_bt.inputs["Height"])
        nt_b.links.new(bmp_bt.outputs["Normal"], bsdf_b.inputs["Normal"])
    mats["blue_boot"] = m_boot

    # 1d. Cobalt Micro-Fuzz Strands (ultra-fine short wool fuzz halo)
    m_yfuzz = get_or_create_material("Mat_BlueYarnFuzz")
    nt_yf = m_yfuzz.node_tree
    bsdf_yf = get_principled_bsdf(m_yfuzz)
    set_bsdf_input(bsdf_yf, "Base Color", hex_to_rgba(PALETTE["blue_yarn_hi"]))
    set_bsdf_input(bsdf_yf, "Roughness", 0.78)
    set_bsdf_input(bsdf_yf, "Sheen Weight", 1.0)
    set_bsdf_input(bsdf_yf, "Sheen Tint", (0.45, 0.68, 1.0, 1.0))
    mats["blue_yarn_fuzz"] = m_yfuzz

    # 2. Matte Porcelain Warm Face Skin (2K delit UV projected + soft creamy collectible vinyl SSS)
    m_face = get_or_create_material("Mat_PorcelainFace")
    nt_f = m_face.node_tree
    bsdf_f = get_principled_bsdf(m_face)
    set_bsdf_input(bsdf_f, "Metallic", 0.0)
    set_bsdf_input(bsdf_f, "Roughness", 0.56)
    set_bsdf_input(bsdf_f, "Specular IOR Level", 0.28)
    set_bsdf_input(bsdf_f, "Subsurface Weight", 0.0)
    set_bsdf_input(bsdf_f, "Coat Weight", 0.0)
    set_bsdf_input(bsdf_f, "Sheen Weight", 0.10)
    if img_face_col is not None:
        tc_f = nt_f.nodes.new("ShaderNodeTexCoord")
        tex_f = nt_f.nodes.new("ShaderNodeTexImage")
        tex_f.image = img_face_col
        tex_f.extension = "EXTEND"
        nt_f.links.new(tc_f.outputs["UV"], tex_f.inputs["Vector"])
        nt_f.links.new(tex_f.outputs["Color"], bsdf_f.inputs["Base Color"])
    else:
        set_bsdf_input(bsdf_f, "Base Color", hex_to_rgba(PALETTE["skin"]))
    mats["face_skin"] = m_face

    # 2b. Matte Porcelain Limbs & Neck (clean smooth matte skin, matches face base tone seamlessly)
    m_skin = get_or_create_material("Mat_PorcelainSkin")
    bsdf_s = get_principled_bsdf(m_skin)
    set_bsdf_input(bsdf_s, "Base Color", hex_to_rgba("#F8CEB9"))
    set_bsdf_input(bsdf_s, "Metallic", 0.0)
    set_bsdf_input(bsdf_s, "Roughness", 0.56)
    set_bsdf_input(bsdf_s, "Specular IOR Level", 0.26)
    set_bsdf_input(bsdf_s, "Subsurface Weight", 0.0)
    set_bsdf_input(bsdf_s, "Sheen Weight", 0.08)
    mats["skin"] = m_skin

    # 3. Luminous Multi-Tone Blue Iris (1K iris texture + glossy vinyl clearcoat!)
    m_iris = get_or_create_material("Mat_BlueIris")
    nt_i = m_iris.node_tree
    bsdf_i = get_principled_bsdf(m_iris)
    set_bsdf_input(bsdf_i, "Roughness", 0.08)
    set_bsdf_input(bsdf_i, "Specular IOR Level", 0.55)
    set_bsdf_input(bsdf_i, "Coat Weight", 0.95)
    set_bsdf_input(bsdf_i, "Coat Roughness", 0.02)
    if img_iris_col is not None:
        tc_i = nt_i.nodes.new("ShaderNodeTexCoord")
        tex_i = nt_i.nodes.new("ShaderNodeTexImage")
        tex_i.image = img_iris_col
        tex_i.extension = "EXTEND"
        nt_i.links.new(tc_i.outputs["UV"], tex_i.inputs["Vector"])
        nt_i.links.new(tex_i.outputs["Color"], bsdf_i.inputs["Base Color"])
        # Gentle self-luminance (0.12) keeps the sky-blue lower iris luminous under half-lidded brows
        if "Emission Color" in bsdf_i.inputs and "Emission Strength" in bsdf_i.inputs:
            nt_i.links.new(tex_i.outputs["Color"], bsdf_i.inputs["Emission Color"])
            bsdf_i.inputs["Emission Strength"].default_value = 0.10
    else:
        set_bsdf_input(bsdf_i, "Base Color", hex_to_rgba(PALETTE["iris"]))
    mats["iris"] = m_iris

    # 4. Eye Sclera (bright clean sclera with subtle top-lid ambient shading via Col vertex color)
    m_sclera = get_or_create_material("Mat_EyeSclera")
    nt_sc = m_sclera.node_tree
    bsdf_sc = get_principled_bsdf(m_sclera)
    set_bsdf_input(bsdf_sc, "Roughness", 0.14)
    set_bsdf_input(bsdf_sc, "Specular IOR Level", 0.45)
    set_bsdf_input(bsdf_sc, "Coat Weight", 0.55)
    set_bsdf_input(bsdf_sc, "Coat Roughness", 0.04)
    vc_sc = nt_sc.nodes.new("ShaderNodeVertexColor")
    vc_sc.layer_name = "Col"
    nt_sc.links.new(vc_sc.outputs["Color"], bsdf_sc.inputs["Base Color"])
    mats["sclera"] = m_sclera

    # 5. Crisp Jet-Black Eyeliner & Lashes
    m_dark = get_or_create_material("Mat_EyelinerBlack")
    bsdf_d = get_principled_bsdf(m_dark)
    set_bsdf_input(bsdf_d, "Base Color", hex_to_rgba(PALETTE["eyeliner"]))
    set_bsdf_input(bsdf_d, "Roughness", 0.22)
    set_bsdf_input(bsdf_d, "Specular IOR Level", 0.35)
    mats["eyeliner"] = m_dark

    # 6. Soft Warm Rose Lip & Inner Mouth
    m_lip = get_or_create_material("Mat_GirlLip")
    bsdf_l = get_principled_bsdf(m_lip)
    set_bsdf_input(bsdf_l, "Base Color", hex_to_rgba(PALETTE["lip"]))
    set_bsdf_input(bsdf_l, "Roughness", 0.46)
    mats["lip"] = m_lip

    m_mouth = get_or_create_material("Mat_MouthInner")
    bsdf_m = get_principled_bsdf(m_mouth)
    set_bsdf_input(bsdf_m, "Base Color", hex_to_rgba(PALETTE["mouth_inner"]))
    set_bsdf_input(bsdf_m, "Roughness", 0.65)
    mats["mouth_inner"] = m_mouth

    # 7. PinkCat Core Skin / Base Mesh under Fur (rich pink-white gradient via Col)
    m_pink_core = get_or_create_material("Mat_PinkFur")
    nt_pc = m_pink_core.node_tree
    bsdf_pc = get_principled_bsdf(m_pink_core)
    set_bsdf_input(bsdf_pc, "Metallic", 0.0)
    set_bsdf_input(bsdf_pc, "Roughness", 0.90)
    set_bsdf_input(bsdf_pc, "Specular IOR Level", 0.12)
    set_bsdf_input(bsdf_pc, "Sheen Weight", 0.90)
    set_bsdf_input(bsdf_pc, "Sheen Roughness", 0.50)
    set_bsdf_input(bsdf_pc, "Sheen Tint", hex_to_rgba(PALETTE["pink_fur_hi"]))
    vc_pc = nt_pc.nodes.new("ShaderNodeVertexColor")
    vc_pc.layer_name = "Col"
    nt_pc.links.new(vc_pc.outputs["Color"], bsdf_pc.inputs["Base Color"])
    mats["pink_fur"] = m_pink_core

    # 7b. PinkCat Silky Plush Fur Strands (Geometry Nodes Curves — Principled Hair BSDF + velvet sheen!)
    m_fur_strand = get_or_create_material("Mat_PinkFurStrand")
    nt_fs = m_fur_strand.node_tree
    nt_fs.nodes.clear()
    out_fs = nt_fs.nodes.new("ShaderNodeOutputMaterial")
    out_fs.location = (620, 0)

    attr_col = nt_fs.nodes.new("ShaderNodeAttribute")
    attr_col.attribute_name = "fur_col"
    attr_col.location = (-780, 200)

    hair_info = nt_fs.nodes.new("ShaderNodeHairInfo")
    hair_info.location = (-780, -80)

    # Root-to-tip silky shading: slightly deeper saturated magenta root -> vibrant base -> airy pastel-pink glowing tip!
    inv_i = nt_fs.nodes.new("ShaderNodeMath")
    inv_i.operation = "SUBTRACT"
    inv_i.inputs[0].default_value = 1.0
    inv_i.location = (-560, 20)

    pow_root = nt_fs.nodes.new("ShaderNodeMath")
    pow_root.operation = "POWER"
    pow_root.inputs[1].default_value = 2.0
    pow_root.location = (-400, 20)

    mul_root = nt_fs.nodes.new("ShaderNodeMath")
    mul_root.operation = "MULTIPLY"
    mul_root.inputs[1].default_value = 0.26
    mul_root.location = (-240, 20)

    mix_root = nt_fs.nodes.new("ShaderNodeMix")
    mix_root.data_type = "RGBA"
    mix_root.blend_type = "MULTIPLY"
    mix_root.inputs["B"].default_value = (0.72, 0.42, 0.62, 1.0)
    mix_root.location = (-60, 200)

    pow_tip = nt_fs.nodes.new("ShaderNodeMath")
    pow_tip.operation = "POWER"
    pow_tip.inputs[1].default_value = 1.8
    pow_tip.location = (-400, -140)

    mul_tip = nt_fs.nodes.new("ShaderNodeMath")
    mul_tip.operation = "MULTIPLY"
    mul_tip.inputs[1].default_value = 0.22
    mul_tip.location = (-240, -140)

    mix_tip = nt_fs.nodes.new("ShaderNodeMix")
    mix_tip.data_type = "RGBA"
    mix_tip.blend_type = "MIX"
    mix_tip.inputs["B"].default_value = hex_to_rgba("#FFAEDB")
    mix_tip.location = (120, 180)

    # Blend 55% Principled Hair BSDF (silky anisotropic plush transmission & rim glow!)
    # + 45% soft velvety Principled BSDF (keeps vibrant pink saturation in Cycles & EEVEE!)
    hair_bsdf = nt_fs.nodes.new("ShaderNodeBsdfHairPrincipled")
    hair_bsdf.parametrization = "COLOR"
    hair_bsdf.inputs["Roughness"].default_value = 0.36
    hair_bsdf.inputs["Radial Roughness"].default_value = 0.56
    if "Coat" in hair_bsdf.inputs:
        hair_bsdf.inputs["Coat"].default_value = 0.12
    hair_bsdf.location = (320, 240)

    velvet_bsdf = nt_fs.nodes.new("ShaderNodeBsdfPrincipled")
    set_bsdf_input(velvet_bsdf, "Roughness", 0.72)
    set_bsdf_input(velvet_bsdf, "Specular IOR Level", 0.22)
    set_bsdf_input(velvet_bsdf, "Sheen Weight", 0.95)
    set_bsdf_input(velvet_bsdf, "Sheen Roughness", 0.48)
    set_bsdf_input(velvet_bsdf, "Sheen Tint", hex_to_rgba("#FFC6E4"))
    velvet_bsdf.location = (320, -40)

    mix_sh = nt_fs.nodes.new("ShaderNodeMixShader")
    mix_sh.inputs["Fac"].default_value = 0.52
    mix_sh.location = (480, 80)

    nt_fs.links.new(hair_info.outputs["Intercept"], inv_i.inputs[1])
    nt_fs.links.new(inv_i.outputs["Value"], pow_root.inputs[0])
    nt_fs.links.new(pow_root.outputs["Value"], mul_root.inputs[0])
    nt_fs.links.new(mul_root.outputs["Value"], mix_root.inputs["Factor"])
    nt_fs.links.new(attr_col.outputs["Color"], mix_root.inputs["A"])

    nt_fs.links.new(hair_info.outputs["Intercept"], pow_tip.inputs[0])
    nt_fs.links.new(pow_tip.outputs["Value"], mul_tip.inputs[0])
    nt_fs.links.new(mul_tip.outputs["Value"], mix_tip.inputs["Factor"])
    nt_fs.links.new(mix_root.outputs["Result"], mix_tip.inputs["A"])

    nt_fs.links.new(mix_tip.outputs["Result"], hair_bsdf.inputs["Color"])
    nt_fs.links.new(mix_tip.outputs["Result"], velvet_bsdf.inputs["Base Color"])
    nt_fs.links.new(velvet_bsdf.outputs["BSDF"], mix_sh.inputs[1])
    nt_fs.links.new(hair_bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt_fs.links.new(mix_sh.outputs["Shader"], out_fs.inputs["Surface"])
    mats["pink_fur_strand"] = m_fur_strand

    # 8. Cat Inner Ear (smooth velvety satin pink cup), Paws, Cat White Eye, Cat Pupil, Cat Hidden Mouth
    m_ear_in = get_or_create_material("Mat_PinkEarInner")
    nt_ei = m_ear_in.node_tree
    bsdf_ei = get_principled_bsdf(m_ear_in)
    set_bsdf_input(bsdf_ei, "Roughness", 0.68)
    set_bsdf_input(bsdf_ei, "Sheen Weight", 0.55)
    set_bsdf_input(bsdf_ei, "Sheen Tint", hex_to_rgba("#FFB8DE"))
    vc_ei = nt_ei.nodes.new("ShaderNodeVertexColor")
    vc_ei.layer_name = "Col"
    nt_ei.links.new(vc_ei.outputs["Color"], bsdf_ei.inputs["Base Color"])
    mats["pink_ear_inner"] = m_ear_in

    m_paw = get_or_create_material("Mat_PinkPaw")
    nt_pw = m_paw.node_tree
    bsdf_pw = get_principled_bsdf(m_paw)
    set_bsdf_input(bsdf_pw, "Roughness", 0.72)
    set_bsdf_input(bsdf_pw, "Sheen Weight", 0.85)
    set_bsdf_input(bsdf_pw, "Sheen Roughness", 0.45)
    set_bsdf_input(bsdf_pw, "Sheen Tint", hex_to_rgba("#FFA8D6"))
    vc_pw = nt_pw.nodes.new("ShaderNodeVertexColor")
    vc_pw.layer_name = "Col"
    nt_pw.links.new(vc_pw.outputs["Color"], bsdf_pw.inputs["Base Color"])
    mats["pink_paw"] = m_paw

    m_cat_eye = get_or_create_material("Mat_CatSclera")
    bsdf_ce = get_principled_bsdf(m_cat_eye)
    set_bsdf_input(bsdf_ce, "Base Color", (0.985, 0.985, 0.985, 1.0))
    set_bsdf_input(bsdf_ce, "Roughness", 0.16)
    set_bsdf_input(bsdf_ce, "Coat Weight", 0.45)
    set_bsdf_input(bsdf_ce, "Coat Roughness", 0.04)
    if "Emission Color" in bsdf_ce.inputs and "Emission Strength" in bsdf_ce.inputs:
        bsdf_ce.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf_ce.inputs["Emission Strength"].default_value = 0.06
    mats["cat_sclera"] = m_cat_eye

    m_cat_pupil = get_or_create_material("Mat_CatPupil")
    bsdf_cp = get_principled_bsdf(m_cat_pupil)
    set_bsdf_input(bsdf_cp, "Base Color", hex_to_rgba(PALETTE["cat_pupil"]))
    set_bsdf_input(bsdf_cp, "Roughness", 0.08)
    set_bsdf_input(bsdf_cp, "Coat Weight", 0.80)
    mats["cat_pupil"] = m_cat_pupil

    m_catch = get_or_create_material("Mat_EyeCatchlight")
    bsdf_ct = get_principled_bsdf(m_catch)
    set_bsdf_input(bsdf_ct, "Base Color", (1.0, 1.0, 1.0, 1.0))
    set_bsdf_input(bsdf_ct, "Roughness", 0.02)
    set_bsdf_input(bsdf_ct, "Emission Color", (1.0, 1.0, 1.0, 1.0))
    set_bsdf_input(bsdf_ct, "Emission Strength", 1.2)
    mats["catchlight"] = m_catch

    m_cat_mouth = get_or_create_material("Mat_CatMouthInner")
    bsdf_cm = get_principled_bsdf(m_cat_mouth)
    set_bsdf_input(bsdf_cm, "Base Color", hex_to_rgba(PALETTE["cat_mouth_inner"]))
    set_bsdf_input(bsdf_cm, "Roughness", 0.55)
    mats["cat_mouth"] = m_cat_mouth

    return mats


# ---------------------------------------------------------------------------
# High-Craft UV-Aware Tagged BMesh Builder
# ---------------------------------------------------------------------------

class TaggedMeshBuilder:
    def __init__(self, name: str, materials: List[bpy.types.Material]):
        self.name = name
        self.materials = materials
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.tags_v: Dict[str, List[bmesh.types.BMVert]] = {}
        self.weights_v: Dict[str, Dict[bmesh.types.BMVert, float]] = {}
        self.vert_colors_v: Dict[bmesh.types.BMVert, Tuple[float, float, float, float]] = {}

    def _register_verts(
        self,
        verts: Sequence[bmesh.types.BMVert],
        tag: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
        color: Optional[Tuple[float, float, float, float]] = None,
    ) -> List[bmesh.types.BMVert]:
        vlist = list(verts)
        if color is not None:
            for v in vlist:
                self.vert_colors_v[v] = color
        if tag:
            self.tags_v.setdefault(tag, []).extend(vlist)
        if weights:
            for bname, w in weights.items():
                if w <= 0.0:
                    continue
                bdict = self.weights_v.setdefault(bname, {})
                for v in vlist:
                    bdict[v] = max(bdict.get(v, 0.0), w)
        return vlist

    def set_vert_weight(self, v: bmesh.types.BMVert, bone: str, weight: float) -> None:
        if weight > 0.0:
            self.weights_v.setdefault(bone, {})[v] = weight

    def set_vert_color(self, v: bmesh.types.BMVert, color: Tuple[float, float, float, float]) -> None:
        self.vert_colors_v[v] = color

    def add_ellipsoid(
        self,
        center: Vector,
        radii: Tuple[float, float, float],
        mat_idx: int,
        u_seg: int = 28,
        v_seg: int = 20,
        rot_euler: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        tag: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
        color: Optional[Tuple[float, float, float, float]] = None,
        deform_fn=None,
        uv_fn=None,
    ) -> List[bmesh.types.BMVert]:
        """O(u_seg * v_seg) direct UV-sphere builder (zero bmesh.ops O(N^2) stall on dense meshes!)."""
        rot = Euler(rot_euler, "XYZ").to_matrix()
        rx, ry, rz = radii
        verts: List[bmesh.types.BMVert] = []
        local_map: Dict[bmesh.types.BMVert, Vector] = {}

        def _make_v(ux: float, uy: float, uz: float) -> bmesh.types.BMVert:
            p = Vector((ux * rx, uy * ry, uz * rz))
            if deform_fn is not None:
                p = deform_fn(p)
            v = self.bm.verts.new(center + (rot @ p))
            local_map[v] = p
            verts.append(v)
            return v

        v_top = _make_v(0.0, 0.0, 1.0)
        rings: List[List[bmesh.types.BMVert]] = []
        for iv in range(1, v_seg):
            phi = math.pi * iv / v_seg
            sp, cp = math.sin(phi), math.cos(phi)
            ring = []
            for iu in range(u_seg):
                th = 2.0 * math.pi * iu / u_seg
                ring.append(_make_v(sp * math.cos(th), sp * math.sin(th), cp))
            rings.append(ring)
        v_bot = _make_v(0.0, 0.0, -1.0)

        new_faces: List[bmesh.types.BMFace] = []
        for iu in range(u_seg):
            iun = (iu + 1) % u_seg
            try:
                new_faces.append(self.bm.faces.new((v_top, rings[0][iu], rings[0][iun])))
            except ValueError:
                pass
        for r_i in range(len(rings) - 1):
            ra, rb = rings[r_i], rings[r_i + 1]
            for iu in range(u_seg):
                iun = (iu + 1) % u_seg
                try:
                    new_faces.append(self.bm.faces.new((ra[iu], rb[iu], rb[iun], ra[iun])))
                except ValueError:
                    pass
        last_r = rings[-1]
        for iu in range(u_seg):
            iun = (iu + 1) % u_seg
            try:
                new_faces.append(self.bm.faces.new((last_r[iu], v_bot, last_r[iun])))
            except ValueError:
                pass

        for f in new_faces:
            f.material_index = mat_idx
            f.smooth = True
            if uv_fn is not None:
                for lp in f.loops:
                    lp[self.uv_layer].uv = uv_fn(lp.vert.co, local_map[lp.vert])

        return self._register_verts(verts, tag=tag, weights=weights, color=color)

    def add_tube(
        self,
        points: Sequence[Vector],
        radii: Sequence[float],
        mat_idx: int,
        ring_seg: int = 12,
        twist_amp: float = 0.0,
        twist_freq: float = 6.0,
        twist_lobes: int = 3,
        closed_loop: bool = False,
        cap_ends: bool = True,
        uv_u_scale: float = 16.0,
        tag: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
        color: Optional[Tuple[float, float, float, float]] = None,
    ) -> List[bmesh.types.BMVert]:
        n = len(points)
        if n < 2:
            return []

        rings: List[List[bmesh.types.BMVert]] = []
        all_verts: List[bmesh.types.BMVert] = []
        arc_lens = [0.0]
        for i in range(1, n):
            arc_lens.append(arc_lens[-1] + (points[i] - points[i - 1]).length)
        total_len = max(1e-5, arc_lens[-1])

        t0 = (points[1] - points[0]).normalized()
        up_ref = Vector((0.0, 0.0, 1.0)) if abs(t0.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        normal = t0.cross(up_ref).normalized()

        for i in range(n):
            if closed_loop:
                prev_p = points[(i - 1) % n]
                next_p = points[(i + 1) % n]
            else:
                prev_p = points[max(0, i - 1)]
                next_p = points[min(n - 1, i + 1)]
            tang = next_p - prev_p
            tang = t0 if tang.length < 1e-6 else tang.normalized()

            normal = normal - tang * normal.dot(tang)
            if normal.length < 1e-6:
                ref = Vector((0.0, 0.0, 1.0)) if abs(tang.z) < 0.9 else Vector((1.0, 0.0, 0.0))
                normal = tang.cross(ref)
            normal.normalize()
            binormal = tang.cross(normal).normalized()

            t_param = arc_lens[i] / total_len
            r_base = radii[i]
            ring: List[bmesh.types.BMVert] = []
            for j in range(ring_seg):
                ang = (2.0 * math.pi * j) / ring_seg
                r = r_base
                if twist_amp > 0.0:
                    ply = math.sin(twist_lobes * ang + twist_freq * 2.0 * math.pi * t_param)
                    r = r_base * (1.0 + twist_amp * ply)
                offset = (normal * math.cos(ang) + binormal * math.sin(ang)) * r
                v = self.bm.verts.new(points[i] + offset)
                ring.append(v)
                all_verts.append(v)
            rings.append(ring)

        ring_count = n if closed_loop else n - 1
        for i in range(ring_count):
            i_next = (i + 1) % n
            r_a = rings[i]
            r_b = rings[i_next]
            ua = arc_lens[i] * uv_u_scale
            ub = (arc_lens[i_next] if i_next != 0 else total_len + (points[0] - points[-1]).length) * uv_u_scale
            for j in range(ring_seg):
                jn = (j + 1) % ring_seg
                va = j / ring_seg
                vb = (j + 1) / ring_seg
                try:
                    f = self.bm.faces.new((r_a[j], r_a[jn], r_b[jn], r_b[j]))
                    f.material_index = mat_idx
                    f.smooth = True
                    uvs = ((ua, va), (ua, vb), (ub, vb), (ub, va))
                    for lp, uv in zip(f.loops, uvs):
                        lp[self.uv_layer].uv = uv
                except ValueError:
                    pass

        if cap_ends and not closed_loop:
            for end_idx, direction in ((0, -1), (n - 1, 1)):
                r_end = rings[end_idx]
                p_end = points[end_idx]
                tang = (points[1] - points[0]).normalized() if end_idx == 0 else (points[-1] - points[-2]).normalized()
                tip_v = self.bm.verts.new(p_end + tang * (direction * radii[end_idx] * 0.55))
                all_verts.append(tip_v)
                for j in range(ring_seg):
                    jn = (j + 1) % ring_seg
                    verts_tri = (r_end[jn], r_end[j], tip_v) if end_idx == 0 else (r_end[j], r_end[jn], tip_v)
                    try:
                        f = self.bm.faces.new(verts_tri)
                        f.material_index = mat_idx
                        f.smooth = True
                    except ValueError:
                        pass

        return self._register_verts(all_verts, tag=tag, weights=weights, color=color)

    def add_ribbon(
        self,
        ctrl_pts: Sequence[Vector],
        center_ref: Vector,
        radii_ref: Tuple[float, float, float],
        n_cords: int = 6,
        cord_rad: float = 0.0112,
        spacing: float = 0.0195,
        shell_offset: float = 0.0,
        mat_idx: int = 0,
        samples_per_seg: int = 7,
        ring_seg: int = 10,
        closed_loop: bool = False,
        tag: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
    ) -> List[bmesh.types.BMVert]:
        """Build a lush ribbon of parallel tightly-packed 3-ply twisted wool cords hugging an ellipsoid shell."""
        base_curve = sample_catmull_rom(ctrl_pts, samples_per_seg, closed=closed_loop)
        n = len(base_curve)
        rx, ry, rz = radii_ref
        all_v: List[bmesh.types.BMVert] = []

        # Precompute outward radial normal & lateral binormal along the ribbon centerline
        normals: List[Vector] = []
        binormals: List[Vector] = []
        for i in range(n):
            p = base_curve[i]
            rel = p - center_ref
            # Ellipsoid gradient normal
            nrm = Vector((rel.x / (rx * rx), rel.y / (ry * ry), rel.z / (rz * rz)))
            nrm = Vector((0, 0, 1)) if nrm.length < 1e-6 else nrm.normalized()
            p_prev = base_curve[(i - 1) % n] if closed_loop else base_curve[max(0, i - 1)]
            p_next = base_curve[(i + 1) % n] if closed_loop else base_curve[min(n - 1, i + 1)]
            tang = (p_next - p_prev)
            tang = Vector((1, 0, 0)) if tang.length < 1e-6 else tang.normalized()
            bn = tang.cross(nrm)
            if bn.length < 1e-6:
                bn = Vector((0, 1, 0))
            else:
                bn.normalize()
            normals.append(nrm)
            binormals.append(bn)

        for k in range(n_cords):
            lat_idx = k - 0.5 * (n_cords - 1)
            lat = lat_idx * spacing
            # Slight pillowed arch across ribbon width so edges tuck gently into lower layers
            arch = -0.0028 * (lat_idx / max(1.0, 0.5 * n_cords)) ** 2
            cord_pts: List[Vector] = []
            for i in range(n):
                p = base_curve[i] + binormals[i] * lat + normals[i] * (shell_offset + arch)
                # Gently snap lateral offset onto ellipsoid shell so outer cords hug the ball contour cleanly
                rel = p - center_ref
                d_ell = math.sqrt((rel.x / rx) ** 2 + (rel.y / ry) ** 2 + (rel.z / rz) ** 2)
                if d_ell > 1e-5:
                    target_d = 1.0 + (shell_offset + arch) / max(rx, ry, rz)
                    # Blend 75% toward exact ellipsoid shell + 25% free curve for organic layering
                    scale_snap = 1.0 + 0.75 * ((target_d / d_ell) - 1.0)
                    p = center_ref + rel * scale_snap
                cord_pts.append(p)

            # Compute exact arc length to keep twist pitch uniform across cords
            clen = sum((cord_pts[i] - cord_pts[i - 1]).length for i in range(1, len(cord_pts)))
            freq = max(3.0, clen / 0.055)
            vs = self.add_tube(
                cord_pts,
                [cord_rad] * len(cord_pts),
                mat_idx=mat_idx,
                ring_seg=ring_seg,
                twist_amp=0.14,
                twist_freq=freq,
                twist_lobes=3,
                closed_loop=closed_loop,
                cap_ends=not closed_loop,
                uv_u_scale=18.0,
                tag=tag,
                weights=weights,
            )
            all_v.extend(vs)
        return all_v

    def add_flat_strip(
        self,
        points: Sequence[Vector],
        widths: Sequence[float],
        thickness: float,
        up_dirs: Sequence[Vector],
        mat_idx: int,
        tag: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
    ) -> List[bmesh.types.BMVert]:
        """Build a sleek tapered flat ribbon (for winged black eyeliner & delicate lashes)."""
        n = len(points)
        if n < 2:
            return []
        rings: List[List[bmesh.types.BMVert]] = []
        all_v: List[bmesh.types.BMVert] = []
        for i in range(n):
            p_prev = points[max(0, i - 1)]
            p_next = points[min(n - 1, i + 1)]
            tang = (p_next - p_prev)
            tang = Vector((1, 0, 0)) if tang.length < 1e-6 else tang.normalized()
            up = up_dirs[i].normalized()
            fwd = tang.cross(up)
            if fwd.length < 1e-6:
                fwd = Vector((0, -1, 0))
            else:
                fwd.normalize()
            up = fwd.cross(tang).normalized()
            hw = 0.5 * widths[i]
            ht = 0.5 * thickness
            # 4-corner beveled diamond/oval strip cross section
            pts4 = [
                points[i] + up * hw,
                points[i] + fwd * ht,
                points[i] - up * hw,
                points[i] - fwd * ht,
            ]
            ring = [self.bm.verts.new(q) for q in pts4]
            rings.append(ring)
            all_v.extend(ring)
        for i in range(n - 1):
            ra, rb = rings[i], rings[i + 1]
            for j in range(4):
                jn = (j + 1) % 4
                try:
                    f = self.bm.faces.new((ra[j], ra[jn], rb[jn], rb[j]))
                    f.material_index = mat_idx
                    f.smooth = True
                except ValueError:
                    pass
        return self._register_verts(all_v, tag=tag, weights=weights)

    def add_lofted_cylinder(
        self,
        centers: Sequence[Vector],
        radii_xy: Sequence[Tuple[float, float]],
        mat_idx: int,
        ring_seg: int = 24,
        cap_bottom: bool = True,
        cap_top: bool = True,
        rib_amp: float = 0.0,
        rib_count: int = 12,
        tag: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
        color: Optional[Tuple[float, float, float, float]] = None,
    ) -> List[bmesh.types.BMVert]:
        n = len(centers)
        rings: List[List[bmesh.types.BMVert]] = []
        all_verts: List[bmesh.types.BMVert] = []
        for i in range(n):
            c = centers[i]
            rx, ry = radii_xy[i]
            ring: List[bmesh.types.BMVert] = []
            for j in range(ring_seg):
                ang = (2.0 * math.pi * j) / ring_seg
                rib = 1.0 + rib_amp * math.cos(rib_count * ang) if rib_amp > 0 else 1.0
                v = self.bm.verts.new(Vector((c.x + rx * rib * math.cos(ang), c.y + ry * rib * math.sin(ang), c.z)))
                ring.append(v)
                all_verts.append(v)
            rings.append(ring)

        for i in range(n - 1):
            r_a, r_b = rings[i], rings[i + 1]
            va = i / max(1, n - 1)
            vb = (i + 1) / max(1, n - 1)
            for j in range(ring_seg):
                jn = (j + 1) % ring_seg
                ua = j / ring_seg
                ub = (j + 1) / ring_seg
                try:
                    f = self.bm.faces.new((r_a[j], r_a[jn], r_b[jn], r_b[j]))
                    f.material_index = mat_idx
                    f.smooth = True
                    for lp, uv in zip(f.loops, ((ua, va), (ub, va), (ub, vb), (ua, vb))):
                        lp[self.uv_layer].uv = uv
                except ValueError:
                    pass

        if cap_bottom:
            cv = self.bm.verts.new(centers[0].copy())
            all_verts.append(cv)
            for j in range(ring_seg):
                jn = (j + 1) % ring_seg
                try:
                    f = self.bm.faces.new((rings[0][jn], rings[0][j], cv))
                    f.material_index = mat_idx
                    f.smooth = True
                except ValueError:
                    pass
        if cap_top:
            cv = self.bm.verts.new(centers[-1].copy())
            all_verts.append(cv)
            for j in range(ring_seg):
                jn = (j + 1) % ring_seg
                try:
                    f = self.bm.faces.new((rings[-1][j], rings[-1][jn], cv))
                    f.material_index = mat_idx
                    f.smooth = True
                except ValueError:
                    pass
        return self._register_verts(all_verts, tag=tag, weights=weights, color=color)

    def build_object(
        self,
        default_color: Tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
    ) -> Tuple[bpy.types.Object, Dict[str, List[int]]]:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.verts.ensure_lookup_table()
        self.bm.verts.index_update()

        tags_idx: Dict[str, List[int]] = {
            tag: [v.index for v in vlist if v.is_valid]
            for tag, vlist in self.tags_v.items()
        }
        colors_idx: Dict[int, Tuple[float, float, float, float]] = {
            v.index: col for v, col in self.vert_colors_v.items() if v.is_valid
        }
        weights_idx: Dict[str, Dict[int, float]] = {}
        for bname, vmap in self.weights_v.items():
            weights_idx[bname] = {v.index: w for v, w in vmap.items() if v.is_valid and w > 0.0}

        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()

        for mat in self.materials:
            mesh.materials.append(mat)

        col_attr = mesh.color_attributes.new(name="Col", type="BYTE_COLOR", domain="CORNER")
        flat_c = []
        for poly in mesh.polygons:
            for loop_idx in poly.loop_indices:
                v_idx = mesh.loops[loop_idx].vertex_index
                flat_c.extend(colors_idx.get(v_idx, default_color))
        col_attr.data.foreach_set("color", flat_c)

        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)

        vert_totals: Dict[int, float] = {}
        for bname, vmap in weights_idx.items():
            for v_idx, w in vmap.items():
                vert_totals[v_idx] = vert_totals.get(v_idx, 0.0) + w

        for bname, vmap in weights_idx.items():
            vg = obj.vertex_groups.new(name=bname)
            by_w: Dict[float, List[int]] = {}
            for v_idx, w in vmap.items():
                tot = vert_totals.get(v_idx, 1.0)
                nw = round(w / tot if tot > 0 else w, 4)
                by_w.setdefault(nw, []).append(v_idx)
            for nw, vlist in by_w.items():
                vg.add(vlist, nw, "REPLACE")

        return obj, tags_idx


def sample_catmull_rom(pts: Sequence[Vector], samples_per_seg: int = 8, closed: bool = False) -> List[Vector]:
    n = len(pts)
    if n < 2:
        return list(pts)
    if closed:
        out: List[Vector] = []
        for i in range(n):
            p0 = pts[(i - 1) % n]
            p1 = pts[i]
            p2 = pts[(i + 1) % n]
            p3 = pts[(i + 2) % n]
            for s in range(samples_per_seg):
                t = s / samples_per_seg
                t2, t3 = t * t, t * t * t
                p = 0.5 * (
                    (2.0 * p1)
                    + (-p0 + p2) * t
                    + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                    + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
                )
                out.append(p)
        return out
    ext = [pts[0] + (pts[0] - pts[1])] + list(pts) + [pts[-1] + (pts[-1] - pts[-2])]
    out = []
    for i in range(1, n):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        steps = samples_per_seg if i < n - 1 else samples_per_seg + 1
        for s in range(steps):
            t = s / samples_per_seg
            t2, t3 = t * t, t * t * t
            p = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out.append(p)
    return out


# ---------------------------------------------------------------------------
# High-Craft BlueGirl (G) Sculpt + Multi-Cord Ribbons + Glossy Eyes + Rig
# ---------------------------------------------------------------------------

def _face_planar_uv(world_co: Vector, _local: Vector) -> Tuple[float, float]:
    u = 0.5 + world_co.x / 0.36
    v = (world_co.z - 0.44) / 0.30
    return (max(0.01, min(0.99, u)), max(0.01, min(0.99, v)))


def _iris_uv(world_co: Vector, local: Vector) -> Tuple[float, float]:
    u = 0.5 + local.x / (2.0 * 0.0268)
    v = 0.5 + local.z / (2.0 * 0.0215)
    return (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))


def build_blue_girl_highcraft(mats: Dict[str, bpy.types.Material]) -> Tuple[bpy.types.Object, Dict[str, List[int]]]:
    mat_list = [
        mats["blue_yarn"],      # 0
        mats["blue_yarn_core"], # 1
        mats["face_skin"],      # 2
        mats["skin"],           # 3
        mats["sclera"],         # 4
        mats["iris"],           # 5
        mats["eyeliner"],       # 6
        mats["lip"],            # 7
        mats["mouth_inner"],    # 8
        mats["blue_boot"],      # 9
    ]
    b = TaggedMeshBuilder("BlueGirl_Mesh", mat_list)
    skin_rgba = hex_to_rgba(PALETTE["skin"])
    sclera_top_shade = hex_to_rgba("#D4DCE8")
    sclera_pure = hex_to_rgba("#FFFFFF")

    # =====================================================================
    # 1. Oversized Spherical Cobalt Yarn Ball Head (0.585m wide x 0.545m deep)
    #    Built from dark cobalt shadow core + 13 lush parallel 5-7 cord ribbons!
    # =====================================================================
    head_c = Vector((0.0, 0.022, 0.728))
    shell_r = (0.270, 0.254, 0.252)

    def core_cavity_deform(p: Vector) -> Vector:
        wp = head_c + p
        if wp.y < -0.02 and 0.455 < wp.z < 0.718:
            fx = wp.x / 0.175
            fz = (wp.z - 0.585) / 0.135
            d2 = fx * fx + fz * fz
            if d2 < 1.2:
                push = max(0.0, 1.0 - d2 / 1.2)
                p.y += 0.22 * push
        return p

    # Recessed dark shadow core behind cords (never visible on surface, deepens cord crevices)
    b.add_ellipsoid(
        center=head_c,
        radii=(0.244, 0.230, 0.230),
        mat_idx=1,
        u_seg=36,
        v_seg=26,
        tag="yarn_core",
        weights={"Head": 1.0},
        deform_fn=core_cavity_deform,
    )

    # Helper to generate spherical great-circle-like arc points around head_c
    def arc_on_head(angles_deg: Sequence[Tuple[float, float]], r_mul: float = 1.0) -> List[Vector]:
        """(az_deg, el_deg): az=0 is -Y (front), +90 is +X (viewer right), 180 is +Y (back)."""
        pts = []
        for az_d, el_d in angles_deg:
            az = math.radians(az_d)
            el = math.radians(el_d)
            ce = math.cos(el)
            vx = shell_r[0] * r_mul * ce * math.sin(az)
            vy = -shell_r[1] * r_mul * ce * math.cos(az)
            vz = shell_r[2] * r_mul * math.sin(el)
            pts.append(head_c + Vector((vx, vy, vz)))
        return pts

    # --- Layer 1: Full Under-Weave Coverage Ribbons (eliminates any gaps from all 360°!) ---
    # 1a. Back lower-to-upper diagonal cross A (6 cords)
    b.add_ribbon(
        arc_on_head([(118, -32), (145, -18), (180, 0), (215, 22), (242, 48), (262, 70), (18, 76), (62, 58)], 0.96),
        head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0195, shell_offset=-0.012,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    # 1b. Back lower-to-upper diagonal cross B (6 cords)
    b.add_ribbon(
        arc_on_head([(-118, -32), (-145, -18), (180, -4), (145, 24), (118, 50), (92, 72), (-18, 76), (-62, 58)], 0.96),
        head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0195, shell_offset=-0.010,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    # 1c. Back horizontal-tilted lower wrap (6 cords — closes back occiput cleanly!)
    b.add_ribbon(
        arc_on_head([(82, -46), (125, -40), (165, -36), (195, -36), (235, -40), (278, -46)], 0.95),
        head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0190, shell_offset=-0.012,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    # 1d. Crown lateral fill A & B (matches G_3D_TopDown_Ortho.png!)
    b.add_ribbon(
        arc_on_head([(-96, 12), (-74, 42), (-32, 68), (16, 76), (68, 60), (108, 30), (132, -8)], 0.98),
        head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0195, shell_offset=-0.006,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(96, 12), (74, 42), (32, 68), (-16, 76), (-68, 60), (-108, 30), (-132, -8)], 0.98),
        head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0195, shell_offset=-0.005,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )

    # --- Layer 2: Signature Foreground & Canonical Back Crossing Ribbons (ZERO holes, snug oval face frame!) ---
    b.add_ribbon(
        arc_on_head([(86, 36), (125, 22), (165, 8), (205, -8), (242, -26), (272, -40)], 1.01),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0182, shell_offset=0.002,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(-86, 38), (-125, 24), (-165, 8), (-205, -10), (-242, -28), (-272, -42)], 1.02),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0182, shell_offset=0.006,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        [
            Vector((-0.215, -0.068, 0.565)),
            Vector((-0.172, -0.106, 0.495)),
            Vector((-0.095, -0.114, 0.460)),
            Vector((0.000, -0.094, 0.452)),
            Vector((0.095, -0.114, 0.460)),
            Vector((0.172, -0.106, 0.495)),
            Vector((0.215, -0.068, 0.565)),
        ],
        head_c, shell_r, n_cords=5, cord_rad=0.0112, spacing=0.0172, shell_offset=-0.010,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    for s_side in (-1.0, 1.0):
        b.add_ribbon(
            [
                Vector((s_side * 0.035, -0.068, 0.454)),
                Vector((s_side * 0.125, -0.095, 0.468)),
                Vector((s_side * 0.186, -0.112, 0.542)),
                Vector((s_side * 0.194, -0.132, 0.638)),
                Vector((s_side * 0.125, -0.175, 0.698)),
                Vector((s_side * 0.025, -0.195, 0.728)),
                Vector((-s_side * 0.105, -0.178, 0.780)),
                Vector((-s_side * 0.212, -0.075, 0.855)),
                Vector((-s_side * 0.218, 0.095, 0.865)),
            ],
            head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0178, shell_offset=-0.002,
            mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
        )
    b.add_ribbon(
        [
            Vector((-0.045, -0.060, 0.456)),
            Vector((-0.145, -0.088, 0.478)),
            Vector((-0.218, -0.082, 0.562)),
            Vector((-0.232, -0.095, 0.678)),
            Vector((-0.155, -0.178, 0.790)),
            Vector((-0.015, -0.185, 0.880)),
            Vector((0.120, -0.112, 0.930)),
            Vector((0.212, 0.038, 0.900)),
            Vector((0.236, 0.170, 0.780)),
        ],
        head_c, shell_r, n_cords=7, cord_rad=0.0116, spacing=0.0178, shell_offset=0.006,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        [
            Vector((-0.148, 0.155, 0.902)),
            Vector((-0.015, 0.035, 0.968)),
            Vector((0.125, -0.082, 0.932)),
            Vector((0.222, -0.092, 0.818)),
            Vector((0.234, -0.098, 0.688)),
            Vector((0.215, -0.088, 0.565)),
            Vector((0.142, -0.088, 0.478)),
            Vector((0.045, -0.060, 0.456)),
        ],
        head_c, shell_r, n_cords=7, cord_rad=0.0116, spacing=0.0178, shell_offset=0.008,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    # Bridge ribbon closing the viewer-right upper-temple triangle 100% solidly!
    b.add_ribbon(
        [
            Vector((-0.145, -0.155, 0.765)),
            Vector((0.010, -0.205, 0.782)),
            Vector((0.155, -0.165, 0.772)),
            Vector((0.245, -0.055, 0.735)),
            Vector((0.248, 0.095, 0.685)),
        ],
        head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0175, shell_offset=0.005,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        [
            Vector((-0.258, 0.015, 0.768)),
            Vector((-0.182, -0.132, 0.822)),
            Vector((-0.030, -0.200, 0.840)),
            Vector((0.125, -0.182, 0.836)),
            Vector((0.236, -0.092, 0.808)),
            Vector((0.260, 0.062, 0.745)),
        ],
        head_c, shell_r, n_cords=7, cord_rad=0.0115, spacing=0.0176, shell_offset=0.011,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(-145, 34), (-95, 62), (-25, 84), (45, 76), (110, 48), (155, 16)], 1.02),
        head_c, shell_r, n_cords=7, cord_rad=0.0115, spacing=0.0178, shell_offset=0.009,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(-160, 12), (-115, 45), (-55, 76), (10, 86), (78, 66), (130, 32)], 1.01),
        head_c, shell_r, n_cords=6, cord_rad=0.0115, spacing=0.0178, shell_offset=0.004,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    # 2i-back: Full Back-Crown & Lower-Occiput Woven Closure Ribbons (100% eliminates back bald dome & lower gap!)
    b.add_ribbon(
        arc_on_head([(110, 26), (148, 52), (180, 64), (212, 52), (250, 26)], 1.00),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0180, shell_offset=0.004,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(128, 72), (162, 66), (198, 54), (232, 34), (260, 8)], 1.01),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0180, shell_offset=0.007,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(-128, 72), (-162, 66), (-198, 54), (-232, 34), (-260, 8)], 1.01),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0180, shell_offset=0.009,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(105, -56), (145, -56), (180, -54), (215, -56), (255, -56)], 0.96),
        head_c, shell_r, n_cords=6, cord_rad=0.0116, spacing=0.0176, shell_offset=-0.006,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(115, -36), (155, -48), (195, -58), (235, -48), (265, -24)], 0.98),
        head_c, shell_r, n_cords=6, cord_rad=0.0116, spacing=0.0178, shell_offset=0.000,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    # 2j-back-crown: 2 crisp crossing ribbons sealing the exact upper-back crown center (az=180, el=+36..+60) 100%!
    b.add_ribbon(
        arc_on_head([(120, 26), (152, 42), (180, 48), (208, 42), (240, 26)], 1.00),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0178, shell_offset=0.005,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(130, 58), (160, 48), (180, 38), (200, 48), (230, 58)], 1.00),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0178, shell_offset=0.008,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(132, 22), (158, 32), (180, 35), (202, 32), (228, 22)], 1.00),
        head_c, shell_r, n_cords=6, cord_rad=0.0118, spacing=0.0176, shell_offset=0.003,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    # 2k-seal: Close upper-front crown, side-left/right temple triangles (Cam_Left45/Right45), & upper-back slit 100%!
    b.add_ribbon(
        arc_on_head([(-88, 42), (-42, 60), (0, 66), (42, 60), (88, 42)], 1.00),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0178, shell_offset=0.002,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    b.add_ribbon(
        arc_on_head([(-105, 58), (-55, 76), (0, 82), (55, 76), (105, 58)], 1.00),
        head_c, shell_r, n_cords=6, cord_rad=0.0116, spacing=0.0176, shell_offset=0.005,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )
    for s_az in (-1.0, 1.0):
        b.add_ribbon(
            arc_on_head([(s_az * 72, -26), (s_az * 92, -6), (s_az * 102, 16), (s_az * 96, 38), (s_az * 78, 56)], 0.99),
            head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0178, shell_offset=0.001,
            mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
        )
    b.add_ribbon(
        arc_on_head([(136, 36), (160, 44), (180, 44), (200, 44), (224, 36)], 1.01),
        head_c, shell_r, n_cords=7, cord_rad=0.0118, spacing=0.0176, shell_offset=0.007,
        mat_idx=0, tag="yarn_head", weights={"Head": 1.0},
    )

    # --- 2. Single Curled Cobalt Stray Yarn Tip (character left-top head = +X, viewer top-right!) ---
    yarn_curve = sample_catmull_rom(GIRL_YARN_TIP_POINTS, 8)
    yarn_rads = [0.0135 * (1.0 - 0.18 * (i / max(1, len(yarn_curve) - 1))) for i in range(len(yarn_curve))]
    yt_verts = b.add_tube(
        yarn_curve,
        yarn_rads,
        mat_idx=0,
        ring_seg=12,
        twist_amp=0.16,
        twist_freq=4.5,
        twist_lobes=3,
        closed_loop=False,
        cap_ends=True,
        uv_u_scale=20.0,
        tag="yarn_tip",
    )
    p_start, p_end = GIRL_YARN_TIP_POINTS[0], GIRL_YARN_TIP_POINTS[-1]
    axis_y = (p_end - p_start).normalized()
    span = max(1e-5, (p_end - p_start).length)
    for v in yt_verts:
        t = max(0.0, min(1.0, (v.co - p_start).dot(axis_y) / span))
        if t < 0.35:
            w_head = 0.25 * (1.0 - t / 0.35)
            b.set_vert_weight(v, "Head", w_head)
            b.set_vert_weight(v, "YarnTip_01", 1.0 - w_head)
        elif t < 0.70:
            u = (t - 0.35) / 0.35
            b.set_vert_weight(v, "YarnTip_01", 1.0 - u)
            b.set_vert_weight(v, "YarnTip_02", u)
        else:
            u = (t - 0.70) / 0.30
            b.set_vert_weight(v, "YarnTip_02", 1.0 - u)
            b.set_vert_weight(v, "YarnTip_03", u)

    # =====================================================================
    # 3. Designer-Toy Matte Porcelain Face (UV-projected to girl_face_albedo_2k.png!)
    # =====================================================================
    face_c = Vector((0.0, -0.068, 0.580))

    def face_sculpt_deform(p: Vector) -> Vector:
        # Tuck back of porcelain head inward so it NEVER pokes behind lower-back yarn hood!
        if p.y > 0.015:
            p.y *= 0.62
            p.x *= 0.85
            p.z *= 0.88
        if p.z < 0.01 and p.y <= 0.015:
            cheek = math.exp(-((p.z + 0.036) / 0.056) ** 2)
            p.x *= 1.0 + 0.115 * cheek
            p.y *= 1.0 + 0.040 * cheek
            chin = max(0.0, (-p.z - 0.064) / 0.065)
            p.x *= 1.0 - 0.15 * chin
        if p.y < -0.07:
            wp = face_c + p
            for sx in (-1.0, 1.0):
                dx = (wp.x - sx * 0.073) / 0.049
                dz = (wp.z - 0.564) / 0.028
                d2 = dx * dx + dz * dz
                if d2 < 1.8:
                    p.y += 0.017 * math.exp(-1.1 * d2)
            # Crisp cute sculpted 3D porcelain button nose (matching G_3D_Face_Delit_Texture.png!)
            dn2 = (wp.x / 0.0115) ** 2 + ((wp.z - 0.542) / 0.0092) ** 2
            if dn2 < 3.4:
                p.y -= 0.0215 * math.exp(-1.45 * dn2)
            dlx = wp.x / 0.016
            z_lip = 0.511 - 0.0045 * min(1.2, abs(dlx))
            dl2 = dlx * dlx + ((wp.z - z_lip) / 0.0055) ** 2
            if dl2 < 3.0:
                p.y -= 0.0055 * math.exp(-1.2 * dl2)
        return p

    b.add_ellipsoid(
        center=face_c,
        radii=(0.168, 0.140, 0.125),
        mat_idx=2,
        u_seg=72,
        v_seg=52,
        tag="face",
        weights={"Head": 1.0},
        color=skin_rgba,
        deform_fn=face_sculpt_deform,
        uv_fn=_face_planar_uv,
    )

    # =====================================================================
    # 4. Large Expressive Glossy Almond Eyes (matching G_3D_Face_Delit_Texture.png!)
    # =====================================================================
    for side_label, sx in (("L", 1.0), ("R", -1.0)):
        eye_pivot = Vector((sx * 0.073, -0.160, 0.563))
        eye_bone = f"Eye_{side_label}"
        yaw = sx * math.radians(15.0)
        eye_rot = Euler((0.0, 0.0, yaw), "XYZ").to_matrix()

        sc_verts = b.add_ellipsoid(
            center=eye_pivot,
            radii=(0.0485, 0.0365, 0.0278),
            mat_idx=4,
            u_seg=34,
            v_seg=22,
            rot_euler=(0.0, 0.0, yaw),
            tag=f"sclera_{side_label}",
            weights={"Head": 1.0},
            color=sclera_pure,
        )
        for v in sc_verts:
            t_top = smoothstep(0.564, 0.588, v.co.z)
            b.set_vert_color(v, lerp_rgba(sclera_pure, sclera_top_shade, 0.62 * t_top))

        # Calm soulful blue iris strictly tucked BELOW upper black eyeliner arch & ABOVE lower lash rim!
        iris_dir = (eye_rot @ Vector((0.0, -1.0, 0.0))).normalized()
        b.add_ellipsoid(
            center=eye_pivot + iris_dir * 0.0338 + Vector((0.0, 0.0, -0.0004)),
            radii=(0.0268, 0.0068, 0.0215),
            mat_idx=5,
            u_seg=34,
            v_seg=18,
            rot_euler=(0.0, 0.0, yaw),
            tag=f"iris_{side_label}",
            weights={eye_bone: 1.0},
            uv_fn=_iris_uv,
        )

        # Seamless upper eyelid covering top curve of sclera cleanly behind bold black eyeliner arch!
        def lid_curve_deform(p: Vector) -> Vector:
            if p.z < -0.004:
                p.z = -0.004 + (p.z + 0.004) * 0.25
            return p

        b.add_ellipsoid(
            center=eye_pivot + Vector((0.0, -0.0005, 0.0195)),
            radii=(0.050, 0.0385, 0.0135),
            mat_idx=2,
            u_seg=30,
            v_seg=18,
            rot_euler=(math.radians(6.0), 0.0, yaw),
            tag=f"eyelid_upper_{side_label}",
            weights={"Head": 1.0},
            color=skin_rgba,
            deform_fn=lid_curve_deform,
            uv_fn=_face_planar_uv,
        )

        # Sleek bold winged black upper eyeliner arch (opened +3.5mm higher for calm soulful gaze!)
        liner_local = [
            Vector((-sx * 0.045, -0.022, -0.0035)),
            Vector((-sx * 0.027, -0.0345, 0.0095)),
            Vector((-sx * 0.005, -0.0398, 0.0140)),
            Vector((sx * 0.020, -0.0365, 0.0132)),
            Vector((sx * 0.040, -0.0275, 0.0108)),
            Vector((sx * 0.052, -0.0185, 0.0125)),
            Vector((sx * 0.061, -0.0115, 0.0185)),
        ]
        liner_world = [eye_pivot + (eye_rot @ p) for p in liner_local]
        liner_curve = sample_catmull_rom(liner_world, 4)
        n_lc = len(liner_curve)
        liner_w = []
        for i in range(n_lc):
            t = i / max(1, n_lc - 1)
            w = 0.0105 * (math.sin(math.pi * min(1.0, t * 0.96 + 0.02)) ** 0.62)
            if t > 0.78:
                w *= max(0.14, 1.0 - (t - 0.78) / 0.24)
            liner_w.append(max(0.0014, w))
        b.add_flat_strip(
            liner_curve,
            liner_w,
            thickness=0.0044,
            up_dirs=[Vector((0.0, 0.0, 1.0))] * n_lc,
            mat_idx=6,
            tag=f"eyeliner_{side_label}",
            weights={"Head": 1.0},
        )

        for fl_t, fl_len, fl_ang in ((0.62, 0.0115, 30.0), (0.74, 0.0125, 25.0), (0.85, 0.0105, 20.0)):
            idx_fl = min(n_lc - 1, int(fl_t * (n_lc - 1)))
            p0 = liner_curve[idx_fl]
            d_out = (eye_rot @ Vector((sx * math.cos(math.radians(fl_ang)), -0.35, math.sin(math.radians(fl_ang))))).normalized()
            b.add_tube(
                [p0, p0 + d_out * (fl_len * 0.55), p0 + d_out * fl_len + Vector((0, 0, 0.0022))],
                [0.0015, 0.0010, 0.0003],
                mat_idx=6,
                ring_seg=6,
                tag=f"eyeliner_{side_label}",
                weights={"Head": 1.0},
            )

        low_local = [
            Vector((-sx * 0.041, -0.024, -0.007)),
            Vector((-sx * 0.015, -0.0365, -0.0172)),
            Vector((sx * 0.014, -0.0360, -0.0168)),
            Vector((sx * 0.040, -0.024, -0.0065)),
        ]
        low_curve = sample_catmull_rom([eye_pivot + (eye_rot @ p) for p in low_local], 4)
        b.add_tube(
            low_curve,
            [0.0016] * len(low_curve),
            mat_idx=6,
            ring_seg=6,
            tag=f"lower_lid_{side_label}",
            weights={"Head": 1.0},
        )

    # =====================================================================
    # 5. Subtle Inverted-V Neutral Lips + Recessed Inner Mouth (for V0-V4)
    # =====================================================================
    mouth_c = Vector((0.0, -0.200, 0.512))
    ul_curve = sample_catmull_rom([
        mouth_c + Vector((-0.013, 0.0045, -0.0032)),
        mouth_c + Vector((-0.0055, -0.0015, 0.0012)),
        mouth_c + Vector((0.000, -0.0028, 0.0022)),
        mouth_c + Vector((0.0055, -0.0015, 0.0012)),
        mouth_c + Vector((0.013, 0.0045, -0.0032)),
    ], 4)
    b.add_tube(ul_curve, [0.0018] * len(ul_curve), mat_idx=7, ring_seg=8, tag="lip_upper", weights={"Head": 1.0})

    ll_curve = sample_catmull_rom([
        mouth_c + Vector((-0.012, 0.0045, -0.0036)),
        mouth_c + Vector((0.000, -0.0020, -0.0010)),
        mouth_c + Vector((0.012, 0.0045, -0.0036)),
    ], 4)
    b.add_tube(ll_curve, [0.0016] * len(ll_curve), mat_idx=7, ring_seg=8, tag="lip_lower", weights={"Head": 1.0})

    b.add_ellipsoid(
        center=mouth_c + Vector((0.0, 0.0055, -0.001)),
        radii=(0.0082, 0.0028, 0.0016),
        mat_idx=8,
        u_seg=12,
        v_seg=8,
        tag="mouth_inner",
        weights={"Head": 1.0},
    )

    # =====================================================================
    # 6. Smooth Neck & Plump Tulip Criss-Cross Yarn Ribbon Mini-Dress
    # =====================================================================
    b.add_lofted_cylinder(
        centers=[Vector((0.0, -0.010, 0.428)), Vector((0.0, -0.012, 0.456)), Vector((0.0, -0.014, 0.484))],
        radii_xy=[(0.029, 0.027), (0.023, 0.022), (0.026, 0.025)],
        mat_idx=3,
        ring_seg=22,
        tag="neck",
        weights={"Neck": 1.0},
        color=skin_rgba,
    )

    # Dark cobalt inner dress core (plump tulip/egg silhouette with visible slender neck above!)
    dress_c = Vector((0.0, -0.006, 0.305))
    dress_r = (0.104, 0.092, 0.118)
    dress_z = [0.194, 0.214, 0.246, 0.288, 0.334, 0.376, 0.412, 0.432]
    dress_prof = [
        (0.056, 0.050),
        (0.092, 0.082),
        (0.108, 0.096),
        (0.104, 0.092),
        (0.088, 0.078),
        (0.068, 0.060),
        (0.048, 0.044),
        (0.035, 0.033),
    ]
    d_verts = b.add_lofted_cylinder(
        centers=[Vector((0.0, -0.006, z)) for z in dress_z],
        radii_xy=dress_prof,
        mat_idx=1,
        ring_seg=32,
        tag="dress",
    )

    def _assign_torso_weights(verts: Sequence[bmesh.types.BMVert]) -> None:
        for v in verts:
            z = v.co.z
            if z < 0.275:
                u = max(0.0, min(1.0, (z - 0.195) / 0.080))
                b.set_vert_weight(v, "Pelvis", 1.0 - 0.5 * u)
                b.set_vert_weight(v, "Spine", 0.5 * u)
            elif z < 0.365:
                u = (z - 0.275) / 0.090
                b.set_vert_weight(v, "Spine", 1.0 - u)
                b.set_vert_weight(v, "Chest", u)
            else:
                b.set_vert_weight(v, "Chest", 1.0)

    _assign_torso_weights(d_verts)

    def _dress_prof_r(z_val: float) -> Tuple[float, float]:
        for idx_z in range(len(dress_z) - 1):
            z0, z1 = dress_z[idx_z], dress_z[idx_z + 1]
            if z0 <= z_val <= z1:
                u = (z_val - z0) / max(1e-6, z1 - z0)
                return (
                    dress_prof[idx_z][0] + (dress_prof[idx_z + 1][0] - dress_prof[idx_z][0]) * u,
                    dress_prof[idx_z][1] + (dress_prof[idx_z + 1][1] - dress_prof[idx_z][1]) * u,
                )
        return dress_prof[0] if z_val < dress_z[0] else dress_prof[-1]

    # Build 6 lush criss-crossing 6-cord 3-ply twisted ribbons tightly wrapping the tulip mini-dress (ZERO gaps!)
    for k in range(6):
        sign = 1.0 if k % 2 == 0 else -1.0
        phase = (k // 2) * (math.pi / 3.0) + (0.28 if sign < 0 else 0.0)
        for c_idx in range(6):
            z_off = (c_idx - 2.5) * 0.0135
            pts_c = []
            for s in range(44):
                ang = (2.0 * math.pi * s) / 44
                z = max(0.198, min(0.430, 0.308 + 0.102 * math.sin(ang + phase) * sign + z_off))
                rxb, ryb = _dress_prof_r(z)
                layer_bump = 0.003 + (k * 0.0014)
                pts_c.append(Vector(((rxb + layer_bump) * math.cos(ang), -0.006 + (ryb + layer_bump) * math.sin(ang), z)))
            bv = b.add_tube(
                pts_c,
                [0.0098] * len(pts_c),
                mat_idx=0,
                ring_seg=10,
                twist_amp=0.16,
                twist_freq=10.0,
                twist_lobes=3,
                closed_loop=True,
                cap_ends=False,
                uv_u_scale=20.0,
                tag="dress_bands",
            )
            _assign_torso_weights(bv)

    # Extra crisp V-crossing collar & mid-belly cords on dress (100% solid tight cobalt!)
    for sx in (-1.0, 1.0):
        for c_idx in range(5):
            sh = (c_idx - 2.0) * 0.0135
            v_pts = sample_catmull_rom([
                Vector((sx * 0.036, 0.034, 0.436 + sh * 0.3)),
                Vector((sx * 0.046, -0.025, 0.428 + sh * 0.4)),
                Vector((0.000, -0.088, 0.350 + sh)),
                Vector((-sx * 0.074, -0.078, 0.278 + sh)),
                Vector((-sx * 0.098, -0.012, 0.236 + sh * 0.5)),
            ], 6)
            bv = b.add_tube(
                v_pts,
                [0.0102] * len(v_pts),
                mat_idx=0,
                ring_seg=10,
                twist_amp=0.16,
                twist_freq=8.0,
                twist_lobes=3,
                uv_u_scale=20.0,
                tag="dress_bands",
            )
            _assign_torso_weights(bv)

    # =====================================================================
    # 7. Slender Smooth Porcelain Arms, Cute Doll Hands, Legs & Knit Boots
    # =====================================================================
    for side_label, sx in (("L", 1.0), ("R", -1.0)):
        arm_pts = sample_catmull_rom([
            Vector((sx * 0.048, -0.006, 0.410)),
            Vector((sx * 0.086, -0.008, 0.362)),
            Vector((sx * 0.120, -0.011, 0.312)),
            Vector((sx * 0.146, -0.015, 0.268)),
            Vector((sx * 0.162, -0.018, 0.240)),
        ], 4)
        n_a = len(arm_pts)
        arm_rads = [0.0170 - 0.0062 * (i / max(1, n_a - 1)) for i in range(n_a)]
        av = b.add_tube(arm_pts, arm_rads, mat_idx=3, ring_seg=20, tag=f"arm_{side_label}", color=skin_rgba)
        for v in av:
            if v.co.z > 0.390:
                b.set_vert_weight(v, f"Clavicle_{side_label}", 0.5)
                b.set_vert_weight(v, f"UpperArm_{side_label}", 0.5)
            elif v.co.z > 0.324:
                b.set_vert_weight(v, f"UpperArm_{side_label}", 1.0)
            elif v.co.z > 0.246:
                b.set_vert_weight(v, f"Forearm_{side_label}", 1.0)
            else:
                b.set_vert_weight(v, f"Forearm_{side_label}", 0.45)
                b.set_vert_weight(v, f"Hand_{side_label}", 0.55)

        # Cute sculpted doll palm + thumb matching girl_body_macro.png!
        hand_c = Vector((sx * 0.167, -0.019, 0.232))
        b.add_ellipsoid(
            center=hand_c,
            radii=(0.0135, 0.0092, 0.0205),
            mat_idx=3,
            u_seg=18,
            v_seg=14,
            rot_euler=(0.0, sx * math.radians(-28.0), 0.0),
            tag=f"hand_{side_label}",
            weights={f"Hand_{side_label}": 1.0},
            color=skin_rgba,
        )
        b.add_ellipsoid(
            center=hand_c + Vector((-sx * 0.011, -0.003, -0.003)),
            radii=(0.0058, 0.0052, 0.0125),
            mat_idx=3,
            u_seg=12,
            v_seg=10,
            rot_euler=(0.0, sx * math.radians(22.0), 0.0),
            tag=f"hand_{side_label}",
            weights={f"Hand_{side_label}": 1.0},
            color=skin_rgba,
        )

    for side_label, sx in (("L", 1.0), ("R", -1.0)):
        lx = sx * 0.036
        lv = b.add_lofted_cylinder(
            centers=[
                Vector((lx, -0.005, 0.095)),
                Vector((lx, -0.005, 0.145)),
                Vector((lx, -0.005, 0.208)),
            ],
            radii_xy=[(0.0185, 0.0185), (0.0205, 0.0205), (0.0235, 0.0235)],
            mat_idx=3,
            ring_seg=22,
            tag=f"leg_{side_label}",
            color=skin_rgba,
        )
        for v in lv:
            b.set_vert_weight(v, f"Thigh_{side_label}" if v.co.z > 0.145 else f"Shin_{side_label}", 1.0)

        # Chunky vertical cable-knit cobalt ankle boot + plush rolled cuff lip
        b.add_lofted_cylinder(
            centers=[
                Vector((lx, -0.008, 0.014)),
                Vector((lx, -0.006, 0.056)),
                Vector((lx, -0.005, 0.094)),
                Vector((lx, -0.005, 0.112)),
                Vector((lx, -0.005, 0.119)),
            ],
            radii_xy=[(0.027, 0.030), (0.0245, 0.0255), (0.0255, 0.0260), (0.0295, 0.0295), (0.0265, 0.0265)],
            mat_idx=9,
            ring_seg=32,
            rib_amp=0.095,
            rib_count=14,
            tag=f"boot_{side_label}",
            weights={f"Foot_{side_label}": 1.0},
        )

        def boot_sole_flat(p: Vector) -> Vector:
            if p.z < -0.018:
                p.z = -0.018
            return p

        b.add_ellipsoid(
            center=Vector((lx, -0.022, 0.018)),
            radii=(0.027, 0.034, 0.018),
            mat_idx=9,
            u_seg=22,
            v_seg=14,
            tag=f"boot_{side_label}",
            weights={f"Foot_{side_label}": 1.0},
            deform_fn=boot_sole_flat,
        )

    obj, tags = b.build_object(default_color=skin_rgba)
    calibrate_mesh_bounds(obj, target_height=GIRL_TARGET_HEIGHT)
    add_blue_girl_shape_keys(obj, tags)
    return obj, tags


def add_blue_girl_yarn_fuzz(girl_mesh_obj: bpy.types.Object, girl_arm: bpy.types.Object, fuzz_mat: bpy.types.Material) -> bpy.types.Object:
    """Add delicate short cobalt wool micro-fuzz halo on a separate CURVES child object (renders in Cycles & EEVEE!)."""
    mesh = girl_mesh_obj.data
    yarn_mat_idx = next((i for i, m in enumerate(mesh.materials) if m and m.name == "Mat_BlueYarn"), 0)
    yarn_verts = set()
    for poly in mesh.polygons:
        if poly.material_index == yarn_mat_idx:
            yarn_verts.update(poly.vertices)

    n_v = len(mesh.vertices)
    for aname in ("fuzz_dens", "rest_pos"):
        old = mesh.attributes.get(aname)
        if old:
            mesh.attributes.remove(old)
    dens_attr = mesh.attributes.new(name="fuzz_dens", type="FLOAT", domain="POINT")
    rest_attr = mesh.attributes.new(name="rest_pos", type="FLOAT_VECTOR", domain="POINT")
    dens_attr.data.foreach_set("value", [1.0 if i in yarn_verts else 0.0 for i in range(n_v)])
    rest_attr.data.foreach_set("vector", [c for v in mesh.vertices for c in (v.co.x, v.co.y, v.co.z)])

    ng_name = "BlueGirl_YarnFuzzGN"
    old_ng = bpy.data.node_groups.get(ng_name)
    if old_ng:
        bpy.data.node_groups.remove(old_ng)
    ng = bpy.data.node_groups.new(ng_name, "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    gout = ng.nodes.new("NodeGroupOutput")
    oinfo = ng.nodes.new("GeometryNodeObjectInfo")
    oinfo.transform_space = "RELATIVE"
    oinfo.inputs["Object"].default_value = girl_mesh_obj

    dist = ng.nodes.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "RANDOM"
    dist.inputs["Seed"].default_value = 17

    attr_d = ng.nodes.new("GeometryNodeInputNamedAttribute")
    attr_d.data_type = "FLOAT"
    attr_d.inputs["Name"].default_value = "fuzz_dens"

    mul_dens = ng.nodes.new("ShaderNodeMath")
    mul_dens.operation = "MULTIPLY"
    mul_dens.inputs[1].default_value = 2600.0

    line = ng.nodes.new("GeometryNodeCurvePrimitiveLine")
    line.inputs["Start"].default_value = (0.0, 0.0, 0.0)
    line.inputs["End"].default_value = (0.0, 0.0, 0.0050)

    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    realize = ng.nodes.new("GeometryNodeRealizeInstances")
    resamp = ng.nodes.new("GeometryNodeResampleCurve")
    resamp.inputs["Count"].default_value = 3

    attr_rp = ng.nodes.new("GeometryNodeInputNamedAttribute")
    attr_rp.data_type = "FLOAT_VECTOR"
    attr_rp.inputs["Name"].default_value = "rest_pos"

    noise = ng.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 65.0
    noise.inputs["Detail"].default_value = 3.0

    sub_half = ng.nodes.new("ShaderNodeVectorMath")
    sub_half.operation = "SUBTRACT"
    sub_half.inputs[1].default_value = (0.5, 0.5, 0.5)

    sp = ng.nodes.new("GeometryNodeSplineParameter")
    mul_off = ng.nodes.new("ShaderNodeMath")
    mul_off.operation = "MULTIPLY"
    mul_off.inputs[1].default_value = 0.0045

    scale_v = ng.nodes.new("ShaderNodeVectorMath")
    scale_v.operation = "SCALE"

    set_pos = ng.nodes.new("GeometryNodeSetPosition")
    set_rad = ng.nodes.new("GeometryNodeSetCurveRadius")
    set_rad.inputs["Radius"].default_value = 0.00024

    set_mat = ng.nodes.new("GeometryNodeSetMaterial")
    set_mat.inputs["Material"].default_value = fuzz_mat

    L = ng.links
    L.new(oinfo.outputs["Geometry"], dist.inputs["Mesh"])
    L.new(attr_d.outputs["Attribute"], mul_dens.inputs[0])
    L.new(mul_dens.outputs["Value"], dist.inputs["Density"])
    L.new(dist.outputs["Points"], inst.inputs["Points"])
    L.new(line.outputs["Curve"], inst.inputs["Instance"])
    L.new(dist.outputs["Rotation"], inst.inputs["Rotation"])
    L.new(inst.outputs["Instances"], realize.inputs["Geometry"])
    L.new(realize.outputs["Geometry"], resamp.inputs["Curve"])
    L.new(resamp.outputs["Curve"], set_pos.inputs["Geometry"])
    L.new(attr_rp.outputs["Attribute"], noise.inputs["Vector"])
    L.new(noise.outputs["Color"], sub_half.inputs[0])
    L.new(sp.outputs["Factor"], mul_off.inputs[0])
    L.new(sub_half.outputs["Vector"], scale_v.inputs[0])
    L.new(mul_off.outputs["Value"], scale_v.inputs["Scale"])
    L.new(scale_v.outputs["Vector"], set_pos.inputs["Offset"])
    L.new(set_pos.outputs["Geometry"], set_rad.inputs["Curve"])
    L.new(set_rad.outputs["Curve"], set_mat.inputs["Geometry"])
    L.new(set_mat.outputs["Geometry"], gout.inputs["Geometry"])

    hc = bpy.data.hair_curves.new("BlueGirl_FuzzCurves")
    fobj = bpy.data.objects.new("BlueGirl_Fuzz", hc)
    bpy.context.collection.objects.link(fobj)
    fobj.parent = girl_arm
    mod = fobj.modifiers.new(name="BlueYarn_FuzzGN", type="NODES")
    mod.node_group = ng
    return fobj


def add_blue_girl_shape_keys(obj: bpy.types.Object, tags: Optional[Dict[str, List[int]]] = None) -> None:
    """Create all 8 required BlueGirl Shape Keys with clean pinned-top eyelid closure."""
    mesh = obj.data
    if mesh.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    tags = tags or {}

    def get_sk(name: str) -> bpy.types.ShapeKey:
        existing = mesh.shape_keys.key_blocks.get(name)
        return existing if existing is not None else obj.shape_key_add(name=name, from_mix=False)

    for side_label, sx in (("L", 1.0), ("R", -1.0)):
        sk = get_sk(f"Blink_{side_label}")
        hood_ids = set(tags.get(f"eyelid_upper_{side_label}", []))
        liner_ids = set(tags.get(f"eyeliner_{side_label}", []))
        sclera_ids = set(tags.get(f"sclera_{side_label}", []))
        iris_ids = set(tags.get(f"iris_{side_label}", []))
        if hood_ids:
            z_top = max(mesh.vertices[i].co.z for i in hood_ids)
            z_bot = min(mesh.vertices[i].co.z for i in hood_ids)
            z_span = max(1e-5, z_top - z_bot)
            for i in hood_ids:
                co = mesh.vertices[i].co
                t = max(0.0, min(1.0, (z_top - co.z) / z_span))
                drop = 0.038 * (t ** 0.68)
                fwd = 0.012 * (0.25 + 0.75 * math.sin(math.pi * min(1.0, t * 0.85)))
                sk.data[i].co = Vector((co.x, co.y - fwd, co.z - drop))
        for i in liner_ids:
            co = mesh.vertices[i].co
            sk.data[i].co = Vector((co.x, co.y - 0.005, co.z - 0.025))
        # Tuck sclera & iris cleanly behind closed porcelain eyelid at Blink=1.0 (zero eyeball poke-through!)
        if sclera_ids:
            eye_z_mid = 0.5 * (max(mesh.vertices[i].co.z for i in sclera_ids) + min(mesh.vertices[i].co.z for i in sclera_ids))
            for i in sclera_ids:
                co = mesh.vertices[i].co
                sk.data[i].co = Vector((co.x, co.y + 0.022, eye_z_mid + (co.z - eye_z_mid) * 0.45))
            for i in iris_ids:
                co = mesh.vertices[i].co
                sk.data[i].co = Vector((co.x, co.y + 0.024, eye_z_mid + (co.z - eye_z_mid) * 0.45))

    sk_sq = get_sk("Squint")
    for side_label in ("L", "R"):
        for i in tags.get(f"lower_lid_{side_label}", []):
            co = mesh.vertices[i].co
            sk_sq.data[i].co = Vector((co.x, co.y - 0.001, co.z + 0.0055))
        for i in tags.get(f"eyeliner_{side_label}", []):
            co = mesh.vertices[i].co
            sk_sq.data[i].co = Vector((co.x, co.y, co.z - 0.0025))

    up_lips = set(tags.get("lip_upper", []))
    lo_lips = set(tags.get("lip_lower", []))
    inner_m = set(tags.get("mouth_inner", []))

    sk_cl = get_sk("Viseme_Closed")
    for i in up_lips:
        co = mesh.vertices[i].co
        sk_cl.data[i].co = Vector((co.x * 1.04, co.y + 0.0008, co.z - 0.0012))
    for i in lo_lips:
        co = mesh.vertices[i].co
        sk_cl.data[i].co = Vector((co.x * 1.04, co.y + 0.0008, co.z + 0.0012))

    sk_so = get_sk("Viseme_SmallOpen")
    for i in up_lips:
        co = mesh.vertices[i].co
        sk_so.data[i].co = Vector((co.x * 0.94, co.y - 0.001, co.z + 0.0022))
    for i in lo_lips:
        co = mesh.vertices[i].co
        sk_so.data[i].co = Vector((co.x * 0.94, co.y - 0.001, co.z - 0.0038))
    for i in inner_m:
        co = mesh.vertices[i].co
        sk_so.data[i].co = Vector((co.x * 0.85, co.y - 0.0055, co.z - 0.0008))

    sk_fl = get_sk("Viseme_Flat")
    for i in up_lips:
        co = mesh.vertices[i].co
        sk_fl.data[i].co = Vector((co.x * 1.24, co.y - 0.0005, co.z + 0.0014))
    for i in lo_lips:
        co = mesh.vertices[i].co
        sk_fl.data[i].co = Vector((co.x * 1.24, co.y - 0.0005, co.z - 0.0024))
    for i in inner_m:
        co = mesh.vertices[i].co
        sk_fl.data[i].co = Vector((co.x * 1.15, co.y - 0.0050, co.z - 0.0005))

    sk_rd = get_sk("Viseme_Round")
    for i in up_lips:
        co = mesh.vertices[i].co
        sk_rd.data[i].co = Vector((co.x * 0.62, co.y - 0.0035, co.z + 0.0030))
    for i in lo_lips:
        co = mesh.vertices[i].co
        sk_rd.data[i].co = Vector((co.x * 0.62, co.y - 0.0035, co.z - 0.0045))
    for i in inner_m:
        co = mesh.vertices[i].co
        sk_rd.data[i].co = Vector((co.x * 0.65, co.y - 0.0060, co.z - 0.0008))

    sk_ah = get_sk("Viseme_Ah")
    for i in up_lips:
        co = mesh.vertices[i].co
        sk_ah.data[i].co = Vector((co.x * 1.02, co.y - 0.0015, co.z + 0.0035))
    for i in lo_lips:
        co = mesh.vertices[i].co
        sk_ah.data[i].co = Vector((co.x * 1.02, co.y - 0.0015, co.z - 0.0075))
    for i in inner_m:
        co = mesh.vertices[i].co
        dz = 0.0025 if co.z >= 0.512 else -0.0055
        sk_ah.data[i].co = Vector((co.x * 1.05, co.y - 0.0065, co.z + dz))


def build_blue_girl_armature() -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("Armature_BlueGirl")
    arm_data.display_type = "OCTAHEDRAL"
    arm_obj = bpy.data.objects.new("Armature_BlueGirl", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, connected=False):
        bn = eb.new(name)
        bn.head = Vector(head)
        bn.tail = Vector(tail)
        if parent:
            bn.parent = eb[parent]
            bn.use_connect = connected
        return bn

    add_bone("Root", (0.0, 0.0, 0.0), (0.0, 0.0, 0.10))
    add_bone("Pelvis", (0.0, -0.006, 0.210), (0.0, -0.006, 0.275), "Root")
    add_bone("Spine", (0.0, -0.006, 0.275), (0.0, -0.006, 0.355), "Pelvis", True)
    add_bone("Chest", (0.0, -0.006, 0.355), (0.0, -0.010, 0.436), "Spine", True)
    add_bone("Neck", (0.0, -0.010, 0.436), (0.0, -0.014, 0.480), "Chest", True)
    add_bone("Head", (0.0, -0.014, 0.480), (0.0, 0.000, 0.960), "Neck", True)

    for side, sx in (("L", 1.0), ("R", -1.0)):
        add_bone(f"Clavicle_{side}", (sx * 0.015, -0.006, 0.416), (sx * 0.056, -0.006, 0.410), "Chest")
        add_bone(f"UpperArm_{side}", (sx * 0.056, -0.006, 0.410), (sx * 0.120, -0.011, 0.312), f"Clavicle_{side}", True)
        add_bone(f"Forearm_{side}", (sx * 0.120, -0.011, 0.312), (sx * 0.162, -0.018, 0.240), f"UpperArm_{side}", True)
        add_bone(f"Hand_{side}", (sx * 0.162, -0.018, 0.240), (sx * 0.178, -0.022, 0.214), f"Forearm_{side}", True)
        add_bone(f"GripTarget_{side}", (sx * 0.178, -0.022, 0.214), (sx * 0.188, -0.032, 0.204), f"Hand_{side}", False)

    for side, sx in (("L", 1.0), ("R", -1.0)):
        add_bone(f"Thigh_{side}", (sx * 0.036, -0.005, 0.210), (sx * 0.036, -0.005, 0.145), "Pelvis")
        add_bone(f"Shin_{side}", (sx * 0.036, -0.005, 0.145), (sx * 0.036, -0.005, 0.060), f"Thigh_{side}", True)
        add_bone(f"Foot_{side}", (sx * 0.036, -0.005, 0.000), (sx * 0.036, -0.052, 0.000), f"Shin_{side}", False)

    add_bone("YarnTip_01", GIRL_YARN_TIP_POINTS[0], GIRL_YARN_TIP_POINTS[1], "Head", False)
    add_bone("YarnTip_02", GIRL_YARN_TIP_POINTS[1], GIRL_YARN_TIP_POINTS[2], "YarnTip_01", True)
    add_bone("YarnTip_03", GIRL_YARN_TIP_POINTS[2], GIRL_YARN_TIP_POINTS[3], "YarnTip_02", True)

    add_bone("Eye_L", (0.073, -0.160, 0.563), (0.073, -0.230, 0.563), "Head", False)
    add_bone("Eye_R", (-0.073, -0.160, 0.563), (-0.073, -0.230, 0.563), "Head", False)

    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    for side in ("L", "R"):
        pb = arm_obj.pose.bones[f"Foot_{side}"]
        c = pb.constraints.new("LIMIT_LOCATION")
        c.owner_space = "WORLD"
        c.use_min_z = True
        c.min_z = 0.0
        c.use_max_z = True
        c.max_z = 0.0
        c.use_transform_limit = True

    for side in ("L", "R"):
        pb = arm_obj.pose.bones[f"Eye_{side}"]
        c = pb.constraints.new("LIMIT_ROTATION")
        c.owner_space = "LOCAL"
        c.use_limit_x = True
        c.min_x = math.radians(-18.0)
        c.max_x = math.radians(18.0)
        c.use_limit_y = True
        c.min_y = math.radians(-5.0)
        c.max_y = math.radians(5.0)
        c.use_limit_z = True
        c.min_z = math.radians(-22.0)
        c.max_z = math.radians(22.0)
        c.use_transform_limit = True

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


# ---------------------------------------------------------------------------
# High-Craft PinkCat (C) Sculpt + 160k Geometry Nodes Silky Plush Groom + Rig
# ---------------------------------------------------------------------------

def _eval_cat_color(co: Vector) -> Tuple[float, float, float, float]:
    """
    Canonical PinkCat Color Distribution matching C_3D_Front_Delit_ColorMap.png & cat_full_macro.png:
      - Front eye-mask pad (around eyes & upper muzzle): rich vivid magenta-pink (#FA2A8D)
      - Symmetrical U-shaped pearlescent white crescent halo (#FFF0F7) strictly on FRONT lower face!
      - Back, top, flanks, lower belly, outer ears, & (?) tail: 100% solid vibrant hot-pink (#FC4DA2)
    """
    pink_base = hex_to_rgba(PALETTE["pink_fur"])
    pink_vivid = hex_to_rgba(PALETTE["pink_fur_vivid"])
    pink_hi = hex_to_rgba(PALETTE["pink_fur_hi"])
    muzzle_white = hex_to_rgba(PALETTE["muzzle"])

    if co.y >= -0.055 or co.z > 0.315:
        # Strictly solid hot-pink on sides-back, top, ears & tail! Zero white on back!
        hi_w = 0.14 * smoothstep(0.44, 0.58, co.z)
        return lerp_rgba(pink_base, pink_hi, hi_w)

    front_gate = smoothstep(-0.055, -0.115, co.y)

    # 1. Symmetrical U-shaped / elliptical crescent ring framing the lower face & cheeks!
    # Center of face oval at (0, z=0.252); ring radius rx=0.132, rz=0.104 -> peaks at bottom-center (0, 0.148)
    # and sweeps smoothly up both cheek sides to (±0.132, 0.252), fading out cleanly above eye level (z>0.275)
    ex = co.x / 0.132
    ez = (co.z - 0.252) / 0.102
    r_oval = math.sqrt(ex * ex + ez * ez)
    # Only lower & side crescent arc (not forehead above eyes!)
    lower_arc_gate = smoothstep(0.300, 0.250, co.z) * smoothstep(0.088, 0.128, co.z)
    ring_band = math.exp(-((r_oval - 1.00) / 0.22) ** 2) * lower_arc_gate * front_gate

    # 2. Vivid rich magenta-pink inner eye-mask / muzzle pad (r_oval < 0.78 around eyes & below eyes!)
    inner_pad = (1.0 - smoothstep(0.55, 0.88, r_oval)) * smoothstep(0.155, 0.215, co.z) * smoothstep(0.305, 0.268, co.z) * front_gate

    col = lerp_rgba(pink_base, pink_vivid, min(1.0, inner_pad * 0.82))
    col = lerp_rgba(col, muzzle_white, min(1.0, ring_band * 0.96))
    return col


def build_pink_cat_highcraft(mats: Dict[str, bpy.types.Material]) -> Tuple[bpy.types.Object, Dict[str, List[int]]]:
    mat_list = [
        mats["pink_fur"],       # 0
        mats["pink_ear_inner"], # 1
        mats["cat_sclera"],     # 2
        mats["cat_pupil"],      # 3
        mats["cat_mouth"],      # 4
        mats["pink_paw"],       # 5
        mats["catchlight"],     # 6
    ]
    b = TaggedMeshBuilder("PinkCat_Mesh", mat_list)
    pink_rgba = hex_to_rgba(PALETTE["pink_fur"])
    pink_paw_c = hex_to_rgba(PALETTE["pink_paw"])
    pink_paw_hi = hex_to_rgba("#FF7BC1")
    ear_in_deep = hex_to_rgba("#F24A9E")
    ear_in_hi = hex_to_rgba("#FFA8D8")

    # =====================================================================
    # 1. Plump Oblate Plush Core Body (Z=0.016..0.340; with 2.4cm fur -> 0.415m wide!)
    # =====================================================================
    body_c = Vector((0.0, 0.0, 0.178))

    def cat_core_deform(p: Vector) -> Vector:
        # Subtle plump low belly settling warmly near floor
        if p.z < 0.0:
            t_low = min(1.0, -p.z / 0.162)
            p.x *= 1.0 + 0.055 * t_low
            p.y *= 1.0 + 0.045 * t_low
            if p.z < -0.145:
                p.z = -0.145 + (p.z + 0.145) * 0.25
        # Slight plush cheek puff on lower front face (matching cat_full_macro.png)
        wp = body_c + p
        if wp.y < -0.10:
            cheek_w = math.exp(-((wp.x / 0.13) ** 2 + ((wp.z - 0.19) / 0.065) ** 2))
            p.y -= 0.008 * cheek_w
            # Gentle eye socket recess so crisp flat-topped white eyes nest naturally inside fur mask
            for sx in (-1.0, 1.0):
                de2 = ((wp.x - sx * 0.052) / 0.032) ** 2 + ((wp.z - 0.248) / 0.020) ** 2
                if de2 < 1.8:
                    p.y += 0.010 * math.exp(-1.1 * de2)
        return p

    body_verts = b.add_ellipsoid(
        center=body_c,
        radii=(0.184, 0.174, 0.160),
        mat_idx=0,
        u_seg=72,
        v_seg=52,
        tag="cat_body",
        color=pink_rgba,
        deform_fn=cat_core_deform,
    )

    for v in body_verts:
        co = v.co
        if co.z > 0.175 and co.y < 0.03:
            hw = max(0.0, min(1.0, (co.z - 0.175) / 0.11)) * max(0.0, min(1.0, (0.04 - co.y) / 0.14))
            b.set_vert_weight(v, "Head", hw * 0.85)
            b.set_vert_weight(v, "Body_Breath", 1.0 - hw * 0.85)
        else:
            b.set_vert_weight(v, "Body_Breath", 1.0)
        b.set_vert_color(v, _eval_cat_color(co))

    # =====================================================================
    # 2. Crisp Rounded-Triangular Cat Ears + Recessed Satin Inner Cup (squat cat ears matching cat_full_macro.png!)
    # =====================================================================
    for side_label, sx in (("L", 1.0), ("R", -1.0)):
        ear_c = Vector((sx * 0.098, -0.022, 0.340))

        def ear_outer_deform(p: Vector) -> Vector:
            t = max(0.0, min(1.0, (p.z + 0.048) / 0.106))
            p.x *= 1.0 - 0.55 * (t ** 1.35)
            p.y *= 1.0 - 0.48 * (t ** 1.2)
            p.x += sx * 0.014 * (t ** 1.2)
            if p.y < 0.0 and 0.15 < t < 0.85:
                cup = math.exp(-((p.x / 0.030) ** 2)) * math.sin(math.pi * (t - 0.15) / 0.70)
                p.y += 0.010 * cup
            return p

        b.add_ellipsoid(
            center=ear_c,
            radii=(0.052, 0.025, 0.058),
            mat_idx=0,
            u_seg=28,
            v_seg=22,
            rot_euler=(math.radians(5.0), sx * math.radians(-12.0), sx * math.radians(14.0)),
            tag=f"ear_{side_label}",
            weights={f"Ear_{side_label}": 1.0},
            color=pink_rgba,
            deform_fn=ear_outer_deform,
        )

        def ear_inner_deform(p: Vector) -> Vector:
            t = max(0.0, min(1.0, (p.z + 0.036) / 0.082))
            p.x *= 1.0 - 0.52 * (t ** 1.3)
            p.x += sx * 0.010 * (t ** 1.2)
            return p

        ei_v = b.add_ellipsoid(
            center=ear_c + Vector((sx * 0.002, -0.016, -0.004)),
            radii=(0.034, 0.010, 0.041),
            mat_idx=1,
            u_seg=22,
            v_seg=16,
            rot_euler=(math.radians(5.0), sx * math.radians(-12.0), sx * math.radians(14.0)),
            tag=f"ear_inner_{side_label}",
            weights={f"Ear_{side_label}": 1.0},
            color=ear_in_hi,
            deform_fn=ear_inner_deform,
        )
        for v in ei_v:
            t_h = smoothstep(0.318, 0.382, v.co.z)
            b.set_vert_color(v, lerp_rgba(ear_in_deep, ear_in_hi, t_h))

    # =====================================================================
    # 3. Crisp Flat-Topped Deadpan White Eyes + Vertical Black Slit Pupils
    # =====================================================================
    for side_label, sx in (("L", 1.0), ("R", -1.0)):
        eye_pivot = Vector((sx * 0.050, -0.148, 0.252))
        eye_bone = f"Eye_{side_label}"
        yaw = sx * math.radians(8.0)
        erot = Euler((0.0, 0.0, yaw), "XYZ").to_matrix()

        def d_eye_deform(p: Vector) -> Vector:
            if p.z > 0.0005:
                p.z = 0.0005 + (p.z - 0.0005) * 0.05
            return p

        b.add_ellipsoid(
            center=eye_pivot + Vector((0.0, -0.028, 0.000)),
            radii=(0.0335, 0.0145, 0.0235),
            mat_idx=2,
            u_seg=28,
            v_seg=18,
            rot_euler=(0.0, 0.0, yaw),
            tag=f"cat_sclera_{side_label}",
            weights={"Head": 1.0},
            deform_fn=d_eye_deform,
        )

        p_dir = (erot @ Vector((0.0, -1.0, 0.0))).normalized()
        b.add_ellipsoid(
            center=eye_pivot + p_dir * 0.0412 + Vector((0.0, 0.0, -0.0050)),
            radii=(0.0046, 0.0036, 0.0102),
            mat_idx=3,
            u_seg=18,
            v_seg=12,
            rot_euler=(0.0, 0.0, yaw),
            tag=f"cat_pupil_{side_label}",
            weights={eye_bone: 1.0},
        )
        b.add_ellipsoid(
            center=eye_pivot + p_dir * 0.0445 + Vector((-0.0014, 0.0, -0.0018)),
            radii=(0.0011, 0.0009, 0.0014),
            mat_idx=6,
            u_seg=10,
            v_seg=8,
            tag=f"cat_pupil_{side_label}",
            weights={eye_bone: 1.0},
        )

        # Eyelid 100% buried deep behind upper eye-mask at rest (0.0 -> ZERO pink bar visible!), softly closes on Blink!
        b.add_ellipsoid(
            center=eye_pivot + Vector((0.0, 0.022, 0.004)),
            radii=(0.032, 0.0085, 0.0095),
            mat_idx=0,
            u_seg=20,
            v_seg=12,
            rot_euler=(0.0, 0.0, yaw),
            tag=f"cat_eyelid_{side_label}",
            weights={"Head": 1.0},
            color=hex_to_rgba(PALETTE["pink_fur_vivid"]),
        )

    b.add_ellipsoid(
        center=Vector((0.0, -0.150, 0.194)),
        radii=(0.0085, 0.0035, 0.0055),
        mat_idx=4,
        u_seg=14,
        v_seg=10,
        tag="cat_hidden_mouth",
        weights={"Head": 1.0},
        color=hex_to_rgba(PALETTE["cat_mouth_inner"]),
    )

    # =====================================================================
    # 4. Cute Chubby 3-Toed Pink Bean Paws resting flat at Z = 0.000m (neatly tucked!)
    # =====================================================================
    def paw_3toe_deform(p: Vector) -> Vector:
        if p.z < -0.018:
            p.z = -0.018
        if p.y < 0.0:
            g1 = math.exp(-((p.x - 0.0105) / 0.0036) ** 2)
            g2 = math.exp(-((p.x + 0.0105) / 0.0036) ** 2)
            front_w = max(0.0, min(1.0, -p.y / 0.020))
            p.y += 0.0075 * (g1 + g2) * front_w
            p.z -= 0.0032 * (g1 + g2) * front_w
        return p

    for side_label, sx in (("FL", 1.0), ("FR", -1.0)):
        pv = b.add_ellipsoid(
            center=Vector((sx * 0.056, -0.104, 0.019)),
            radii=(0.032, 0.029, 0.020),
            mat_idx=5,
            u_seg=32,
            v_seg=20,
            tag=f"paw_{side_label}",
            weights={f"PawLock_{side_label}": 1.0},
            color=pink_paw_c,
            deform_fn=paw_3toe_deform,
        )
        for v in pv:
            g = math.exp(-(((v.co.x - sx * 0.056) - 0.0105) / 0.0036) ** 2) + math.exp(-(((v.co.x - sx * 0.056) + 0.0105) / 0.0036) ** 2)
            c = lerp_rgba(pink_paw_c, pink_paw_hi, smoothstep(0.005, 0.034, v.co.z) * 0.45)
            c = lerp_rgba(c, hex_to_rgba(PALETTE["pink_fur_dark"]), min(0.55, g * 0.45))
            b.set_vert_color(v, c)

    for side_label, sx in (("BL", 1.0), ("BR", -1.0)):
        b.add_ellipsoid(
            center=Vector((sx * 0.072, 0.076, 0.019)),
            radii=(0.031, 0.031, 0.019),
            mat_idx=5,
            u_seg=20,
            v_seg=14,
            tag=f"paw_{side_label}",
            weights={f"Paw_{side_label}": 1.0},
            color=pink_paw_c,
            deform_fn=paw_3toe_deform,
        )

    # =====================================================================
    # 5. Thick Lush 3D-Arched Question-Mark (?) Tail + Rounded Plush Tip Cap
    # =====================================================================
    tail_curve = sample_catmull_rom(CAT_TAIL_POINTS, 9)
    n_tc = len(tail_curve)
    tail_rads = []
    for i in range(n_tc):
        t = i / max(1, n_tc - 1)
        r = 0.031 + 0.011 * math.sin(math.pi * min(1.0, t * 1.08))
        if t > 0.88:
            r *= 1.0 - 0.10 * ((t - 0.88) / 0.12)
        tail_rads.append(r)

    tv = b.add_tube(
        tail_curve,
        tail_rads,
        mat_idx=0,
        ring_seg=24,
        twist_amp=0.0,
        closed_loop=False,
        cap_ends=False,
        tag="cat_tail",
        color=pink_rgba,
    )
    tip_v = b.add_ellipsoid(
        center=tail_curve[-1],
        radii=(tail_rads[-1] * 1.02, tail_rads[-1] * 1.02, tail_rads[-1] * 1.08),
        mat_idx=0,
        u_seg=20,
        v_seg=14,
        tag="cat_tail",
        weights={"Tail_08": 1.0},
        color=pink_rgba,
    )
    tv = list(tv) + list(tip_v)
    seg_vecs = [CAT_TAIL_POINTS[k + 1] - CAT_TAIL_POINTS[k] for k in range(8)]
    seg_lens = [max(1e-6, sv.length) for sv in seg_vecs]
    for v in tv:
        best_s, best_d, best_u = 0, 1e9, 0.0
        for s in range(8):
            a = CAT_TAIL_POINTS[s]
            sv = seg_vecs[s]
            u = max(0.0, min(1.0, (v.co - a).dot(sv) / (seg_lens[s] ** 2)))
            d = (v.co - (a + sv * u)).length
            if d < best_d:
                best_d, best_s, best_u = d, s, u
        bone_cur = f"Tail_{best_s + 1:02d}"
        if best_u > 0.65 and best_s < 7:
            bl = (best_u - 0.65) / 0.35 * 0.5
            b.set_vert_weight(v, bone_cur, 1.0 - bl)
            b.set_vert_weight(v, f"Tail_{best_s + 2:02d}", bl)
        elif best_u < 0.35 and best_s > 0:
            bl = (0.35 - best_u) / 0.35 * 0.5
            b.set_vert_weight(v, bone_cur, 1.0 - bl)
            b.set_vert_weight(v, f"Tail_{best_s:02d}", bl)
        else:
            b.set_vert_weight(v, bone_cur, 1.0)
        b.set_vert_color(v, _eval_cat_color(v.co))

    obj, tags = b.build_object(default_color=pink_rgba)
    calibrate_mesh_bounds(obj, target_height=CAT_TARGET_HEIGHT)
    add_pink_cat_shape_keys(obj, tags)
    return obj, tags


def add_pink_cat_gn_fur_groom(cat_mesh_obj: bpy.types.Object, cat_arm: bpy.types.Object, fur_strand_mat: bpy.types.Material) -> bpy.types.Object:
    """
    Build ultra-dense (~125k strands) combed silky plush fur on a separate CURVES child object `PinkCat_Fur`!
    - Reads evaluated `PinkCat_Mesh` (post-Armature, post-ShapeKeys) via ObjectInfo(RELATIVE) -> renders natively in Cycles & EEVEE!
    - Strictly keeps eyes, satin inner ears (ONLY z<0.406 so tail tip stays 100% fluffy!), hidden mouth, and paw soles clean!
    """
    mesh = cat_mesh_obj.data
    n_v = len(mesh.vertices)

    non_fur_mats = {i for i, m in enumerate(mesh.materials) if m and m.name != "Mat_PinkFur"}
    non_fur_verts = set()
    for poly in mesh.polygons:
        if poly.material_index in non_fur_mats:
            non_fur_verts.update(poly.vertices)

    eyelid_verts = set()
    if mesh.shape_keys:
        basis = mesh.shape_keys.key_blocks.get("Basis")
        if basis:
            for kname in ("Blink_L", "Blink_R"):
                kb = mesh.shape_keys.key_blocks.get(kname)
                if kb:
                    for i in range(n_v):
                        if (kb.data[i].co - basis.data[i].co).length > 1e-4:
                            eyelid_verts.add(i)

    # Compute per-vertex attributes: fur_dens, fur_len, fur_col, fur_comb (world rest direction), rest_pos
    dens_arr = [0.0] * n_v
    len_arr = [0.0] * n_v
    col_arr = [0.0] * (n_v * 4)
    comb_arr = [0.0] * (n_v * 3)
    rest_arr = [0.0] * (n_v * 3)

    face_origin = Vector((0.0, -0.178, 0.242))
    tail_seg_vecs = [CAT_TAIL_POINTS[k + 1] - CAT_TAIL_POINTS[k] for k in range(8)]

    for i, v in enumerate(mesh.vertices):
        co = v.co
        nrm = v.normal.normalized() if v.normal.length > 1e-5 else Vector((0, 0, 1))
        rest_arr[3 * i : 3 * i + 3] = (co.x, co.y, co.z)

        c_rgba = _eval_cat_color(co)
        col_arr[4 * i : 4 * i + 4] = c_rgba

        # Zero fur on eyes, eyelids, inner ears, paws, mouth, and floor-contact underside
        if i in non_fur_verts or i in eyelid_verts or co.z < 0.018:
            comb_arr[3 * i : 3 * i + 3] = (nrm.x, nrm.y, nrm.z)
            continue

        # Clean eye sockets: crisp border right around D-shaped flat-topped white eyes
        d_eye = min(
            (co - Vector((0.050, -0.175, 0.250))).length,
            (co - Vector((-0.050, -0.175, 0.250))).length,
        )
        if d_eye < 0.036:
            comb_arr[3 * i : 3 * i + 3] = (nrm.x, nrm.y, nrm.z)
            continue

        # Keep front satin inner-ear cup unobstructed (STRICTLY bounded z < 0.406 so forward tail tip stays 100% fluffy!)
        if 0.308 < co.z < 0.406 and co.y < -0.012 and 0.062 < abs(co.x) < 0.134:
            comb_arr[3 * i : 3 * i + 3] = (nrm.x, nrm.y, nrm.z)
            continue

        dens = 1.0
        flen = 0.030  # lush 3.0cm silky plush default!

        # Gentle feathering around eye sockets (short crisp vivid-pink brow/cheek fur!)
        if d_eye < 0.064:
            t = (d_eye - 0.036) / 0.028
            dens = 0.55 + 0.45 * t
            flen = 0.010 + 0.018 * t

        # Soft velvety medium plush on front muzzle crescent so white U-halo reads silky & sharp!
        if co.y < -0.095 and co.z < 0.245 and abs(co.x) < 0.145:
            flen = min(flen, 0.023)

        # Outer ear trim: short velvety plush preserving crisp ear tips (<=0.415m)
        if co.z > 0.312 and co.y < 0.030 and abs(co.x) > 0.055:
            flen = min(flen, 0.011)
            dens = 0.85

        # Lower belly right above floor: softly shorten so fur kisses floor without clipping Z<0
        if co.z < 0.055:
            flen = min(flen, 0.014 + 0.014 * smoothstep(0.018, 0.055, co.z))

        # Question-mark tail: lush thick velvety plush tapering cleanly near very top so total Z <= 0.600m
        is_tail = (co.z > 0.325 and (co.y >= 0.025 or co.z > 0.418))
        if is_tail:
            flen = 0.022 if co.z < 0.545 else 0.015
            dens = 0.98

        # --- Exact Mathematical Combing Direction ---
        if is_tail:
            # Find nearest tail segment tangent so fur flows gracefully along the (?) curve!
            best_s, best_d = 0, 1e9
            for s in range(8):
                mid = 0.5 * (CAT_TAIL_POINTS[s] + CAT_TAIL_POINTS[s + 1])
                d = (co - mid).length
                if d < best_d:
                    best_d, best_s = d, s
            t_dir = tail_seg_vecs[best_s].normalized()
            comb = (nrm * 0.62 + t_dir * 0.38).normalized()
        elif co.y < -0.02:
            # FRONT FACE: Silky radial sunburst fanning outward from eye/nose bridge + downward sweep on lower belly!
            rad = co - face_origin
            rad.y *= 0.25  # keep radial flow hugging front face surface!
            rad_n = rad.normalized() if rad.length > 1e-5 else Vector((0, 0, -1))
            down_w = smoothstep(0.220, 0.105, co.z) * 0.45
            flow = (rad_n * (1.0 - down_w) + Vector((0.0, 0.0, -1.0)) * down_w).normalized()
            # Keep tangent component smooth along surface so strands never poke straight at camera!
            tang_flow = flow - nrm * flow.dot(nrm)
            tang_n = tang_flow.normalized() if tang_flow.length > 1e-5 else flow
            comb = (nrm * 0.44 + tang_n * 0.56).normalized()
        else:
            # SIDES & BACK: Silky layered Persian plush flowing outward & smoothly downward!
            down = Vector((co.x * 0.22, co.y * 0.15, -1.0)).normalized()
            tang_d = down - nrm * down.dot(nrm)
            tang_dn = tang_d.normalized() if tang_d.length > 1e-5 else down
            # Crown top flows radially outward from center-top
            top_w = smoothstep(0.25, 0.33, co.z)
            comb = (nrm * (0.48 + 0.14 * top_w) + tang_dn * (0.52 - 0.14 * top_w)).normalized()

        dens_arr[i] = dens
        len_arr[i] = flen
        comb_arr[3 * i : 3 * i + 3] = (comb.x, comb.y, comb.z)

    # Store attributes on PinkCat_Mesh
    for aname in ("fur_dens", "fur_len", "fur_col", "fur_comb", "rest_pos"):
        old = mesh.attributes.get(aname)
        if old:
            mesh.attributes.remove(old)

    a_d = mesh.attributes.new("fur_dens", "FLOAT", "POINT")
    a_d.data.foreach_set("value", dens_arr)
    a_l = mesh.attributes.new("fur_len", "FLOAT", "POINT")
    a_l.data.foreach_set("value", len_arr)
    a_c = mesh.attributes.new("fur_col", "FLOAT_COLOR", "POINT")
    a_c.data.foreach_set("color", col_arr)
    a_v = mesh.attributes.new("fur_comb", "FLOAT_VECTOR", "POINT")
    a_v.data.foreach_set("vector", comb_arr)
    a_r = mesh.attributes.new("rest_pos", "FLOAT_VECTOR", "POINT")
    a_r.data.foreach_set("vector", rest_arr)

    # Build Blender 5.2 Geometry Nodes Tree for Silky Combed Plush Fur
    ng_name = "PinkCat_FurGN"
    old_ng = bpy.data.node_groups.get(ng_name)
    if old_ng:
        bpy.data.node_groups.remove(old_ng)
    ng = bpy.data.node_groups.new(ng_name, "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    gout = ng.nodes.new("NodeGroupOutput")
    oinfo = ng.nodes.new("GeometryNodeObjectInfo")
    oinfo.transform_space = "RELATIVE"
    oinfo.inputs["Object"].default_value = cat_mesh_obj

    # 1. Distribute ~125,000 dense silky hairs across plush surface
    dist = ng.nodes.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "RANDOM"
    dist.inputs["Seed"].default_value = 42

    in_dens = ng.nodes.new("GeometryNodeInputNamedAttribute")
    in_dens.data_type = "FLOAT"
    in_dens.inputs["Name"].default_value = "fur_dens"

    mul_dens = ng.nodes.new("ShaderNodeMath")
    mul_dens.operation = "MULTIPLY"
    mul_dens.inputs[1].default_value = 240000.0

    # 2. Unit-length 1.0m curve line (5 points after resample), scaled per-point by fur_len * random(0.84..1.14)
    line = ng.nodes.new("GeometryNodeCurvePrimitiveLine")
    line.inputs["Start"].default_value = (0.0, 0.0, 0.0)
    line.inputs["End"].default_value = (0.0, 0.0, 1.0)

    in_len = ng.nodes.new("GeometryNodeInputNamedAttribute")
    in_len.data_type = "FLOAT"
    in_len.inputs["Name"].default_value = "fur_len"

    in_rp = ng.nodes.new("GeometryNodeInputNamedAttribute")
    in_rp.data_type = "FLOAT_VECTOR"
    in_rp.inputs["Name"].default_value = "rest_pos"

    # Deterministic length variation (0.82 .. 1.15) driven by high-freq rest_pos noise
    noise_len = ng.nodes.new("ShaderNodeTexNoise")
    noise_len.inputs["Scale"].default_value = 180.0
    noise_len.inputs["Detail"].default_value = 2.0

    map_len = ng.nodes.new("ShaderNodeMapRange")
    map_len.inputs["From Min"].default_value = 0.25
    map_len.inputs["From Max"].default_value = 0.75
    map_len.inputs["To Min"].default_value = 0.80
    map_len.inputs["To Max"].default_value = 1.14

    mul_len = ng.nodes.new("ShaderNodeMath")
    mul_len.operation = "MULTIPLY"

    # Instance along deformed surface Normal, scale by per-strand length!
    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    realize = ng.nodes.new("GeometryNodeRealizeInstances")

    resamp = ng.nodes.new("GeometryNodeResampleCurve")
    resamp.inputs["Count"].default_value = 4

    # 3. Comb & Softly Clump every strand along fur_comb + silky rest-pose tuft wave!
    # At spline factor t in [0..1]:
    #   root (t=0) stays locked on mesh surface;
    #   as t increases (t^1.35), strand bends smoothly from surface Normal toward fur_comb + soft tuft clumping!
    sp = ng.nodes.new("GeometryNodeSplineParameter")
    pow_t = ng.nodes.new("ShaderNodeMath")
    pow_t.operation = "POWER"
    pow_t.inputs[1].default_value = 1.35

    in_comb = ng.nodes.new("GeometryNodeInputNamedAttribute")
    in_comb.data_type = "FLOAT_VECTOR"
    in_comb.inputs["Name"].default_value = "fur_comb"

    # Store deformed surface normal on points before instancing so realized curve points know their root Normal!
    in_nrm = ng.nodes.new("GeometryNodeInputNormal")
    store_rn = ng.nodes.new("GeometryNodeStoreNamedAttribute")
    store_rn.data_type = "FLOAT_VECTOR"
    store_rn.domain = "POINT"
    store_rn.inputs["Name"].default_value = "root_nrm"

    read_rn = ng.nodes.new("GeometryNodeInputNamedAttribute")
    read_rn.data_type = "FLOAT_VECTOR"
    read_rn.inputs["Name"].default_value = "root_nrm"

    # Bend delta = (fur_comb - root_nrm) * (fur_len * 0.92 * t^1.35)
    sub_cn = ng.nodes.new("ShaderNodeVectorMath")
    sub_cn.operation = "SUBTRACT"

    mul_bt = ng.nodes.new("ShaderNodeMath")
    mul_bt.operation = "MULTIPLY"

    mul_b92 = ng.nodes.new("ShaderNodeMath")
    mul_b92.operation = "MULTIPLY"
    mul_b92.inputs[1].default_value = 0.92

    scale_bend = ng.nodes.new("ShaderNodeVectorMath")
    scale_bend.operation = "SCALE"

    # Silky coherent tuft clumping (medium-scale noise at rest_pos -> neighboring strands flow in soft feathery tufts!)
    noise_tuft = ng.nodes.new("ShaderNodeTexNoise")
    noise_tuft.inputs["Scale"].default_value = 28.0
    noise_tuft.inputs["Detail"].default_value = 3.0
    noise_tuft.inputs["Roughness"].default_value = 0.55

    sub_tuft = ng.nodes.new("ShaderNodeVectorMath")
    sub_tuft.operation = "SUBTRACT"
    sub_tuft.inputs[1].default_value = (0.5, 0.5, 0.5)

    mul_ta = ng.nodes.new("ShaderNodeMath")
    mul_ta.operation = "MULTIPLY"
    mul_ta.inputs[1].default_value = 0.0095

    scale_tuft = ng.nodes.new("ShaderNodeVectorMath")
    scale_tuft.operation = "SCALE"

    add_off = ng.nodes.new("ShaderNodeVectorMath")
    add_off.operation = "ADD"

    set_pos = ng.nodes.new("GeometryNodeSetPosition")

    # 4. Ultra-fine silky taper radius: 0.00095m root -> 0.00010m wispy pointed tip!
    map_rad = ng.nodes.new("ShaderNodeMapRange")
    map_rad.inputs["From Min"].default_value = 0.0
    map_rad.inputs["From Max"].default_value = 1.0
    map_rad.inputs["To Min"].default_value = 0.00095
    map_rad.inputs["To Max"].default_value = 0.00010

    set_rad = ng.nodes.new("GeometryNodeSetCurveRadius")
    set_mat = ng.nodes.new("GeometryNodeSetMaterial")
    set_mat.inputs["Material"].default_value = fur_strand_mat

    L = ng.links
    L.new(oinfo.outputs["Geometry"], store_rn.inputs["Geometry"])
    L.new(in_nrm.outputs["Normal"], store_rn.inputs["Value"])

    L.new(store_rn.outputs["Geometry"], dist.inputs["Mesh"])
    L.new(in_dens.outputs["Attribute"], mul_dens.inputs[0])
    L.new(mul_dens.outputs["Value"], dist.inputs["Density"])

    L.new(in_rp.outputs["Attribute"], noise_len.inputs["Vector"])
    L.new(noise_len.outputs["Fac"], map_len.inputs["Value"])
    L.new(in_len.outputs["Attribute"], mul_len.inputs[0])
    L.new(map_len.outputs["Result"], mul_len.inputs[1])

    L.new(dist.outputs["Points"], inst.inputs["Points"])
    L.new(line.outputs["Curve"], inst.inputs["Instance"])
    L.new(dist.outputs["Rotation"], inst.inputs["Rotation"])
    L.new(mul_len.outputs["Value"], inst.inputs["Scale"])

    L.new(inst.outputs["Instances"], realize.inputs["Geometry"])
    L.new(realize.outputs["Geometry"], resamp.inputs["Curve"])
    L.new(resamp.outputs["Curve"], set_pos.inputs["Geometry"])

    # Combing offset
    L.new(in_comb.outputs["Attribute"], sub_cn.inputs[0])
    L.new(read_rn.outputs["Attribute"], sub_cn.inputs[1])
    L.new(sp.outputs["Factor"], pow_t.inputs[0])
    L.new(pow_t.outputs["Value"], mul_bt.inputs[0])
    L.new(in_len.outputs["Attribute"], mul_bt.inputs[1])
    L.new(mul_bt.outputs["Value"], mul_b92.inputs[0])
    L.new(sub_cn.outputs["Vector"], scale_bend.inputs[0])
    L.new(mul_b92.outputs["Value"], scale_bend.inputs["Scale"])

    # Coherent silky tuft clumping offset
    L.new(in_rp.outputs["Attribute"], noise_tuft.inputs["Vector"])
    L.new(noise_tuft.outputs["Color"], sub_tuft.inputs[0])
    L.new(pow_t.outputs["Value"], mul_ta.inputs[0])
    L.new(sub_tuft.outputs["Vector"], scale_tuft.inputs[0])
    L.new(mul_ta.outputs["Value"], scale_tuft.inputs["Scale"])

    L.new(scale_bend.outputs["Vector"], add_off.inputs[0])
    L.new(scale_tuft.outputs["Vector"], add_off.inputs[1])
    L.new(add_off.outputs["Vector"], set_pos.inputs["Offset"])

    # Taper radius & material
    L.new(set_pos.outputs["Geometry"], set_rad.inputs["Curve"])
    L.new(sp.outputs["Factor"], map_rad.inputs["Value"])
    L.new(map_rad.outputs["Result"], set_rad.inputs["Radius"])
    L.new(set_rad.outputs["Curve"], set_mat.inputs["Geometry"])

    # Output pure CURVES directly on PinkCat_Fur object (native Cycles & EEVEE hair rendering!)
    L.new(set_mat.outputs["Geometry"], gout.inputs["Geometry"])

    hc = bpy.data.hair_curves.new("PinkCat_FurCurves")
    fobj = bpy.data.objects.new("PinkCat_Fur", hc)
    bpy.context.collection.objects.link(fobj)
    fobj.parent = cat_arm
    mod = fobj.modifiers.new(name="PinkFur_Groom", type="NODES")
    mod.node_group = ng
    return fobj


def add_pink_cat_shape_keys(obj: bpy.types.Object, tags: Optional[Dict[str, List[int]]] = None) -> None:
    """Create all 5 required PinkCat Shape Keys (mouth strictly invisible at 0.0!)."""
    mesh = obj.data
    if mesh.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    tags = tags or {}

    def get_sk(name: str) -> bpy.types.ShapeKey:
        existing = mesh.shape_keys.key_blocks.get(name)
        return existing if existing is not None else obj.shape_key_add(name=name, from_mix=False)

    for side_label, sx in (("L", 1.0), ("R", -1.0)):
        sk = get_sk(f"Blink_{side_label}")
        lid_ids = set(tags.get(f"cat_eyelid_{side_label}", []))
        sc_ids = set(tags.get(f"cat_sclera_{side_label}", []))
        pup_ids = set(tags.get(f"cat_pupil_{side_label}", []))
        # Flush plush eyelid sweep (never protrudes like balloons) + tuck sclera & pupil cleanly inside socket!
        if lid_ids and sc_ids:
            z_top = max(mesh.vertices[i].co.z for i in lid_ids)
            z_bot = min(mesh.vertices[i].co.z for i in lid_ids)
            z_span = max(1e-5, z_top - z_bot)
            sc_front_y = min(mesh.vertices[i].co.y for i in sc_ids)
            lid_front_y = min(mesh.vertices[i].co.y for i in lid_ids)
            eye_z_mid = 0.5 * (max(mesh.vertices[i].co.z for i in sc_ids) + min(mesh.vertices[i].co.z for i in sc_ids))
            fwd = max(0.0, (lid_front_y - sc_front_y) - 0.005)
            for i in lid_ids:
                co = mesh.vertices[i].co
                t = max(0.0, min(1.0, (z_top - co.z) / z_span))
                drop = 0.014 * (t ** 0.75)
                sk.data[i].co = Vector((co.x, co.y - fwd, co.z - drop))
            for i in sc_ids:
                co = mesh.vertices[i].co
                sk.data[i].co = Vector((co.x, co.y + 0.024, eye_z_mid + (co.z - eye_z_mid) * 0.25))
            for i in pup_ids:
                co = mesh.vertices[i].co
                sk.data[i].co = Vector((co.x, co.y + 0.028, eye_z_mid + (co.z - eye_z_mid) * 0.25))

    mouth_ids = set(tags.get("cat_hidden_mouth", []))
    center_m = Vector((0.0, -0.150, 0.194))
    sk_sub = get_sk("Speak_Subtle")
    sk_rnd = get_sk("Speak_Round")
    sk_set = get_sk("Speak_Settle")
    for i in mouth_ids:
        co = mesh.vertices[i].co
        d = co - center_m
        sk_sub.data[i].co = Vector((d.x * 1.15, -0.181 + d.y * 0.6, 0.194 + d.z * 0.85))
        sk_rnd.data[i].co = Vector((d.x * 0.85, -0.182 + d.y * 0.6, 0.194 + d.z * 1.35))
        sk_set.data[i].co = Vector((d.x * 1.05, -0.179 + d.y * 0.4, 0.194 + d.z * 0.40))


def build_pink_cat_armature() -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("Armature_PinkCat")
    arm_data.display_type = "OCTAHEDRAL"
    arm_obj = bpy.data.objects.new("Armature_PinkCat", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, connected=False, deform=True):
        bn = eb.new(name)
        bn.head = Vector(head)
        bn.tail = Vector(tail)
        bn.use_deform = deform
        if parent:
            bn.parent = eb[parent]
            bn.use_connect = connected
        return bn

    add_bone("Root", (0.0, 0.0, 0.0), (0.0, 0.0, 0.08))
    add_bone("Body_Breath", (0.0, 0.0, 0.060), (0.0, 0.0, 0.220), "Root", False)
    add_bone("Head", (0.0, -0.025, 0.220), (0.0, -0.025, 0.355), "Body_Breath", False)

    add_bone("Ear_L", (0.104, -0.024, 0.312), (0.118, -0.026, 0.415), "Head", False)
    add_bone("Ear_R", (-0.104, -0.024, 0.312), (-0.118, -0.026, 0.415), "Head", False)

    add_bone("Eye_L", (0.052, -0.148, 0.248), (0.052, -0.212, 0.248), "Head", False)
    add_bone("Eye_R", (-0.052, -0.148, 0.248), (-0.052, -0.212, 0.248), "Head", False)

    add_bone("PawLock_FL", (0.060, -0.118, 0.000), (0.060, -0.155, 0.000), "Root", False)
    add_bone("PawLock_FR", (-0.060, -0.118, 0.000), (-0.060, -0.155, 0.000), "Root", False)
    add_bone("Paw_BL", (0.088, 0.084, 0.000), (0.088, 0.120, 0.000), "Root", False)
    add_bone("Paw_BR", (-0.088, 0.084, 0.000), (-0.088, 0.120, 0.000), "Root", False)

    for k in range(8):
        parent_name = "Body_Breath" if k == 0 else f"Tail_{k:02d}"
        add_bone(f"Tail_{k + 1:02d}", CAT_TAIL_POINTS[k], CAT_TAIL_POINTS[k + 1], parent_name, connected=(k > 0))

    add_bone("Tail_Ctrl_Root", CAT_TAIL_POINTS[0], CAT_TAIL_POINTS[0] + Vector((0.0, 0.0, 0.06)), "Body_Breath", False, deform=False)
    add_bone("Tail_Ctrl_Mid", CAT_TAIL_POINTS[3], CAT_TAIL_POINTS[3] + Vector((0.0, 0.0, 0.06)), "Tail_Ctrl_Root", False, deform=False)
    add_bone("Tail_Ctrl_Tip", CAT_TAIL_POINTS[6], CAT_TAIL_POINTS[6] + Vector((0.0, 0.0, 0.06)), "Tail_Ctrl_Mid", False, deform=False)

    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    for pname in ("PawLock_FL", "PawLock_FR", "Paw_BL", "Paw_BR"):
        pb = arm_obj.pose.bones[pname]
        c = pb.constraints.new("LIMIT_LOCATION")
        c.owner_space = "WORLD"
        c.use_min_z = True
        c.min_z = 0.0
        c.use_max_z = True
        c.max_z = 0.0
        c.use_transform_limit = True

    ctrl_map = {
        "Tail_01": ("Tail_Ctrl_Root", 0.50),
        "Tail_02": ("Tail_Ctrl_Root", 0.45),
        "Tail_03": ("Tail_Ctrl_Mid", 0.45),
        "Tail_04": ("Tail_Ctrl_Mid", 0.50),
        "Tail_05": ("Tail_Ctrl_Mid", 0.40),
        "Tail_06": ("Tail_Ctrl_Tip", 0.45),
        "Tail_07": ("Tail_Ctrl_Tip", 0.65),
        "Tail_08": ("Tail_Ctrl_Tip", 0.80),
    }
    for tname, (ctrl_name, infl) in ctrl_map.items():
        pb = arm_obj.pose.bones[tname]
        cp = pb.constraints.new("COPY_ROTATION")
        cp.target = arm_obj
        cp.subtarget = ctrl_name
        cp.target_space = "LOCAL"
        cp.owner_space = "LOCAL"
        cp.mix_mode = "ADD"
        cp.influence = infl

        lim = pb.constraints.new("LIMIT_ROTATION")
        lim.owner_space = "LOCAL"
        lim.use_limit_x = True
        lim.min_x = math.radians(-8.0)
        lim.max_x = math.radians(14.0)
        lim.use_limit_y = True
        lim.min_y = math.radians(-18.0)
        lim.max_y = math.radians(6.0)
        lim.use_limit_z = True
        lim.min_z = math.radians(-20.0)
        lim.max_z = math.radians(8.0)
        lim.use_transform_limit = True

    for side in ("L", "R"):
        pb = arm_obj.pose.bones[f"Eye_{side}"]
        c = pb.constraints.new("LIMIT_ROTATION")
        c.owner_space = "LOCAL"
        c.use_limit_x = True
        c.min_x = math.radians(-14.0)
        c.max_x = math.radians(16.0)
        c.use_limit_y = True
        c.min_y = math.radians(-5.0)
        c.max_y = math.radians(5.0)
        c.use_limit_z = True
        c.min_z = math.radians(-24.0)
        c.max_z = math.radians(24.0)
        c.use_transform_limit = True

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


# ---------------------------------------------------------------------------
# Calibration, Rig Binding, Gallery White Studio & Cameras
# ---------------------------------------------------------------------------

def calibrate_mesh_bounds(obj: bpy.types.Object, target_height: float) -> Tuple[Vector, Vector]:
    bpy.context.view_layer.update()
    bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    min_x = min(p.x for p in bbox)
    max_x = max(p.x for p in bbox)
    min_y = min(p.y for p in bbox)
    max_y = max(p.y for p in bbox)
    min_z = min(p.z for p in bbox)
    max_z = max(p.z for p in bbox)
    cur_h = max(1e-6, max_z - min_z)
    scale = target_height / cur_h
    cx = 0.5 * (min_x + max_x)
    cy = 0.5 * (min_y + max_y)

    mat_norm = Matrix.Scale(scale, 4) @ Matrix.Translation(Vector((-cx, -cy, -min_z)))
    obj.data.transform(mat_norm @ obj.matrix_world)
    obj.matrix_world = Matrix.Identity(4)
    obj.data.update()

    bpy.context.view_layer.update()
    bbox2 = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    bmin = Vector((min(p.x for p in bbox2), min(p.y for p in bbox2), min(p.z for p in bbox2)))
    bmax = Vector((max(p.x for p in bbox2), max(p.y for p in bbox2), max(p.z for p in bbox2)))
    return bmin, bmax


def bind_mesh_to_armature(mesh_obj: bpy.types.Object, arm_obj: bpy.types.Object) -> None:
    mesh_obj.parent = arm_obj
    mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True


def aim_object_at(obj: bpy.types.Object, target: Vector) -> None:
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def setup_studio_environment() -> None:
    """
    Pure Gallery White Studio (#FFFFFF) matching 00-双人原始母图-1254.png:
      - LightPath Camera Ray -> crisp pure white #FFFFFF background (zero grey cast!)
      - Diffuse/Glossy bounce -> balanced soft wrap light (Strength 0.72) preserving rich cobalt & hot-pink depth
      - Shadow Catcher floor -> seamless invisible floor casting ONLY subtle neutral contact shadows under boots & paws!
    """
    scene = bpy.context.scene
    world = bpy.data.worlds.get("StudioWorld") or bpy.data.worlds.new("StudioWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()

    out_w = nt.nodes.new("ShaderNodeOutputWorld")
    out_w.location = (420, 0)
    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (-260, 220)
    bg_lit = nt.nodes.new("ShaderNodeBackground")
    bg_lit.inputs["Color"].default_value = (1.0, 0.992, 0.985, 1.0)
    bg_lit.inputs["Strength"].default_value = 0.72
    bg_lit.location = (-40, 60)
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bg_cam.inputs["Strength"].default_value = 3.2
    bg_cam.location = (-40, -100)
    mix_w = nt.nodes.new("ShaderNodeMixShader")
    mix_w.location = (220, 0)
    nt.links.new(lp.outputs["Is Camera Ray"], mix_w.inputs["Fac"])
    nt.links.new(bg_lit.outputs["Background"], mix_w.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_w.inputs[2])
    nt.links.new(mix_w.outputs["Shader"], out_w.inputs["Surface"])

    # High-craft Museum Softbox 3-Point Rig
    light_specs = [
        ("Light_Key", Vector((-1.45, -2.65, 2.35)), Vector((0.0, 0.0, 0.48)), 135.0, 2.20, (1.00, 0.992, 0.982)),
        ("Light_Fill", Vector((2.15, -2.10, 1.45)), Vector((0.0, 0.0, 0.46)), 72.0, 2.60, (0.975, 0.988, 1.00)),
        ("Light_Rim", Vector((0.05, 2.40, 2.05)), Vector((0.0, 0.0, 0.50)), 145.0, 2.20, (1.00, 0.995, 1.00)),
    ]
    for name, loc, target, energy, size, col in light_specs:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = col
        ldata.shape = "DISK"
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        aim_object_at(lobj, target)
        bpy.context.collection.objects.link(lobj)

    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=6.5, segments=64)
    fmesh = bpy.data.meshes.new("Studio_Floor")
    bm.to_mesh(fmesh)
    bm.free()
    fmat = get_or_create_material("Mat_StudioFloor")
    bsdf = get_principled_bsdf(fmat)
    set_bsdf_input(bsdf, "Base Color", (1.0, 1.0, 1.0, 1.0))
    set_bsdf_input(bsdf, "Roughness", 0.95)
    set_bsdf_input(bsdf, "Specular IOR Level", 0.02)
    fmesh.materials.append(fmat)
    fobj = bpy.data.objects.new("Studio_Floor", fmesh)
    fobj.location = (0.0, 0.0, -0.0005)
    fobj.is_shadow_catcher = True  # Seamless pure #FFFFFF gallery sweep with soft contact shadows!
    bpy.context.collection.objects.link(fobj)


def setup_studio_cameras(duo_mode: bool = True) -> None:
    g_x = DUO_GIRL_POS.x if duo_mode else 0.0
    c_x = DUO_CAT_POS.x if duo_mode else 0.0
    duo_cx = 0.005 if duo_mode else 0.0

    cam_specs = [
        ("Cam_Front", Vector((duo_cx, -2.95, 0.50)), Vector((duo_cx, 0.0, 0.50)), 72.0),
        ("Cam_Left45", Vector((duo_cx - 2.08, -2.08, 0.56)), Vector((duo_cx, 0.0, 0.48)), 72.0),
        ("Cam_Right45", Vector((duo_cx + 2.08, -2.08, 0.56)), Vector((duo_cx, 0.0, 0.48)), 72.0),
        ("Cam_Back", Vector((duo_cx, 2.95, 0.50)), Vector((duo_cx, 0.0, 0.50)), 72.0),
        ("Cam_Closeup_G", Vector((g_x, -2.56, 0.50)), Vector((g_x, 0.0, 0.50)), 85.0),
        ("Cam_Closeup_C", Vector((c_x, -1.65, 0.30)), Vector((c_x, 0.0, 0.30)), 85.0),
        ("Cam_Duo_1080p", Vector((duo_cx, -3.55, 0.50)), Vector((duo_cx, 0.0, 0.50)), 58.0),
    ]
    for name, loc, target, lens in cam_specs:
        cdata = bpy.data.cameras.new(name)
        cdata.lens = lens
        cdata.clip_start = 0.05
        cdata.clip_end = 50.0
        cobj = bpy.data.objects.new(name, cdata)
        cobj.location = loc
        aim_object_at(cobj, target)
        bpy.context.collection.objects.link(cobj)

    bpy.context.scene.camera = bpy.data.objects["Cam_Duo_1080p"]


def configure_render_defaults(samples: int = 48) -> str:
    scene = bpy.context.scene
    engine = detect_preferred_render_engine(prefer_cycles=True)
    scene.render.engine = engine
    scene.render.fps = 30
    scene.render.fps_base = 1.0
    scene.frame_start = 0
    scene.frame_end = 119
    scene.frame_set(0)

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False

    if engine == "CYCLES":
        # Use M1 8-core CPU + OpenImageDenoise (instant 0s startup; avoids macOS 5-min MTLCompilerService megakernel stalls!)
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
        if hasattr(scene.cycles, "curve_subdivisions"):
            scene.cycles.curve_subdivisions = 1

    try:
        scene.view_settings.view_transform = "Khronos PBR Neutral"
        scene.view_settings.exposure = 0.0
    except Exception:
        try:
            scene.view_settings.view_transform = "Standard"
            scene.view_settings.exposure = 0.0
        except Exception:
            pass

    return engine


# ---------------------------------------------------------------------------
# 120-Frame (4.0s @ 30fps) Dual-IP Eye-Contact Action: D_Look_120f
# ---------------------------------------------------------------------------

def world_rot_to_pose_euler(arm_obj: bpy.types.Object, bone_name: str, world_euler_deg: Tuple[float, float, float]) -> Euler:
    rest_mat = arm_obj.data.bones[bone_name].matrix_local.to_3x3()
    w_rot = Euler(tuple(math.radians(a) for a in world_euler_deg), "XYZ").to_matrix()
    local_rot = rest_mat.inverted() @ w_rot @ rest_mat
    return local_rot.to_euler("XYZ")


def _kf_bone_world(arm_obj, bone_name, frame, world_rot_deg, scale=None):
    pb = arm_obj.pose.bones[bone_name]
    pb.rotation_euler = world_rot_to_pose_euler(arm_obj, bone_name, world_rot_deg)
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    if scale is not None:
        pb.scale = Vector(scale)
        pb.keyframe_insert(data_path="scale", frame=frame)


def _kf_bone_local(arm_obj, bone_name, frame, local_rot_deg):
    pb = arm_obj.pose.bones[bone_name]
    pb.rotation_euler = Euler(tuple(math.radians(a) for a in local_rot_deg), "XYZ")
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def _kf_sk(mesh, key_name, frame, val):
    kb = mesh.shape_keys.key_blocks[key_name]
    kb.value = val
    kb.keyframe_insert(data_path="value", frame=frame)


def _smooth_action_handles(action: bpy.types.Action) -> None:
    if not action.layers:
        return
    strip = action.layers[0].strips[0]
    for slot in action.slots:
        cbag = strip.channelbag(slot)
        if cbag is None:
            continue
        for fc in cbag.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def setup_d_look_120f_action(girl_arm=None, girl_mesh=None, cat_arm=None, cat_mesh=None) -> bpy.types.Action:
    action = bpy.data.actions.get("D_Look_120f")
    if action is not None:
        bpy.data.actions.remove(action)
    action = bpy.data.actions.new(name="D_Look_120f")
    action.use_frame_range = True
    action.frame_start = 0.0
    action.frame_end = 119.0
    action.use_fake_user = True

    if girl_arm is not None:
        girl_arm.animation_data_create()
        girl_arm.animation_data.action = action
        slot_g_arm = action.slots.new(id_type="OBJECT", name="Armature_BlueGirl")
        girl_arm.animation_data.action_slot = slot_g_arm

        for f, rot in ((0, (0, 0, 0)), (11, (0, 0, 0)), (33, (0, 0, 0)), (52, (9.5, 5.0, 15.0)), (90, (8.5, 4.5, 14.0)), (119, (8.5, 4.5, 14.0))):
            _kf_bone_world(girl_arm, "Head", f, rot)
        for f, rot in ((0, (0, 0, 0)), (33, (0, 0, 0)), (52, (2.5, 1.2, 4.5)), (90, (2.0, 1.0, 4.0)), (119, (2.0, 1.0, 4.0))):
            _kf_bone_world(girl_arm, "Neck", f, rot)
        for f, rot, sc in ((0, (0, 0, 0), (1, 1, 1)), (33, (0, 0, 0), (1, 1, 1)), (54, (1.2, 0.8, 2.5), (1.008, 1.008, 1.008)), (90, (1.0, 0.5, 2.0), (1, 1, 1)), (119, (1.0, 0.5, 2.0), (1.005, 1.005, 1.005))):
            _kf_bone_world(girl_arm, "Chest", f, rot, sc)
        for ename in ("Eye_L", "Eye_R"):
            for f, rot in ((0, (0, 0, 0)), (11, (0, 0, 0)), (33, (0, 0, 0)), (44, (10.5, 0.0, 14.5)), (52, (11.5, 0.0, 15.5)), (90, (11.0, 0.0, 15.0)), (119, (11.0, 0.0, 15.0))):
                _kf_bone_world(girl_arm, ename, f, rot)
        for f, r1, r2, r3 in (
            (0, (0, 0, 0), (0, 0, 0), (0, 0, 0)),
            (33, (0, 0, 0), (0, 0, 0), (0, 0, 0)),
            (43, (0, -9.0, -3.0), (0, -14.0, -4.0), (0, -19.0, -5.0)),
            (52, (0, -3.5, -1.0), (0, -7.5, -2.0), (0, -12.0, -3.0)),
            (61, (0, 7.5, 2.5), (0, 12.0, 3.5), (0, 16.0, 4.5)),
            (74, (0, -2.0, 0.0), (0, -3.0, 0.0), (0, -4.0, 0.0)),
            (90, (0, 1.2, 0.4), (0, 1.8, 0.5), (0, 2.2, 0.5)),
            (119, (0, 1.2, 0.4), (0, 1.8, 0.5), (0, 2.2, 0.5)),
        ):
            _kf_bone_world(girl_arm, "YarnTip_01", f, r1)
            _kf_bone_world(girl_arm, "YarnTip_02", f, r2)
            _kf_bone_world(girl_arm, "YarnTip_03", f, r3)
        for side, sx in (("L", 1.0), ("R", -1.0)):
            for f, rot in ((0, (0, 0, 0)), (33, (0, 0, 0)), (54, (1.5, sx * 2.0, 0)), (119, (1.0, sx * 1.5, 0))):
                _kf_bone_world(girl_arm, f"UpperArm_{side}", f, rot)

    if girl_mesh is not None and girl_mesh.data.shape_keys is not None:
        sk_id = girl_mesh.data.shape_keys
        sk_id.animation_data_create()
        sk_id.animation_data.action = action
        slot_g_sk = action.slots.new(id_type="KEY", name="BlueGirl_Keys")
        sk_id.animation_data.action_slot = slot_g_sk
        for kname in ("Blink_L", "Blink_R"):
            for f, val in ((0, 0.0), (70, 0.0), (74, 1.0), (78, 0.0), (119, 0.0)):
                _kf_sk(girl_mesh.data, kname, f, val)
        for f, val in ((0, 0.0), (52, 0.08), (78, 0.16), (90, 0.18), (119, 0.18)):
            _kf_sk(girl_mesh.data, "Squint", f, val)
        for vname in ("Viseme_Closed", "Viseme_SmallOpen", "Viseme_Flat", "Viseme_Round", "Viseme_Ah"):
            _kf_sk(girl_mesh.data, vname, 0, 0.0)
            _kf_sk(girl_mesh.data, vname, 119, 0.0)

    if cat_arm is not None:
        cat_arm.animation_data_create()
        cat_arm.animation_data.action = action
        slot_c_arm = action.slots.new(id_type="OBJECT", name="Armature_PinkCat")
        cat_arm.animation_data.action_slot = slot_c_arm

        for f, rot in ((0, (0, 0, 0)), (11, (0, 0, 0)), (30, (-5.5, 0.0, -14.5)), (52, (-6.0, 0.0, -15.5)), (90, (-5.5, 0.0, -15.0)), (119, (-5.5, 0.0, -15.0))):
            _kf_bone_world(cat_arm, "Head", f, rot)
        for ename in ("Eye_L", "Eye_R"):
            for f, rot in ((0, (0, 0, 0)), (11, (0, 0, 0)), (24, (-7.5, 0.0, -18.5)), (30, (-8.5, 0.0, -20.5)), (90, (-8.0, 0.0, -19.5)), (119, (-8.0, 0.0, -19.5))):
                _kf_bone_world(cat_arm, ename, f, rot)
        for f, rl, rr in (
            (0, (0, 0, 0), (0, 0, 0)),
            (11, (0, 0, 0), (0, 0, 0)),
            (22, (-3.0, -4.5, -4.0), (-4.0, 5.5, -5.0)),
            (30, (-2.5, -3.5, -3.0), (-3.0, 4.0, -3.5)),
            (90, (-2.0, -2.5, -2.0), (-2.5, 3.0, -2.5)),
            (119, (-2.0, -2.5, -2.0), (-2.5, 3.0, -2.5)),
        ):
            _kf_bone_world(cat_arm, "Ear_L", f, rl)
            _kf_bone_world(cat_arm, "Ear_R", f, rr)
        for f, sc in ((0, (1, 1, 1)), (11, (1, 1, 1)), (30, (1.012, 1.010, 1.014)), (68, (0.996, 0.996, 0.995)), (95, (1.008, 1.008, 1.010)), (119, (1.004, 1.004, 1.005))):
            _kf_bone_world(cat_arm, "Body_Breath", f, (0, 0, 0), sc)
        for f, r_root, r_mid, r_tip in (
            (0, (0, 0, 0), (0, 0, 0), (0, 0, 0)),
            (11, (0, 0, 0), (0, 0, 0), (0, 0, 0)),
            (24, (1.0, -4.5, -5.5), (1.5, -8.5, -9.5), (2.0, -13.0, -14.0)),
            (30, (1.5, -6.0, -7.0), (2.0, -11.0, -12.0), (2.5, -16.0, -17.5)),
            (52, (1.0, -4.0, -5.0), (1.5, -7.5, -8.5), (2.0, -11.0, -12.0)),
            (74, (0.8, -3.5, -4.0), (1.2, -6.5, -7.0), (1.5, -9.5, -10.5)),
            (90, (1.0, -4.0, -4.5), (1.5, -7.0, -8.0), (1.8, -10.5, -11.5)),
            (119, (1.0, -4.0, -4.5), (1.5, -7.0, -8.0), (1.8, -10.5, -11.5)),
        ):
            _kf_bone_local(cat_arm, "Tail_Ctrl_Root", f, r_root)
            _kf_bone_local(cat_arm, "Tail_Ctrl_Mid", f, r_mid)
            _kf_bone_local(cat_arm, "Tail_Ctrl_Tip", f, r_tip)

    if cat_mesh is not None and cat_mesh.data.shape_keys is not None:
        sk_id = cat_mesh.data.shape_keys
        sk_id.animation_data_create()
        sk_id.animation_data.action = action
        slot_c_sk = action.slots.new(id_type="KEY", name="PinkCat_Keys")
        sk_id.animation_data.action_slot = slot_c_sk
        for kname in ("Blink_L", "Blink_R"):
            for f, val in ((0, 0.0), (70, 0.0), (74, 1.0), (78, 0.0), (119, 0.0)):
                _kf_sk(cat_mesh.data, kname, f, val)
        for sname in ("Speak_Subtle", "Speak_Round", "Speak_Settle"):
            _kf_sk(cat_mesh.data, sname, 0, 0.0)
            _kf_sk(cat_mesh.data, sname, 119, 0.0)

    _smooth_action_handles(action)
    bpy.context.scene.frame_set(0)
    return action


# ---------------------------------------------------------------------------
# Measurement, Export & Build Entrypoints
# ---------------------------------------------------------------------------

def measure_world_bounds(obj: bpy.types.Object) -> Dict[str, float]:
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    xs = [(eval_obj.matrix_world @ v.co).x for v in mesh.vertices]
    ys = [(eval_obj.matrix_world @ v.co).y for v in mesh.vertices]
    zs = [(eval_obj.matrix_world @ v.co).z for v in mesh.vertices]
    eval_obj.to_mesh_clear()
    return {
        "min_x": round(min(xs), 4),
        "max_x": round(max(xs), 4),
        "min_y": round(min(ys), 4),
        "max_y": round(max(ys), 4),
        "min_z": round(min(zs), 4),
        "max_z": round(max(zs), 4),
        "width": round(max(xs) - min(xs), 4),
        "depth": round(max(ys) - min(ys), 4),
        "height": round(max(zs) - min(zs), 4),
    }


def export_character_glb(arm_obj: bpy.types.Object, mesh_obj: bpy.types.Object, glb_path: Path) -> int:
    glb_path.parent.mkdir(parents=True, exist_ok=True)
    # Temporarily disable Geometry Nodes modifiers on all mesh & CURVES objects during glTF bone bake (50x faster!)
    disabled_mods = []
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVES"):
            for m in o.modifiers:
                if m.type == "NODES":
                    disabled_mods.append((m, m.show_viewport, m.show_render))
                    m.show_viewport = False
                    m.show_render = False
    try:
        bpy.ops.object.select_all(action="DESELECT")
        arm_obj.select_set(True)
        mesh_obj.select_set(True)
        bpy.context.view_layer.objects.active = arm_obj
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            use_selection=True,
            export_skins=True,
            export_morph=True,
            export_animations=True,
            export_materials="EXPORT",
        )
    finally:
        for m, sv, sr in disabled_mods:
            m.show_viewport = sv
            m.show_render = sr
    return glb_path.stat().st_size


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_single_character_master(char_kind: str, tex_dir: Path, blend_out: Path, glb_out: Path) -> Dict:
    reset_scene()
    mats = create_calibrated_materials(tex_dir)
    engine = configure_render_defaults()
    setup_studio_environment()

    if char_kind == "girl":
        arm = build_blue_girl_armature()
        mesh_obj, _ = build_blue_girl_highcraft(mats)
        bind_mesh_to_armature(mesh_obj, arm)
        add_blue_girl_yarn_fuzz(mesh_obj, arm, mats["blue_yarn_fuzz"])
        setup_d_look_120f_action(girl_arm=arm, girl_mesh=mesh_obj)
    else:
        arm = build_pink_cat_armature()
        mesh_obj, _ = build_pink_cat_highcraft(mats)
        bind_mesh_to_armature(mesh_obj, arm)
        add_pink_cat_gn_fur_groom(mesh_obj, arm, mats["pink_fur_strand"])
        setup_d_look_120f_action(cat_arm=arm, cat_mesh=mesh_obj)

    setup_studio_cameras(duo_mode=False)
    bpy.context.scene.frame_set(0)
    bounds = measure_world_bounds(mesh_obj)
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))
    glb_bytes = export_character_glb(arm, mesh_obj, glb_out)
    return {
        "blend": str(blend_out),
        "glb": str(glb_out),
        "glb_bytes": glb_bytes,
        "engine": engine,
        "bones": [bn.name for bn in arm.data.bones],
        "shape_keys": [k.name for k in mesh_obj.data.shape_keys.key_blocks],
        "bounds_rest": bounds,
    }


def build_dual_ip_studio(tex_dir: Path, blend_out: Path) -> Dict:
    reset_scene()
    mats = create_calibrated_materials(tex_dir)
    engine = configure_render_defaults()
    setup_studio_environment()

    g_arm = build_blue_girl_armature()
    g_mesh, _ = build_blue_girl_highcraft(mats)
    bind_mesh_to_armature(g_mesh, g_arm)
    add_blue_girl_yarn_fuzz(g_mesh, g_arm, mats["blue_yarn_fuzz"])

    c_arm = build_pink_cat_armature()
    c_mesh, _ = build_pink_cat_highcraft(mats)
    bind_mesh_to_armature(c_mesh, c_arm)
    add_pink_cat_gn_fur_groom(c_mesh, c_arm, mats["pink_fur_strand"])

    g_arm.location = DUO_GIRL_POS.copy()
    c_arm.location = DUO_CAT_POS.copy()

    setup_studio_cameras(duo_mode=True)
    action = setup_d_look_120f_action(girl_arm=g_arm, girl_mesh=g_mesh, cat_arm=c_arm, cat_mesh=c_mesh)

    bpy.context.scene.frame_set(0)
    g_bounds = measure_world_bounds(g_mesh)
    c_bounds = measure_world_bounds(c_mesh)
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    blend_out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))
    return {
        "blend": str(blend_out),
        "engine": engine,
        "action": action.name,
        "action_slots": [(s.identifier, s.target_id_type) for s in action.slots],
        "cameras": [c for c in STUDIO_CAMERAS if c in bpy.data.objects],
        "girl_bounds_duo": g_bounds,
        "cat_bounds_duo": c_bounds,
        "height_ratio": round(c_bounds["height"] / max(1e-6, g_bounds["height"]), 4),
    }


def render_lookdev_preview(out_dir: Path, samples: int = 36) -> None:
    """Render quick high-craft Cycles Metal GPU lookdev shots (Girl Front/Back, Cat Front/Back, Duo Front)."""
    scene = bpy.context.scene
    scene.frame_set(0)
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = samples

    g_mesh = bpy.data.objects["BlueGirl_Mesh"]
    c_mesh = bpy.data.objects["PinkCat_Mesh"]
    g_fuzz = bpy.data.objects.get("BlueGirl_Fuzz")
    c_fur = bpy.data.objects.get("PinkCat_Fur")

    for name, loc, tgt in (
        ("Cam_Lookdev_G_Front", Vector((DUO_GIRL_POS.x, -2.35, 0.50)), Vector((DUO_GIRL_POS.x, 0.0, 0.50))),
        ("Cam_Lookdev_G_Back", Vector((DUO_GIRL_POS.x, 2.35, 0.50)), Vector((DUO_GIRL_POS.x, 0.0, 0.50))),
        ("Cam_Lookdev_G_Face", Vector((DUO_GIRL_POS.x, -1.25, 0.57)), Vector((DUO_GIRL_POS.x, -0.05, 0.57))),
        ("Cam_Lookdev_C_Front", Vector((DUO_CAT_POS.x, -1.70, 0.30)), Vector((DUO_CAT_POS.x, 0.0, 0.30))),
        ("Cam_Lookdev_C_Back", Vector((DUO_CAT_POS.x, 1.70, 0.30)), Vector((DUO_CAT_POS.x, 0.0, 0.30))),
    ):
        cd = bpy.data.cameras.new(name)
        cd.lens = 82.0
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        aim_object_at(co, tgt)
        bpy.context.collection.objects.link(co)

    out_dir.mkdir(parents=True, exist_ok=True)
    shots = [
        ("lookdev_duo_front.png", "Cam_Front", False, False),
        ("lookdev_g_front.png", "Cam_Lookdev_G_Front", False, True),
        ("lookdev_g_face.png", "Cam_Lookdev_G_Face", False, True),
        ("lookdev_g_back.png", "Cam_Lookdev_G_Back", False, True),
        ("lookdev_c_front.png", "Cam_Lookdev_C_Front", True, False),
        ("lookdev_c_back.png", "Cam_Lookdev_C_Back", True, False),
    ]
    for fname, cname, hide_g, hide_c in shots:
        g_mesh.hide_render = hide_g
        if g_fuzz:
            g_fuzz.hide_render = hide_g
        c_mesh.hide_render = hide_c
        if c_fur:
            c_fur.hide_render = hide_c
        scene.camera = bpy.data.objects[cname]
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
    g_mesh.hide_render = False
    c_mesh.hide_render = False
    if g_fuzz:
        g_fuzz.hide_render = False
    if c_fur:
        c_fur.hide_render = False


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    default_out = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description="Dual-IP High-Craft Blender 5.2.3 Pipeline v2.0")
    ap.add_argument("--output-dir", type=str, default=str(default_out))
    ap.add_argument("--textures-dir", type=str, default=str(DEFAULT_TEX_DIR))
    ap.add_argument("--lookdev-only", action="store_true", help="Build Duo studio + render 6 lookdev comparison stills")
    ap.add_argument("--lookdev-samples", type=int, default=36)
    ap.add_argument("--proxy", action="store_true", help="Kept for CLI backward compatibility (v2.0 always builds high-craft)")
    return ap.parse_args(argv)


def main() -> None:
    args = parse_args()
    out_dir = Path(args.output_dir).resolve()
    tex_dir = Path(args.textures_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.lookdev_only:
        studio_info = build_dual_ip_studio(tex_dir, out_dir / "DualIP_Studio_v2_lookdev.blend")
        render_lookdev_preview(out_dir / "lookdev", samples=args.lookdev_samples)
        print("LOOKDEV_INFO:", json.dumps(studio_info, ensure_ascii=False, indent=2))
        return

    g_info = build_single_character_master(
        "girl", tex_dir, out_dir / "BlueGirl_Master_v1.0.blend", out_dir / "export" / "BlueGirl_v1.0.glb"
    )
    c_info = build_single_character_master(
        "cat", tex_dir, out_dir / "PinkCat_Master_v1.0.blend", out_dir / "export" / "PinkCat_v1.0.glb"
    )
    studio_info = build_dual_ip_studio(tex_dir, out_dir / "DualIP_Studio_v1.0.blend")

    report = {
        "pipeline_version": "2.0_highcraft_flow_blender",
        "blender_version": bpy.app.version_string,
        "girl": g_info,
        "cat": c_info,
        "studio": studio_info,
    }
    rep_p = out_dir / "renders" / "rig_build_report.json"
    rep_p.parent.mkdir(parents=True, exist_ok=True)
    rep_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("RIG_BUILD_DONE:", json.dumps(report["studio"], ensure_ascii=False))


if __name__ == "__main__":
    main()
