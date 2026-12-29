<div align="center" dir="rtl">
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

## نصب

<div dir="ltr">

```sh
python -m pip install papilio-flow
```

</div>

## بررسی انتشار محلی

در ریشهٔ پروژه‌ای که نام و نسخهٔ آن در pyproject مشخص است، دستورهای زیر را اجرا کنید.

<div dir="ltr">

```sh
flow plan
flow build
flow verify dist
flow test --wheel dist/*.whl
flow publish dist --to pypi --dry-run
```

</div>

دستور آخر هش فایل‌ها را با SHA256SUMS تطبیق می‌دهد. در این حالت توکن خوانده نمی‌شود و درخواستی به شبکه نمی‌رود.

## انتخاب قابلیت‌ها

| کاربرد | دستور |
| --- | --- |
| ترتیب انتشار چند پروژه | `flow plan ./core ./client --json` |
| ساخت بستهٔ بومی | `pip install "papilio-flow[native]"` |
| پیش‌نمایش اعلان | `flow notify release --preview` |
| بررسی پیام درخواست ادغام | `flow notify pr --preview` |
| فهرست بسته‌های عمومی | `flow family PapilioAPI --json` |

برای تنظیم ماتریس تست، انتشار روی PyPI و GitHub و پیگیری اعلان تلگرام [راهنمای انتشار](https://github.com/PapilioAPI/papilio-flow/blob/main/docs/README.md) را بخوانید.

## مجوز

کد این پروژه با [مجوز MIT](https://github.com/PapilioAPI/papilio-flow/blob/main/LICENSE) منتشر می‌شود.

</div>
