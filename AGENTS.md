# Contributing to the profile product

This repository contains the public profile generator and its published outputs. Internal authoring materials remain in the access-controlled private project handoff. Public runtime renderers, design profiles, contracts and tests are usable without a private checkout. Do not copy private instructions, evidence or source into public changes.

## Make a bounded change

1. Identify the affected product behavior and its existing contract. Keep unrelated work out of the branch.
2. For a behavior change, establish a failing regression and a valid control before implementing. Register new governed files in the same change; update the affected contract and documentation.
3. Implement the smallest correct fix. Run the relevant tests, full suite and mutation/reversion check for the corrected behavior. Record actual results and any unexecuted checks.
4. Push a reviewable branch and open a PR. An author and an independent reviewer have distinct roles; a fresh session may review an already-pushed revision. Record review against the exact revision. Do not mark unreviewed work approved or merge it to main. Design, code and adversarial review gates still apply to material changes.

For native admission of a behavior change, use `python -m scripts.organization.bootstrap_red_ref "<task>" "<red_ref>"`. Follow the existing source-owned tests and contracts. Documentation-only changes that preserve product behavior do not need a fabricated behavior defect.

## Visible changes

For an affected visible surface, verify the real data, rendering, facts and acceptance predicate; token provenance alone does not establish correctness. Before approval, capture Chrome headless screenshots at 1280px and 390px DOM overflow probes for every affected page. Use `scripts/quality/headless_receipts.py` and retain actual command, browser version and viewport in provenance sidecars. Missing required Chrome evidence is a failed gate, not a placeholder success.

## Repository layout and documentation

`contracts/repo_layout.json` declares the home of governed source, tests, contracts and site or receipt files. Update it in the same change when adding a governed path. Keep current product requirements in their owning specification or contract; keep dated plans in Git history. [Development status](docs/plans/ACTIVE.md) is a navigation page, not a second work selector.
