# Moa, Lab Intern · Player 3 - Game Character Asset Specification

**Asset Name:** CH_Moa_Intern  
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

**Name:** Moa  
**Role:** Lab Intern · Player 3  
**Appearance:**
- Adult lab intern in her twenties
- Long ash-beige wavy hair
- One white frilled headband
- One white ribbon over her **left** ear
- Amber eyes

**Outfit:**
- White blouse with a red and navy plaid bow tie
- Camel knit cardigan
- White frilled apron
- Long navy skirt
- Brown loafers
- Headband and ribbon that glow soft gold

---

## 2. Color Palette

| Name | Role | Hex | Usage |
|---|---|---|---|
| **Ash Beige** | Primary | #CDB59A | 머리카락 |
| **Camel** | Secondary | #B8864B | 카디건 |
| **Navy** | Accent | #2A3550 | 치마, 체크 |
| **Frill White** | Detail | #F8F6F0 | 블라우스, 앞치마, 리본 |

**Additional Colors:**
- **Eye Amber:** #C98A2E - 눈동자
- **Plaid Red:** #A33A3A - 나비넥타이
- **Emissive Gold:** #FFD66B - 리본·기술 발광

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
| Skeleton | Humanoid (Unity), UE5 Mannequin compatible |
| UV Channels | UV0 = Main texture, UV1 = Lightmap |
| Model Format | FBX (2018), OBJ (reference) |
| Shader | Cel-Shaded Toon + PBR hybrid |
| LOD Group | LOD0 / LOD1 / LOD2 + Mobile |

---

## 4. Model Views

| View Type | Filename | Description |
|---|---|---|
| Front | `01_Moa_TPose_Front.png` | T-Pose front view, wireframe overlay |
| Back | `02_Moa_TPose_Back.png` | T-Pose back view, wireframe overlay |
| Side (Left) | `03_Moa_TPose_Side.png` | T-Pose side view, wireframe overlay |

---

## 5. Modular Outfit Assets

| Part ID | Asset Name | Description | Physics |
|---|---|---|---|
| A01 | Main Outfit | White blouse, plaid bow tie and long navy skirt | None (Static) |
| A02 | Outer Layer | White frilled apron, cloth-sim ready | **Cloth Simulation** |
| A03 | Sleeves | Camel knit cardigan sleeves, separate mesh | None (Static with blendshapes) |
| A04 | Shoes | Brown loafers | None (Static) |
| A05 | Accessory | White frilled headband and left-side ribbon (emissive map) | **Emissive Glow** |

---

## 6. PBR Texture Maps

| Map Type | Korean Label | Filename | Description |
|---|---|---|---|
| Albedo / Diffuse | 알베도 / 확산 | T_Moa_Albedo.png | Base color information |
| Normal | 노멀 | T_Moa_Normal.png | Surface bump details |
| Roughness | 거칠기 | T_Moa_Roughness.png | Surface smoothness |
| Metallic | 금속 | T_Moa_Metallic.png | Metal/non-metal mask |
| Emissive | 발광 | T_Moa_Emissive.png | Self-illuminating areas |
| Ambient Occlusion | 앰비언트 오클루전 | T_Moa_AO.png | Ambient shadowing |

**Channel Packing:**
- **MRA Map:** R = Metallic, G = Roughness, B = AO
- **Combined File:** T_Moa_MRA.png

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
| VFX_01 | Ribbon Orb | Particle System | Glowing energy particle orb in the effect colors |
| VFX_02 | Skill_RibbonStorm | Particle System | Ribbon Storm — a storm of white ribbons and lace frills with warm golden light |
| VFX_03 | Ultimate Burst | Particle System | Large glowing magic circle with floating particles |
| UI_01 | Ribbon Symbol | UI Icon | Flat element icon |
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
| Hair | 머리카락 UV | Top area | 20 px/cm |
| Body | 얼굴·몸 UV | Upper center | 25 px/cm |
| Blouse & Skirt | 블라우스·치마 UV | Center (largest) | 25 px/cm |
| Cardigan Sleeves | 카디건 소매 UV | Center left | 22 px/cm |
| Apron | 앞치마 UV | Right area | 18 px/cm |
| Loafers | 로퍼 UV | Bottom area | 20 px/cm |
| Headband & Ribbon | 머리띠·리본 UV | Lower left | 25 px/cm |

