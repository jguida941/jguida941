"""Generate the web dashboard (site/index.html) — the second projection of the one
analytics contract, built the SAME way the SVG cards are: from the single design-token
source (scripts.rendering.design_tokens) + the shared snapshot.

Design laws made literal here:
  * IA = Power BI: one dominant hero KPI, then a bento of cards; every number has ONE
    home (no metric repeated across cards); tabular figures everywhere.
  * Public theme roster = active design profiles. The switcher exposes only governed
    active profiles; reserved profiles stay out of the canonical site surface.
  * Projection parity: the page hydrates client-side from data/profile_snapshot.json
    (same source as the README SVGs), so the bot's hourly refresh flows in with no
    regeneration. The committed index.html is GENERATED — a drift guard forbids hand
    edits, and a token-parity guard requires emit_css_root() verbatim.

Privacy: token_mode and any private-repo file content are NEVER emitted — only authorized
counts/metadata. The page is static (GitHub Pages safe): no inline secrets, no server.
"""
from __future__ import annotations

from pathlib import Path
from html import escape
from scripts.contracts import profile_timezone_name
from scripts.contracts.profile_contract import (
    AUTOMATION_REPOS_LABEL, AUTOMATION_FILES_LABEL, AUTOMATION_ADOPTION_LABEL,
    AUTOMATION_SCOPE, AUTOMATION_MEANING,
    automation_description, automation_display,
)


from scripts.rendering.design_tokens import DEFAULT_THEME, THEME_META, THEMES, emit_css_root, emit_project_activity_css

DATA_URL = "./data/profile_snapshot.json"

# The filled brand mark is deliberately separate from the Lucide metric icons.
# Preserve the upstream MIT notice with the mark in the generated HTML.
_GITHUB_MARK = """<!--
Octicons mark-github-16: https://github.com/primer/octicons/blob/main/icons/mark-github-16.svg
Source blob: 0e55a8ef2db1913cb35f81ae09ffdb58b5422319
MIT License
Copyright (c) 2026 GitHub Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
--><svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M6.766 11.328c-2.063-.25-3.516-1.734-3.516-3.656 0-.781.281-1.625.75-2.188-.203-.515-.172-1.609.063-2.062.625-.078 1.468.25 1.968.703.594-.187 1.219-.281 1.985-.281.765 0 1.39.094 1.953.265.484-.437 1.344-.765 1.969-.687.218.422.25 1.515.046 2.047.5.593.766 1.39.766 2.203 0 1.922-1.453 3.375-3.547 3.64.531.344.89 1.094.89 1.954v1.625c0 .468.391.734.86.547C13.781 14.359 16 11.53 16 8.03 16 3.61 12.406 0 7.984 0 3.563 0 0 3.61 0 8.031a7.88 7.88 0 0 0 5.172 7.422c.422.156.828-.125.828-.547v-1.25c-.219.094-.5.156-.75.156-1.031 0-1.64-.562-2.078-1.609-.172-.422-.36-.672-.719-.719-.187-.015-.25-.093-.25-.187 0-.188.313-.328.625-.328.453 0 .844.281 1.25.86.313.452.64.655 1.031.655s.641-.14 1-.5c.266-.265.47-.5.657-.656"/></svg>"""



