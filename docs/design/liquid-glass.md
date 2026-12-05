# Liquid Glass — design doctrine (Apple HIG, cited)

> Default design language for the Builder Scorecard dashboard: **Apple frosted glass
> (Liquid Glass) + Tokyo Night palette**. IA is `scripts/core/config.py` /
> `scripts/rendering/design_tokens.py`. This doc records the **cited Apple values** that
> govern how a *multi-metric readout* (the Builder Scorecard KPI cluster and the Raw-Data
> Snapshot cluster) is composed. Quotes/typography carry the `developer.apple.com` URL they
> came from. Numeric geometry that is a **UIKit/empirical convention** (not published as a
> literal at the cited URL) is marked **[derived]** — those drive thresholds, not HIG literals.

## 0. The gap this closes

Our design invariants measured **tokens** (`panel_pad >= 24` ⇒ "airy"). A single number floating
in a tall rounded card *passes* the padding token while being ~70% dead space — the AI tell the
owner flagged ("huge blocks around stuff … Apple designers and pros don't do this"). Tokens can't
catch it: the failure is a **pattern** failure (content-to-chrome + grouped composition), not
padding magnitude. This doc grounds a **pattern invariant** (`test_design_character.
test_metric_readout_is_grouped_not_giant_boxes`).

## 1. Grouped-list anatomy — the canonical Apple many-metrics readout

Apple presents N small metrics as **ONE rounded inset-grouped container of N compact rows**, not
one card per number (Settings, Battery, Health "Show All Data"). The row is the UIKit **"Value 1"**
cell: a leading label + a right-aligned trailing value on one line.

| Property | Value | Source |
|---|---|---|
| Group related items into one area via separator lines / background shapes | "Group related items… use negative space, background shapes, colors, materials, or separator lines to show when elements are related and to separate information into distinct areas." | https://developer.apple.com/design/human-interface-guidelines/layout |
| Grouped style separates groups with headers/footers/space | "the grouped style uses headers, footers, and additional space to separate groups of data" | https://developer.apple.com/design/human-interface-guidelines/lists-and-tables |
| Row = "Value 1" cell (label + trailing value, lighter font, one line) | UIKit "Value 1": left-aligned title + right-aligned subtitle in a lighter font on the same line | https://developer.apple.com/design/human-interface-guidelines/lists-and-tables |
| Inset-grouped = single rounded container around the rows | `.insetGrouped` — "inset with rounded corners", continuous background around the rows | https://developer.apple.com/documentation/uikit/uitableviewstyle/uitableviewstyleinsetgrouped |
| Standard single-line row height | **44pt** **[derived: this URL publishes 44pt as the comfortable touch target, used here as the row height]** | https://developer.apple.com/design/human-interface-guidelines/layout |
| Two-line (label + caption) row | **~60pt [derived]** | https://developer.apple.com/design/human-interface-guidelines/lists-and-tables |
| Row content inset (leading/trailing) | **16pt** iPhone / 20pt iPad (8pt grid) | https://developer.apple.com/design/human-interface-guidelines/layout |
| Separator | **1pt hairline**, leading inset **16pt** | https://developer.apple.com/documentation/uikit/uitableview/separatorinset |
| Container corner radius | **~10pt [derived: Settings.app/`.insetGrouped`]** | https://developer.apple.com/documentation/uikit/uitableviewstyle/uitableviewstyleinsetgrouped |

**Rule:** the whole block shares **ONE** background/border/radius — the *container*. The rows inside
carry none; they are divided by **hairlines, not gaps between cards**. Ten metrics = one surface of
ten rows, not ten cards.

## 2. Content density (content fills the surface; space lives BETWEEN groups)

Density is the **ratio of inked content to surface area**, not padding magnitude.

| Principle | Value | Source |
|---|---|---|
| Give essential info space, don't crowd it | "Make essential information easy to find by giving it sufficient space… don't obscure it by crowding it with nonessential details." | https://developer.apple.com/design/human-interface-guidelines/layout |
| Content fills the screen/window | "Extend content to fill the screen or window…" | https://developer.apple.com/design/human-interface-guidelines/layout |
| Make the data the focus | summary → detail; make the data the focus | https://developer.apple.com/design/human-interface-guidelines/charting-data |

