# Profile Pipeline CLI

This project uses one CLI entry point for pipeline tasks:

```bash
python scripts/profile_cli.py <command> [flags]
```

## Main Commands

- `build` — generates the README, SVG assets and dashboard snapshot.

- `publication-status --require-ready` — checks whether the stored artifact set is ready to publish. Exits non-zero if it is not ready.

- `generate-profile --validate`
  - Builds SVG assets, dashboard JSON, and README.
  - Runs contract validation when `--validate` is set.
  - Optional fixture mode: `--fixture tests/fixtures/sample_collected_data.json` (no live API calls).

- `check-metrics --path metrics.general.svg`
  - Checks key values in the metrics SVG card.
  - Treats repository count as required.
  - Treats stargazer and release drift as warnings by default.

- `validate`
  - Validates generated outputs and snapshot contract.

- `doctor`
  - Runs local environment checks.
  - Writes `site/data/doctor_report.json`.

- `triage --workflow "Generate Metrics" --limit 20`
  - Builds machine-friendly triage report with findings.
  - Writes `site/data/triage_report.json`.
  - Supports `--fail-on <severity>`.

- `triage-summary --input site/data/triage_report.json`
  - Prints a deterministic, severity-ranked fix order.
  - Supports `--min-severity` and `--limit`.

- `audit-runs --workflow "Generate Metrics"`
  - Prints workflow run summary from GitHub Actions.

- `branch-protection --repo owner/repo --apply --fail-on-missing`
  - Audits required checks on a branch.
  - Can apply missing required checks with `gh api`.

## Workflow configuration and CI activity

Workflow configuration counts owned public and private non-fork repositories with
workflow files observed at default-branch HEAD. It does not count successful runs.
The dashboard and README project personal repository CI activity from the saved
`ci_timeline` observation. They show fourteen UTC calendar dates ending at the
saved cutoff, with coverage and outcome qualifications. Organization observations
are not mixed into that personal view. See the [design specification](DESIGN_SPEC.md)
for the metric scopes and display rules.

The separate `ci_execution` field retains a bounded sample of public profile
workflow runs. Do not use that sample as an account-wide success rate or treat
unavailable observations as zero. Run logs and credentials are not public outputs.

## Triage report format

`site/data/triage_report.json` contains structured diagnostic findings.

- `schema.name`: `profile_triage_report`
- `schema.version`: `1.0.0`
- `findings[]` fields:
  - `finding_id`
  - `severity`
  - `status`
  - `evidence`
  - `likely_cause`
  - `fix_hint`
  - `confidence`

Use this report to summarize and prioritize findings. Consult the original source
and execution evidence before deciding on a repair.

## Diagnostics Files

Every CLI command writes diagnostics:

- latest: `site/data/run_diagnostics.json`
- history: `site/data/run_diagnostics_history.jsonl`

Each entry includes:

- command
- exit code
- token mode
- cache mode
- warnings and errors

## Data and outputs

The collected GitHub observations and metric contracts determine reported values.
`site/data/profile_snapshot.json` is the published snapshot, and
`metrics.general.svg` is a generated presentation of those values. Neither output
is an independent metric authority. Validate the artifact set before publication.