def _component_css() -> str:
    """Component styles — every value resolves from a token var (no raw hex here)."""
    css = """
*,*::before,*::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  font-family: var(--font-sans);
  background:
    radial-gradient(1200px 800px at 50% -10%, color-mix(in srgb, var(--accent) 10%, transparent), transparent 60%),
    var(--backdrop);
  color: var(--ink);
  line-height: 1.45;
  -webkit-font-smoothing: antialiased;
  font-feature-settings: "tnum" 1, "cv01" 1;
  min-height: 100vh;
  overflow-x: hidden;  /* a min-width child (calendar/heatmap) scrolls in its own wrap, never the page */
}
.wrap { max-width: 980px; margin: 0 auto; padding: clamp(20px, 4vw, 56px) 20px 72px; }
.num { font-variant-numeric: tabular-nums; }

/* --- glass panel (governed material) --- */
.panel {
  position: relative;
  background: color-mix(in srgb, var(--surface) calc(var(--surface-opacity) * 100%), transparent);
  -webkit-backdrop-filter: blur(var(--glass-blur)) saturate(var(--glass-saturate));
  backdrop-filter: blur(var(--glass-blur)) saturate(var(--glass-saturate));
  border: 1px solid color-mix(in srgb, var(--hairline) 16%, transparent);
  border-radius: var(--radius-panel);
  box-shadow: 0 24px 60px -28px rgba(0,0,0,.65), inset 0 1px 0 color-mix(in srgb, white calc(var(--sheen-opacity)*100%), transparent);
  padding: var(--pad-panel, clamp(20px, 3vw, 30px));
  margin-bottom: var(--gap-grid, 20px);
}
.eyebrow {
  font-size: var(--type-eyebrow); font-weight: var(--type-eyebrow-weight);
  letter-spacing: .12em; text-transform: uppercase; color: var(--ink-dim); margin: 0 0 6px;
}
.title { font-size: var(--type-title); font-weight: var(--type-title-weight); color: var(--ink-strong); margin: 0; }
.hairline { height: 1px; background: color-mix(in srgb, var(--hairline) 14%, transparent); border: 0; margin: 16px 0 22px; }
.section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
.section-meta { font-size: var(--type-caption); color: var(--ink-dim); }

/* --- activity overview: DESIGN_SPEC, operator reference 2026-11-15 --- */
.dashboard-toolbar { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; margin-bottom: var(--gap-grid, 20px); }
.hero { padding: 0; overflow: hidden; }
.hero-content { padding: var(--pad-panel, 28px); }
.hero .profile-heading { display: flex; align-items: center; gap: 20px; }
.hero .profile-avatar { width: 64px; height: 64px; object-fit: cover; border-radius: 50%; clip-path: circle(48%); }
.hero h1 { font-size: var(--type-metric_lg); font-weight: 600; color: var(--ink-strong); margin: 0; letter-spacing: -0.01em; }
.hero .tag:empty { display: none; }
.hero .tag { font-size: var(--type-body); color: var(--ink); margin: 12px 0 0; }
.hero .kpi { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); align-items: end; gap: var(--gap-grid, 20px); margin-top: 32px; padding-bottom: 8px; }
.hero .kpi-value { font-size: var(--type-display); font-weight: 600; color: var(--ink-strong); line-height: 1.05; letter-spacing: -0.02em; }
.hero .kpi-label { display: flex; align-items: center; gap: 8px; font-size: var(--type-body); color: var(--ink); margin: 0 0 12px; }
.hero svg { width: 20px; height: 20px; stroke: currentColor; fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; flex-shrink: 0; }
.hero .stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; border-left: 1px solid var(--hairline); padding-left: var(--pad-panel, 28px); }
.hero .stat svg { color: var(--ink); margin-bottom: 12px; }
.stat .v { font-size: var(--type-metric_lg); font-weight: 600; color: var(--ink-strong); line-height: 1.2; }
.stat .l { font-size: var(--type-caption); color: var(--ink-dim); margin-top: 8px; }
.hero-footer { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; padding: 16px var(--pad-panel, 28px); border-top: 1px solid var(--hairline); background: color-mix(in srgb, var(--surface-raised) 35%, transparent); font-size: var(--type-caption); color: var(--ink-dim); }
.hero .github-profile-link { display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  min-height: 44px; padding: 8px 12px; border: 1px solid var(--hairline); border-radius: var(--radius-tile);
  background: var(--surface); color: var(--ink-strong); text-decoration: none; }
.hero .github-profile-link svg { width: 20px; height: 20px; fill: currentColor; stroke: none; }
.hero .github-profile-link:hover { border-color: var(--accent); background: var(--surface-raised); }
.github-profile-link:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.hero .live { display: inline-flex; align-items: center; gap: 8px; }
@media (max-width: 640px) {
  .hero .kpi { grid-template-columns: minmax(0, 1fr); gap: 24px; }
  .hero .stats { border-left: 0; border-top: 1px solid var(--hairline); padding: 20px 0 0; }
}

/* --- theme switcher --- */
.switcher { display: inline-flex; gap: 3px; padding: 3px; border-radius: 999px;
  background: color-mix(in srgb, var(--surface-raised) 70%, transparent);
  border: 1px solid color-mix(in srgb, var(--hairline) 14%, transparent); }
.switcher button {
  font: inherit; font-size: var(--type-chip); font-weight: var(--type-chip-weight); color: var(--ink-dim);
  background: transparent; border: 0; border-radius: 999px; padding: 7px 13px; cursor: pointer; white-space: nowrap;
  transition: color var(--motion-fast) var(--ease-standard), background var(--motion-fast) var(--ease-standard); }
.switcher button[aria-pressed="true"] { color: var(--ink-strong); background: color-mix(in srgb, var(--accent) 22%, transparent); }
.switcher button:hover { color: var(--ink); }

/* --- bento grid --- */
.bento { display: grid; grid-template-columns: 1fr 1fr; gap: var(--gap-grid, 20px); align-items: start; }
.bento .panel { margin: 0; }
.span-2 { grid-column: 1 / -1; }

/* --- metric tiles --- */
/* Apple grouped inset-list readout (docs/design/liquid-glass.md, cited HIG): a cluster of >=3
   scalar metrics is ONE chromed container of BARE, hairline-divided 'Value 1' rows (label left,
   value right) — never N independently-chromed cards. Only .mgroup carries chrome; rows are
   divided by a 1px hairline, the value dominates. Closes the giant-empty-box anti-pattern. */
.mgroup { border: 1px solid color-mix(in srgb, var(--hairline) 12%, transparent); border-radius: var(--radius-tile); background: color-mix(in srgb, var(--surface-raised) calc(var(--raised-opacity)*100%), transparent); overflow: hidden; }
.mrow { display: grid; grid-template-columns: 1fr auto; align-items: center; gap: 16px; padding: 11px var(--pad-tile, 16px); min-height: 44px; }
.mrow + .mrow { border-top: 1px solid color-mix(in srgb, var(--hairline) 9%, transparent); }
.ml { display: flex; flex-direction: column; gap: 1px; min-width: 0; }
.mt { display: flex; align-items: center; gap: 8px; font-size: var(--type-body); font-weight: 600; color: var(--ink); }
.ms { font-size: var(--type-caption); color: var(--ink-dim); }
.mv { font-size: var(--type-metric); font-weight: 600; color: var(--ink-strong); text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.mrow svg { width: 15px; height: 15px; stroke: var(--ink-dim); fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; flex: 0 0 auto; }


/* CI repository lanes retain the horizontal time axis and outcome shapes. */
.ci-observatory { min-width: 0; }
.ci-observatory .section-meta { overflow-wrap: anywhere; }
.ci-observatory .ci-summary-head { display: grid; grid-template-columns: minmax(190px,1fr) minmax(0,1.4fr); gap: var(--space-xl); align-items: center; padding-bottom: var(--space-xl); border-bottom: 1px solid var(--hairline); }
.ci-observatory .ci-heading { display: flex; align-items: center; gap: var(--space-md); }
.ci-observatory .ci-heading > svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; color: var(--ink-dim); }
.ci-observatory .ci-subtitle { margin: var(--space-xs) 0 0; color: var(--ink-dim); font-size: var(--type-caption); }
.ci-observatory .ci-header-metrics { display: grid; grid-template-columns: repeat(4,minmax(0,1fr)); gap: var(--space-md); padding-left: var(--space-xl); border-left: 1px solid var(--hairline); }
.ci-observatory .ci-header-metrics[data-columns="5"] { grid-template-columns: repeat(5,minmax(0,1fr)); }
.ci-observatory .ci-metric { min-width: 0; }
.ci-observatory .ci-metric-value { display: flex; flex-direction: column; align-items: flex-start; gap: var(--space-sm); color: var(--ink-strong); font-size: 26px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1.15; }
.ci-observatory .ci-metric-value .ci-icon { color: var(--ink-dim); }
.ci-observatory .ci-metric-label { display: block; margin-top: var(--space-xs); color: var(--ink-dim); font-size: var(--type-caption); overflow-wrap: anywhere; }
.ci-observatory .ci-icon { width: 17px; height: 17px; display: inline-flex; flex: none; }
.ci-observatory .ci-icon svg { width: 100%; height: 100%; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
.ci-observatory .ci-pass { --ci-color: var(--status-success); }
.ci-observatory .ci-fail { --ci-color: var(--status-danger); }
.ci-observatory .ci-pending { --ci-color: var(--status-warning); }
.ci-observatory .ci-other { --ci-color: var(--ink-dim); }
.ci-observatory .ci-unknown { --ci-color: var(--ink-strong); }
.ci-observatory .ci-plot-scroll { min-width: 0; max-width: 100%; overflow-x: auto; overscroll-behavior-inline: contain; margin-top: var(--space-lg); }
.ci-observatory .ci-axis { display: grid; grid-template-columns: 180px minmax(0,1fr) 54px; gap: var(--space-lg); color: var(--ink-dim); font-size: var(--type-caption); }
.ci-observatory .ci-axis-plot { display: flex; justify-content: space-between; }
.ci-observatory .ci-lane { min-width: 0; border-bottom: 1px solid color-mix(in srgb,var(--hairline) 24%,transparent); }
.ci-observatory .ci-group { list-style: none; display: grid; grid-template-columns: 180px minmax(0,1fr) 54px; align-items: center; gap: var(--space-lg); min-height: 64px; padding: var(--space-md) 0; border-radius: var(--radius-tile); cursor: pointer; scroll-margin-block: var(--space-md); }
.ci-observatory .ci-group::-webkit-details-marker { display: none; }
.ci-observatory .ci-group:hover { background: color-mix(in srgb,var(--accent) 5%,transparent); }
.ci-observatory .ci-group:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; }
.ci-observatory .ci-identity { display: flex; align-items: baseline; gap: var(--space-xs); min-width: 0; }
.ci-observatory .ci-repo-name { display: block; color: var(--ink-strong); font-size: var(--type-body); font-weight: 600; overflow-wrap: anywhere; }
.ci-observatory .ci-private { display: inline-flex; flex: none; align-items: center; color: var(--ink-dim); }
.ci-observatory .ci-private .ci-icon { width: 12px; height: 12px; }
.ci-observatory .ci-bar-wrap { min-width: 0; }
.ci-observatory .ci-bar-track { display: flex; height: 22px; width: 100%; background: transparent; border-radius: var(--radius-tile); overflow: hidden; }
.ci-observatory .ci-bar-segment { flex: none; display: flex; align-items: center; justify-content: center; height: 100%; background: var(--ci-color); color: var(--ci-count-ink); font-size: 11px; font-weight: 600; font-variant-numeric: tabular-nums; }
.ci-observatory .ci-bar-segment.ci-unknown { background: transparent; color: var(--ink-strong); box-shadow: inset 0 0 0 1.5px var(--ink-strong); }
.ci-observatory .ci-outside-counts { display: flex; flex-wrap: wrap; gap: var(--space-xs) var(--space-md); margin-top: var(--space-xs); font-size: 11px; color: var(--ink-dim); }
.ci-observatory .ci-outside-counts strong { color: var(--ink-strong); font-weight: 600; }
.ci-observatory .ci-row-total { display: flex; align-items: center; justify-content: flex-end; gap: var(--space-sm); font-size: var(--type-body); font-weight: 600; color: var(--ink-strong); font-variant-numeric: tabular-nums; }
.ci-observatory .ci-caret { width: 7px; height: 7px; border-right: 1.5px solid currentColor; border-bottom: 1.5px solid currentColor; transform: rotate(45deg); margin: 0 var(--space-xs) var(--space-xs); }
.ci-observatory .ci-lane[open] .ci-caret { transform: rotate(225deg); margin-bottom: 0; }
.ci-observatory .ci-empty-state { display: block; font-size: var(--type-caption); color: var(--ink-dim); padding: var(--space-xs) 0; }
.ci-observatory .ci-run-details { list-style: none; margin: 0 0 var(--space-lg); padding: 0; }
.ci-observatory .ci-run-detail { padding: var(--space-sm) 0; border-top: 1px solid color-mix(in srgb,var(--hairline) 15%,transparent); }
.ci-observatory .ci-run-link { display: flex; align-items: center; min-height: 44px; color: var(--ink-strong); font-size: var(--type-body); font-weight: 600; overflow-wrap: anywhere; }
.ci-observatory .ci-run-meta { display: block; font-size: var(--type-caption); color: var(--ink-dim); overflow-wrap: anywhere; }
.ci-observatory .ci-row-context { margin: var(--space-md) 0; font-size: var(--type-caption); color: var(--ink-dim); overflow-wrap: anywhere; }
.ci-observatory .ci-legend { display: flex; flex-wrap: wrap; gap: var(--space-sm) var(--space-md); margin: 0; font-size: var(--type-caption); color: var(--ink-dim); }
.ci-observatory .ci-legend > span { display: inline-flex; align-items: center; gap: var(--space-sm); }
.ci-observatory .ci-marker { display: inline-block; flex: none; width: 8px; height: 8px; border-radius: 50%; background: var(--ci-color); }
.ci-observatory .ci-unknown .ci-marker { background: transparent; border: 1.5px solid var(--ink-strong); }
.ci-observatory .ci-sample-footer { display: flex; align-items: center; gap: var(--space-md) var(--space-xl); flex-wrap: wrap; margin-top: var(--space-lg); }
.ci-observatory .ci-sample-footer > p { margin: 0; font-size: var(--type-caption); }
.ci-observatory .ci-sample-details { min-width: 0; }
.ci-observatory .ci-sample-details[open] { flex-basis: 100%; }
.ci-observatory .ci-sample-details > summary { display: flex; align-items: center; min-height: 44px; font-size: var(--type-caption); color: var(--ink-dim); cursor: pointer; }
.ci-observatory .ci-sample-details > summary::before { content: "+"; margin-right: var(--space-sm); }
.ci-observatory .ci-sample-details[open] > summary::before { content: "−"; }
@media (max-width: 760px) {
  .ci-observatory .ci-summary-head { grid-template-columns: minmax(0,1fr); }
  .ci-observatory .ci-header-metrics, .ci-observatory .ci-header-metrics[data-columns="5"] { grid-template-columns: repeat(2,minmax(0,1fr)); border-left: 0; padding-left: 0; }
  .ci-observatory .ci-sample-footer > p, .ci-observatory .ci-legend { flex-basis: 100%; }
  .ci-observatory .ci-axis { grid-template-columns: minmax(0,1fr) 44px; gap: var(--space-md); }
  .ci-observatory .ci-axis-label { display: none; }
  .ci-observatory .ci-group { grid-template-columns: minmax(0,1fr) 44px; gap: var(--space-sm) var(--space-md); padding: var(--space-lg) 0; }
  .ci-observatory .ci-identity { grid-column: 1; grid-row: 1; }
  .ci-observatory .ci-row-total { grid-column: 2; grid-row: 1; }
  .ci-observatory .ci-bar-wrap { grid-column: 1 / -1; grid-row: 2; }
}

/* --- ring (CI coverage) --- */
.ring { --p: 0; position: relative; width: 64px; height: 64px; border-radius: 50%; flex: 0 0 auto;
  background: conic-gradient(var(--accent) calc(var(--p)*1%), color-mix(in srgb,var(--hairline) 12%, transparent) 0);
  display: grid; place-items: center; }
.ring::after { content: ""; position: absolute; inset: 8px; border-radius: 50%; background: var(--surface-raised); z-index: 0; }
.ring span { position: relative; z-index: 1; font-size: var(--type-caption); font-weight: 600; color: var(--ink-strong); }
.ring-row { display: flex; align-items: center; gap: 14px; }

/* --- language bar --- */
.langbar { height: 13px; border-radius: 7px; overflow: hidden; display: flex; background: color-mix(in srgb,var(--hairline) 10%, transparent); }
.langbar i { height: 100%; display: block; }
.langlegend { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px 16px; margin-top: 16px; }
.langlegend .row { display: flex; align-items: center; gap: 8px; font-size: var(--type-caption); }
.langlegend .swatch { width: 9px; height: 9px; border-radius: 3px; flex: 0 0 auto; }
.langlegend .nm { color: var(--ink); }
.langlegend .pc { margin-left: auto; color: var(--ink-strong); font-weight: 600; }
/* --- list rows (repos / focus) --- */
.rows { display: flex; flex-direction: column; gap: 8px; }
.rrow { display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-radius: var(--radius-tile);
  background: color-mix(in srgb, var(--surface-raised) calc(var(--raised-opacity)*100%), transparent);
  border: 1px solid color-mix(in srgb, var(--hairline) 10%, transparent); }
.rrow .ldot { width: 9px; height: 9px; border-radius: 50%; flex: 0 0 auto; }
.rrow .nm { color: var(--ink-strong); font-weight: 500; font-size: var(--type-body); text-decoration: none; }
.rrow a.nm:hover { color: var(--accent); }
.rrow .meta { margin-left: auto; font-size: var(--type-caption); color: var(--ink-dim); text-align: right; white-space: nowrap; }
.lockico { width: 12px; height: 12px; stroke: var(--ink-dim); fill: none; stroke-width: 1.6; }
.lanes { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.lane h4 { font-size: var(--type-eyebrow); font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: var(--ink-dim); margin: 0 0 10px; }
.lane .item { font-size: var(--type-caption); color: var(--ink); padding: 8px 0; border-top: 1px solid color-mix(in srgb,var(--hairline) 10%, transparent); }
.lane .item b { display: block; color: var(--ink-strong); font-weight: 500; font-size: var(--type-body); }

/* --- pipeline status chips --- */
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
/* Status by SHAPE + label (DESIGN_SPEC 3.6): a neutral pill carries a small status
   glyph — colour lives in the 13px icon, never a saturated full-hue button. */
.chip { display: inline-flex; align-items: center; gap: 7px; font-size: var(--type-chip); font-weight: var(--type-chip-weight);
  padding: 6px 12px; border-radius: 999px; color: var(--ink);
  background: color-mix(in srgb, var(--surface-raised) 70%, transparent);
  border: 1px solid color-mix(in srgb, var(--hairline) 12%, transparent); }
.chip svg { width: 13px; height: 13px; fill: none; stroke: var(--ink-dim); stroke-width: 2.2;
  stroke-linecap: round; stroke-linejoin: round; flex: 0 0 auto; }
.chip.ok svg { stroke: var(--status-success); }
.chip.warn svg { stroke: var(--status-warning); }
.chip.bad svg { stroke: var(--status-danger); }

/* --- contribution calendar (intensity = accent opacity; restraint holds) --- */
.cal-wrap { overflow-x: auto; padding-bottom: 4px; }
.cal { display: grid; grid-auto-flow: column; grid-template-rows: repeat(7, 1fr); gap: 3px; min-width: max-content; }
.cal i { width: 11px; height: 11px; border-radius: 3px; background: color-mix(in srgb, var(--hairline) 9%, transparent); display: block; }
.cal-foot { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 16px; font-size: var(--type-caption); color: var(--ink-dim); }
.cal-scale { display: inline-flex; align-items: center; gap: 7px; }
.cal-swatches { display: inline-flex; gap: 3px; }
.cal-swatches i { width: 11px; height: 11px; border-radius: 3px; }

/* --- contribution rhythm: one dated model, seven readable weekday rows --- */
.rhythm-list { list-style: none; margin: 20px 0 0; padding: 0; display: grid; gap: 16px; }
.rhythm-row { display: grid; grid-template-columns: 3ch minmax(24px, 1fr) minmax(4ch, auto); gap: 12px; align-items: center; font-size: var(--type-body); }
.rhythm-bar { height: 10px; border-radius: 4px; background: color-mix(in srgb, var(--hairline) 9%, transparent); }
.rhythm-bar i { display: block; height: 100%; border-radius: 4px; background: var(--accent); }
.rhythm-count { text-align: right; color: var(--ink-strong); font-weight: 600; }
.rhythm-caption, .rhythm-status, .rhythm-detail { color: var(--ink-dim); font-size: var(--type-body); }
.rhythm-caption { margin: 0; }
.rhythm-status:empty { display: none; }
.rhythm-detail { margin-top: 18px; }
.rhythm-detail summary { cursor: pointer; min-height: 44px; display: flex; align-items: center; }
.rhythm-detail p { margin: 0 0 8px; }
@media (max-width: 480px) {
  .rhythm-row { grid-template-columns: 3ch minmax(24px, 1fr) auto; gap: 6px 10px; }
}

#weekly-chart svg { display:block; width:100%; height:auto; font:16px var(--font-sans); fill:var(--ink); }
#weekly-table table { border-collapse:collapse; width:100%; font-size:var(--type-body); }
#weekly-table th, #weekly-table td { padding:10px 4px; text-align:left; border-bottom:1px solid var(--hairline); }
[id][tabindex="-1"]:focus-visible { outline:2px solid var(--accent); outline-offset:4px; }
footer { text-align: center; color: var(--ink-dim); font-size: var(--type-caption); margin-top: 26px; }
footer a { color: var(--ink); text-decoration: none; }

.code-projects { display: grid; gap: 16px; }
.code-changes { overflow-wrap: anywhere; min-width: 0; }
.code-heading { display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: 8px 24px; }
.code-heading .title { margin: 0; }
.code-totals { display: flex; flex-wrap: wrap; gap: 12px 24px; margin: 0; font-size: 24px; font-weight: 600; }
.code-additions { color: var(--status-success); }
.code-deletions { color: var(--status-danger); }
.code-branch { color: var(--ink-dim); font-weight: 400; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin: 8px 0 16px; }
.code-branch a { color: inherit; }
.code-chart { display: block; width: 100%; height: auto; color: var(--ink-dim); }
.code-chart text { fill: currentColor; font-size: 14px; }
.code-chart .additions { fill: var(--status-success); }
.code-chart .deletions { fill: var(--status-danger); }
.code-legend { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 24px; color: var(--ink-dim); font-size: var(--type-body); }
.code-legend span { display: inline-flex; align-items: center; gap: 8px; }
.code-legend i { width: 10px; height: 10px; border-radius: 50%; flex: none; }
.code-legend .additions { background: var(--status-success); }
.code-legend .deletions { background: var(--status-danger); }
.code-legend .code-scale { margin-left: auto; }
.code-details { margin-top: 12px; }
.code-details ul { padding-left: 20px; }

.recent-push-list { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.recent-push-item { min-width: 0; border: 1px solid color-mix(in srgb, var(--hairline) 16%, transparent); border-radius: var(--radius-tile); padding: 14px; }
.recent-push-name { font-weight: 600; overflow-wrap: anywhere; margin: 0 0 6px; }
.recent-push-name a, .recent-push-commit a { color: var(--ink); }
.recent-push-meta { margin: 4px 0; color: var(--ink-dim); font-size: var(--type-caption); overflow-wrap: anywhere; }
.recent-push-total { display: flex; gap: 12px; flex-wrap: wrap; align-items: baseline; font-variant-numeric: tabular-nums; font-weight: 600; margin: 10px 0 4px; }
.recent-push-additions { color: var(--status-success); }
.recent-push-deletions { color: var(--status-danger); }
.recent-push-commits { margin-top: 7px; }
.recent-push-commits summary { cursor: pointer; min-height: 28px; }
.recent-push-commits ul { margin: 4px 0 0; padding-left: 20px; }
@media (max-width: 760px) {
  .recent-push-list { grid-template-columns: 1fr; }
  .recent-push-item { padding: 12px; }
}
@media (max-width: 480px) {
  .code-totals { font-size: 20px; }
  .code-chart text { font-size: 14px; }
  .code-legend { gap: 8px 16px; }
}
/* --- a11y + responsive --- */
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 6px; }
@media (max-width: 760px) {
  /* section-level layout collapses to one column on a narrow screen; the metric readouts are
     grouped inset-LISTS (.mgroup of .mrow rows), already a single dense column at every width */
  .bento, .langlegend, .lanes { grid-template-columns: 1fr; }
  .hero .kpi { gap: 18px; }
  .hero .stats { gap: 18px; }
}
/* Phone tier (Apple HIG / WCAG 2.5.5): >=44px touch targets, tighter margins, the dense
   contribution rows reflow at the phone breakpoint. */
@media (max-width: 480px) {
  .wrap { padding: 16px 12px 48px; }
  .section-head { flex-wrap: wrap; }
  .hero .stats { flex-wrap: wrap; gap: 14px; }
  .switcher { width: 100%; }
  .switcher button { flex: 1; min-height: 44px; }
  .rrow { min-height: 44px; }
}
""" + _nav_parts()[1] + """
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
@media (prefers-reduced-transparency: reduce) {
  .panel, .switcher, .mgroup, .rrow { -webkit-backdrop-filter: none; backdrop-filter: none;
    background: var(--surface); }
}
"""
    # Choose between existing theme text/background roles for filled-bar labels.
    # Every active theme keeps the same component and its own semantic palette.
    def luminance(color):
        channels = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
        linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
        return sum(v * weight for v, weight in zip(linear, (.2126, .7152, .0722)))
    def contrast(first, second):
        a, b = sorted((luminance(first), luminance(second)))
        return (b + .05) / (a + .05)
    for name, theme in THEMES.items():
        for group, role in (("pass", "status-success"), ("fail", "status-danger"),
                            ("pending", "status-warning"), ("other", "ink-dim")):
            ink = max(("backdrop", "ink-strong"), key=lambda candidate: contrast(theme[candidate], theme[role]))
            selector = "" if name == DEFAULT_THEME else name
            css += f'[data-theme="{selector}"] .ci-bar-segment.ci-{group} {{ --ci-count-ink: var(--{ink}); }}\n'
    return css


