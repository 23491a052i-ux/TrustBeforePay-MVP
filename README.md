# TrustBeforePay V3
Run pip install -r requirements.txt, python manage.py check, then python manage.py runserver. Open http://127.0.0.1:8000/.
Screenshot OCR requires a separate Tesseract installation with English language data. On Windows the default Program Files installation is detected automatically; otherwise put tesseract on PATH. Other features work without the executable.
URL and email checks are offline heuristics, not verification. PDF report contains warning labels only. Session cookies retain scores and warning labels, not submitted text. Local demo settings must be hardened before public deployment.
