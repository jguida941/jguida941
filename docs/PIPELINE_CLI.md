# Profile pipeline commands

This reference describes the current public generator. It does not select development work or authorize publication.

Run commands from the repository using:

```sh
python scripts/profile_cli.py <command> [flags]
```

Use the command's `--help` output for its current arguments.

## Generation and publication

| Command | Purpose |
| --- | --- |
| `build` | Attempt live generation of the README, SVG assets and snapshot. |
| `generate-profile --validate` | Generate the profile and validate the resulting stored outputs. |
| `generate-profile --fixture tests/fixtures/sample_collected_data.json --validate` | Generate from fixture data without live API collection. Use a disposable checkout; fixture outputs are not eligible for live publication. |
| `validate` | Validate the stored profile artifacts. |
| `publication-status --require-ready` | Evaluate readiness of the stored artifact set. Returns a nonzero exit code unless publication is permitted. |

A successful generation command does not necessarily mean the attempt wrote a publishable artifact set. Incomplete observations can hold publication while the previous valid outputs remain in place. Validation alone does not establish publication readiness. Use the stored publication decision for that purpose.

`publication-status` does not collect new provider data. It evaluates the stored manifest, snapshot, artifact bytes and recorded quality. Its optional `--github-output` argument writes the publication decision fields for Actions.

## Inspection and diagnostics

| Command | Purpose and options |
| --- | --- |
| `check-metrics --path metrics.general.svg` | Inspect repository, stargazer and release values. Repository count is required unless `--allow-missing-repositories` is set. Optional minimum thresholds are `--stargazers-min` and `--releases-min`. The alias is `sanity-check-metrics`. |
| `doctor` | Check the local environment. Options: `--output`, `--fail-on`. |
| `audit-runs --workflow "Generate Metrics"` | Inspect recent GitHub Actions results. Options: `--limit`, `--branch`, `--failure-limit`. |
| `triage --workflow "Generate Metrics" --limit 20` | Write structured findings. Options: `--branch`, `--output`, `--fail-on`. |
| `triage-summary --input site/data/triage_report.json` | Print the prioritized findings. Options: `--min-severity`, `--limit`. |
| `branch-protection --repo owner/repo --fail-on-missing` | Audit required status checks. Options: `--branch`, `--require`, `--no-strict`. |

The branch protection command is an audit unless `--apply` is specified. Applying changes modifies repository settings and requires authorization. Do not use that option as part of ordinary validation.

## Workflow configuration and CI activity

Workflow configuration counts owned public and private repositories, excluding forks, with workflow files observed at their default branch HEAD. It does not count successful runs.

The dashboard and README display personal repository CI activity from the saved `ci_timeline` observation. The period is fourteen UTC calendar dates ending at the saved cutoff. Coverage and outcome qualifications are preserved, and organization observations are not mixed into this personal view. See the [design specification](DESIGN_SPEC.md) for metric meaning.

The separate `ci_execution` observation retains a bounded sample of public profile workflow runs. It is not an account wide success rate. Unavailable observations are not zero. Run logs and credentials are not public outputs.

## Triage report format

The default report is `site/data/triage_report.json`. Its schema name is `profile_triage_report` and its version is `1.0.0`.

Each finding carries `finding_id`, `severity`, `status`, `evidence`, `likely_cause`, `fix_hint` and `confidence`. Use these findings to prioritize investigation. Consult original observations before deciding what to repair.

## Diagnostics files

Completed CLI commands write the latest diagnostics to `site/data/run_diagnostics.json` and append the same record to `site/data/run_diagnostics_history.jsonl`. Each record includes the command, exit code, token and cache modes, warnings, errors and additional command facts.

The default doctor report is `site/data/doctor_report.json`.

## Data and outputs

The collected GitHub observations and metric contracts determine reported values. The published `site/data/profile_snapshot.json` and `metrics.general.svg` are projections, not independent metric authorities. Correct the producer rather than editing generated outputs. Evaluate the complete stored artifact set before publication.
