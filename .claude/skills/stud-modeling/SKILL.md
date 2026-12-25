---
name: stud-modeling
description: Step-by-step workflow for building stud-style Roblox models. Use when asked to model, build or polish a stud-style Roblox model, creature or prop.
---

# Stud-Style Roblox Model Workflow

When asked to build a stud-style Roblox model, creature, or prop, follow this exact multi-step pipeline:

## 1. Planning & Scale Setup
- Before placing parts, output a brief structural plan listing the sub-assemblies.
- Always ensure a standard Roblox character dummy (5 studs tall) is present in Workspace next to the build origin for scale comparison.

## 2. Geometry & Aesthetic Rules
- **Style:** Classic Roblox stud-style aesthetic. Apply flat `Studs` top surfaces (or your MaterialService stud variants) consistently.
- **Proportions:** Use bold, readable silhouettes—oversized heads, chunky limbs, and layered/tilted overlapping plates rather than thin, fragile strips.
- **Color & Glow:** Use a cohesive palette with **at most one** `Neon` glow color for eyes, cores, or accents.
- **Animation-Ready Hierarchy:** Group every articulated body part (e.g., `Head`, `Torso`, `LeftArm`, `RightArm`, `Tail`, `Wings`) into separate named sub-models with logical pivot points.

## 3. Self-Critique Loop (Mandatory)
- After the initial block-out, inspect the model from front, side, and 3/4 angles (via viewport screenshots/renders if available, or coordinate/bounding-box audits).
- Critique proportions, part intersections, and silhouette against the user's concept.
- Run at least 2–3 iterative polish passes to refine curves, overlapping plates, and symmetry before finishing.