def _svg_icon(paths: str) -> str:
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{paths}</svg>'


# Minimal inline Lucide glyphs (currentColor via CSS stroke) for tile labels.
_ICONS = {
    "fire": '<path d="M12 2c1 4 4 5 4 9a4 4 0 0 1-8 0c0-1.5.7-2.4 1.3-3.2C10.5 6.5 11 4 12 2Z"/>',
    "commit": '<circle cx="12" cy="12" r="3.2"/><path d="M3 12h5.8M15.2 12H21"/>',
    "ci": '<path d="M20 6 9 17l-5-5"/>',
    "workflow": '<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="15" width="6" height="6" rx="1"/><path d="M9 6h6a3 3 0 0 1 3 3v6"/>',
    "release": '<path d="M3 11l8-8 10 10-8 8z"/><circle cx="8.5" cy="8.5" r="1.4"/>',
    "code": '<path d="m8 6-5 6 5 6M16 6l5 6-5 6"/>',
    "calendar": '<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M3 9h18M8 2.5v4M16 2.5v4"/>',
    "star": '<path d="m12 3 2.6 5.6L21 9.3l-4.5 4.3 1.1 6.1L12 17l-5.6 2.7 1.1-6.1L3 9.3l6.4-.7z"/>',
}



_NAV_LINKS = [("home", "index.html"), ("showcase", "showcase.html"),
              ("studio", "studio.html"), ("settings", "settings.html")]


def _nav_parts() -> tuple[str, str]:
    """The governed site-nav band (P5-BOARD B-1b) rendered in the page's own language."""
    from scripts.rendering.webkit.components import render_nav
    return render_nav("liquid-glass", _NAV_LINKS, active="index.html")


def _nav_band_html() -> str:
    return _nav_parts()[0]


def _hero() -> str:
    from base64 import b64encode
    from scripts.rendering.icons import LUCIDE
    avatar = b64encode((Path(__file__).resolve().parents[2] / "assets/profile-avatar.jpg").read_bytes()).decode("ascii")
    metas = "".join(
        f'<button type="button" data-theme-set="{name}" aria-pressed="{str(name == DEFAULT_THEME).lower()}" '
        f'title="{THEME_META[name]["blurb"]}">{THEME_META[name]["label"]}</button>'
        for name in THEMES
    )
    return f"""
  <div class="dashboard-toolbar">
    {_nav_band_html()}
    <div class="switcher" role="group" aria-label="Theme">{metas}</div>
  </div>
  <header class="panel hero" id="overview" tabindex="-1">
    <div class="hero-content">
      <div class="profile-heading">
        <img class="profile-avatar" src="data:image/jpeg;base64,{avatar}" width="64" height="64" alt="">
        <div>
          <p class="eyebrow">Activity overview</p>
          <h1 id="hero-name">@jguida941</h1>
        </div>
      </div>
      <p class="tag" id="hero-tag" role="status"></p>
      <div class="kpi">
        <div class="contribution-primary">
          <div class="kpi-label">{_svg_icon(LUCIDE['calendar'])}<span id="hero-contribution-window">Contributions</span></div>
          <div class="kpi-value num" id="hero-contribution-total">n/a</div>
        </div>
        <div class="stats">
          <div class="stat">{_svg_icon(LUCIDE['calendar_check'])}<div class="v num" data-calendar-fact="calendar.active_days">n/a</div><div class="l">Active days</div></div>
          <div class="stat">{_svg_icon(LUCIDE['globe'])}<div class="v num" data-inventory-fact="inventory.public_total">—</div><div class="l">Public repos</div></div>
          <div class="stat">{_svg_icon(LUCIDE['star'])}<div class="v num" data-bind="snapshot.total_stars">—</div><div class="l">Stargazers</div></div>
        </div>
      </div>
    </div>
    <div class="hero-footer">
      <div class="live">{_svg_icon(LUCIDE['clock'])}<span id="updated">Update time unavailable</span></div>
      <a class="github-profile-link" href="https://github.com/jguida941">{_GITHUB_MARK}<span>View GitHub profile</span></a>
    </div>
  </header>"""


def _workflow_breakdown() -> str:
    rows = []
    fields = (("configured_repos", "Configured repositories"),
              ("eligible_repos", "Eligible repositories"),
              ("workflow_files", "Workflow files"),
              ("unknown_workflow_repos", "Unknown workflow observations"),
              ("status", "Observation status"))
    for key, label in (("public", "Public"), ("private", "Private"), ("combined", "Combined")):
        items = "".join(
            f'<div class="mrow"><span class="ms">{caption}</span>'
            f'<span class="num" data-bind="automation_display.{key}.{field}">n/a</span></div>'
            for field, caption in fields
        )
        rows.append(f'<h3 class="mt">{label}</h3><div class="mgroup">{items}</div>'
                    f'<p class="ms" data-bind="automation_display.{key}.qualification">Workflow observation unavailable</p>')
    return "".join(rows)


def _scorecard() -> str:
    return f"""
  <section class="panel" id="automation" tabindex="-1">
    <div class="section-head"><div><p class="eyebrow">GitHub Signals</p><h2 class="title">Builder Scorecard</h2></div></div>
    <hr class="hairline">
    <div class="ring-row" style="margin-bottom:14px">
      <div class="ring" id="ci-ring"><span class="num" data-bind="automation_display.combined.adoption">—</span></div>
      <div><div class="mt">{AUTOMATION_ADOPTION_LABEL}</div><div class="ms" data-bind="automation_display.combined.gauge_detail">Workflow observation unavailable</div></div>
    </div>
    <div class="mgroup">
      <div class="mrow"><span class="ml"><span class="mt">{_svg_icon(_ICONS['fire'])} active days</span><span class="ms" data-calendar-window>GitHub calendar dates</span></span><span class="mv num" data-calendar-fact="calendar.active_days">n/a</span></div>
      <div class="mrow"><span class="ml"><span class="mt">{_svg_icon(_ICONS['commit'])} active repos</span><span class="ms">last 7 days</span></span><span class="mv num" data-bind="scorecard.active_repos_7d">—</span></div>
      <div class="mrow"><span class="ml"><span class="mt">{_svg_icon(_ICONS['workflow'])} {AUTOMATION_FILES_LABEL}</span><span class="ms">observed default-branch HEAD</span></span><span class="mv num" data-bind="automation_display.combined.workflow_files">—</span></div>
      <div class="mrow"><span class="ml"><span class="mt">{_svg_icon(_ICONS['release'])} releases</span><span class="ms">last 30 days</span></span><span class="mv num" data-bind="scorecard.releases_30d">—</span></div>
      <div class="mrow"><span class="ml"><span class="mt">{_svg_icon(_ICONS['code'])} <span id="lang-name">primary language</span></span><span class="ms">share of code</span></span><span class="mv num" data-bind="scorecard.primary_lang_share_pct" data-suffix="%" data-round="0">—</span></div>
      <div class="mrow"><span class="ml"><span class="mt">{_svg_icon(_ICONS['calendar'])} last push</span><span class="ms">days since last commit</span></span><span class="mv num" data-bind="scorecard.days_since_last_push" data-suffix="d" data-round="0">—</span></div>
    </div>
    <p class="ms" data-bind="automation_display.combined.qualification">Workflow observation unavailable</p>
    <details>
      <summary class="mt">Workflow configuration breakdown</summary>
      <p class="ms">{escape(AUTOMATION_SCOPE)} {escape(AUTOMATION_MEANING)}</p>
      {_workflow_breakdown()}
    </details>
  </section>"""


def _ci_observatory() -> str:
    """One personal CI activity view, shared with the README's saved projection."""
    from scripts.rendering.icons import LUCIDE
    return f"""
  <section class="panel ci-observatory" id="ci-observatory" tabindex="-1" aria-labelledby="ci-observatory-title">
    <div class="ci-summary-head">
      <div class="ci-heading">{_svg_icon(LUCIDE['workflow'])}<div><h2 class="title" id="ci-observatory-title">CI activity</h2><p class="ci-subtitle">Workflow runs and results</p></div></div>
      <div class="ci-header-metrics" id="ci-header-metrics" data-role="ci-header-metrics" aria-label="Sampled workflow outcomes"></div>
    </div>
    <div class="ci-plot-scroll" id="ci-timeline-scroll">
      <div class="ci-axis" id="ci-timeline-axis"></div><div id="ci-timeline-rows" aria-label="Personal repository workflow samples"></div>
    </div>
    <div class="ci-sample-footer">
      <p class="section-meta" id="ci-observatory-note">Workflow history unavailable</p>
      <p class="section-meta" id="ci-observatory-count" role="status">Run count unavailable</p>
      <div class="ci-legend" id="ci-legend" data-role="ci-legend" aria-label="Workflow outcomes"></div>
    </div>
    <details class="ci-sample-details"><summary>Sampling details</summary><p class="section-meta" id="ci-observatory-scope"></p></details>
  </section>"""


def _languages() -> str:
    return """
  <section class="panel" id="languages" tabindex="-1">
    <div class="section-head"><div><p class="eyebrow">Code Composition</p><h2 class="title">Language Breakdown</h2></div><span class="section-meta" id="lang-count">—</span></div>
    <hr class="hairline">
    <div class="lang-bars">
      <div class="langbar" id="langbar"></div>
      <div class="langlegend" id="langlegend"></div>
    </div>
  </section>"""


def _calendar() -> str:
    return """
  <section class="panel" id="calendar-panel" tabindex="-1">
    <div class="section-head"><div><p class="eyebrow">GitHub Activity</p><h2 class="title">Contribution Calendar</h2></div><span class="section-meta" id="cal-total">n/a</span></div>
    <hr class="hairline">
    <p id="calendar-status" role="status">Loading contribution calendar…</p>
    <div class="cal-wrap"><div class="cal" id="cal"></div></div>
    <div class="cal-foot"><span id="cal-months"></span><span class="cal-scale">Less <span class="cal-swatches" id="cal-scale"></span> More</span></div>
  </section>"""


def _weekly() -> str:
    return """
  <section class="panel" id="weekly-contributions" tabindex="-1">
    <div class="section-head"><div><p class="eyebrow">Contribution calendar</p><h2 class="title">Weekly contributions</h2></div></div>
    <hr class="hairline">
    <p id="weekly-window" class="section-meta"></p>
    <p id="weekly-status" role="status">Loading weekly contributions…</p>
    <div id="weekly-chart"></div>
    <details class="rhythm-detail"><summary>Weekly numbers</summary><div id="weekly-table"></div></details>
  </section>"""


def _rhythm() -> str:
    return """
  <section class="panel" id="rhythm-panel">
    <div class="section-head"><div><p class="eyebrow">Contributions by weekday</p><h2 class="title">Contribution Rhythm</h2></div></div>
    <hr class="hairline">
    <p class="rhythm-caption" id="rhythm-caption"></p>
    <ul class="rhythm-list" id="rhythm-list"></ul>
    <p class="rhythm-status" id="rhythm-message">Contribution rhythm unavailable</p>
    <p class="rhythm-status" id="rhythm-qualification"></p>
    <details class="rhythm-detail"><summary>How to read this</summary><p id="rhythm-explanation"></p><p id="rhythm-coverage"></p><p id="rhythm-scope"></p></details>
  </section>"""


