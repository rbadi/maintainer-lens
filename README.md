# Maintainer Lens

Maintainer Lens is a dependency-free CLI that audits an open-source repository
and produces an evidence-backed maintainer health report.

It helps maintainers answer practical questions:

- Can a new contributor find the project rules quickly?
- Is there a security policy and release process?
- Are issue and pull request templates present?
- Is CI configured?
- Does the repository have tests, docs, and ownership signals?
- What should the maintainer fix first?

The output is meant to be useful in weekly maintenance reviews, project
onboarding, grant applications, handoff notes, and automation experiments.

## Install

```bash
python -m pip install .
```

## Quick Start

Audit the current repository:

```bash
maintainer-lens .
```

Write JSON for automation:

```bash
maintainer-lens . --format json > maintainer-report.json
```

Write Markdown to a file:

```bash
maintainer-lens . --output MAINTAINER_REPORT.md
```

## Example

```markdown
# Maintainer Lens report for maintainer-lens

Overall health: 82/100

## Priority findings

- High: Add a SECURITY.md policy
  - Why: users and contributors need a private vulnerability reporting path.
  - Fix: add SECURITY.md with supported versions and disclosure instructions.

## Scores

- Onboarding: 88/100
- Security: 60/100
- Release hygiene: 75/100
- Automation: 90/100
- Sustainability: 80/100
```

## What It Checks

Maintainer Lens currently inspects local repository evidence:

- README, license, contributing guide, code of conduct
- security policy and vulnerability reporting path
- changelog/release notes
- GitHub Actions workflows
- issue and pull request templates
- tests and docs directories
- CODEOWNERS, MAINTAINERS, governance, or ownership docs
- dependency update configuration
- recent git activity and contributor count when git history is available

The scoring model is intentionally transparent. The goal is not to produce a
perfect badge score; it is to create a useful maintainer review artifact.

## GitHub Action

```yaml
name: Maintainer Lens
on:
  workflow_dispatch:
  schedule:
    - cron: "0 8 * * 1"

jobs:
  report:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 50
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m pip install .
      - run: maintainer-lens . --output MAINTAINER_REPORT.md
      - uses: actions/upload-artifact@v4
        with:
          name: maintainer-lens-report
          path: MAINTAINER_REPORT.md
```

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Project Status

Maintainer Lens is intentionally small and auditable. It is useful today for
maintainers who want a plain-text repo health review without a hosted dashboard.

Future directions:

- optional GitHub issue/PR workload integration
- risk trend snapshots over time
- Codex-assisted recommendations while preserving evidence-first output
- SARIF or Checks API output for CI annotations

## License

MIT
