# Working on the profile

This repository contains the public profile generator, its tests, and the generated
README, SVG images and website. Current development assignments, private authoring
instructions and original review evidence are maintained outside this public tree.
Access to private development guidance requires authorization. Contributors with
that authorization use the private development repository.
Public runtime renderers, design profiles, contracts and tests remain usable
without a private checkout. Do not publish private instructions, source, logs or
credentials.

## Documentation and source ownership

- [Design specification](docs/DESIGN_SPEC.md) defines product behavior and visual requirements.
- [Design references](docs/design/) describe individual themes and components.
- [Pipeline CLI](docs/PIPELINE_CLI.md) describes supported commands and data outputs.
- [Layout registry](contracts/repo_layout.json) lists maintained document paths and code homes.
- Source, tests and generated files describe the inspected revision, not future work.

Keep each document focused on its reader's question. Replace obsolete guidance in
its owner; use Git history for earlier versions. Do not add project plans, agent
handoffs, review diaries or private development instructions to the public tree.

## Changes and verification

Use an isolated branch. Name the relevant failing contract before a behavior or
layout change with `python -m scripts.organization.bootstrap_red_ref "<task>" "<red_ref>"`.
Keep the regression, valid controls, placement registry and relevant documentation
with the change. Run the applicable tests and the required full suite; demonstrate
that the regression detects the old behavior. Obtain independent design, code and
adversarial review as required by the authorized development process before merging.
A behavior-preserving documentation edit does not need an invented product defect.
An author may publish a committed candidate for independent review in a fresh session.
Record review against the exact revision; an authored branch is not approval or
successful publication.

For visible changes, establish the requirement and test actual rendered behavior.
Run Chrome-headless captures at 1280px and 390px DOM overflow checks for all affected
pages, including shared-shell and token consumers. Retain real provenance sidecars
with producer, command, Chrome version and viewport. Missing Chrome cannot qualify
an affected visible layout. Use `scripts/quality/headless_receipts.py`.

Do not add or move governed files without updating their existing layout registry.
Do not edit generated files to repair a metric or rendering defect; correct their
producer and verify the resulting artifacts through the publication workflow.
