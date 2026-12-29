# Release guide

## Configure only what you use

Flow reads static project metadata from `pyproject.toml`. Test dependencies
come from the `test` dependency group, then `dev` if no test group exists.
Use `[tool.flow.test]` for extra requirements that apply only to testing.

```toml
[tool.flow]
python = ["3.11", "3.13", "3.14"]
systems = ["linux", "macos", "windows"]

[tool.flow.test]
extras = ["redis"]
services = ["TEST_REDIS_URL"]

[tool.flow.notify]
banner = "assets/banner-dark.svg"
```

The plan displays these targets. Local commands use the selected interpreter
on the current machine. Set the named service variables before starting a
test. Flow fails before installation when a required variable is missing.
Supply the selected runner labels and interpreter matrix to the reusable
workflows. The optional Redis service uses port 6379 on a Linux runner.

## Build and test

```sh
flow plan . ../another-project --json
flow build --out dist
flow verify dist --tag v0.1.0
flow test --wheel dist/*.whl --python 3.13 --types
```

Use a clean output directory. Set `UV_FIND_LINKS` to an absolute directory
to test a family of unpublished wheels. Native projects use the standard
`[tool.cibuildwheel]` settings and the native extra. Use `--kind standard`
for a host build, or `--kind sdist` to produce the common source artifact.
Use `--platform manylinux --platform macosx --platform win` with verify to
require all three platform families. Set `tool.flow.wheel-files` to a list
of glob patterns to check for bundled libraries and notices.

## Publish from a trusted checkout

```sh
flow publish dist --to pypi --dry-run
flow publish dist --to pypi --token-file ~/.pypi-token
flow publish dist --to github
```

Keep the token outside the repository. The PyPI command accepts
`UV_PUBLISH_TOKEN` or uses trusted publishing if a token is absent.
Grant `id-token: write` only to a release job in the caller repository.
Download the verified artifact in that job. Run the publish command there.
For GitHub, sign in with gh and push the matching version tag first.
Existing remote files must have the verified SHA-256 digest. If an upload
stops, rerun it with the original directory including SHA256SUMS.

## Reusable workflows

```yaml
jobs:
  checks:
    uses: PapilioAPI/papilio-flow/.github/workflows/test.yml@main
    with:
      python: '["3.11", "3.13"]'
      systems: '["ubuntu-latest", "windows-latest"]'
  artifacts:
    needs: checks
    uses: PapilioAPI/papilio-flow/.github/workflows/build.yml@main
    with:
      tag: v0.1.0
```

Pin workflows to a reviewed commit in production. For native builds pass
`systems` to the artifact job and set cibuildwheel's test command. The source
job runs once. Each native job downloads the same sdist. The verify job
rejects colliding names before collecting wheels into the verified artifact.
Use notify.yml independently. Its default mode is a preview.

## Telegram

Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID for releases. Reviews use a
separate TELEGRAM_PR_CHAT_ID. Provide a trusted GitHub event with `--event`.
Use `--link pypi` and `--link github` for confirmed destinations. Preview
never queries a remote service. Install the banner extra for SVG rendering.

```sh
flow notify release --preview --summary "New file readers" --link pypi --image preview.png
flow notify pr --event pull_request.json --preview
flow notify edit --message-id 123 --summary "Updated notes" --preview
```

A pending receipt means the delivery was not confirmed. Inspect the chat
before removing that receipt. Keep the receipt directory across retries.
Use the same banner configuration when editing a photo caption.

## Organization index

`flow family PapilioAPI --json` lists public, active, non-fork repositories
with a same-name PyPI project and a matching source URL. The Papilio
framework owns its own documentation layout and SVG animation.
