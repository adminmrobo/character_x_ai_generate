# Sia, Lab Intern · Player 2 - Game Character Asset Specification

**Asset Name:** CH_Sia_Intern  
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

**Name:** Sia  
**Role:** Lab Intern · Player 2  
**Appearance:**
- Adult lab intern in her twenties
- Long straight jet-black hair
- No hair accessories
- Gray eyes
- Small silver stud earrings

**Outfit:**
- Charcoal-black long-sleeved ankle-length maid dress
- Large gray bow at the collar
- Long white frilled apron
- White cuffs
- Black low-heeled strap shoes
- Glowing silver ink-drop emblem

---

## 2. Color Palette

| Name | Role | Hex | Usage |
|---|---|---|---|
| **Ink Black** | Primary | #1A1A1F | 머리카락, 드레스 |
| **Charcoal** | Secondary | #3D3D52 | 드레스 음영 |
| **Apron White** | Accent | #F5F5F5 | 앞치마, 소맷부리 |
| **Silver** | Detail | #C0C6D0 | 귀걸이, 이펙트 |

**Additional Colors:**
- **Eye Gray:** #7A8090 - 눈동자
- **Bow Gray:** #9A9AA8 - 옷깃 리본
- **Emissive Silver-Blue:** #CFE3FF - 먹물 표식·기술 발광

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
| Front | `01_Sia_TPose_Front.png` | T-Pose front view, wireframe overlay |
| Back | `02_Sia_TPose_Back.png` | T-Pose back view, wireframe overlay |
| Side (Left) | `03_Sia_TPose_Side.png` | T-Pose side view, wireframe overlay |

---

## 5. Modular Outfit Assets

| Part ID | Asset Name | Description | Physics |
|---|---|---|---|
| A01 | Main Outfit | Ankle-length maid dress with collar bow | None (Static) |
| A02 | Outer Layer | Long white frilled apron, cloth-sim ready | **Cloth Simulation** |
| A03 | Sleeves | Black sleeves with white cuffs, separate mesh | None (Static with blendshapes) |
| A04 | Shoes | Black low-heeled strap shoes | None (Static) |
| A05 | Accessory | Silver ink-drop emblem (emissive map) | **Emissive Glow** |

---

## 6. PBR Texture Maps

| Map Type | Korean Label | Filename | Description |
|---|---|---|---|
| Albedo / Diffuse | 알베도 / 확산 | T_Sia_Albedo.png | Base color information |
| Normal | 노멀 | T_Sia_Normal.png | Surface bump details |
| Roughness | 거칠기 | T_Sia_Roughness.png | Surface smoothness |
| Metallic | 금속 | T_Sia_Metallic.png | Metal/non-metal mask |
| Emissive | 발광 | T_Sia_Emissive.png | Self-illuminating areas |
| Ambient Occlusion | 앰비언트 오클루전 | T_Sia_AO.png | Ambient shadowing |

**Channel Packing:**
- **MRA Map:** R = Metallic, G = Roughness, B = AO
- **Combined File:** T_Sia_MRA.png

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
| VFX_01 | Ink Orb | Particle System | Glowing energy particle orb in the effect colors |
| VFX_02 | Skill_Ink-LineStrike | Particle System | Ink-Line Strike — one huge sweeping wave of black ink with silver splashes |
| VFX_03 | Ultimate Burst | Particle System | Large glowing magic circle with floating particles |
| UI_01 | Ink Symbol | UI Icon | Flat element icon |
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
| Dress | 드레스 UV | Center (largest) | 25 px/cm |
| Sleeves | 소매 UV | Center left | 22 px/cm |
| Apron | 앞치마 UV | Right area | 18 px/cm |
| Shoes | 구두 UV | Bottom area | 20 px/cm |
| Accessories | 장신구 UV | Lower left | 25 px/cm |

---

## 11. File Naming Convention

```
Character Models:
  CH_Sia.fbx
  CH_Sia_LOD0.fbx
  CH_Sia_LOD1.fbx
  CH_Sia_LOD2.fbx

Texture Maps:
  T_Sia_Albedo.png
  T_Sia_Normal.png
  T_Sia_Roughness.png
  T_Sia_Metallic.png
  T_Sia_Emissive.png
  T_Sia_AO.png
  T_Sia_MRA.png (Packed)

Animations:
  A_Sia_Idle.fbx
  A_Sia_Walk.fbx
  A_Sia_Run.fbx
  A_Sia_Combat_Cast.fbx
  A_Sia_Interaction_Read.fbx
  A_Sia_Emote_Smile.fbx
  A_Sia_Emote_Focus.fbx

VFX Assets:
  VFX_Sia_InkOrb.prefab
  VFX_Sia_Skill.prefab
  VFX_Sia_UltimateBurst.prefab

UI Icons:
  UI_Ink_Symbol.png
  UI_Sia_Skill_Icon_Set.png
```

---

## 12. Deliverables List

| # | Korean Filename | English Filename | Content |
|---|---|---|---|
| 1 | 시아_T포즈_정면.png | 01_Sia_TPose_Front.png | T-Pose front view, wireframe overlay |
| 2 | 시아_T포즈_후면.png | 02_Sia_TPose_Back.png | T-Pose back view, wireframe overlay |
| 3 | 시아_T포즈_측면.png | 03_Sia_TPose_Side.png | T-Pose side view, wireframe overlay |
| 4 | 시아_모듈러_의상_에셋.png | 04_Sia_Modular_Outfit_Assets.png | 5-part modular outfit breakdown |
| 5 | 시아_PBR_텍스처_맵.png | 05_Sia_PBR_Texture_Maps.png | PBR 5-channel texture map samples |
| 6 | 시아_애니메이션_키프레임.png | 06_Sia_Animation_Keyframe_Preview.png | 6 animation state keyframes |
| 7 | 시아_VFX_에셋.png | 07_Sia_VFX_Assets.png | Particle effects & UI icon set |
| 8 | 시아_LOD_비교.png | 08_Sia_LOD_Comparison.png | High/Med/Low LOD comparison |
| 9 | 시아_UV_레이아웃.png | 09_Sia_UV_Layout.png | UV island layout overview |
| 10 | 시아_최종_프레젠테이션_시트.png | 10_Sia_Final_Presentation_Sheet.png | Final integrated presentation sheet |
| 11 | 시아_에셋_스펙_문서.md | Sia_Asset_Spec_Document.md | **Korean specification document** |
| 12 | (This file) | Sia_Asset_Spec_Document_EN.md | **English specification document** |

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