---

## 11. File Naming Convention

```
Character Models:
  CH_Moa.fbx
  CH_Moa_LOD0.fbx
  CH_Moa_LOD1.fbx
  CH_Moa_LOD2.fbx

Texture Maps:
  T_Moa_Albedo.png
  T_Moa_Normal.png
  T_Moa_Roughness.png
  T_Moa_Metallic.png
  T_Moa_Emissive.png
  T_Moa_AO.png
  T_Moa_MRA.png (Packed)

Animations:
  A_Moa_Idle.fbx
  A_Moa_Walk.fbx
  A_Moa_Run.fbx
  A_Moa_Combat_Cast.fbx
  A_Moa_Interaction_Read.fbx
  A_Moa_Emote_Smile.fbx
  A_Moa_Emote_Focus.fbx

VFX Assets:
  VFX_Moa_RibbonOrb.prefab
  VFX_Moa_Skill.prefab
  VFX_Moa_UltimateBurst.prefab

UI Icons:
  UI_Ribbon_Symbol.png
  UI_Moa_Skill_Icon_Set.png
```

---

## 12. Deliverables List

| # | Korean Filename | English Filename | Content |
|---|---|---|---|
| 1 | 모아_T포즈_정면.png | 01_Moa_TPose_Front.png | T-Pose front view, wireframe overlay |
| 2 | 모아_T포즈_후면.png | 02_Moa_TPose_Back.png | T-Pose back view, wireframe overlay |
| 3 | 모아_T포즈_측면.png | 03_Moa_TPose_Side.png | T-Pose side view, wireframe overlay |
| 4 | 모아_모듈러_의상_에셋.png | 04_Moa_Modular_Outfit_Assets.png | 5-part modular outfit breakdown |
| 5 | 모아_PBR_텍스처_맵.png | 05_Moa_PBR_Texture_Maps.png | PBR 5-channel texture map samples |
| 6 | 모아_애니메이션_키프레임.png | 06_Moa_Animation_Keyframe_Preview.png | 6 animation state keyframes |
| 7 | 모아_VFX_에셋.png | 07_Moa_VFX_Assets.png | Particle effects & UI icon set |
| 8 | 모아_LOD_비교.png | 08_Moa_LOD_Comparison.png | High/Med/Low LOD comparison |
| 9 | 모아_UV_레이아웃.png | 09_Moa_UV_Layout.png | UV island layout overview |
| 10 | 모아_최종_프레젠테이션_시트.png | 10_Moa_Final_Presentation_Sheet.png | Final integrated presentation sheet |
| 11 | 모아_에셋_스펙_문서.md | Moa_Asset_Spec_Document.md | **Korean specification document** |
| 12 | (This file) | Moa_Asset_Spec_Document_EN.md | **English specification document** |

---

## Notes

- All textures are **sharp with no blurring**
- Rendered under **consistent lighting** conditions
- **No texture bleeding** - clean UV boundaries
- Maintains **stylized anime look** - not photorealistic
- **Accurate proportions** with no distorted limbs
- **Rigging-ready T-pose** provided
- Emissive map is used for glow effects when skill energy is charged
- Outer Layer is a **separated mesh** for cloth/physics simulation support
- Images 01-10 are **explanatory pictures** made with the GPT image API, not real 3D model files. They contain no text; label areas are left as empty bars
- Polygon counts, distances and texel densities are **example values**
- All human characters are adults (the Fruit Fly is an object character). The structure follows an example game-asset spec; the original character design in that example is not used

---

*Document Date: 2026-12-04*  
*Author: Ahn Sangsun (CEO, M-Robo Inc.)*  
*Engine: Unity / Unreal Engine Compatible*
