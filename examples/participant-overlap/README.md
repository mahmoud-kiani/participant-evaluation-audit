# تمرین پنج‌دقیقه‌ای بررسی هم‌پوشانی افراد
# Five-minute participant overlap exercise

<div dir="rtl" lang="fa">

چطور می‌فهمیم یک نفر هم در داده‌های آموزش و هم در داده‌های آزمون حضور دارد؟ در این تمرین، دو فایل با هشت ردیف ساختگی داریم. تنها تفاوتشان یک شناسه در بخش آزمون است.

۱. کد مخزن را دریافت کنید و فایل فشرده را از حالت فشرده خارج کنید. در ویندوز، در پوشهٔ اصلی مخزن که فایل برنامه را می‌بینید، روی نوار آدرس بزنید، `powershell` را تایپ کنید و کلید ورود را بزنید. به پایتون ۳٫۱۰ یا جدیدتر نیاز دارید. نصب کتابخانهٔ اضافی لازم نیست.

۲. قبل از اجرا، [فایل سالم](01_clean.csv) و [فایل دارای هم‌پوشانی](02_overlap.csv) را مقایسه کنید. کدام شناسه هم در آموزش است و هم در آزمون؟ حدس بزنید ابزار برای کدام فایل معیارهای عملکرد را گزارش می‌کند.

۳. دستورهای زیر را جداگانه اجرا کنید. اگر در ویندوز دستور `python` شناخته نشد، از `py` استفاده کنید.

</div>

```text
python audit_predictions.py examples/participant-overlap/01_clean.csv --output clean-report.json
python audit_predictions.py examples/participant-overlap/02_overlap.csv --output overlap-report.json
```

<div dir="rtl" lang="fa">

دو گزارش را در همان پوشه باز کنید و نتیجه‌ها را مقایسه کنید.

- **نمونهٔ سالم.** بررسی تقسیم داده موفق است، شمار هم‌پوشانی صفر است و معیار دقت در بخش آزمون ۰٫۵ است. این عدد از چهار پیش‌بینی ساختگی به دست آمده است.
- **نمونهٔ دارای هم‌پوشانی.** شناسهٔ `demo_01` در آموزش و آزمون تکرار شده است. شمار هم‌پوشانی یک است و ابزار معیارهای عملکرد را محاسبه نمی‌کند. برنامه همچنان گزارش را می‌سازد و کد خروج ۱ نشان می‌دهد که بررسی موفق نبوده است.
- **تمرین اصلاح.** در یک کپی از نمونهٔ دوم، مقدار سلول شناسهٔ ردیف آزمون را به مقدار اصلی آن در فایل سالم، یعنی `demo_07`، برگردانید. روی کپی دوباره اجرا کنید و ببینید معیارها برمی‌گردند. در دادهٔ واقعی، همهٔ نمونه‌های یک فرد را در یک بخش نگه دارید. عوض‌کردن شناسهٔ یک فرد مشکل تقسیم داده را حل نمی‌کند.

عبور از این بررسی یعنی در شناسه‌های ورودی هم‌پوشانی و ناسازگاری بررسی‌شده پیدا نشده است. طراحی پیش‌پردازش و سایر مسیرهای نشت داده باید جداگانه بررسی شوند.

</div>

## English

Both files contain eight synthetic records. They differ in one cell. Before running the two commands above, compare the files and predict which one should produce evaluation metrics.

1. Download and extract the source archive, then open a terminal at the repository root where the Python script is located. Both CSV files are in the examples/participant-overlap folder. Use Python 3.10 or later. No additional libraries are required.
2. Run the two commands and open the JSON reports in a text editor. In the clean report, the overlap count is zero and test accuracy is 0.5. In the second report, participant `demo_01` occurs in both training and test. The overlap count is one, the test metrics are `null`, and the program exits with code 1 after writing the report.
3. In a copy of the overlap example, restore the original test ID `demo_07` from the clean file. Rerun the audit and verify that the metrics reappear. For real data, assign all records from one person to the same split and keep their identifier consistent.

The four test predictions in this exercise illustrate the calculation. Check preprocessing and other sources of leakage separately.

[Participant Evaluation Audit v0.1.0](https://github.com/mahmoud-kiani/participant-evaluation-audit/releases/tag/v0.1.0) · Mahmoud Kiani Ghaleh Tol
