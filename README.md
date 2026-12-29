<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="540" alt="Papilio Flow">
  </picture>
  <h1>Papilio Flow</h1>
  <p dir="ltr">
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/CHANGELOG.md"><img alt="Repository version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-2458B8"></a>
    <a href="https://pypi.org/project/papilio-flow/"><img alt="PyPI" src="https://img.shields.io/pypi/v/papilio-flow?color=2458B8"></a>
    <a href="https://t.me/papilio_framework"><img alt="Papilio Telegram channel" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <a href="https://pypi.org/project/papilio-flow/"><img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&amp;logoColor=white"></a>
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-7C3AED"></a>
  </p>
  <p>
    <a href="https://github.com/PapilioAPI/papilio-flow/tree/main/docs">Documentation</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/releases">Releases</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/CHANGELOG.md">Changelog</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/CONTRIBUTING.md">Contributing</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/issues">Issues</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/README.fa.md">فارسی</a>
  </p>
</div>

Run tests against the wheel your users will install. Build an sdist once, verify the artifacts and choose a release destination. Each command runs independently.

## Installation

```sh
python -m pip install papilio-flow
```

## Verify a release locally

Run these commands from a Python project with static name and version metadata.

```sh
flow plan
flow build
flow verify dist
flow test --wheel dist/*.whl
flow publish dist --to pypi --dry-run
```

The last command reads the checksums in `dist/SHA256SUMS`. It does not make a network request or read a token.

## Choose a workflow

| Task | Command |
| --- | --- |
| Plan related packages | `flow plan ./core ./client --json` |
| Build a native wheel matrix | `pip install "papilio-flow[native]"` then `flow build` |
| Render an SVG release preview | `pip install "papilio-flow[banner]"` then `flow notify release --preview --image release.png` |
| Inspect a pull request notice | `flow notify pr --preview` |
| Discover public packages | `flow family PapilioAPI --json` |

Read the [release guide](https://github.com/PapilioAPI/papilio-flow/blob/main/docs/README.md) for matrix inputs, trusted publishing, GitHub releases and delivery receipts.

## License

This project is distributed under the [MIT License](https://github.com/PapilioAPI/papilio-flow/blob/main/LICENSE).

