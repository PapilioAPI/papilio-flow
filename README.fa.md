<div align="center" dir="rtl">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" width="540" alt="Papilio Flow">
  </picture>
  <h1>Papilio Flow</h1>
  <p dir="ltr">
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/CHANGELOG.md"><img alt="Repository version 0.0.1" src="https://img.shields.io/badge/version-0.0.1-2458B8"></a>
    <a href="https://t.me/papilio_framework"><img alt="Papilio Telegram channel" src="https://img.shields.io/badge/Telegram-Papilio-26A5E4?logo=telegram&amp;logoColor=white"></a>
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/pyproject.toml"><img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&amp;logoColor=white"></a>
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-7C3AED"></a>
  </p>
  <p>
    <a href="https://github.com/PapilioAPI/papilio-flow/tree/main/docs">مستندات</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/releases">انتشارها</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/CHANGELOG.md">تغییرات</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/CONTRIBUTING.md">مشارکت</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/issues">گزارش مشکل</a> ·
    <a href="https://github.com/PapilioAPI/papilio-flow/blob/main/README.md">English</a>
  </p>
</div>

<div dir="rtl">

تست‌ها را روی همان wheel اجرا کنید که کاربر نصب می‌کند. سورس را یک‌ بار بسازید، هش فایل‌ها را بررسی کنید و مقصد انتشار را انتخاب کنید. هر دستور مستقل اجرا می‌شود.

## استفاده در هر مخزن

فایل زیر را در `.github/workflows/project.yml` همان پروژه بگذارید. Flow از سورس گردش‌کار اجرا می‌شود. در Pull Request و پوش به main تست اجرا می‌شود. فقط پوش تگ نسخه مانند `v0.0.1` انتشار همان مخزن را با سکرت `PYPI_TOKEN` فعال می‌کند. اگر این سکرت تنظیم نشده باشد، فایل‌های تأییدشده برای انتشار دستی در دسترس می‌مانند.

<div dir="ltr">

```yaml
name: Project
on:
  pull_request:
  workflow_dispatch:
  push:
    branches: [main]
    tags: ['v*']
permissions:
  contents: read
jobs:
  project:
    uses: PapilioAPI/papilio-flow/.github/workflows/project.yml@main
    secrets:
      pypi-token: ${{ secrets.PYPI_TOKEN }}
```

</div>

## بررسی انتشار محلی

در پوشهٔ Flow فرمان‌های زیر را برای پروژهٔ کناری اجرا کنید.

<div dir="ltr">

```sh
uv run python -m papilio_flow plan ../project
uv run python -m papilio_flow build --path ../project
uv run python -m papilio_flow verify dist --path ../project
uv run python -m papilio_flow test --path ../project --wheel dist/*.whl
uv run python -m papilio_flow publish dist --path ../project --to pypi --dry-run
```

</div>

دستور آخر هش فایل‌ها را با SHA256SUMS تطبیق می‌دهد. در این حالت توکن خوانده نمی‌شود و درخواستی به شبکه نمی‌رود.

## انتخاب قابلیت‌ها

| کاربرد | دستور |
| --- | --- |
| ترتیب انتشار چند پروژه | `uv run python -m papilio_flow plan ../core ../client --json` |
| ساخت بستهٔ بومی | `uv run --extra native python -m papilio_flow build --path ../project` |
| پیش‌نمایش اعلان | `uv run python -m papilio_flow notify release --preview --path ../project` |
| بررسی پیام درخواست ادغام | `uv run python -m papilio_flow notify pr --preview --path ../project` |
| فهرست بسته‌های عمومی | `uv run python -m papilio_flow family PapilioAPI --json` |

برای تنظیم ماتریس تست، انتشار روی PyPI و GitHub و پیگیری اعلان تلگرام [راهنمای انتشار](https://github.com/PapilioAPI/papilio-flow/blob/main/docs/README.md) را بخوانید.

## مجوز

کد این پروژه با [مجوز MIT](https://github.com/PapilioAPI/papilio-flow/blob/main/LICENSE) منتشر می‌شود.

</div>
