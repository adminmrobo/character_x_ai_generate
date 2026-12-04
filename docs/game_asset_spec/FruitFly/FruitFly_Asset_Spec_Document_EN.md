# FruitFly, Fruit Fly Researcher · Villain 1 - Game Character Asset Specification

**Asset Name:** CH_FruitFly_Villain  
**Version:** v1.0  
**Date:** 2026-12-04  
**Engine Compatibility:** Unity 2022+, Unreal Engine 5+  
**Texture Resolution:** 4K (4096x4096)  
**Shader:** Cel-Shaded / Toon Shader with PBR blend

---

## Table of Contents
1. Character Overview
2. Color Palette
3. Technical Specifications
4. Model Views
5. Modular Outfit Assets
6. PBR Texture Maps
7. Animation Set
8. VFX Assets
9. LOD Specifications
10. UV Layout
11. File Naming Convention
12. Deliverables List

---

## 1. Character Overview

**Name:** FruitFly  
**Role:** Fruit Fly Researcher · Villain 1  
**Appearance:**
- Tiny cartoon fruit fly
- Large red compound eyes
- Retro dark blue helmet with a yellow-white stripe
- Colorful dangling cables
- Translucent wings

**Outfit:**
- Tiny white lab coat
- Two translucent wings
- Colorful cables
- Dark blue helmet
- Glowing red compound-eye visor

---

## 2. Color Palette

| Name | Role | Hex | Usage |
|---|---|---|---|
| **Helmet Navy** | Primary | #24345F | 헬멧 |
| **Eye Red** | Secondary | #D8322E | 겹눈 |
| **Coat White** | Accent | #F2F2F2 | 실험복 |
| **Cable Teal** | Detail | #19C7B5 | 케이블, 이펙트 |

**Additional Colors:**
- **Stripe Yellow:** #F3D58A - 헬멧 줄
- **Wing Clear:** #DDE8F0 - 날개(알파)
- **Emissive Red:** #FF3B3B - 겹눈 스캐너 발광

---

## 3. Technical Specifications

| Item | Specification |
|---|---|
| Polygon Count (HIGH_POLY) | ~50,000 tris |
| Polygon Count (MEDIUM_POLY) | ~20,000 tris |
| Polygon Count (LOW_POLY) | ~5,000 tris |
| Texture Resolution | 4096x4096 (4K) |
| Texture Format | PNG (lossless), TGA (with alpha) |
| Rigging Pose | T-Pose (rigging-ready) |
| Skeleton | Generic (insect rig: 4 limbs + 2 wings + cable chains) |
| UV Channels | UV0 = Main texture, UV1 = Lightmap |
| Model Format | FBX (2018), OBJ (reference) |
| Shader | Cel-Shaded Toon + PBR hybrid |
| LOD Group | LOD0 / LOD1 / LOD2 + Mobile |

---

## 4. Model Views

| View Type | Filename | Description |
|---|---|---|
| Front | `01_FruitFly_TPose_Front.png` | T-Pose front view, wireframe overlay |
| Back | `02_FruitFly_TPose_Back.png` | T-Pose back view, wireframe overlay |
| Side (Left) | `03_FruitFly_TPose_Side.png` | T-Pose side view, wireframe overlay |

---

## 5. Modular Outfit Assets

| Part ID | Asset Name | Description | Physics |
|---|---|---|---|
| A01 | Main Outfit | Tiny white lab coat | None (Static) |
| A02 | Wings | Two translucent wings, physics-sim ready | **Physics Simulation** |
| A03 | Cables | Colorful cables, separate mesh | **Bone-chain Sway** |
| A04 | Helmet | Dark blue helmet with yellow-white stripe | None (Static) |
| A05 | Accessory | Red compound-eye visor (emissive map) | **Emissive Glow** |

---

## 6. PBR Texture Maps

| Map Type | Korean Label | Filename | Description |
|---|---|---|---|
| Albedo / Diffuse | 알베도 / 확산 | T_FruitFly_Albedo.png | Base color information |
| Normal | 노멀 | T_FruitFly_Normal.png | Surface bump details |
| Roughness | 거칠기 | T_FruitFly_Roughness.png | Surface smoothness |
| Metallic | 금속 | T_FruitFly_Metallic.png | Metal/non-metal mask |
| Emissive | 발광 | T_FruitFly_Emissive.png | Self-illuminating areas |
| Ambient Occlusion | 앰비언트 오클루전 | T_FruitFly_AO.png | Ambient shadowing |

**Channel Packing:**
- **MRA Map:** R = Metallic, G = Roughness, B = AO
- **Combined File:** T_FruitFly_MRA.png

---

## 7. Animation Set

| State ID | State Name | Type | Description |
|---|---|---|---|
| ANIM_01 | Idle | Loop | Relaxed breathing pose, a few sparkles in the effect colors |
| ANIM_02 | Walk | Loop | Smooth walking cycle |
| ANIM_03 | Run | Loop | Dynamic running cycle, hair and clothes flow |
| ANIM_04 | Combat_Cast | One-shot | Gathering skill energy in the hands |
| ANIM_05 | Interaction_Read | Loop | Sitting and reading a sketchbook, curious face |
| ANIM_06 | Emote_Smile | One-shot | Smiling expression (bust close-up) |
| ANIM_07 | Emote_Focus | Loop | Focused expression with softly glowing eyes |

---

## 8. VFX Assets