def _repos_focus() -> str:
    return """
  <div class="code-projects">
    <section class="panel">
      <div class="section-head"><div><p class="eyebrow">Active Focus</p><h2 class="title">Current Focus</h2></div></div>
      <hr class="hairline">
      <div class="lanes" id="focus"></div>
    </section>
    <section class="panel code-changes"><div id="activity-code"><h2 class="title">Code changes</h2></div></section>
    <section class="panel project-activity" id="project-activity" tabindex="-1"><div id="activity-project"><h2 class="title">Project activity</h2></div></section>
    <section class="panel recent-pushes" id="recent-pushes" tabindex="-1"><div id="activity-pushes"><h2 class="title">Recent repository pushes</h2></div></section>
    <section class="panel" id="projects" tabindex="-1">
      <div class="section-head"><div><p class="eyebrow">Showcase</p><h2 class="title">Flagship Projects</h2></div></div>
      <hr class="hairline">
      <div class="rows" id="flagship"></div>
    </section>
  </div>"""


def _snapshot() -> str:
    return """
  <section class="panel" id="snapshot" tabindex="-1">
    <div class="section-head"><div><p class="eyebrow">Live GitHub Data</p><h2 class="title">Raw Data Snapshot</h2></div></div>
    <hr class="hairline">
    <div class="mgroup" id="snap-tiles"></div>
    <p class="eyebrow" style="margin:20px 0 0">Pipeline Status</p>
    <div class="chips" id="pipeline"></div>
  </section>"""


def _project_activity_css() -> str:
    """Additive repository/day layout; existing graph and card chrome is untouched."""
    return """
.project-activity { min-width: 0; }
.project-activity .project-activity-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }
.project-activity .project-activity-subtitle { color: var(--ink-dim); font-size: var(--type-caption); margin: 7px 0 0; }
.project-activity .project-activity-periods { display: inline-flex; gap: 4px; padding: 3px; border: 1px solid color-mix(in srgb, var(--hairline) 18%, transparent); border-radius: 12px; }
.project-activity .project-activity-periods button, .project-activity .project-activity-show-all { min-height: 44px; border: 0; padding: 8px 12px; background: transparent; border-radius: 8px; font: inherit; font-size: var(--type-caption); color: var(--ink-dim); cursor: pointer; }
.project-activity .project-activity-periods button[aria-pressed="true"] { background: color-mix(in srgb, var(--accent) 18%, transparent); color: var(--ink-strong); font-weight: 600; }
.project-activity .project-activity-scroll { max-width: 100%; overflow-x: auto; overscroll-behavior-inline: contain; margin-top: 24px; padding: 0 0 6px; }
.project-activity .project-activity-matrix { width: 100%; min-width: 0; }
.project-activity .project-activity-scroll[data-days="30"] .project-activity-matrix { min-width: 720px; }
.project-activity .project-activity-lane, .project-activity .project-activity-date-row { display: grid; grid-template-columns: minmax(160px, 200px) minmax(0, 1fr); column-gap: 16px; align-items: center; }
.project-activity .project-activity-lane { min-height: 48px; padding: 1px 0; border-bottom: 1px solid color-mix(in srgb, var(--hairline) 13%, transparent); }
.project-activity .project-activity-date-row { padding-bottom: 6px; color: var(--ink-dim); font-size: var(--type-caption); }
.project-activity .project-activity-grid { display: grid; grid-template-columns: repeat(var(--project-days), minmax(0, 1fr)); gap: 4px; min-width: 0; align-items: center; }
.project-activity .project-activity-date { position: relative; min-width: 0; height: 24px; }
.project-activity .project-activity-date > span { position: absolute; left: 50%; transform: translateX(-50%); white-space: nowrap; }
.project-activity .project-activity-date:first-child > span { left: 0; transform: none; }
.project-activity .project-activity-date:last-child > span { left: 100%; transform: translateX(-100%); }
.project-activity .project-activity-label { min-width: 0; max-width: 100%; text-align: left; }
.project-activity .project-activity-toggle { display: flex; align-items: center; gap: 8px; min-height: 44px; width: 100%; min-width: 0; padding: 6px 3px; text-align: left; border: 0; background: transparent; font: inherit; color: var(--ink); cursor: pointer; border-radius: 6px; }
.project-activity .project-activity-toggle:disabled { cursor: default; }
.project-activity .project-activity-chevron { display: block; flex: 0 0 12px; font-size: 22px; line-height: 1; text-align: center; color: var(--ink-dim); }
.project-activity .project-activity-toggle[aria-expanded="true"] .project-activity-chevron { transform: rotate(90deg); }
.project-activity .project-activity-name-wrap { min-width: 0; }
.project-activity .project-activity-name { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: var(--ink-strong); font-size: var(--type-body); font-weight: 500; }
.project-activity .project-activity-branch .project-activity-label { padding: 8px 8px 8px 23px; color: var(--ink-dim); font-size: var(--type-caption); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.project-activity .project-activity-branches[hidden] { display: none; }
.project-activity .project-activity-cell { display: block; width: 12px; height: 12px; justify-self: center; border: 1px solid color-mix(in srgb, var(--hairline) 35%, transparent); border-radius: 50%; background: transparent; }
.project-activity .project-activity-cell[data-complete="false"], .project-activity .project-activity-unknown { border-style: dashed; border-color: color-mix(in srgb, var(--ink-dim) 70%, transparent); }
.project-activity [data-level="0"] { background: var(--project-activity-0); }
.project-activity [data-level="1"] { background: var(--project-activity-1); }
.project-activity [data-level="2"] { background: var(--project-activity-2); }
.project-activity [data-level="3"] { background: var(--project-activity-3); }
.project-activity [data-level="4"] { background: var(--project-activity-4); }
.project-activity .project-activity-legend { margin-top: 16px; color: var(--ink-dim); font-size: var(--type-caption); }
.project-activity .project-activity-legend-heading { display: flex; justify-content: space-between; align-items: baseline; gap: 4px 16px; flex-wrap: wrap; margin-bottom: 9px; }
.project-activity .project-activity-legend p { margin: 0; }
.project-activity .project-activity-key { display: flex; gap: 10px 20px; flex-wrap: wrap; align-items: flex-start; }
.project-activity .project-activity-key-item { display: grid; justify-items: center; gap: 5px; min-width: 28px; }
.project-activity .project-activity-swatch { display: block; width: 10px; height: 10px; border: 1px solid color-mix(in srgb, var(--hairline) 35%, transparent); border-radius: 50%; }
.project-activity .project-activity-swatch.project-activity-unknown { border-style: dashed; }
.project-activity .project-activity-qualification { color: var(--ink-dim); font-size: var(--type-caption); margin: 14px 0 0; overflow-wrap: anywhere; }
.project-activity .project-activity-show-all { margin-top: 10px; color: var(--ink); border: 1px solid color-mix(in srgb, var(--hairline) 18%, transparent); }
.project-activity .project-activity-details { margin-top: 10px; color: var(--ink-dim); font-size: var(--type-caption); overflow-wrap: anywhere; }
.project-activity .project-activity-details summary { cursor: pointer; min-height: 44px; display: flex; align-items: center; }
.project-activity .project-activity-details ul { padding-left: 20px; }
@media (max-width: 600px) {
  .project-activity .project-activity-header { display: block; }
  .project-activity .project-activity-periods { margin-top: 14px; }
  .project-activity .project-activity-lane, .project-activity .project-activity-date-row { grid-template-columns: minmax(0, 1fr); gap: 4px; }
  .project-activity .project-activity-date-row > .project-activity-label { display: none; }
  .project-activity .project-activity-lane { padding: 4px 0 8px; }
  .project-activity .project-activity-toggle { padding: 5px 3px; }
  .project-activity .project-activity-cell { width: 10px; height: 10px; }
  .project-activity .project-activity-scroll[data-days="30"] .project-activity-label { position: sticky; left: 0; width: var(--project-visible-width); max-width: var(--project-visible-width); }
  .project-activity .project-activity-branch .project-activity-label { min-height: 36px; }
}
"""


