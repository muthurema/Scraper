# Contributing

Thanks for considering a contribution! 🙌

## Ways to help

- 🐛 **Report bugs** via [GitHub Issues](../../issues) — please include the URL you were scraping (if shareable), your Python version, and the error.
- 💡 **Suggest features** — open an issue describing the use case.
- 🛠️ **Submit pull requests** — see the workflow below.

## Development setup

```bash
git clone https://github.com/<your-username>/contact-scraper.git
cd contact-scraper
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run the app locally:

```bash
streamlit run app.py
```

## Pull request workflow

1. Fork the repo and create a feature branch:
   ```bash
   git checkout -b feat/your-feature
   ```
2. Make your changes. Keep the diff focused — one logical change per PR.
3. Test against at least two real sites before pushing.
4. Use a clear commit message:
   - `feat: add Playwright support for JS-rendered sites`
   - `fix: handle redirects with missing Content-Type header`
   - `docs: clarify robots.txt guidance`
5. Open a PR and describe **what** you changed and **why**.

## Code style

- Stick to standard PEP 8.
- Keep functions small and focused.
- Docstrings on public functions and classes.
- No new heavy dependencies without good reason — this should stay lightweight.

## Ideas list

Open to PRs on any of these:

- [ ] Playwright/Selenium backend for JavaScript-rendered sites
- [ ] `robots.txt` parsing and auto-respect (`urllib.robotparser`)
- [ ] spaCy-based NER for better name extraction
- [ ] LinkedIn / Twitter / GitHub profile link extraction
- [ ] Multi-domain crawling with shared deduplication
- [ ] Export to JSON / XLSX
- [ ] Background job queue (so the UI stays responsive on long crawls)
- [ ] Resume from a previous crawl checkpoint
- [ ] Unit tests with `pytest`

## Code of conduct

Be kind, be patient, assume good faith. Personal attacks, harassment, or
discrimination will not be tolerated.

Thanks for helping make this project better! 💜