| Asset ID | Asset Name | Type | Description |
|---|---|---|---|
| VFX_01 | Scan Orb | Particle System | Glowing energy particle orb in the effect colors |
| VFX_02 | Skill_Compound-EyeScanner_CableRampage | Particle System | Compound-Eye Scanner · Cable Rampage — a red scanning grid from its compound eyes and whipping colorful cables with green sparks |
| VFX_03 | Ultimate Burst | Particle System | Large glowing magic circle with floating particles |
| UI_01 | Scan Symbol | UI Icon | Flat element icon |
| UI_02 | Skill Icon Set | UI Icon | Skill/Burst/Passive icons (flat design) |

---

## 9. LOD Specifications

| LOD Level | Polygon Count | Distance | Notes |
|---|---|---|---|
| **LOD0 (High)** | ~50,000 tris | 0-5m | Full detail, close-up |
| **LOD1 (Medium)** | ~20,000 tris | 5-15m | Merged details |
| **LOD2 (Low)** | ~5,000 tris | 15-30m | Simplified silhouette |
| **Mobile LOD** | ~5,000 tris | All distances | Mobile optimized |

---

## 10. UV Layout

| UV Section | Korean Label | UV Space | Texel Density |
|---|---|---|---|
| Helmet | 헬멧 UV | Top area | 20 px/cm |
| Body | 몸통 UV | Upper center | 25 px/cm |
| Lab Coat | 실험복 UV | Center (largest) | 25 px/cm |
| Cables | 케이블 UV | Center left | 22 px/cm |
| Wings | 날개 UV | Right area | 18 px/cm |
| Legs | 다리 UV | Bottom area | 20 px/cm |
| Eye Visor | 겹눈 바이저 UV | Lower left | 25 px/cm |

---

## 11. File Naming Convention

```
Character Models:
  CH_FruitFly.fbx
  CH_FruitFly_LOD0.fbx
  CH_FruitFly_LOD1.fbx
  CH_FruitFly_LOD2.fbx

Texture Maps:
  T_FruitFly_Albedo.png
  T_FruitFly_Normal.png
  T_FruitFly_Roughness.png
  T_FruitFly_Metallic.png
  T_FruitFly_Emissive.png
  T_FruitFly_AO.png
  T_FruitFly_MRA.png (Packed)

Animations:
  A_FruitFly_Idle.fbx
  A_FruitFly_Walk.fbx
  A_FruitFly_Run.fbx
  A_FruitFly_Combat_Cast.fbx
  A_FruitFly_Interaction_Read.fbx
  A_FruitFly_Emote_Smile.fbx
  A_FruitFly_Emote_Focus.fbx

VFX Assets:
  VFX_FruitFly_ScanOrb.prefab
  VFX_FruitFly_Skill.prefab
  VFX_FruitFly_UltimateBurst.prefab

UI Icons:
  UI_Scan_Symbol.png
  UI_FruitFly_Skill_Icon_Set.png
```

---

## 12. Deliverables List

| # | Korean Filename | English Filename | Content |
|---|---|---|---|
| 1 | 초파리_T포즈_정면.png | 01_FruitFly_TPose_Front.png | T-Pose front view, wireframe overlay |
| 2 | 초파리_T포즈_후면.png | 02_FruitFly_TPose_Back.png | T-Pose back view, wireframe overlay |
| 3 | 초파리_T포즈_측면.png | 03_FruitFly_TPose_Side.png | T-Pose side view, wireframe overlay |
| 4 | 초파리_모듈러_의상_에셋.png | 04_FruitFly_Modular_Outfit_Assets.png | 5-part modular outfit breakdown |
| 5 | 초파리_PBR_텍스처_맵.png | 05_FruitFly_PBR_Texture_Maps.png | PBR 5-channel texture map samples |
| 6 | 초파리_애니메이션_키프레임.png | 06_FruitFly_Animation_Keyframe_Preview.png | 6 animation state keyframes |
| 7 | 초파리_VFX_에셋.png | 07_FruitFly_VFX_Assets.png | Particle effects & UI icon set |
| 8 | 초파리_LOD_비교.png | 08_FruitFly_LOD_Comparison.png | High/Med/Low LOD comparison |
| 9 | 초파리_UV_레이아웃.png | 09_FruitFly_UV_Layout.png | UV island layout overview |
| 10 | 초파리_최종_프레젠테이션_시트.png | 10_FruitFly_Final_Presentation_Sheet.png | Final integrated presentation sheet |
| 11 | 초파리_에셋_스펙_문서.md | FruitFly_Asset_Spec_Document.md | **Korean specification document** |
| 12 | (This file) | FruitFly_Asset_Spec_Document_EN.md | **English specification document** |

---

## Notes

- All textures are **sharp with no blurring**
- Rendered under **consistent lighting** conditions
- **No texture bleeding** - clean UV boundaries
- Maintains **stylized anime look** - not photorealistic
- **Accurate proportions** with no distorted limbs
- **Rigging-ready T-pose** provided
- Emissive map is used for glow effects when skill energy is charged
- Wings is a **separated mesh** for cloth/physics simulation support
- Images 01-10 are **explanatory pictures** made with the GPT image API, not real 3D model files. They contain no text; label areas are left as empty bars
- Polygon counts, distances and texel densities are **example values**
- All human characters are adults (the Fruit Fly is an object character). The structure follows an example game-asset spec; the original character design in that example is not used

---

*Document Date: 2026-12-04*  
*Author: Ahn Sangsun (CEO, M-Robo Inc.)*  
*Engine: Unity / Unreal Engine Compatible*
