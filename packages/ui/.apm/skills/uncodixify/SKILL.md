---
name: uncodixify
description: Guides UI design away from generic AI aesthetic patterns ("Codex UI") toward human-designed, functional interfaces inspired by Linear, Raycast, Stripe, and GitHub. Use when building any UI, web interface, dashboard, component, or canvas — especially when the user asks for beautiful, professional, or non-generic UI, or when generating HTML/CSS/React UI from scratch.
---

# Uncodixify

Build plain, functional interfaces with the established patterns of Linear, Raycast, Stripe and GitHub. The product's existing design system, colours and fonts come first. Otherwise, use these preferences unless the user asks for something else.

## Style

- **Colour:** dark, muted tones rather than blue. No blue-black and cyan SaaS look, gradients, glows, blur or glass.
- **Type:** one deliberately chosen sans-serif, 14–16px body. Not `Inter`, `Roboto`, `Arial`, `Segoe UI`, `Trebuchet MS` or a default font stack.
- **Shape:** radius at most 12px on cards and 10px on buttons, 1px subtle borders, shadows at most `0 2px 8px rgba(0,0,0,0.1)`. No pills.
- **Spacing:** 4/8/12/16/24/32px scale, containers 1200–1400px wide. No overpadding.
- **Motion:** 100–200ms, opacity and colour only. No transforms on hover.

## Colours

Priority order — do not skip steps:

1. **Use existing project colours** if provided (search a few source files first).
2. If no palette exists, **pick one from the tables below** (choose randomly, not always the first).
3. **Do not invent random colour combinations** unless explicitly requested.

### Dark Palettes

| Palette         | Background | Surface   | Primary   | Secondary | Accent    | Text      |
| --------------- | ---------- | --------- | --------- | --------- | --------- | --------- |
| Carbon Elegance | `#121212`  | `#1e1e1e` | `#bb86fc` | `#03dac6` | `#cf6679` | `#e1e1e1` |
| Charcoal Studio | `#1c1c1e`  | `#2c2c2e` | `#0a84ff` | `#5e5ce6` | `#ff375f` | `#f2f2f7` |
| Graphite Pro    | `#18181b`  | `#27272a` | `#a855f7` | `#ec4899` | `#14b8a6` | `#fafafa` |
| Twilight Mist   | `#1a1625`  | `#2d2438` | `#9d7cd8` | `#7aa2f7` | `#ff9e64` | `#dcd7e8` |

### Light Palettes

| Palette         | Background | Surface   | Primary   | Secondary | Accent    | Text      |
| --------------- | ---------- | --------- | --------- | --------- | --------- | --------- |
| Cloud Canvas    | `#fafafa`  | `#ffffff` | `#2563eb` | `#7c3aed` | `#dc2626` | `#0f172a` |
| Pearl Minimal   | `#f8f9fa`  | `#ffffff` | `#0066cc` | `#6610f2` | `#ff6b35` | `#212529` |
| Ivory Studio    | `#f5f5f4`  | `#fafaf9` | `#0891b2` | `#06b6d4` | `#f59e0b` | `#1c1917` |
| Linen Soft      | `#fef7f0`  | `#fffbf5` | `#d97706` | `#ea580c` | `#0284c7` | `#292524` |
| Porcelain Clean | `#f9fafb`  | `#ffffff` | `#4f46e5` | `#8b5cf6` | `#ec4899` | `#111827` |
| Cream Elegance  | `#fefce8`  | `#fefce8` | `#65a30d` | `#84cc16` | `#f97316` | `#365314` |
| Arctic Breeze   | `#f0f9ff`  | `#f8fafc` | `#0284c7` | `#0ea5e9` | `#f43f5e` | `#0c4a6e` |
| Alabaster Pure  | `#fcfcfc`  | `#ffffff` | `#1d4ed8` | `#2563eb` | `#dc2626` | `#1e293b` |
| Sand Warm       | `#faf8f5`  | `#ffffff` | `#b45309` | `#d97706` | `#059669` | `#451a03` |
| Frost Bright    | `#f1f5f9`  | `#f8fafc` | `#0f766e` | `#14b8a6` | `#e11d48` | `#0f172a` |

## Components

- **Sidebars:** only when the information architecture needs one. 240–260px, solid, flush to the edge, with a plain right border.
- **Headers:** plain `h1`/`h2`. No eyebrow labels, uppercase or slogans.
- **Forms:** labels above fields.
- **Tabs:** underline or border indicator.
- **Tables:** left-aligned, no zebra striping, no badge on every row's status.
- **Panels:** one panel style, not nested variants.

## Leave out

- Metric-card grids as the first instinct, coloured trend indicators, and charts that only fill space.
- Hero sections inside internal tools.
- Text that explains what the UI does, "Live" badges in navigation, and footers about the page itself.
