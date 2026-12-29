# Contributing

Run `uv run --group test python -m pytest`, `uv run --group dev ruff check` and
`uv run --group dev pyright`. Tests use simulated destinations. Keep credentials
out of fixtures and run a dry run against the built wheel before proposing changes.
