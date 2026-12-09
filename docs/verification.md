# Verification — v0.2.0, 9 December 2026

Local environment: Linux, Python 3.13; Streamlit 1.68.0, Plotly 7.2.0, pandas 3.1.2. Python 3.11 is the documented minimum; this local run used Python 3.13. The proposed 3.11/3.13 CI matrix is retained as a template because the publishing OAuth token lacks workflow scope. No successful hosted CI run is claimed. No real telescope data or private scientific results are used as fixtures.

- 17 unittest tests pass, including Streamlit default-example smoke tests for both standalone pages.
- Light curve independent reference: multiples of 100 s in inclusive [2000,4000] give 21 samples. Exported endpoints, counts, units, synthetic labels, hashes and bundle members agree.
- Optical independent reference: symmetric Gaussian centred at 5000 Angstrom on a 0.5 Angstrom grid gives a centroid of 5000 in [4980,5020], with 81 exported samples. Separate hand quadrature on an irregular grid verifies widths and centroid (5000 + 6/4.5).
- Actual Chromium browser checks pass for toolkit navigation, both synthetic workflows, drag zoom/reset, real CSV/JSON downloads, required metadata gates, invalid uploads and their audits, reversed time interval, withholding when the continuum removes positive excess, model labels, optional uncertainty, mobile horizontal overflow and absence of page/Streamlit exceptions.
- Screenshots show synthetic examples in the actual application.

Run core/UI smoke checks: `python -m unittest discover -s tests -v`.

For developer browser checks, install Playwright and Chromium separately, run `python -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1`, then `python tests/browser_check.py`. Set `TOOLKIT_URL` if using a different port. Screenshots are regenerated in `assets/`.

Limits: no real-data scientific validation, telescope-native import, inference, production deployment/security audit, full screen-reader audit or Windows/macOS installation test. Upload size/row limits are guards, not performance claims. The centroid does not estimate its uncertainty or establish line significance. Changes to adapters or methods require new reference fixtures.

Automated CI template: `docs/ci-workflow.yml.example`. A repository owner with workflow-authorized credentials can install it as `.github/workflows/ci.yml`. Local tests and browser checks above were run before release.
