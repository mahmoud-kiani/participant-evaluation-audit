# Participant Evaluation Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25139810.svg)](https://doi.org/10.5281/zenodo.25139810)

**Inspect the participant counts behind a binary-classification score.**

A small, dependency-free Python tool for auditing **one fixed train / validation / test partition**. It checks participant identifiers before producing classification metrics. It is an initial research-support utility, not a depression classifier or a clinical validation tool.

Maintained by [Mahmoud Kiani](https://github.com/mahmoud-kiani), PhD Candidate in Artificial Intelligence. [ORCID](https://orcid.org/0009-0001-7117-2593).

## Quick start

Python **3.10 or later** is required. No package installation is needed.

1. Open the [v0.1.0 release](https://github.com/mahmoud-kiani/participant-evaluation-audit/releases/tag/v0.1.0) and download **Source code (zip)** under Assets.
2. Extract the archive and open a terminal in the extracted folder containing `audit_predictions.py`.
3. Run the commands below. The first writes `report.json`; the second runs the nine software tests. On Windows, use `py` instead of `python` if that is your Python launcher.

```bash
python audit_predictions.py synthetic_predictions.csv --output report.json
python -m unittest -v
```

The included CSV contains **14 invented records**: 4 training, 4 validation and 6 test participants. It contains no real participant data and no results from a manuscript. For the six synthetic test predictions, `tn=2`, `fp=1`, `fn=1`, `tp=2`; accuracy and F1 are both `2/3`. These are arithmetic examples, not model-performance claims.

**Try the [five-minute participant overlap exercise](examples/participant-overlap/).** Run the audit on two synthetic files that differ in one participant ID, then fix the example and compare the results.

## What is checked

| Check | Behaviour |
| --- | --- |
| Same participant in multiple splits | Report the number affected and suppress metrics |
| Duplicate participant within a split | Flag the invalid evaluation unit; do not silently aggregate |
| Conflicting labels for an identifier | Flag the inconsistency and suppress metrics |
| Missing or malformed values | Reject input with a line-specific error |
| Undefined metric denominator | Return JSON `null`, not a fabricated zero |
| Input provenance | Include the input file's SHA-256 digest and tool version |

When partition checks pass, the tool reports class counts and `tn`, `fp`, `fn`, `tp`, accuracy, precision, recall, specificity, F1 and balanced accuracy for each available set of predictions. Scores are fractions on `[0, 1]`, not percentages. The positive label is **1**.

## Input contract

Use exactly these columns, in this order:

```csv
participant_id,split,y_true,y_pred
example_train,train,0,
example_test_positive,test,1,1
example_test_negative,test,0,0
```

- One row represents one participant in one fixed split.
- `split` is `train`, `validation` or `test`; not every split must be present.
- `y_true` and `y_pred` are binary `0` or `1`. A missing prediction is permitted **only for training membership rows**. Training labels are still required.
- Identifiers are compared **case-sensitively**, after trimming surrounding whitespace. Normalize identifiers consistently before export. The tool cannot infer that two different identifiers belong to one person.
- Repeated recordings require a documented participant-level aggregation before this input. Repeated cross-validation predictions require a different data model and are not supported here.
- A split with only one true class produces a warning; affected ratios remain undefined.

The JSON report does not list participant identifiers. Keep source files and reports local when working with restricted data. This program does not upload data or make network requests.

### Exit codes

- `0`: supported input; participant partition checks passed.
- `1`: input parsed, but overlap, duplication or conflicting labels invalidated the partition.
- `2`: invalid CSV, unreadable file or invalid output destination.

An exit code of `0` does **not** establish that the experiment is free from leakage. Feature preprocessing, tuning, recruitment effects and other sources of bias remain outside these identifier checks.

## Reproducibility and limits

Record your dataset release, label definition, participant exclusions, preprocessing, aggregation method and evaluation protocol alongside the report. [Use the evaluation checklist](EVALUATION_CHECKLIST.md).

This utility does not train a model, estimate clinical validity, compute AUC, reproduce either of the maintainer's manuscripts, or validate claimed metrics from rounded paper tables. It computes pooled participant-level metrics within a split; it does not compute fold means, confidence intervals or causal effects. Passing unit tests validates the tested software behaviour, not a research conclusion.

## Contributing and citation

Please open an issue with a minimal **synthetic** example and expected behaviour. Never submit identifying, clinical or restricted dataset records in an issue or pull request. Run `python -m unittest -v` before proposing a change. The project is at version `0.1.0`; its interface may evolve.

Kiani Ghaleh Tol, M. (2026). *Participant Evaluation Audit* (Version 0.1.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25139810

See [CITATION.cff](CITATION.cff) for citation metadata. If you used a different revision, specify its version or commit. Code and accompanying synthetic examples are distributed under the [MIT license](LICENSE).

---

<div dir="rtl">

## معرفی فارسی

**بررسی شمار شرکت‌کننده‌ها پیش از تفسیر امتیاز مدل**

این ابزار کوچک برای بررسی یک تقسیم ثابت داده به بخش‌های آموزش، اعتبارسنجی و آزمون ساخته شده است. پیش از محاسبهٔ معیارها، تکرار شناسهٔ شرکت‌کننده‌ها بین بخش‌ها، ردیف‌های تکراری و ناسازگاری برچسب‌ها را بررسی می‌کند.

مثال همراه مخزن شامل ۱۴ رکورد کاملاً ساختگی است. این رکوردها دادهٔ واقعی افراد یا نتیجهٔ مقاله‌های پژوهشی نیستند. ابزار، سامانهٔ تشخیص افسردگی نیست و معتبر بودن بالینی یک مدل را تعیین نمی‌کند.

### روش استفاده

در [تمرین پنج‌دقیقه‌ای هم‌پوشانی افراد](examples/participant-overlap/)، دو فایل ساختگی را مقایسه کنید، خطا را پیدا کنید و پس از اصلاح نمونه، ابزار را دوباره اجرا کنید.

به پایتون نسخهٔ ۳٫۱۰ یا جدیدتر نیاز دارید. نصب کتابخانهٔ اضافی لازم نیست. ابتدا از [صفحهٔ نسخهٔ نخست](https://github.com/mahmoud-kiani/participant-evaluation-audit/releases/tag/v0.1.0)، فایل فشردهٔ کد منبع را در بخش Assets دریافت و از حالت فشرده خارج کنید. سپس پایانه را در پوشهٔ حاوی فایل برنامه باز کنید و دو دستور بخش انگلیسی را اجرا کنید. دستور نخست گزارش مثال ساختگی را در فایل خروجی ذخیره می‌کند؛ دستور دوم ۹ آزمون نرم‌افزاری را اجرا می‌کند. در ویندوز، اگر راه‌انداز پایتون شما با دستور py در دسترس است، آن را جایگزین python کنید.

هر ردیف باید مربوط به یک شرکت‌کننده باشد. اگر یک فرد چند ضبط دارد، ابتدا باید روش تجمیع در سطح شرکت‌کننده مشخص شود. برای اعتبارسنجی متقاطع تکرارشونده نمی‌توان همین قالب را بدون تغییر به کار برد.

در صورت مشاهدهٔ هم‌پوشانی افراد، تکرار ردیف‌ها یا ناسازگاری برچسب‌ها، معیارها محاسبه نمی‌شوند. نسبت‌هایی که مخرج صفر دارند، با مقدار تهی گزارش می‌شوند. گذر از این بررسی‌ها به‌تنهایی نبودِ نشت اطلاعات یا سوگیری را اثبات نمی‌کند.

برای گزارش اشکال، فقط از مثال‌های ساختگی استفاده کنید. داده‌های شناسایی‌پذیر، بالینی یا دارای محدودیت انتشار را در مخزن، بخش گفت‌وگو یا گزارش اشکال بارگذاری نکنید.

برای استناد به نسخهٔ ۰٫۱٫۰، از [شناسهٔ دیجیتال نرم‌افزار در زنودو](https://doi.org/10.5281/zenodo.25139810) و مشخصات بخش انگلیسی استفاده کنید.

**نگه‌دارنده: محمود کیانی، کاندیدای دکتری هوش مصنوعی**

</div>
