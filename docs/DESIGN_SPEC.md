# DESIGN_SPEC.md — Developer-Analytics Product

**Thesis:** "Power BI information architecture + Apple restraint, on a deliberate frosted-glass
surface." One analytics *contract* (metrics, tiers, status semantics), two *projections*: (1) static
GitHub README SVG cards, (2) a GitHub Pages web dashboard.

## DOCTRINE (binding — three separated laws; supersedes contradictory guidance below)

**The doctrine is `PowerBI_IA + Apple_LiquidGlass + shared projection contract`.** Glass is NOT an
anti-pattern in this system — *uncontrolled* glass is. The per-element guidance further down is read
subject to these three laws.

1. **Information architecture = Power BI.** One focal metric (largest, top-left), secondary metrics
   visually subordinate, grid alignment, correct chart for purpose (donut/gauge only part-to-whole or
   goal; tables/rows when exact comparison matters), section order, and status = icon + label (never
   colour alone). Enforced by the hierarchy / tile / IA contracts.
2. **Material = Apple Liquid Glass, GOVERNED (required, not banned).** Glass panels with depth,
   translucency, rim highlight, and refraction-like backdrop are REQUIRED — but **token-driven**: no
   ad-hoc blur values, no ad-hoc shadows, no random per-card blobs, no per-card hue drift, and never a
   glass layer that drops text below the contrast floor. The Part 4 "glass/neon → flat surface" line is
   **SUPERSEDED** — it is retained ONLY for the genuine AI tells: rainbow per-metric hues, glowing/
   coloured big numbers, mixed/decorative icons, tiny text, dashboard soup. The glass material resolves
   from shared `MATERIAL_GLASS` / `ELEVATION` tokens whose NAMES are identical in both projections.
   **Enforced today:** `tests/contracts/test_glass_preserved.py` (glass survives — 2 representative
   cards, being extended to the full stack). **PLANNED / RED-pending (Phase-4 C, NOT yet enforced):** a
   material-governance contract (glass token-driven — no ad-hoc blur/shadow/blob/hue-drift).
3. **Projection parity = README SVG ⟷ HTML are two renderings of ONE source-of-truth.** They MUST share
   card IDs, metric IDs + tiers, titles, the primary KPI, status semantics, card order, the layout grid,
   and the token NAMES (`CARD_WIDTH`, `GRID_COLUMNS`, `CARD_PADDING`, `SECTION_GAP`, `PANEL_RADIUS`,
   `TILE_RADIUS`, `TYPE_SCALE`, `MATERIAL_GLASS`, `ELEVATION`, `STATUS`). They differ ONLY where the
   platform requires it: the HTML projection may use CSS variables, `backdrop-filter`, a responsive grid,
   and hover/live interaction; the README projection must emulate the same material with static,
   GitHub-safe SVG primitives. Same semantic components + token-resolved visual outcome — NOT identical
   implementation. **PLANNED / RED-pending (Phase-4 C, NOT yet enforced):** the cross-projection parity
   contract (shared card IDs / metric tiers / order / token names across README SVG + HTML).

**README image-sizing policy:** every analytics card image uses ONE uniform policy — `width="100%"` —
so the assembled README is a single aligned column (same width, same left/right edges). The historical
mixed policy (only hero + streak had `width="100%"`) was the visible offset; it is banned. Canonical
intrinsic SVG width = `SVG_WIDTH` (840), `viewBox="0 0 840 H"`. Enforced by
`tests/contracts/test_readme_projection.py` + `test_card_contracts.py`.

**Generated-SVG fit and compact-composition doctrine (operator decision, 2026-08-27):** visible ink,
not merely element coordinates, must fit its assigned region. This specializes the spacing and
legibility laws for the two compact layouts the live README exposed:

1. **Hero scope/provenance footer.** `metrics.general.svg` keeps the readable repository, stargazer,
   and release totals exactly once and keeps the public/private scope meaning visible. With the longest
   live all-owned language scope, it wraps or humanizes at semantic boundaries into at least two
   discrete lines; every line's conservative glyph-width estimate stays inside the 28–812 content
   bounds. Ellipsis, clipping, and `textLength`/`lengthAdjust` compression are not wrapping. The first
   footer ink begins 12–32px below the 3×2 metric grid, using the existing spacing scale; this removes
   the unbalanced dead band without inventing horizontal centering.