The 16–20pt margins and ~32pt **[derived]** section gaps frame a **dense** block — breathing room
lives AROUND/BETWEEN groups, never as padding wrapped around a single floating number. Target ink
ratio **≥ ~0.30 [derived proxy]**.

## 3. Type carries hierarchy → no per-metric box is needed

| Style | Size / leading / weight | Source |
|---|---|---|
| Title 3 | 20pt / 25pt | https://developer.apple.com/design/human-interface-guidelines/typography |
| Headline (metric LABEL) | 17pt / 22pt **Semibold** | https://developer.apple.com/design/human-interface-guidelines/typography |
| Body (metric VALUE) | 17pt / 22pt Regular | https://developer.apple.com/design/human-interface-guidelines/typography |
| Footnote (units/secondary) | 13pt / 18pt | https://developer.apple.com/design/human-interface-guidelines/typography |
| Caption 2 (legible floor) | 11pt / 13pt | https://developer.apple.com/design/human-interface-guidelines/typography |
| Hierarchy via weight/size/color | "Adjust font weight, size, and color… to emphasize important information and help people visualize hierarchy." | https://developer.apple.com/design/human-interface-guidelines/typography |

A Semibold value next to a secondary-color label + a 1pt hairline does ALL the separating work the
AI layout wrongly delegates to a bordered box.

## 4. Materials — Liquid Glass is the floating layer, used sparingly

| Rule | Quote | Source |
|---|---|---|
| Don't push material into the content layer | "Don't use Liquid Glass in the content layer." | https://developer.apple.com/design/human-interface-guidelines/materials |
| Use it sparingly | "Use Liquid Glass effects sparingly…" | https://developer.apple.com/design/human-interface-guidelines/materials |

⇒ `backdrop-filter: blur()` belongs on the **group container**, not replicated per row.

## 5. The anti-pattern (one metric per oversized card)

Inverts content-to-chrome, multiplies containers instead of grouping, re-pays chrome per number,
and (when frosted per tile) pushes material into the content layer. **The measurable, deterministic
tell:** a per-metric element that *independently* carries chrome (border / border-radius /
background). Apple grouped ⇒ only the container is chromed; anti-pattern ⇒ every metric is.

## 6. Grouped readouts in the dashboard

The [dashboard generator](../../scripts/pipeline/web_render.py) produces
`site/index.html`. Grouped metric readouts use a single `.mgroup` container
with `.mrow` children. The container owns the background, border and radius;
adjacent rows are separated by a hairline. Each row places its label and value
inline without independent chrome.

| Design responsibility | Implementation |
| --- | --- |
| Engineering metric readout | `.mgroup` with label/value `.mrow` children |
| Snapshot readout | `#snap-tiles.mgroup`, populated with `.mrow` children |
| Group chrome | `.mgroup` |
| Row separation | `.mrow + .mrow` |

The grouped-readout rule applies to clusters of three or more sibling scalar
metrics, regardless of the number of columns. The CI-coverage ring and hero are
individual charts or headers, not clusters of scalar metric cards. They remain
outside this rule.

## 7. Structural checks and visual acceptance

The retained
[`test_metric_readout_is_grouped_not_giant_boxes`](../../tests/contracts/test_design_character.py)
checks the generated HTML and CSS: a rounded group container, inline grid or
flex rows with no independent border, radius or background, and hairline
separation. Reintroducing per-row chrome must fail the check. Neither a
two-column grid of separately chromed cards nor a smaller chromed box satisfies
the rule.

Structural checks do not establish actual visual fit. For affected visible
layouts, use the existing
[Chrome-headless receipt producer](../../scripts/quality/headless_receipts.py)
and the viewport and provenance requirements in the
[design specification](../DESIGN_SPEC.md). Inspect actual rendered ink,
content density, spacing and overflow. A passing structural check or a
historical screenshot is not a substitute for current visual evidence.