def _script() -> str:
    import json
    from scripts.rendering.icons import LUCIDE
    # Client-side hydration + theme switch. Reads ONLY public fields (no token_mode).
    return """
  <script>
  const DATA_URL = "__DATA_URL__";
  const LANG_COLORS = __LANG_COLORS__;
  const PROFILE_TIMEZONE = __PROFILE_TIMEZONE__;
  const fmt = (n) => {
    if (n == null || isNaN(n)) return "—";
    n = Number(n);
    if (Math.abs(n) >= 1e6) return (n/1e6).toFixed(1)+"M";
    if (Math.abs(n) >= 1e4) return Math.round(n/1e3)+"k";
    return n.toLocaleString("en-US");
  };
  const get = (obj, path) => path.split(".").reduce((o,k)=> (o==null?undefined:o[k]), obj);
  const esc = (s) => String(s==null?"":s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
  const safeUrl = (u) => /^https?:\\/\\//i.test(String(u||"")) ? esc(u) : "#";
  // Status reads by SHAPE + label, never hue alone (DESIGN_SPEC 3.6): 3 distinct glyphs.
  const STATUS_ICON = {
    ok: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>',
    warn: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 2 20h20z"/><path d="M12 10v4M12 16.5v.01"/></svg>',
    bad: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
  };


  function formatUpdatedAt(value) {
    const unavailable = "Update time unavailable";
    if (typeof value !== "string") return unavailable;
    // Accept an actual, explicitly zoned ISO instant; Date.parse alone normalizes
    // impossible dates such as February 30 and guesses a zone for naive input.
    const fields = /^(\\d{4})-(\\d{2})-(\\d{2})T(\\d{2}):(\\d{2}):(\\d{2})(?:\\.\\d{1,6})?(Z|[+-]\\d{2}:\\d{2})$/.exec(value);
    if (!fields) return unavailable;
    const [, yearText, monthText, dayText, hourText, minuteText, secondText, offset] = fields;
    const [year, month, day, hour, minute, second] = [yearText, monthText, dayText, hourText, minuteText, secondText].map(Number);
    const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
    const monthDays = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    if (year < 1 || month < 1 || month > 12 || day < 1 || day > monthDays[month - 1] ||
        hour > 23 || minute > 59 || second > 59 ||
        (offset !== "Z" && (+offset.slice(1, 3) > 23 || +offset.slice(4) > 59))) return unavailable;
    const observed = new Date(value);
    if (isNaN(observed)) return unavailable;
    const parts = new Intl.DateTimeFormat("en-US", {
      timeZone: PROFILE_TIMEZONE, year: "numeric", month: "short", day: "numeric",
      hour: "numeric", minute: "2-digit", timeZoneName: "short",
    }).formatToParts(observed);
    const label = Object.fromEntries(parts.map(part => [part.type, part.value]));
    return `Updated ${label.month} ${label.day}, ${label.year}, ${label.hour}:${label.minute} ${label.dayPeriod} ${label.timeZoneName}`;
  }

  function setTheme(name) {
    document.documentElement.dataset.theme = (name === "__DEFAULT_THEME__") ? "" : name;
    try { localStorage.setItem("dash-theme", name); } catch (e) {}
    document.querySelectorAll("[data-theme-set]").forEach(b =>
      b.setAttribute("aria-pressed", String(b.dataset.themeSet === name)));
  }
  document.querySelectorAll("[data-theme-set]").forEach(b =>
    b.addEventListener("click", () => setTheme(b.dataset.themeSet)));
  const THEMES = __THEME_NAMES__;
  const urlTheme = new URLSearchParams(location.search).get("theme");
  try {
    const t = urlTheme || localStorage.getItem("dash-theme");
    if (t && THEMES.includes(t)) setTheme(t);
  } catch (e) { if (urlTheme && THEMES.includes(urlTheme)) setTheme(urlTheme); }


  let selectedHash = location.hash;
  let interruptedScroll = false;
  addEventListener("wheel", () => { interruptedScroll = true; }, {passive:true});
  addEventListener("touchstart", () => { interruptedScroll = true; }, {passive:true});
  addEventListener("pointerdown", () => { interruptedScroll = true; }, {passive:true});
  addEventListener("keydown", e => { if (["PageDown","PageUp","ArrowDown","ArrowUp","Home","End"," "].includes(e.key)) interruptedScroll = true; });
  addEventListener("hashchange", () => { selectedHash = location.hash; interruptedScroll = false; });
  function realignSelectedHash() {
    if (!selectedHash || interruptedScroll || selectedHash !== location.hash) return;
    let id;
    try { id = decodeURIComponent(selectedHash.slice(1)); } catch (_) { return; }
    const target = document.getElementById(id);
    if (!target) return;
    requestAnimationFrame(() => { if (!interruptedScroll && location.hash === selectedHash) target.scrollIntoView({block:"start"}); });
  }


  function hydrateCodeChanges(a) {
    a=a||{};
    const code=a.code_changes||{}, cohort=a.cohort||{}, selection=code.selection||{}, history=code.history||{};
    const start=Date.parse((a.window_start||"").slice(0,10)+"T00:00:00Z"), end=Date.parse((a.window_end||"").slice(0,10)+"T00:00:00Z");
    const days=Math.round((end-start)/86400000)+1;
    const unavailable=code.additions==null||code.status==="unavailable";
    const windowText=(Number.isFinite(days)&&days>0?`Last ${days} days`:"Observation window unavailable")+(!unavailable&&!code.complete?" · Limited coverage":"");
    const repository=r=>typeof r==="string"&&/^[A-Za-z0-9_.-]+\\/[A-Za-z0-9_.-]+$/.test(r);
    const commitLink=repository(code.repository)&&/^[0-9a-f]{40}$/.test(code.head_sha||"")?`https://github.com/${code.repository}/commit/${code.head_sha}`:"#";
    const identity=`${code.repository||""} · ${code.ref||""} · ${code.head_sha||""}`;
    const totals=unavailable?"":`<p class="code-totals"><span class="code-additions">+${esc(code.additions.toLocaleString("en-US"))}</span><span class="code-deletions">−${esc(code.deletions.toLocaleString("en-US"))}</span></p>`;
    let html=`<div class="code-heading"><h2 class="title">Code changes</h2>${totals}</div><p class="section-meta">${windowText}</p>`;
    const daily=code.daily||[];
    if(unavailable) html+='<p>Code changes unavailable</p>';
    else {
      const branch=(code.ref||"").startsWith("refs/heads/")?code.ref.slice(11):(code.ref||"");
      html+=`<p class="code-branch" title="${esc(identity)}">Latest observed pushed branch · ${esc(code.repository)} · ${esc(branch)} · <a href="${commitLink}" title="${esc(code.head_sha)}">${esc((code.head_sha||"").slice(0,7))}</a></p>`;
      // Presentation bins retain only observed counts; missing signs stay unknown.
      const bucketSize=Math.max(1,Math.ceil(daily.length/60)), buckets=[];
      for(let i=0;i<daily.length;i+=bucketSize) {
        const rows=daily.slice(i,i+bucketSize), bucket={date:rows[0].date,endDate:rows.at(-1).date,complete:rows.every(d=>d.complete)};
        for(const kind of ["additions","deletions"]) {
          const known=rows.map(d=>d[kind]).filter(Number.isInteger);
          bucket[kind]=known.length?known.reduce((sum,v)=>sum+v,0):null;
          bucket.complete=bucket.complete&&known.length===rows.length;
        }
        buckets.push(bucket);
      }
      const maximum=Math.max(1,...buckets.flatMap(d=>[d.additions||0,d.deletions||0]));
      const isYear=Number.isFinite(days)&&days>=365&&daily.length>=365;
      const cap=isYear?maximum:10**Math.ceil(Math.log10(maximum)), halfHeight=116, zero=132, right=632;
      const middle=isYear?Math.floor(cap/2):10**Math.floor(Math.log10(cap)/2), ticks=[...new Set([-cap,-middle,0,middle,cap])];
      const tickLabel=v=>{
        const value=Math.abs(v);
        return (v<0?"−":"")+(value>=1000?`${value/1000}k`:value);
      };
      // The 14px theme font needs room for the longest signed Y-axis tick.
      // Reserve the same chart-scale inset on phone and desktop without dropping the minus sign.
      const longestTick=Math.max(...ticks.map(v=>tickLabel(v).length));
      const left=Math.min(right-160, Math.max(64, 24+14*longestTick));
      const magnitude=v=>isYear?halfHeight*v/cap:halfHeight*Math.log1p(v)/Math.log1p(cap);
      let guides=ticks.map(v=>{
        const y=zero-Math.sign(v)*magnitude(Math.abs(v)), label=tickLabel(v);
        return `<line x1="${left}" y1="${y}" x2="${right}" y2="${y}" stroke="currentColor" stroke-opacity="${v===0?.65:.2}"/><text data-role="code-y-tick" x="${left-8}" y="${y+5}" text-anchor="end">${label}</text>`;
      }).join("");
      const step=(right-left)/Math.max(1,buckets.length), width=Math.min(18,step*.7);
      let bars=''; buckets.forEach((d,i)=>{
        for(const kind of ["additions","deletions"]) {
          const v=d[kind]; if(!Number.isInteger(v)||v<=0) continue;
          const h=magnitude(v), dates=d.date+(bucketSize>1?` – ${d.endDate}`:"");
          bars+=`<rect x="${left+(i+.5)*step-width/2}" y="${kind==="additions"?zero-h:zero}" width="${width}" height="${h}" class="${kind}" data-role="code-change-bar" data-kind="${kind}" data-date="${esc(d.date)}"${bucketSize>1?` data-end-date="${esc(d.endDate)}"`:""} data-value="${v}"><title>${esc(dates)}: ${v} observed ${kind}${d.complete?"":" (partial)"}</title></rect>`;
        }
      });
      if(!bars) {
        const known=buckets.some(d=>Number.isInteger(d.additions)||Number.isInteger(d.deletions));
        bars=`<text x="${(left+right)/2}" y="${zero-20}" text-anchor="middle">${known?"No line changes observed":"Line counts unavailable"}</text>`;
      }
      const months=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
      const dates=daily.length?[...new Set([0,1,2,3,4].map(i=>Math.round((daily.length-1)*i/4)))].map(i=>{
        const day=new Date(daily[i].date+"T00:00:00Z"), label=`${months[day.getUTCMonth()]} ${day.getUTCDate()}`;
        return `<text x="${left+(right-left)*i/Math.max(1,daily.length-1)}" y="280" text-anchor="${i===0?"start":i===daily.length-1?"end":"middle"}">${label}</text>`;
      }).join(""):"";
      html+=`<svg class="code-chart" viewBox="0 0 640 300" role="img" aria-label="Observed additions above zero and deletions below, ${isYear?"proportional":"logarithmic"} magnitude scale">${guides}${bars}${dates}</svg><div class="code-legend"><span><i class="additions" aria-hidden="true"></i>Additions</span><span><i class="deletions" aria-hidden="true"></i>Deletions</span><span class="code-scale">${isYear?"Proportional scale":"Log scale"}${bucketSize>1?` · ${bucketSize}-day totals`:""}</span></div>`;
    }
    html+=`<details class="rhythm-detail code-details"><summary>How to read this</summary><p>${esc(a.window_start||"unavailable")} – ${esc(a.window_end||"unavailable")} UTC</p><p>Latest observed pushed branch · ${esc(identity)}</p><p>Inspected ${esc(cohort.queried??"unknown")} of ${esc(cohort.eligible??"unknown")} eligible recently pushed repositories</p><p>${esc(code.stats_observed??0)} of ${esc(code.commit_count??0)} observed non-merge commits have line stats; ${esc(code.excluded_merges??0)} merges excluded.</p><p>Selection: ${esc(selection.status||"unavailable")} · ${esc(selection.reason||"coverage unknown")}. History: ${esc(history.status||"unavailable")} · ${esc(history.reason||"coverage unknown")}.</p><p>Summed non-merge commit line changes reachable from this head; not net tree size or all branches. Missing history is not zero.</p><ul>${daily.map(d=>`<li>${esc(d.date)}: ${esc(d.additions??"unavailable")} additions; ${esc(d.deletions??"unavailable")} deletions</li>`).join("")}</ul></details>`;
    document.getElementById("activity-code").innerHTML=html;
  }



  let projectActivity = null, projectDays = 14, projectShowAll = false;
  const projectExpanded = new Set();
  const projectCount = value => Number.isSafeInteger(value) && value >= 0;

  function validProjectDates(dates) {
    return Array.isArray(dates) && dates.length === 30 && dates.every((date, index) => {
      if (typeof date !== "string" || !/^\\d{4}-\\d{2}-\\d{2}$/.test(date)) return false;
      const time = Date.parse(date + "T00:00:00Z");
      return Number.isFinite(time) && new Date(time).toISOString().slice(0, 10) === date &&
        (index === 0 || time - Date.parse(dates[index - 1] + "T00:00:00Z") === 86400000);
    });
  }

  function projectCellLabel(repository, ref, day, today) {
    const known = projectCount(day.count), complete = day.complete === true;
    const count = !known ? "Push count unavailable" : day.count === 0 ? "0 observed pushes" :
      `${complete ? "" : "At least "}${day.count.toLocaleString("en-US")} observed ${day.count === 1 ? "push" : "pushes"}`;
    const coverage = complete ? "Complete observed history" : day.date === today ?
      "Today in progress; observation incomplete" : "Observation incomplete; missing history is not zero";
    return `${repository}${ref ? " · " + ref : ""} · ${day.date} UTC: ${count}. ${coverage}.`;
  }

  function projectCells(repository, ref, daily, dates, today, emptyDaily = null) {
    const byDate = new Map((Array.isArray(daily) ? daily : []).filter(day => day && typeof day.date === "string").map(day => [day.date, day]));
    const defaults = new Map((Array.isArray(emptyDaily) ? emptyDaily : []).filter(day => day &&
      typeof day.date === "string" && ((day.count === 0 && day.complete === true && day.level === 0) ||
        (day.count === null && day.complete === false && day.level === null))).map(day => [day.date, day]));
    return dates.map(date => {
      const supplied = byDate.get(date) || defaults.get(date) || {};
      const known = projectCount(supplied.count) && (supplied.count > 0 || supplied.complete === true);
      const day = {date, count:known ? supplied.count : null, complete:known && supplied.complete === true, level:supplied.level};
      const level = known && Number.isInteger(day.level) && day.level >= 0 && day.level <= 4 && (day.count === 0) === (day.level === 0);
      const label = projectCellLabel(repository, ref, day, today);
      return `<span class="project-activity-cell" role="cell" data-role="project-activity-cell" data-repository="${esc(repository)}"${ref ? ` data-ref="${esc(ref)}"` : ""} data-date="${esc(date)}" data-complete="${day.complete === true}"${known ? ` data-count="${day.count}"` : ""}${level ? ` data-level="${day.level}"` : ""} aria-label="${esc(label)}" title="${esc(label)}"></span>`;
    }).join("");
  }

  function projectLegend(scale) {
    const bands = (Array.isArray(scale.bands) ? scale.bands : []).filter(band => band &&
      projectCount(band.lower) && band.lower > 0 && projectCount(band.upper) && band.upper >= band.lower &&
      Number.isInteger(band.level) && band.level >= 1 && band.level <= 4);
    const swatch = (level, label, extra = "", description = label) => `<span class="project-activity-key-item" role="img" aria-label="${esc(description)}" title="${esc(description)}"><i class="project-activity-swatch${extra}"${level == null ? "" : ` data-level="${level}"`} aria-hidden="true"></i><span>${esc(label)}</span></span>`;
    const positive = bands.map(band => swatch(band.level, band.lower === band.upper ? String(band.lower) : `${band.lower}–${band.upper}`)).join("");
    return `<div class="project-activity-legend" data-role="project-activity-legend"><div class="project-activity-legend-heading"><p>${bands.length ? "Pushes/day · low → high" : "No positive push counts to scale"}</p><span>Dashed: partial</span></div><div class="project-activity-key">${swatch(0, "0", "", "0 observed pushes; complete past-day observation")}${positive}${swatch(null, "Unknown", " project-activity-unknown", "Push count unknown; observation incomplete or unavailable")}</div></div>`;
  }

  function sizeProjectActivity(newest = false, scrollLeft = null) {
    const scroller = document.querySelector("#project-activity .project-activity-scroll");
    if (!scroller) return;
    scroller.style.setProperty("--project-visible-width", `${scroller.clientWidth}px`);
    if (newest) scroller.scrollLeft = scroller.scrollWidth - scroller.clientWidth;
    else if (scrollLeft != null) scroller.scrollLeft = scrollLeft;
  }

  function renderProjectActivity({focus = null, newest = false, scrollLeft = null} = {}) {
    const root = document.getElementById("activity-project");
    if (!root) return;
    const model = projectActivity || {}, scale = model.scale || {};
    const valid = model.schema === "profile-project-activity/v1" && validProjectDates(model.dates);
    const rows = valid && Array.isArray(model.rows) ? model.rows.filter(row => row && typeof row.repository === "string" && Array.isArray(row.daily)).slice(0,20) : [];
    const visible = rows.slice(0, projectShowAll ? rows.length : 8), dates = valid ? model.dates.slice(-projectDays) : [];
    const today = valid ? model.dates.at(-1) : null, cutoff = valid && typeof model.observed_at === "string" ? model.observed_at : null;
    const context = valid ? `Last ${projectDays} days${model.complete === true ? "" : " · Limited coverage"}` : "Observation cutoff unavailable";
    let html = `<div class="project-activity-header"><div><h2 class="title">Project activity</h2><p class="project-activity-subtitle">${context}</p></div>`;
    html += `<div class="project-activity-periods" role="group" aria-label="Project activity time window"><button type="button" data-project-period="14" aria-pressed="${projectDays === 14}" aria-controls="project-activity-matrix">14 days</button><button type="button" data-project-period="30" aria-pressed="${projectDays === 30}" aria-controls="project-activity-matrix">30 days</button></div></div>`;
    if (valid && model.complete === true && model.observed_pushes === 0) html += '<p class="project-activity-qualification">No push events observed in this window.</p>';
    if (valid && model.status === "unavailable" && rows.length) html += '<p class="project-activity-qualification">Project activity unavailable. Missing history is not zero.</p>';
    if (!valid || !rows.length) {
      html += `<div id="project-activity-matrix"><p class="project-activity-qualification">${valid && model.complete === true ? "No eligible repositories in the received cohort." : "Project activity unavailable. Missing history is not zero."}</p></div>`;
    } else {
      const markers = new Set([0, Math.floor((dates.length - 1) / 2), dates.length - 1]);
      const dateLabel = date => new Date(date + "T00:00:00Z").toLocaleDateString("en-US", {month:"short", day:"numeric", timeZone:"UTC"});
      html += `<div class="project-activity-scroll" data-days="${projectDays}" role="region" aria-label="Repository activity dates${projectDays === 30 ? "; scroll horizontally for earlier dates" : ""}"${projectDays === 30 ? ' tabindex="0"' : ""}><div class="project-activity-matrix" id="project-activity-matrix" role="table" aria-label="Observed branch pushes by repository and UTC day" style="--project-days:${projectDays}"><div class="project-activity-date-row" role="row"><span class="project-activity-label" role="columnheader">Repository</span><div class="project-activity-grid" role="presentation">${dates.map((date,index) => `<span class="project-activity-date" role="columnheader" aria-label="${esc(date)} UTC">${markers.has(index) ? `<span>${esc(dateLabel(date))}</span>` : ""}</span>`).join("")}</div></div>`;
      visible.forEach((row, index) => {
        const repository = row.repository, withheld = row.branch_details_withheld === true;
        const branches = (!withheld && Array.isArray(row.branches) ? row.branches : []).filter(branch => branch && typeof branch.ref === "string" && Array.isArray(branch.daily));
        const expanded = branches.length > 0 && projectExpanded.has(repository), branchId = `project-activity-branches-${index}`;
        const branchCount = withheld ? (Number.isSafeInteger(row.observed_branch_count) && row.observed_branch_count >= 0 ? row.observed_branch_count : null) : branches.length;
        const shortName = repository.split("/").at(-1), branchText = branchCount === null ? "Branch details withheld" : `${branchCount} observed ${branchCount === 1 ? "branch" : "branches"}${withheld ? " · details withheld" : ""}`;
        html += `<div role="rowgroup"><div class="project-activity-lane" role="row" data-role="project-activity-row" data-repository="${esc(repository)}"><div class="project-activity-label" role="rowheader"><button type="button" class="project-activity-toggle" data-project-branch-toggle="${index}" aria-expanded="${expanded}" aria-controls="${branchId}" aria-label="${esc(repository)} · ${branchText}" title="${esc(repository)} · ${branchText}"${branches.length ? "" : " disabled"}><span class="project-activity-chevron" aria-hidden="true">›</span><span class="project-activity-name-wrap"><span class="project-activity-name" title="${esc(repository)}">${esc(shortName)}</span></span></button></div><div class="project-activity-grid" role="presentation">${projectCells(repository, null, row.daily, dates, today)}</div></div>`;
        html += `<div class="project-activity-branches" id="${branchId}" role="presentation"${expanded ? "" : " hidden"}>${expanded ? branches.map(branch => `<div class="project-activity-lane project-activity-branch" role="row" data-role="project-activity-branch" data-repository="${esc(repository)}" data-ref="${esc(branch.ref)}"><span class="project-activity-label" role="rowheader" title="${esc(branch.ref)}">${esc(branch.ref.replace(/^refs\\/heads\\//, ""))}</span><div class="project-activity-grid" role="presentation">${projectCells(repository, branch.ref, branch.daily, dates, today, row.branch_empty_daily)}</div></div>`).join("") : ""}</div></div>`;
      });
      html += '</div></div>';
      if (rows.length > 8) html += `<button type="button" class="project-activity-show-all" data-project-show-all aria-expanded="${projectShowAll}" aria-controls="project-activity-matrix">${projectShowAll ? "Show first 8 repositories" : `Show all ${rows.length} repositories`}</button>`;
    }
    html += projectLegend(valid ? scale : {});
    html += `<details class="project-activity-details"><summary>How to read this</summary><p>${esc(model.meaning || "Counts are observed branch push events, not commits, contributions, or line changes.")}</p><p>${cutoff ? `Observed through ${esc(cutoff)} · today in progress` : "Observation cutoff unavailable"}</p><p>${esc(model.qualification || "Received repository activity is incomplete; exact global ranking is not guaranteed.")}</p><p>One scale across all 30 days, received repositories, and observed branches.${scale.lower_bounds_included ? " Partial positive counts are observed lower bounds." : ""} Each cell uses the push event's UTC date. Repository rows combine their observed branches. Expand a repository to inspect those branches on the same scale. Deleted branches retain their historical pushes.</p><p>Solid zero cells mean no pushes in a complete past-day observation. Unfilled cells mean unknown activity; colored cells with dashed outlines are observed lower bounds. Today remains in progress. The repository list is a bounded received cohort, ordered by its latest qualified observed push.</p>${visible.length ? `<ul>${visible.map(row => `<li>${esc(row.repository)}<ul>${dates.map(date => { const day = row.daily.find(item => item && item.date === date) || {date,count:null,complete:false}; return `<li>${esc(projectCellLabel(row.repository, null, day, today))}</li>`; }).join("")}</ul></li>`).join("")}</ul>` : ""}</details>`;
    root.innerHTML = html;
    root.querySelectorAll("[data-project-period]").forEach(button => button.addEventListener("click", () => {
      const next = button.dataset.projectPeriod === "30" ? 30 : 14;
      const changed = next !== projectDays;
      projectDays = next;
      renderProjectActivity({focus:`[data-project-period="${next}"]`, newest:changed && next === 30});
    }));
    root.querySelectorAll("[data-project-branch-toggle]").forEach(button => button.addEventListener("click", () => {
      const index = Number(button.dataset.projectBranchToggle), row = visible[index];
      if (!row) return;
      if (projectExpanded.has(row.repository)) projectExpanded.delete(row.repository); else projectExpanded.add(row.repository);
      const previous = root.querySelector(".project-activity-scroll");
      renderProjectActivity({focus:`[data-project-branch-toggle="${index}"]`, scrollLeft:previous ? previous.scrollLeft : 0});
    }));
    const all = root.querySelector("[data-project-show-all]");
    if (all) all.addEventListener("click", () => {
      projectShowAll = !projectShowAll;
      const previous = root.querySelector(".project-activity-scroll");
      renderProjectActivity({focus:"[data-project-show-all]", scrollLeft:previous ? previous.scrollLeft : 0});
    });
    sizeProjectActivity(newest, scrollLeft);
    if (focus) root.querySelector(focus)?.focus({preventScroll:true});
  }

  function hydrateProjectActivity(a) {
    projectActivity = a && a.project_activity || null;
    projectDays = 14;
    projectShowAll = false;
    projectExpanded.clear();
    renderProjectActivity();
  }
  addEventListener("resize", () => sizeProjectActivity());

  function hydrateRecentPushes(a) {
    const state = a && a.recent_pushes || {};
    const rows = Array.isArray(state.rows) ? state.rows : [];
    const validRepo = value => {
      if (typeof value !== "string") return false;
      const parts = value.split("/");
      return parts.length === 2 && /^[A-Za-z0-9][A-Za-z0-9-]{0,38}$/.test(parts[0]) &&
        /^[A-Za-z0-9_.-]{1,100}$/.test(parts[1]) && parts[1] !== "." && parts[1] !== "..";
    };
    const validSha = value => typeof value === "string" && /^[0-9a-f]{40}$/.test(value);
    const seen = new Set();
    const items = rows.filter(row => {
      if (!row || !validRepo(row.repository) || seen.has(row.repository.toLowerCase())) return false;
      if (row.metadata_only === true) {
        if (row.activity_type !== "repository_metadata" || typeof row.timestamp !== "string") return false;
      } else if (!validSha(row.after)) return false;
      seen.add(row.repository.toLowerCase());
      return true;
    }).slice(0, 3);
    let html = '<div class="code-heading"><h2 class="title">Recent repository pushes</h2></div>';
    const knownEmpty = Array.isArray(state.rows) && state.rows.length === 0 &&
      state.status === "ok" && state.complete === true;
    html += knownEmpty ? '<p class="section-meta">Complete observation · no recent push events</p>' :
      items.length && items[0].metadata_only !== true ? '<p class="section-meta">Latest observed push per repository · not an all-branch total</p>' :
      '<p class="section-meta">Reported repository push dates · branches and commits unverified</p>';
    if (state.status !== "ok" || state.complete !== true) {
      html += '<p class="section-meta">Observation incomplete · exact global ranking not guaranteed</p>';
    }
    if (!items.length) {
      html += knownEmpty ? '<p>No recent pushes observed</p>' : '<p>Recent pushes unavailable</p>';
    } else {
      html += '<div class="recent-push-list">';
      for (const row of items) {
        if (row.metadata_only === true) {
          const name = row.repository, repoURL = "https://github.com/" + name;
          const timestamp = row.timestamp.slice(0, 16).replace("T", " ") + " UTC";
          html += '<article class="recent-push-item" data-repository="' + esc(name) + '">';
          html += '<p class="recent-push-name"><a href="' + repoURL + '">' + esc(name) + '</a></p>';
          html += '<p class="recent-push-meta">Repository pushed · ' + esc(timestamp) + '</p>';
          html += '<p class="recent-push-meta">Branch and push commits not verified</p>';
          html += '<p class="recent-push-meta">Change totals unavailable</p>';
          html += '</article>';
          continue;
        }
        const name = row.repository, repoURL = "https://github.com/" + name;
        const ref = typeof row.ref === "string" && row.ref.startsWith("refs/heads/") ? row.ref.slice(11) : "branch unavailable";
        const timestamp = typeof row.timestamp === "string" ? row.timestamp.slice(0, 16).replace("T", " ") + " UTC" : "time unavailable";
        const headURL = repoURL + "/commit/" + row.after;
        const commits = Array.isArray(row.commits) ? row.commits : [];
        const verified = row.activity_type === "push" && row.diff_status === "ok" && Number.isSafeInteger(row.additions) && row.additions >= 0 &&
          Number.isSafeInteger(row.deletions) && row.deletions >= 0 &&
          commits.length > 0 && commits.length <= 25 &&
          commits.every(validSha) && new Set(commits).size === commits.length && commits.at(-1) === row.after;
        html += '<article class="recent-push-item" data-repository="' + esc(name) + '">';
        html += '<p class="recent-push-name"><a href="' + repoURL + '">' + esc(name) + '</a></p>';
        html += '<p class="recent-push-meta">Branch · ' + esc(ref) + '</p>';
        html += '<p class="recent-push-meta">' + esc(timestamp) + '</p>';
        html += '<p class="recent-push-meta recent-push-commit">Head · <a href="' + headURL + '">' + esc(row.after.slice(0, 7)) + '</a></p>';
        if (verified) {
          html += '<p class="recent-push-total"><span class="recent-push-additions">+' + row.additions.toLocaleString("en-US") +
            '</span><span class="recent-push-deletions">−' + row.deletions.toLocaleString("en-US") + '</span></p>';
          html += '<p class="recent-push-meta">Tree diff · verified before/after</p>';
          html += '<details class="recent-push-commits"><summary>' + commits.length + ' commits related to this push</summary><ul>';
          for (const sha of commits) {
            html += '<li class="recent-push-commit"><a href="' + repoURL + '/commit/' + sha + '">' + esc(sha.slice(0, 7)) + '</a></li>';
          }
          html += '</ul></details>';
        } else {
          html += '<p class="recent-push-meta">Change totals unverified · related commits unavailable</p>';
        }
        html += '</article>';
      }
      html += '</div>';
    }
    document.getElementById("activity-pushes").innerHTML = html;
  }


  // Only the profile repository's published, bounded Actions sample.
  // Build links from verified positive numeric run IDs; provider strings
  // enter the DOM as text, never as HTML or untrusted URLs.
  const CI_WEEK_GROUPS = ["pass", "fail", "pending", "other", "unknown"];
  const CI_OUTCOME_GROUPS = Object.freeze({success:"pass",failure:"fail",timed_out:"fail",startup_failure:"fail",queued:"pending",in_progress:"pending",action_required:"pending",cancelled:"other",skipped:"other",neutral:"other",stale:"other",unknown:"unknown"});
  const CI_KNOWN_GRAY = ["cancelled", "skipped", "neutral", "stale"];
  const CI_ICON_PATHS = __CI_ICONS__;
  function ciTimestamp(value) {
    if (typeof value !== "string") return null;
    const parts = /^(\\d{4})-(\\d{2})-(\\d{2})T(\\d{2}):(\\d{2}):(\\d{2})(?:\\.(\\d{1,3}))?Z$/.exec(value);
    if (!parts || parts[0] !== value || Number(parts[1]) < 1) return null;
    const parsed = new Date(value);
    if (!Number.isFinite(parsed.getTime()) || parsed.getUTCFullYear() !== Number(parts[1]) ||
        parsed.getUTCMonth()+1 !== Number(parts[2]) || parsed.getUTCDate() !== Number(parts[3]) ||
        parsed.getUTCHours() !== Number(parts[4]) || parsed.getUTCMinutes() !== Number(parts[5]) ||
        parsed.getUTCSeconds() !== Number(parts[6])) return null;
    return parsed.getTime();
  }
  function ciStamp(value) { return new Date(value).toISOString().replace(/\\.000Z$/, "Z"); }
  function ciWeeklyProjection(sample) {
    const zeroOutcomes = () => Object.fromEntries(Object.keys(CI_OUTCOME_GROUPS).map(key=>[key,0]));
    const zeroGroups = () => Object.fromEntries(CI_WEEK_GROUPS.map(key=>[key,0]));
    const value = {status:"unavailable",owner:null,observed_at:null,window_start:null,window_end:null,sample_limit_per_repo:null,observed_runs:null,scale_max:null,weeks:[],repositories:[],outcome_counts:zeroOutcomes(),counts:zeroGroups()};
    if (!sample || sample.schema !== "profile-ci-timeline/v1") return value;
    const owner = sample.owner;
    if (typeof owner !== "string" || owner !== owner.trim() || !/^[A-Za-z0-9][A-Za-z0-9-]{0,38}$/.test(owner)) return value;
    const sourceStart = ciTimestamp(sample.window_start), end = ciTimestamp(sample.window_end);
    if (sourceStart === null || end === null || !(end > sourceStart) || end-sourceStart > 365*86400000) return value;
    const midnight = new Date(end); midnight.setUTCHours(0,0,0,0);
    const start = Math.max(sourceStart,midnight.getTime()-13*86400000);
    const interval = {index:0,start:ciStamp(start),end:ciStamp(end),inclusive_end:true};
    const observed = ciTimestamp(sample.observed_at);
    Object.assign(value,{status:["available","partial","unavailable"].includes(sample.status)?sample.status:"unavailable",owner,observed_at:observed===null?null:ciStamp(observed),window_start:ciStamp(start),window_end:ciStamp(end),weeks:[interval],sample_limit_per_repo:Number.isSafeInteger(sample.sample_limit_per_repo)&&sample.sample_limit_per_repo>0?sample.sample_limit_per_repo:null});
    const seenRepositories = new Set(), seenLocators = new Set();
    for (const raw of Array.isArray(sample.repositories)?sample.repositories:[]) {
      if (!raw || typeof raw !== "object") continue;
      const repository = raw.repository;
      if (typeof repository !== "string" || repository !== repository.trim() || !/^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})\\/[A-Za-z0-9_.-]{1,100}$/.test(repository) || [".",".."].includes(repository.split("/")[1])) continue;
      const repository_id = Number.isSafeInteger(raw.repository_id)&&raw.repository_id>0?raw.repository_id:null;
      let key = repository_id?`github:${repository_id}`:raw.repository_key;
      if (typeof key !== "string" || key !== key.trim() || !/^github:[1-9][0-9]*$/.test(key)) key = repository.toLowerCase();
      if (seenRepositories.has(key) || seenLocators.has(repository.toLowerCase())) continue;
      seenRepositories.add(key); seenLocators.add(repository.toLowerCase());
      if (repository.split("/")[0].toLowerCase() !== owner.toLowerCase()) continue;
      const status = value.status!=="unavailable"&&["available","partial","empty","unavailable"].includes(raw.status)?raw.status:"unavailable";
      const row = {repository,repository_id,repository_key:key,is_private:raw.is_private===true,status,truncated:raw.truncated===true,outside_window:raw.outside_window===true,observed_runs:status==="unavailable"?null:0,runs:[],outcome_counts:zeroOutcomes(),counts:zeroGroups()};
      const seenRuns = new Set();
      for (const run of Array.isArray(raw.runs)&&status!=="unavailable"?raw.runs:[]) {
        if (!run || typeof run !== "object") continue;
        const identity = run.run_id, when = ciTimestamp(run.created_at);
        if (!Number.isSafeInteger(identity) || identity<=0 || seenRuns.has(identity) || when===null || when<start || when>end) continue;
        seenRuns.add(identity);
        const outcome = typeof run.outcome==="string"&&Object.hasOwn(CI_OUTCOME_GROUPS,run.outcome)?run.outcome:"unknown";
        const workflow = typeof run.workflow==="string"?Array.from(run.workflow.replace(/[\\x00-\\x1f\\x7f-\\x9f]/g," ").trim()).slice(0,100).join(""):"";
        const item = {run_id:identity,workflow:workflow||"Workflow",created_at:ciStamp(when),outcome,group:CI_OUTCOME_GROUPS[outcome],url:`https://github.com/${repository}/actions/runs/${identity}`};
        row.runs.push(item); row.outcome_counts[outcome]+=1; row.counts[item.group]+=1; row.observed_runs+=1;
      }
      row.runs.sort((a,b)=>ciTimestamp(a.created_at)-ciTimestamp(b.created_at)||a.run_id-b.run_id);
      row.weeks=[{...interval,count:row.observed_runs||0,...row.counts,runs:row.runs}];
      for (const [outcome,count] of Object.entries(row.outcome_counts)) value.outcome_counts[outcome]+=count;
      for (const [group,count] of Object.entries(row.counts)) value.counts[group]+=count;
      value.repositories.push(row);
    }
    const known = value.repositories.map(row=>row.observed_runs).filter(count=>count!==null);
    value.observed_runs = known.length?known.reduce((sum,count)=>sum+count,0):null;
    const extent=Math.max(value.sample_limit_per_repo||0,...known);
    value.scale_max=extent>0?extent:null;
    return value;
  }
  function ciDateLabel(value) {
    return new Intl.DateTimeFormat("en-US",{month:"short",day:"numeric",timeZone:"UTC"}).format(new Date(value));
  }
  function ciRunDate(value) {
    return new Intl.DateTimeFormat("en-US",{year:"numeric",month:"short",day:"numeric",hour:"2-digit",minute:"2-digit",second:"2-digit",hour12:false,timeZone:"UTC"}).format(new Date(value))+" UTC";
  }
  function ciEmptyLabel(row) {
    return row.status==="unavailable"?"Unavailable":row.status==="empty"?"No runs returned":"No runs observed in window";
  }
  function ciGroupLabel(group,counts) {
    if(group==="other") return CI_KNOWN_GRAY.filter(name=>counts[name]).map(name=>name[0].toUpperCase()+name.slice(1)).join(" / ")||"Other observed outcomes";
    return {pass:"Passed",fail:"Failed",pending:"Pending",unknown:"Unknown"}[group];
  }
  function ciGroupDetail(group,counts) {
    return Object.entries(counts).filter(([outcome,count])=>count&&CI_OUTCOME_GROUPS[outcome]===group).map(([outcome,count])=>outcome.replaceAll("_"," ")+" "+count).join(", ");
  }
  function ciIcon(group) {
    const span=document.createElement("span"); span.className="ci-icon";
    span.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'+CI_ICON_PATHS[group]+'</svg>';
    return span;
  }
  function hydrateCITimeline(sample) {
    const host=document.getElementById("ci-observatory"),axis=document.getElementById("ci-timeline-axis"),lanes=document.getElementById("ci-timeline-rows"),note=document.getElementById("ci-observatory-note"),footer=document.getElementById("ci-observatory-count"),scope=document.getElementById("ci-observatory-scope"),legend=document.getElementById("ci-legend"),metrics=document.getElementById("ci-header-metrics");
    if(!host||!axis||!lanes||!note||!footer||!scope||!legend||!metrics) return;
    for(const node of [axis,lanes,legend,metrics]) node.replaceChildren();
    const projected=ciWeeklyProjection(sample),element=(tag,className,text)=>{const el=document.createElement(tag);if(className)el.className=className;if(text!==undefined)el.textContent=text;return el;};
    host.dataset.status=projected.status;
    host.dataset.scaleMax=projected.scale_max===null?"":String(projected.scale_max);
    const count=projected.observed_runs;
    footer.textContent="Run count unavailable";
    if(!projected.weeks.length){note.textContent="Workflow history unavailable";scope.textContent="Personal repository scope or saved source bounds unavailable.";return;}
    note.textContent=projected.window_start.slice(0,10)+" – "+projected.window_end.slice(0,10)+" UTC";
    const qualification=projected.status==="partial"?"partial sample":projected.status==="unavailable"?"sample unavailable":"sampled history";
    footer.textContent=(count===null?"Run count unavailable":count+" sampled runs")+(projected.repositories.length?" · "+projected.repositories.length+" personal repositories":"")+" · "+qualification;
    scope.textContent="Personal repositories of "+projected.owner+" from the collector's profile-first selection, followed by repositories ordered by latest push; there is no recent-push age cutoff. Saved display window "+projected.window_start+" ≤ created_at ≤ "+projected.window_end+"; the last UTC date is partial. Source observed at "+(projected.observed_at||"unavailable")+". Newest "+(projected.sample_limit_per_repo===null?"an unspecified number of":projected.sample_limit_per_repo)+" runs per repository retained by the collector; displayed counts include only this window and can include any actor or workflow trigger. Partial/truncated samples are lower bounds, unavailable is not zero. Empty rail is unused scale, not another outcome.";
    const groups=CI_WEEK_GROUPS.filter(group=>["pass","fail","pending"].includes(group)||projected.counts[group]);
    metrics.dataset.columns=String(groups.length);
    for(const group of groups){
      const metric=element("div","ci-metric"),value=element("div","ci-metric-value"),label=ciGroupLabel(group,projected.outcome_counts);
      metric.dataset.group=group;value.appendChild(element("span","num",count===null?"—":String(projected.counts[group])));
      metric.appendChild(value);metric.appendChild(element("span","ci-metric-label",label));metrics.appendChild(metric);
      const key=element("span","ci-"+group),marker=element("span","ci-marker");marker.setAttribute("aria-hidden","true");key.appendChild(marker);key.appendChild(element("span","",label));key.title=ciGroupDetail(group,projected.outcome_counts);legend.appendChild(key);
    }
    const ticks=element("div","ci-axis-plot");ticks.appendChild(element("span","","0"));ticks.appendChild(element("span","",projected.scale_max===null?"Scale unavailable":projected.scale_max+" runs"));
    axis.appendChild(element("span","ci-axis-label","Repository"));axis.appendChild(ticks);axis.appendChild(element("span","","Total"));
    const accordions=[];
    for(const row of projected.repositories){
      const lane=element("details","ci-lane"),summary=element("summary","ci-group");lane.name="ci-repository";
      Object.assign(lane.dataset,{role:"ci-repository-row",repository:row.repository,repositoryKey:row.repository_key,private:String(row.is_private),status:row.status});
      if(row.observed_runs!==null)lane.dataset.observedRuns=String(row.observed_runs);
      Object.assign(summary.dataset,{role:"ci-group",repository:row.repository,windowStart:projected.window_start,windowEnd:projected.window_end,weekIndex:"0",runCount:String(row.observed_runs||0)});
      summary.setAttribute("aria-expanded","false");
      const qualifier=(row.status==="partial"||row.truncated||row.outside_window)?" · partial sample":"";
      summary.setAttribute("aria-label",row.repository+(row.is_private?" · Private repository":"")+" · "+(row.observed_runs===null?"unavailable":row.observed_runs+" sampled runs")+qualifier+"; expand workflow details");
      const identity=element("span","ci-identity"),name=row.repository.split("/")[1];
      if(row.is_private){const lock=element("span","ci-private");lock.setAttribute("role","img");lock.setAttribute("aria-label","Private repository");lock.title="Private repository";lock.appendChild(ciIcon("lock"));identity.appendChild(lock);}
      identity.appendChild(element("span","ci-repo-name",name));
      const barWrap=element("span","ci-bar-wrap"),track=element("span","ci-bar-track");
      Object.assign(track.dataset,{role:"ci-bar-track",scaleMax:projected.scale_max===null?"":String(projected.scale_max)});
      const outside=element("span","ci-outside-counts");
      for(const group of CI_WEEK_GROUPS){
        const number=row.counts[group];if(!number)continue;
        const segment=element("span","ci-bar-segment ci-"+group),portion=number/projected.scale_max;
        Object.assign(segment.dataset,{role:"ci-bar-segment",group,count:String(number)});segment.style.width=(portion*100)+"%";
        const meaning=ciGroupDetail(group,row.outcome_counts);segment.title=meaning;segment.setAttribute("aria-label",meaning);
        const numeral=element(portion>=0.07?"span":"strong","",String(number));numeral.dataset.role="ci-count";
        if(portion>=0.07)segment.appendChild(numeral);
        else{const key=element("span","ci-"+group);key.appendChild(numeral);key.appendChild(element("span",""," "+ciGroupLabel(group,row.outcome_counts)));outside.appendChild(key);}
        track.appendChild(segment);
      }
      if(!row.observed_runs){barWrap.appendChild(element("span","ci-empty-state",ciEmptyLabel(row)));track.setAttribute("aria-hidden","true");}
      else barWrap.appendChild(track);
      if(outside.children.length)barWrap.appendChild(outside);
      const total=element("span","ci-row-total");total.dataset.role="ci-row-total";total.appendChild(element("span","",row.observed_runs===null?"—":String(row.observed_runs)));const caret=element("span","ci-caret");caret.setAttribute("aria-hidden","true");total.appendChild(caret);
      summary.appendChild(identity);summary.appendChild(barWrap);summary.appendChild(total);lane.appendChild(summary);
      const context=element("p","ci-row-context",row.repository+" · "+projected.window_start+" ≤ created_at ≤ "+projected.window_end+qualifier);lane.appendChild(context);
      const list=element("ul","ci-run-details");
      for(const run of row.runs){
        const item=element("li","ci-run-detail");Object.assign(item.dataset,{role:"ci-run-detail",repository:row.repository,runId:String(run.run_id),createdAt:run.created_at,outcome:run.outcome});
        const link=element("a","ci-run-link",run.workflow);link.href=run.url;link.rel="noopener noreferrer";link.target="_blank";
        item.appendChild(link);item.appendChild(element("span","ci-run-meta",ciRunDate(run.created_at)+" · "+run.outcome.replaceAll("_"," ")+" · #"+run.run_id));list.appendChild(item);
      }
      if(!row.runs.length)list.appendChild(element("li","ci-empty-state",ciEmptyLabel(row)));
      lane.appendChild(list);accordions.push({lane,summary});
      lane.addEventListener("toggle",()=>{
        summary.setAttribute("aria-expanded",String(lane.open));
        if(lane.open)for(const other of accordions)if(other.lane!==lane){other.lane.open=false;other.summary.setAttribute("aria-expanded","false");}
      });
      lanes.appendChild(lane);
    }
    if(!projected.repositories.length)lanes.appendChild(element("p","section-meta","Personal repository observations unavailable"));
  }

  function hydrate(d) {
    hydrateCITimeline(d.ci_timeline);
    hydrateCodeChanges(d.activity_analytics);
    hydrateProjectActivity(d.activity_analytics);
    hydrateRecentPushes(d.activity_analytics);
    document.querySelectorAll("[data-bind]").forEach(el => {
      let v = get(d, el.getAttribute("data-bind"));
      if (v == null) return;
      const round = el.getAttribute("data-round");
      if (round != null && !isNaN(v)) v = Number(v).toFixed(+round);
      el.textContent = (typeof v === "number" || (round != null)) ? fmt(v) : v;
      const suf = el.getAttribute("data-suffix"); if (suf) el.textContent += suf;
    });
    // hero meta
    if (d.username) document.getElementById("hero-name").textContent = "@" + d.username;
    document.getElementById("updated").textContent = formatUpdatedAt(d.generated_at);
    // CI ring fill
    const ci = get(d, "scorecard.ci_coverage_pct");
    if (ci != null) document.getElementById("ci-ring").style.setProperty("--p", Math.max(0, Math.min(100, ci)));
    // primary language name
    const langs = d.top_languages || [];
    if (langs[0] && langs[0].name) document.getElementById("lang-name").textContent = langs[0].name;
    document.getElementById("lang-count").textContent = (get(d,"snapshot.languages_count")||langs.length) + " languages";
    // language bar + legend
    const top = langs.slice(0, 6);
    const colorFor = (nm) => LANG_COLORS[nm] || "var(--accent)";
    document.getElementById("langbar").innerHTML = top.map(l =>
      `<i style="width:${(l.percent||0).toFixed(2)}%;background:${colorFor(l.name)}"></i>`).join("");
    document.getElementById("langlegend").innerHTML = top.map(l =>
      `<div class="row"><span class="swatch" style="background:${colorFor(l.name)}"></span>`+
      `<span class="nm">${esc(l.name)}</span><span class="pc num">${(l.percent||0).toFixed(1)}%</span></div>`).join("");
    // flagship repos
    const repos = (d.featured_repo_facts || []).slice(0, 5);
    document.getElementById("flagship").innerHTML = repos.map(r => {
      const nm = r.url ? `<a class="nm" href="${safeUrl(r.url)}">${esc(r.name)}</a>` : `<span class="nm">${esc(r.name)}</span>`;
      return `<div class="rrow"><span class="ldot" style="background:${colorFor(r.language)}"></span>${nm}`+
        `<span class="meta">${esc(r.language||"")} · ★ ${fmt(r.stars||0)} · ${esc(r.pushed_ago||"")}</span></div>`;
    }).join("") || `<div class="rrow"><span class="meta">No flagship repositories</span></div>`;
    // focus lanes
    const lanes = [["Now","now"],["Next","next"],["Shipped","shipped"]];
    const lock = `<svg class="lockico" viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>`;
    document.getElementById("focus").innerHTML = lanes.map(([label, key]) => {
      const items = (get(d, "focus."+key) || []).slice(0, 3);
      const body = items.map(it =>
        `<div class="item"><b>${it.is_private?lock+" ":""}${esc(it.title)}</b>${esc(it.detail||"")}</div>`).join("")
        || `<div class="item">—</div>`;
      return `<div class="lane"><h4>${label}</h4>${body}</div>`;
    }).join("");
    // snapshot tiles (deduped: contributions is the hero, not repeated here)
    const TILE = {public_scope_commits:"Commits", public_repos_total:"Public Repos", private_owned_repos:"Private",
      total_stars:"Stargazers", prs_merged:"PRs Merged", ci_repos:"Workflow repos"};
    const rows = (d.snapshot_rows || []).filter(r => TILE[r.key]);
    document.getElementById("snap-tiles").innerHTML = rows.slice(0, 6).map(r =>
      `<div class="mrow"><span class="ml"><span class="mt">${esc(TILE[r.key])}</span>${r.key==="ci_repos"?`<span class="ms">${esc(get(d,"automation_display.combined.qualification")||"Workflow observation unavailable")}</span>`:""}</span><span class="mv num">${esc(r.display_value)}</span></div>`).join("");
    // pipeline status — public source health only (never auth/credential fields)
    const q = d.data_quality || {};
    const cls = (s) => s==="ok"?"ok":(["error","failed","missing"].includes(s)?"bad":"warn");
    const PIPE = [["Workflow observation","ci_status"],["Commits","commits_status"],["Releases","releases_status"],["Events","events_status"]];
    document.getElementById("pipeline").innerHTML = PIPE.map(([nm,k]) => {
      const s = q[k] || "unknown";
      const state = cls(s);
      const label = s === "ok" ? "OK" : esc(s[0].toUpperCase() + s.slice(1));
      return `<span class="chip ${state}">${STATUS_ICON[state] || STATUS_ICON.warn}${nm} · ${label}</span>`;
    }).join("");
    // The README and website select the same reconciled contribution facts.
    const selectedCalendar = d.dashboard_summary;
    const cal = selectedCalendar?.calendar;
    const calendarFacts = Array.isArray(selectedCalendar?.facts) ? selectedCalendar.facts : [];
    document.querySelectorAll("[data-inventory-fact]").forEach(el => {
      const fact = calendarFacts.find(row => row.metric_id === el.getAttribute("data-inventory-fact"));
      el.textContent = Number.isSafeInteger(fact?.value) && fact.value >= 0 && fact?.quality?.status !== "unavailable"
        ? fact.value.toLocaleString("en-US") : "n/a";
    });
    const totalFact = calendarFacts.find(row => row.metric_id === "calendar.total");
    const calendarAvailable = ["exact", "unknown"].includes(cal?.status) &&
      Array.isArray(cal?.days) && cal.days.length > 0 &&
      Number.isSafeInteger(totalFact?.value) && totalFact.value >= 0 &&
      totalFact?.quality?.status !== "unavailable";
    document.querySelectorAll("[data-calendar-fact]").forEach(el => {
      const fact = calendarFacts.find(row => row.metric_id === el.getAttribute("data-calendar-fact"));
      el.textContent = calendarAvailable && Number.isSafeInteger(fact?.value) && fact.value >= 0
        ? fact.value.toLocaleString("en-US") : "n/a";
    });
    const profileFact = calendarFacts.find(row => row.metric_id === "profile.contributions");
    const profileAvailable = profileFact?.quality?.status === "exact" &&
      Number.isSafeInteger(profileFact?.value) && profileFact.value >= 0;
    document.getElementById("hero-contribution-total").textContent = profileAvailable
      ? profileFact.value.toLocaleString("en-US") : "n/a";
    document.getElementById("hero-contribution-window").textContent = "Contributions";
    document.querySelectorAll("[data-calendar-window]").forEach(el => {
      el.textContent = calendarAvailable ? cal.window : "Calendar unavailable";
    });
    if (calendarAvailable) {
      const days = cal.days;
      const maxc = Math.max(1, ...days.map(x => x.count || 0));
      const op = [0, 38, 58, 78, 100];
      const lvl = (c) => c <= 0 ? 0 : (c/maxc <= .25 ? 1 : c/maxc <= .5 ? 2 : c/maxc <= .75 ? 3 : 4);
      const fill = (l) => l ? `background:color-mix(in srgb, var(--accent) ${op[l]}%, transparent)` : "";
      const first = new Date(days[0].date + "T00:00:00Z").getUTCDay();
      let cells = "";
      for (let i = 0; i < first; i++) cells += "<i></i>";
      days.forEach(dy => cells += `<i style="${fill(lvl(dy.count))}" title="${esc(dy.date)}: ${fmt(dy.count)}"></i>`);
      document.getElementById("cal").innerHTML = cells;
      document.getElementById("cal-total").textContent = totalFact.value.toLocaleString("en-US") + " contributions";
      document.getElementById("cal-months").textContent = cal.window;
      document.getElementById("cal-scale").innerHTML = [0,1,2,3,4].map(l => `<i style="${fill(l)}"></i>`).join("");
      document.getElementById("calendar-status").textContent = totalFact.value === 0 ? "No contributions in the observed dates" : "";
    } else {
      document.getElementById("cal").replaceChildren();
      document.getElementById("cal-total").textContent = "n/a";
      document.getElementById("cal-months").textContent = "";
      document.getElementById("cal-scale").replaceChildren();
      document.getElementById("calendar-status").textContent = "Contribution calendar unavailable";
    }

    const selectedWeekly = d.dashboard_summary?.weekly;
    const wt = selectedWeekly?.model;
    const wd = selectedWeekly?.display;
    const availableWeekly = wd?.available === true && wt?.status === "available" &&
      Array.isArray(wt.points) && wt.points.length > 0;
    // Source/calendar and partial-endpoint details remain in the data and table.
    const weeklyStatus = document.getElementById("weekly-status");
    weeklyStatus.textContent = availableWeekly ? (wt.completeness === "unknown" ? "Coverage unknown" : "") : "Contribution trend unavailable";
    weeklyStatus.hidden = !weeklyStatus.textContent;
    document.getElementById("weekly-window").textContent = availableWeekly ? wd.window : "";
    if (availableWeekly) {
      const points = wt.points;
      const upper = Math.max(1, Math.ceil(Math.max(...points.map(p => p.contributions)) / 3)) * 3;
      const xy = points.map((p, i) => [56 + i / Math.max(1, points.length - 1) * 700, 192 - p.contributions / upper * 156]);
      let drawing = [0,1,2,3].map(i => `<line x1="56" x2="756" y1="${192-i*52}" y2="${192-i*52}" stroke="var(--hairline)"/><text x="48" y="${197-i*52}" text-anchor="end">${(upper*i/3).toLocaleString("en-US")}</text>`).join("");
      drawing += `<polyline points="${xy.map(p=>p.join(",")).join(" ")}" fill="none" stroke="var(--accent)" stroke-width="3"/>`;
      drawing += points.map((p,i)=>`<circle cx="${xy[i][0]}" cy="${xy[i][1]}" r="4" fill="var(--accent)"><title>${esc(p.observed_start)} to ${esc(p.observed_end)}: ${esc(p.contributions)} contributions${p.partial?" (partial)":""}</title></circle>`).join("");
      drawing += [...new Set([0,Math.floor(points.length/2),points.length-1])].map(i=>`<text x="${xy[i][0]}" y="224" text-anchor="${i===0?"start":i===points.length-1?"end":"middle"}">${esc(points[i].observed_start.slice(5))}</text>`).join("");
      document.getElementById("weekly-chart").innerHTML = `<svg viewBox="0 0 800 240" role="img" aria-label="Weekly contributions; exact values in the table below">${drawing}</svg>`;
      document.getElementById("weekly-table").innerHTML = `<table><thead><tr><th>GitHub calendar dates</th><th>Contributions</th><th>Week</th></tr></thead><tbody>${points.map(p=>`<tr><td>${esc(p.observed_start)} – ${esc(p.observed_end)}</td><td>${p.contributions.toLocaleString("en-US")}</td><td>${p.partial?"Partial":"Complete"}</td></tr>`).join("")}</tbody></table>`;
    } else {
      document.getElementById("weekly-chart").replaceChildren();
      document.getElementById("weekly-table").replaceChildren();
    }
    realignSelectedHash();

    // Display the serialized calendar projection; dates are labels, never local instants.
    const rh = d.contribution_rhythm;
    const rd = d.contribution_rhythm_display;
    const rhythmAvailable = rh?.status === "available" && rd?.available === true &&
      Array.isArray(rh.weekdays) && rh.weekdays.length === 7 && Array.isArray(rd.rows) && rd.rows.length === 7;
    document.getElementById("rhythm-caption").textContent = rhythmAvailable ? rd.caption.replace(/ · (?:GitHub|UTC) calendar dates$/, "") : "";
    document.getElementById("rhythm-message").textContent = rhythmAvailable ? rd.message : "Contribution rhythm unavailable";
    document.getElementById("rhythm-qualification").textContent = rd?.qualification || "";
    document.getElementById("rhythm-scope").textContent = rd?.scope || "Calendar data unavailable";
    document.getElementById("rhythm-explanation").textContent = rd?.explanation || "";
    document.getElementById("rhythm-coverage").textContent = rhythmAvailable ? rd.coverage_summary : "";
    if (rhythmAvailable) {
      const maximum = Math.max(1, ...rh.weekdays.map(row => row.contributions));
      document.getElementById("rhythm-list").innerHTML = rh.weekdays.map((row, i) =>
        `<li class="rhythm-row" data-weekday="${esc(row.weekday)}"><span>${esc(row.weekday)}</span><span class="rhythm-bar" aria-hidden="true"><i style="width:${row.contributions / maximum * 100}%"></i></span><span class="rhythm-count num">${esc(rd.rows[i].count_text)}</span></li>`).join("");
    } else {
      document.getElementById("rhythm-list").replaceChildren();
    }
  }

  fetch(DATA_URL, { cache: "no-store" }).then(r => { if (!r.ok) throw new Error("Snapshot request failed"); return r.json(); }).then(hydrate).catch(e => {
    document.getElementById("hero-tag").textContent = "Could not load profile_snapshot.json";
    document.getElementById("weekly-status").textContent = "Contribution trend unavailable";
    document.getElementById("weekly-status").hidden = false;
    document.getElementById("calendar-status").textContent = "Contribution calendar unavailable";
    realignSelectedHash();
  });
  </script>""".replace("__CI_ICONS__", json.dumps({group:LUCIDE[name] for group,name in
        {"pass":"ci_check","fail":"cross","pending":"clock","other":"workflow","unknown":"alert","lock":"lock"}.items()}))


