# project-bootstrap

`project-bootstrap` یک meta-skill پروژه‌محور برای Codex و یک CLI پایتون بدون وابستگی اجرایی است. ابزار، مخزن را بدون اجرای کد آن بررسی می‌کند، stack را تشخیص می‌دهد، اسکیل‌های مرتبط را پیشنهاد می‌کند، index فشرده و افزایشی می‌سازد و فقط اسکیل‌هایی را نصب می‌کند که کاربر صریحاً انتخاب کرده باشد.

مالک: [AAbbasRR](https://github.com/AAbbasRR)

## اصول

- دستورالعمل و اسکیل project-local به‌جای انباشتن اسکیل‌های Global
- انتخاب صریح پیش از نصب
- progressive disclosure با `SKILL.md` کوتاه و referenceهای موضوعی
- بررسی read-only و بدون اجرای فایل‌های پروژه
- indexing افزایشی و فقط بر پایهٔ metadata و hash
- پروفایل‌های شفاف و overrideهای قابل اعتبارسنجی
- عدم اختراع تنظیمات یا قابلیت‌های پشتیبانی‌نشدهٔ Codex

## شروع سریع

Python 3.11 یا جدیدتر لازم است.

```bash
python -m project_bootstrap.cli scan /path/to/project
python -m project_bootstrap.cli recommend /path/to/project
python -m project_bootstrap.cli init /path/to/project --profile balanced
python -m project_bootstrap.cli index /path/to/project
python -m project_bootstrap.cli validate /path/to/project
```

فرمان `init` به‌طور پیش‌فرض فقط فایل‌های موجودنبودن را می‌سازد. هیچ اسکیل catalog بدون `--skills` نصب نمی‌شود و فایل موجود نیز بدون `--overwrite` جایگزین نخواهد شد.

## مرزهای ایمنی

scanner فقط نام فایل‌ها و manifestهای کوچک تنظیمات را می‌خواند. هیچ module، script یا dependency را اجرا یا نصب نمی‌کند. index دانش نیز فقط path، اندازه، زمان تغییر و SHA-256 را نگه می‌دارد و محتوای فایل‌ها را ذخیره نمی‌کند.

برای طراحی فنی [docs/architecture.md](docs/architecture.md) و برای گزینه‌های CLI [README.md](README.md) را ببینید.

## اعتبارسنجی

```bash
python -m unittest discover -s tests
python -m project_bootstrap.cli validate .
```

مجوز پروژه MIT است.