## Chip / pill (component-chip)

Apple's HIG has **no dedicated "chip"**; the closest primitives are **Labels** (static text +
optional leading SF Symbol) and **search tokens** (removable capsules). The Liquid-Glass chip is a
small **frosted capsule pill**. Chip px are **[derived]** (Apple publishes no chip metric).

| Property | Value | Source |
|---|---|---|
| Radius | **capsule** (radius = ½ height) — rendered 999px | https://developer.apple.com/videos/play/wwdc2025/219/ |
| Material | **Liquid Glass** frosted; blur/saturate single-sourced from `design_tokens.material('liquid-glass')`, adapts luminosity | https://developer.apple.com/design/human-interface-guidelines/materials |
| Anatomy | **centered label**, optional leading SF Symbol; **no trailing dismiss ×** (that belongs to search tokens only) | https://developer.apple.com/design/human-interface-guidelines/components/layout-and-organization/labels/ |
| Type | **SF, sentence case** (Footnote 13pt / Caption 12pt), never ALL-CAPS | https://developer.apple.com/design/human-interface-guidelines/typography |
| State mechanic | **glass-brightness** (illuminate-from-within) press — brightness UP, NOT opacity-dim | https://developer.apple.com/videos/play/wwdc2025/219/ |
| Focus | **capsule halo** (accent ring hugging the pill) **[derived]** | https://developer.apple.com/design/human-interface-guidelines/accessibility |

**Distinctness:** vs carbon — radius (capsule vs 16px token), material (glass vs flat), anatomy
(centered vs dismissible ×), state (brightness vs token-swap), focus (halo vs outline). vs
apple-dark (near-sibling) — the SAME honest wall as the button: **material** (frosted-glass vs
opaque-fill, the load-bearing doc axis) + state (glass-brightness vs opacity-dim) + focus
(capsule-halo vs rounded ring) + elevation (floating vs none) = 4 fingerprint axes.

## Card / grouped metrics (component-card)

The Apple **inset grouped list** (UIKit `insetGrouped`; Settings/Health) — related metrics share
ONE rounded frosted container as hairline-divided rows, NOT one box per number.

| Property | Value | Source |
|---|---|---|
| Composition | **ONE container, chrome-less rows** — LITERAL: `insetGrouped` = *"grouped sections are inset with rounded corners"*; rows are the section's *content* (`UIListContentConfiguration`) | https://developer.apple.com/documentation/uikit/uitableview/style-swift.enum/insetgrouped · https://developer.apple.com/design/human-interface-guidelines/lists-and-tables |
| Row anatomy | LITERAL: leading label *"followed by"* a trailing accessory/detail on one line | https://developer.apple.com/design/human-interface-guidelines/lists-and-tables |
| Container | rounded + inset (literal); radius ~10–14px **[derived]** | https://developer.apple.com/documentation/uikit/uitableview/style-swift.enum/insetgrouped |
| Divider | *"separator lines"* between rows (literal); ~1px, inset **[derived]** | https://developer.apple.com/design/human-interface-guidelines/layout |
| Material | Liquid Glass frosted (single-sourced blur/saturate) | https://developer.apple.com/design/human-interface-guidelines/materials |
| Hierarchy | from TYPE — `label` / `secondaryLabel` vibrancy levels carry emphasis, not per-stat boxes (literal) | https://developer.apple.com/design/human-interface-guidelines/materials |

**Deterministic invariants:** single container (chrome-less rows), ≥2 rows, 1px divider, horizontal
row axis, `material_glass`, radius 14. **Anti-pattern (the AI tell):** one full-width card per stat,
or a grid of chromed tiles — both fail `card_single_container` / `card_multi_row`. **"Content fills
the card"** is JUDGMENT (ink-to-chrome is an emergent layout property) → `candidate` + visual
receipt, never a static fake-green (the exact string-green trap to avoid).