def _lang_colors_json() -> str:
    import json
    from scripts.core.config import LANG_COLORS
    return json.dumps(LANG_COLORS)


def render_dashboard(default_theme: str = DEFAULT_THEME) -> str:
    css = emit_css_root() + emit_project_activity_css() + _component_css() + _project_activity_css()
    import json
    script = (
        _script()
        .replace("__DATA_URL__", DATA_URL)
        .replace("__DEFAULT_THEME__", DEFAULT_THEME)
        .replace("__LANG_COLORS__", _lang_colors_json())
        .replace("__THEME_NAMES__", json.dumps(list(THEMES)))
        .replace("__PROFILE_TIMEZONE__", json.dumps(profile_timezone_name()))
    )
    body = "".join([_hero(), _scorecard(), _ci_observatory(), _weekly(), _calendar(), _languages(), _rhythm(), _repos_focus(), _snapshot()])
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>jguida941 · Builder Dashboard</title>
<meta name="description" content="Live GitHub builder analytics — regenerated hourly.">
<style>
{css}
</style>
</head>
<body>
<main class="wrap">
{body}
  <footer>Generated from the GitHub API · <a href="https://github.com/jguida941">@jguida941</a></footer>
</main>
{script}
</body>
</html>
"""


def write_dashboard(output_path: str = "site/index.html") -> str:
    Path(output_path).write_text(render_dashboard(), encoding="utf-8")
    return output_path


if __name__ == "__main__":
    print(write_dashboard())