2. **Compact CI donut tile.** In both Builder Scorecard and Engineering Cadence, the painted ring
   radius (`r + stroke/2`) stays at least 8px from every tile edge. The copy column begins at least 12px
   after the painted ring and ends at least 8px before the tile edge. The centered percentage remains
   at the ≥12px secondary-text floor and its conservative glyph-width estimate, including `100%`, fits
   inside the ring hole with 2px clear space on both sides. These bounds apply to the live `21%` /
   `53`-automated-repository case and the whole valid 0–100% boundary, not just the current string.

The deterministic test proxy uses conservative glyph classes because the system-font stack resolves
differently by host; the live GitHub render remains the visual receipt. This is grounded in Microsoft's
[clean, glanceable, labeled dashboard guidance](https://learn.microsoft.com/en-us/power-bi/create-reports/service-dashboards-design-tips),
Apple's [fit-without-horizontal-scroll and no-text-overlap guidance](https://developer.apple.com/design/tips/),
and SVG 2's [text layout model](https://www.w3.org/TR/SVG2/text.html). Named wrong examples:
`WRONG-FOOTER-ONE-LINE` (the raw scopes run beyond x=812), `WRONG-FOOTER-SQUASH` (`textLength` hides
the overflow), `WRONG-FOOTER-DEAD-BAND` (grid bottom 227 to footer ink near 296),
`WRONG-GAUGE-EDGE-HUG` (r=24/stroke=6 leaves only 5–6px), `WRONG-GAUGE-COPY-COLLISION` (copy starts
5px after ring paint), and `WRONG-GAUGE-21-ONLY` (a 20px `21%` happens to fit while `100%` does not).

**Authority boundary:** DESIGN_SPEC = intended law; `config.py`/`design_tokens`/components =
implementation; `templates/README.md.tpl` + generated `README.md` + the web generator = projection code;
the **live GitHub README / HTML render is the rendered receipt** — the truth. Tests are an admissibility
gate: they prove the projection is *admissible*, not that it *looks right*. The live render is the final
arbiter, and no card may be dropped from a contract to make the suite green (un-converted cards stay an
explicit, plan-tagged expected-fail with a receipt).

Each element below carries a **red-first testable invariant** (Part 3 `(e)`). Those invariants are the
contracts in `tests/contracts/` (design/IA/A11y/SVG/projection/cross-projection). Sources: Part 6.

---

## Activity overview card — operator reference, 2026-11-15

The supplied activity-overview reference governs the website's header structure.
Retain the existing analytics and theme owners; this is a layout correction, not a
new theme or a new metric. The README and website headline both read the accepted
`profile.contributions` fact and label it **Contributions** beside the calendar icon.
The independently dated calendar and active-day facts keep their own meanings.

| Law | Rendered obligation | Negative example / verification |
| --- | --- | --- |
| Controls outside the card | One navigation band and the theme switcher share a toolbar above the overview. The theme control stays to the right when space permits. | Controls nested in the metric card fail the structural test. |
| Grouped overview | Avatar and username form the profile heading. The focal contribution value sits beside one group of three secondary facts on desktop. | Missing heading/avatar or ungrouped metrics fail the structural test. |
| Quiet labels | The contribution icon and label are above the value, with no duplicate lower label, ISO date-range caption, snapshot mismatch banner, or explanatory header paragraph. | Existing cross-projection headline guard rejects these substitutions. |
| Compact footer | One update time and a GitHub profile link share the card footer. Error text appears only when loading fails. | An update time outside the footer or a missing/wrong profile link fails the structural test. |
| Responsive and themed | The two metric groups stack at narrow widths; navigation and theme controls may wrap. Text uses existing ink/type roles, card material and spacing use the active theme. | Chrome at 1280 and 390 pixels in every active theme must show legible labels, intact icons and no horizontal overflow. This is a browser receipt, not proof of taste. |

The structure follows the operator's reference and the existing Power BI hierarchy,
Apple fit and projection laws above. Layout measures are **derived** from that reference:
64px circular avatar (the existing compact SVG size; a 48% clip removes the source image’s white edge), a two-column metric group above 640px,
and a one-column stack below it. Padding, gaps, radii, surfaces and type use the existing
profile tokens; no new palette or theme-specific override is introduced.
`contracts/page_manifest.json` declares the regions. `ActivityOverviewLayoutTests` and
`GithubProfileHeadlineTests` inspect the emitted structure and labels. MF1 Chrome
receipts and the all-theme desktop/mobile captures verify actual fit and appearance.
Moving controls back into the card and removing the grouped footer are the retained
negative mutations. This bounded change does not implement the queued presentation
architecture or settings redesign.

**Single site navigation (operator correction, 2026-11-15):** Home, showcase,
studio and settings each have one primary navigation band above their content.
The blue row of sibling links below the introduction is redundant and is removed.
A page title, introduction and active navigation item provide orientation; the
page manifest therefore binds orientation to the real title, not a duplicate link
row. The reusable shell still supports real hierarchical breadcrumbs when a
caller supplies them, and emits no empty breadcrumb container otherwise.
`SingleSiteNavigationTests` inspects all four rendered pages, rejects an added
peer-link row, and retains the genuine-breadcrumb control. All four routes keep
MF1 desktop/mobile browser receipts. This does not redesign settings behavior.

## Part 0 — Design tokens (single source of truth)

Both projections MUST draw every value from these tokens (operationalizes Power BI "report theme =
centralized style" + Apple "hierarchy via size/weight/whitespace"). No ad-hoc hex, no off-scale sizes.

**Type scale** (SVG user-units == CSS px):

| Token | Size | Weight | Use | Effective floor |
|---|---|---|---|---|
| `display` | 48–56 | 600 | PrimaryKpiCard value (the one big number) | always largest |
| `metric-lg` | 28–32 | 600 | Secondary metric values | ≥24 |
| `title` | 18–20 | 600 | Section/hero titles | ≥16 |
| `body` | 14–15 | 400/500 | Primary labels, row primary text | **≥14** |
| `caption` | 12–13 | 400 | Secondary labels, timestamps | **≥12** |
| `eyebrow` | 11–12 | 600 | Overlines (UPPERCASE +0.08em) | ≥11 |
| `chip` | 11–12 | 500 | Chip text | ≥11 |

Floors derive from GitHub's 16px Markdown base + the ~880px no-downscale column (Part 2): 12px is the
legibility floor, 14px for primary text.

**Color tiers** (neutral-forward, single accent; every *text* tier ≥4.5:1 on its surface — WCAG 1.4.3,
the ratio Power BI cites). Light-projection values track GitHub Primer (WCAG-tuned):

| Token | Hex (light) | On `#FFFFFF` | Role |
|---|---|---|---|
| `ink-1` | `#1F2328` | ~16:1 | Primary text / big numbers |
| `ink-2` | `#57606A` | ~5.6:1 | Secondary text |
| `ink-3` | `#6E7781` | ~4.6:1 | Tertiary text (floor for text) |
| `ink-disabled` | `#8B949E` | ~3.0:1 | Decorative/borders only — never text |
| `surface` | `#FFFFFF` | — | Card surface |
| `surface-subtle` | `#F6F8FA` | — | Section/inset fill |
| `hairline` | `#D0D7DE` | — | 1px borders/dividers |
| `accent` | `#0969DA` | ~4.6:1 | The single accent |

(Dark projection swaps the same *roles* to a dark ramp — see Part 5 + the open palette decision; the
token NAMES and contrast rules are projection-invariant.)

**Status palette** (each ships a text tone + tint; status is NEVER color alone — Power BI
color-independence):

| Status | Text tone | Tint bg | Redundant cue |
|---|---|---|---|
| success | `#1A7F37` | `#DAFBE1` | check icon + label |
| warning | `#9A6700` | `#FFF8C5` | triangle icon + label |
| danger | `#D1242F` | `#FFEBE9` | x/alert icon + label |
| neutral | `#57606A` | `#F6F8FA` | dot + label |

Because success(green)+danger(red) are semantically adjacent (a CVD-unsafe pair Power BI lists), both
MUST carry distinct icon *shapes*, not just hue.

**Spacing/grid:** 4px base. Gaps ∈ {4,8,12,16,24,32}. Card padding **16**, card radius **12**, chip
radius **6**, hairline **1px**. Section gap **24**. 12-col conceptual grid; README collapses to 1 col.

---

## Part 1 — Power BI IA invariants (cited)
1. **One-screen storytelling** — summary fits one viewport, no scroll; remove all but essential.
2. **Top-left reading path** — highest-level metric top-left; detail increases down/right.
3. **Size = emphasis** — exactly one dominant metric; its value is the largest text on the surface.
4. **Right visual for the purpose** — Card=one number; KPI=base+target+trend; Gauge=single value in
   min–max; Line/Area=trends over continuous time; Table=exact values; Pie/Donut/stacked=part-to-whole
   only; Slicer=on-canvas filtering.
5. **Circular charts = proportion, not comparison** — donut/gauge only for part-to-whole/single goal;
   ≤6 segments; comparisons use bars.
6. **Group into sections; align to the 4px grid; use whitespace.**
7. **Remove non-essential tiles** — no duplicate metric; cap tiles per section.
8. **Number formatting** — ≤4 numerals, scaled (k/M).
9. **Centralized theme** — all styling resolves from Part 0 tokens.
10. **Accessibility** — 4.5:1 text contrast; color-independence (text/icon, not hue alone); focus
    order matches reading order; alt text; never tooltip-only critical info.

## Part 2 — GitHub README SVG hard constraints (cited)
1. **Static — no scripts ever** (`<img>` SVG secure mode + Camo CSP `default-src 'none'`).
2. **No external resources**; forbid animation entirely (restraint + reliability) — frozen frame.
3. **Fonts: system stack or outline to `<path>`** (no external/`@font-face` fonts load).
4. **White canvas + theme bleed** — bake an explicit background rect; dual-theme via
   `<picture>`+`prefers-color-scheme` if needed.
5. **Downscaled into a ~880px column** — intrinsic width 400–880px; if rendered 2×, keep
   `font_size × min(1, 880/W) ≥ 12`.
6. **Valid XML + `viewBox`** (xmlns set; viewBox defines coordinate space).
7. **Sanitizer strips scripts/handlers/external refs/foreignObject** — primitive shapes + text/paths.
Practical floors: primary text ≥14, secondary ≥12, strokes ≥1.5px, explicit bg rect, viewBox present.

## Part 3 — Per-element spec (each has a red-first invariant `(e)`)

- **3.1 Hero band** — (e) top-most (y==0), exactly one band, ≤1 title, summary ≤ one viewport.
- **3.2 PrimaryKpiCard** — (e) `count==1`; value font == max of all value fonts; grid pos top-left;
  if KPI carries {base,target,trend}; ≥4.5:1; ≤4 numerals. **(The central missing piece today.)**
- **3.3 SecondaryMetricTile** — (e) `secondary.valueFont < primary.valueFont`; uniform label size.
- **3.4 MetricTile** — (e) one numeric value + non-empty label; ≤4 numerals; siblings share size.
- **3.5 SectionPanel** — (e) exactly one title; header ≤3 slots (eyebrow/title/right-label); uniform
  padding across sections.
- **3.6 StatusChip** — (e) text ≥4.5:1 on tint; status by icon-shape AND label (never hue alone);
  hue ∈ {success,warning,danger,neutral}; success≠danger icon shape.
- **3.7 DataQualityChip** — (e) includes a freshness/coverage word AND a quantity; never a bare dot.
- **3.8 TrendPanel** — (e) x is continuous time; ≤3 series; distinct marker shapes if >1; stroke
  ≥1.5px; axis labels ≥12; data labels off if they out-shout the line.
- **3.9 DonutGauge** — (e) ≤6 segments; sum==100% OR single value in [min,max]; not for comparing
  independent categories; every segment text-labeled.
- **3.10 LanguageBar** — (e) sum==100%; ≤6 visible (+Other); each segment name+value text; height ≥8.
- **3.11 ActivityRow** — (e) {actor, action, timestamp}; uniform row height/padding; aligned left
  edge; visible rows ≤ cap.
- **3.12 RepositoryRow** — (e) language by dot AND label; numeric columns share right edge; uniform
  row height; ≤4 numerals/cell.
- **3.13 EmptyState** — (e) rendered iff count==0; explanatory text line; **zero numeric values** (no
  fabricated metrics); no status color.
- **3.14 Icons** — (e) monochrome one family; stroke ≥1.5px; zero external font refs; meaning icons
  paired with label/`<title>`.
- **3.15 Typography** — (e) every text node maps to a scale token; no off-scale sizes; primary ≥14 /
  secondary ≥12; like-elements share size; ≤4 numerals.
- **3.16 Color** — (e) every text/bg ≥4.5:1; status never color-only; all colors ∈ token set; exactly
  one accent.
- **3.17 Spacing/grid** — (e) every x/y/padding/gap multiple of 4; one card padding; siblings one
  size; radii ∈ {6,12}.

## Part 4 — AI-look anti-patterns → professional fix
Uncontrolled/neon glow backgrounds → governed Liquid-Glass material (tokenized, ≤1 subtle shadow; see
DOCTRINE — glass itself is REQUIRED, not flattened) · glowing big numbers → solid
`ink-1`, size+weight emphasis · rainbow per-metric hues → neutral ramp + one accent (color only for
status) · neon pills / color-only dots → 6px tinted chip, icon+label, ≥4.5:1 · emoji/mixed icons → one
monochrome `<path>` family · donut-for-everything → part-to-whole/goal only, bars for comparison ·
heavy shadows → hairlines · centered no-reading-path → top-left primary, left-aligned · lorem when
empty → real EmptyState, zero fake numbers · animated README SVG → frozen frame · tiny text → 14/12
floors · dashboard soup → one-screen, cap per section · bubbly corners → cards 12 / chips 6 · external
font in SVG → system stack/outline.

## Part 5 — README-SVG projection vs Web projection (same contract, two surfaces)
Same metrics, same primary/secondary tiers, same status semantics, same tokens. Differ only in
density, interactivity, responsiveness — never in *what* is primary or *what* a status means.

| Dimension | README-SVG | Web |
|---|---|---|
| Interactivity | none (static image) | filters/sort/drill; hover (never for critical info) |
| Animation | forbidden | restrained motion ok |
| Data | baked at render (times frozen) | live; relative times update |
| Width/layout | fixed 400–880px, 1 col | responsive 12-col |
| Fonts | system stack / outlined | one web font ok |
| Density | curated subset (hero + KPI + 2–4 secondary + 1 trend + 1 breakdown) | full sections + tables |
| Detail | overview only | overview → drill tables |

**Cross-projection invariants (both):** (1) tier(metric) identical; (2) status semantics identical;
(3) token parity; (4) same focal metric, top-left, largest; (5) color-independence + 4.5:1; (6) README
is a *subset* of web, never a different story.

## Part 6 — Sources (verified)
Power BI: dashboards-design-tips, visualizations-overview, visualization-kpi/-card/-radial-gauge/
-pie-donut-chart, line-chart, visualization-tables, visualization-slicers, desktop-accessibility-
creating-reports, desktop-report-themes, desktop-gridlines-snap-to-grid (learn.microsoft.com). GitHub
SVG: W3C SVG2 conform.html + SVG_Security wiki, Mozilla bug 628747, GitHub about-anonymized-urls +
atmos/camo + github/markup#289 + #1160, sindresorhus/github-markdown-css, github.blog dark/light
`<picture>`, MDN viewBox/preserveAspectRatio. **Flagged (derived, not officially published):** exact
sanitizer allowlist; inline-CSS-animation reliability; a published min font-size (12/14 derived from
16px base + ~880px column); the 980px column (de-facto replica — treat ~880–890px as safe).

## Notes — turning invariants into test suites
- **IA suite**: focal-metric uniqueness/position, `secondary<primary` font size, one-screen/no-scroll,
  section-header arity, tile caps, numeral ≤4.
- **A11y suite**: 4.5:1 on every text/bg, color-independence, focus/tab order (web), alt text, floors.
- **SVG-projection suite**: valid XML + viewBox, explicit bg rect, width 400–880, no script/on*/external
  refs/fonts, stroke ≥1.5, effective font ≥12/14, token-only colors.
- **Cross-projection suite**: tier parity, status-semantics parity, token parity, README ⊆ web.

## Generated unified summary

The active README uses one linked picture with 840-unit desktop and 360-unit phone
projections. The phone source is selected below 768 viewport pixels; its content
reflows. Counts are exact grouped integers, language shares one decimal, and workflow
adoption keeps its existing rounding alongside numerator/denominator. Twelve earlier
SVGs remain generated compatibility details, not additional mounted headline panels.
The shared public dashboard_summary value owns selected facts, qualification, calendar
and project rows. Unknown inventory is labeled Reported, with its definition in text.
A fresh, complete personal GitHub census qualifies only matching inventory values.
Verified inventory uses the normal compact metric presentation without a warning;
missing or mismatched evidence keeps the reported/unverified state in both SVG sizes.
A retained private count cannot become verified from unavailable current evidence.
Working repositories use a full-width count/row container followed by full-width Focus,
projects and remaining facts. Calendar dates and weekly points retain their associations.
Rounded outer corners stay transparent; no shadow or filter paints outside the surface.
Main's three website themes are unchanged. The weekly destination and section anchors
are generated separately; SVG images provide native README links and text equivalents.

### Overview snapshot and generated authorship — 2026-11-19

The SVG overview groups avatar and identity together, keeps Contributions on the
left and public repositories, private repositories and stargazers alongside it on
desktop, and reflows those facts on phones. A separate footer shows the retained
`generated_at` date, year, time and explicit profile timezone. The website uses the
same instant and configured `PROFILE_TIMEZONE` (America/New_York by default).
Absent, invalid or timezone-naive timestamps read “Update time unavailable”; neither
projection substitutes the build clock. Exact values and quality meanings survive
the layout change, including zero and unavailable values.

The website footer uses a real GitHub link with a filled brand mark, visible label,
44px target and visible keyboard focus. The static SVG has no imitation control.
The mark inherits theme ink independently of the line-icon system.

Only the generated-artifact commit steps in Analytics and Generate Metrics assign
the Actions bot as both author and committer. Human commits and push collection
retain their existing attribution and activity rules. Observed GitHub counts are
never incremented to predict a future commit; publication no longer adds a personal
contribution after collecting its own snapshot. Historical commits stay unchanged.

### Contribution observation and publication

The headline and calendar use one default `contributionsCollection` response without a
custom date or organization filter. Retain its actual `startedAt`, `endedAt`, observation
time and returned day labels. Website and README select the same reported total,
labeled “Contributions” beside its icon. Reporting details belong in the website
disclosure and README definitions. Missing native evidence shows `n/a`, never a
substitute day sum or a fixed adjustment.

Native day labels define the visible calendar range; do not relabel them as requested
UTC dates or shift them to a locally calculated year. Preserve GitHub's reported total
even when it differs from the sum of its returned days. Active days, weekly and weekday
charts, and streaks derive from those returned dated cells; they must not redistribute
the difference. Profile-local dates govern the streak cutoff. Pull-request and release
windows retain their existing definitions.

A complete native calendar has canonical, unique, contiguous dated counts covering its
returned endpoints, including zero-count dates. The producer retains a content digest
of the total, dates and endpoints before projection. Both candidate and stored
publication reconcile calendar contents and the headline against that same observation.
Mixing day cells from another response is refused even when totals and endpoints agree.
This is an accidental-mixing guard, not an authenticity signature against replacement
of every trusted input. The legacy explicit UTC query retains its separate strict
requested-boundary and sum-equality checks; it cannot substitute for native evidence.
Missing or inconsistent evidence holds live publication and preserves previous outputs.

The streak cutoff must match the retained generation time in the effective profile
timezone. One captured date governs both the snapshot and the shared summary.

### Account and organization metric scopes

The main view follows GitHub account definitions. Native Contributions includes
eligible activity across repository owners through GitHub's unfiltered collection;
never add an organization subtotal to it. Merged PRs counts this account's authored
PRs across all repository owners, within the stated past-year interval. Accept only
complete search results, using the same timestamps for the query and its evidence.
Old owned-only or other-author cache entries cannot answer that request.

The public repository headline includes personally owned forks, as GitHub's public
repository count does. Keep the separate nonfork fact for metrics that require it.
Stargazers means received stars, not repositories the account has starred. Custom
language, workflow and push aggregates retain their declared personal repository
scope, including the profile repository; they do not claim a native GitHub total.
The separate `ci_execution` observation is a bounded sample of public-profile workflow runs.
The displayed personal-repository CI timeline uses `ci_timeline` and follows the
window, coverage and outcome rules in [CI-REPO-TIMELINE-02](#ci-repo-timeline-02-personal-two-week-ci-activity-2026-11-19).

Only Currently Working On suppresses proven automatic profile artifact updates.
Require the exact supported producer message, Actions bot committer, complete
artifact-only file evidence and event/commit identity; a manual edit, source change
or unproven update remains eligible. Rank genuine updates by observed repository
activity time, including PR merges. This filter never changes Contributions or raw
repository aggregate observations. Card and website share the filtered rows/count.
If observed updates are all proven refreshes but older history is incomplete, omit
the known refreshes while retaining partial working coverage; do not imply an exact
zero or complete weekly inactivity. A newer repository push invalidates older proof.

A later SemVerity Labs section uses separately qualified organization observations.
It cannot redefine or be added to the main account facts. Private visibility and
incomplete evidence remain explicit in data qualifications. Scope details belong in
existing disclosures and definitions, not new paragraphs around the visualization.

### Current activity layout — 2026-10-12

The activity sections appear in this order: **Code changes → Project activity → Recent
repository pushes**. Code changes retains the latest observed branch chart and its
calculations. Recent repository pushes retains its latest three repository cards,
verified additions/deletions, and commit details.

Project activity counts unique observed push and force-push events by repository and
UTC day, including all observed branches and actors in the received feed. These are
push counts, not commits, contributions, or lines changed. The website starts with
14 days and at most eight actual repositories. Its 30-day control, repository branch
expansion, and full received-repository view preserve the same order and counts.
Phone labels sit above their grids; the 30-day grid scrolls within the panel.

Small circular dots use one sequential palette with finite numeric legend ranges
calibrated from positive repository/day counts across the entire received 30-day
window. That scale is shared across repositories, branches, periods, and both README
SVG sizes. A compact numeric legend underneath shows low-to-high intensity, zero,
unknown, and the dashed partial-observation key. A confirmed past-day zero has a
distinct solid dot; unknown activity is unfilled, and incomplete positive counts
have dashed outlines. Short context identifies the UTC period, current partial day,
and incomplete data. Full meaning, coverage qualification, cutoff, and lower-bound
descriptions remain in the website's closed details and the SVG descriptions/titles.

The static README panels show the same first eight repositories and fourteen dates
with branches collapsed. An ordinary **Project activity details** link after the
summary picture opens the website's Project activity section.

### CI-REPO-TIMELINE-02: personal two-week CI activity (2026-11-19)

The latest operator direction replaces the earlier dated weekly lanes with compact
horizontal stacked bars. Website and README SVG share one personal-repository view
of the saved `ci_timeline` carrier. The underlying collector retains its admitted
personal and organization data; organization presentation is a separate future
section. This change does not alter collection, privacy, other cards or themes.

The display covers fourteen UTC calendar dates, including the partial final date,
ending at the saved carrier cutoff. Its start is the later of carrier start and
UTC midnight thirteen dates before that cutoff. A shorter carrier stays qualified.
Never substitute the build clock. Require a valid carrier owner and match the exact
case-insensitive owner component after canonical identity admission. Preserve stable
repository/run deduplication, interval boundaries, safe canonical links and every
qualified outcome. Unavailable stays null; observed empty and an observed sample
with no runs inside the display window remain distinct.

One repository row contains its name and private identity, a horizontal outcome
stack, and an exact total. All rows share the absolute extent
`max(valid sample_limit_per_repo, largest observed row total)`; an unspecified limit
uses the largest observed row. A two-run row uses 2/20 of a twenty-run scale. Do not
normalize each row to full width, clip larger counts or invent a denominator when
no positive scale exists. Empty rail is transparent unused scale, not an outcome.
Do not paint unused scale as a dark segment. The personal owner is not repeated
visibly on each row; full canonical identity stays accessible and in data/link
bindings. A lock precedes private repository names, without a redundant visible
Private label.

Passed means success. Failed includes failure, timed_out and startup_failure.
Pending includes queued, in_progress and action_required. The known gray segment
names its actual cancelled/skipped/neutral/stale subtypes in stable order and
retains their exact breakdown. Unknown has its own labeled non-success segment;
it never shares known gray or success. The bottom legend is the single chart key,
using filled color dots and literal labels; Unknown uses an outlined dot. Header
totals retain the existing neutral outline icons, like the profile summary card.
Color supplements literal labels and accessible descriptions.
Numerals remain at least11px; if a segment is too narrow, put its exact count outside
without inflating its width. Theme foregrounds derive from existing semantic roles
and keep readable contrast on every current status fill.

The same 4.5:1 floor applies on the initial document without a theme query or saved
preference. The generated root initializes the existing empty default-theme
attribute before scripts run. The actual index Chrome probe records raw computed
ink and opaque fill colors, rendered label identities, count coverage, initial
theme/search/storage context and finite painted bounds. Its receiving predicate
recomputes the ratio and refuses missing, malformed, duplicate, hidden or
low-contrast measurements. Unknown transparent fills and outside labels are
explicit exclusions from this narrow opaque-inline-count check; zero applicable
labels is recorded as non-applicable, never a contrast pass. These current page
receipts do not promote deferred profile-engine color/chart conformance.

A compact CI activity header uses the existing canonical Lucide icon family, theme
tokens, type hierarchy and metric spacing. On desktop, the neutral workflow icon,
title and Workflow runs and results subtitle sit left of a vertical divider; the
neutral outcome icons, counts and labels sit to the right. On phones the title and
summary stack, with two metric columns. The saved ISO date range and UTC, sample
total, personal repository count, qualification and colored-dot legend form the
wrapping bottom footer. All values and outcome readouts derive
from the same personal projection as the bars and are observations, never constants.
No all-owner total may appear over personal rows. Keep partial sample meaning in the
footer and exact cutoff/final-date incompleteness in Sampling details and SVG
descriptions. Do not repeat a navigation instruction or generic sample sentence in
the chart footer. Repository selection is profile-first, followed by latest-push
ordering from the collector's admitted inventory; it has no recent-push age cutoff.
Small counts outside website bars use the shared primary text role. Expanded row
context has spacing below the visible keyboard focus outline.

The website uses native per-repository details/summary, closed initially, with
visible keyboard focus and at least44px targets. Expansion exposes exact workflow,
UTC timestamp, raw outcome, run ID and canonical run link. Opening another repository
closes the previous one; unavailable refresh clears old details. Static SVG has no
fake interactive caret. An ordinary README CI activity details link opens the website.
The README textual Repository CI sample table consumes the same `ci_activity`
projection argument instead of interpreting the raw carrier again.

Phone identity labels move above the bar, with total/caret aligned right. Bars and
labels fit the actual360px SVG /390px page without body overflow. Desktop rows are
about64px unless names require wrapping. Round only the shared outer rail contour;
segment widths still express exact counts. Preserve page section order and all
unrelated source facts.

Current tests retain Python/JavaScript parity, nonzero and unknown controls,
canonical identity, privacy and wrong-fix discrimination. Named personal-projection
and shared-composition native successors retain the immutable earlier witnesses.
The current browser route measures native open → close → keyboard reopen, exact run
membership, true1280/390 viewport, labels, clipping, all theme views and full parent
plus CI screenshots. A nonoverflowing compact rail may remain at scrollLeft0;
actual overflowing rails still owe scoped motion while body scroll remains0.
Actual populated Chrome/Safari observations, canonical generated output receipts,
SVG840/360 pixel review, independent review and operator visual acceptance remain
required. Ordinary tests and provisional pixels do not establish those outcomes.
