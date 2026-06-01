# Contributing

Thanks for helping improve Maintainer Lens.

## Local Setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Pull Requests

Please keep changes focused and include tests for scoring, scanning, or rendering
logic when practical.

Good pull requests usually include:

- a short explanation of the maintainer problem being solved
- a test or example report update
- documentation when behavior changes

## Design Principles

- Evidence first: reports should show what was observed.
- Transparent scoring: rules should be easy to inspect and debate.
- Dependency-light: the default CLI should remain easy to run in small repos.
