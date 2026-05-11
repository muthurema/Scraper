# 🕷️ Contact Scraper

A Streamlit web app that crawls a website and extracts contact information — emails, phone numbers, and best-guess names — and lets you download the result as CSV.

![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-FF4B4B.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

---

## ✨ Features

- 🌐 **Single-domain BFS crawler** — stays within the site you point it at
- 🎯 **Smart prioritisation** — visits `/contact`, `/about`, `/team`, `/staff` etc. first
- 📧 **Email extraction** from text and `mailto:` links, with junk filtering
- 📱 **Phone extraction** supporting international and Indian formats, from text and `tel:` links
- 👤 **Heuristic name detection** — looks for capitalised name tokens near each contact
- 🏢 **Organisation auto-detect** from `<meta og:site_name>` or `<title>`
- 📊 **Live progress** — pages crawled, current URL, contacts found
- 🔍 **Filter, search, and download** results from the UI
- ⏱️ **Polite by default** — configurable delay between requests

---

## 🚀 Quick start

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/contact-scraper.git
cd contact-scraper
pip install -r requirements.txt
```

### 2. Run the Streamlit app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. Enter a URL in the sidebar, adjust the page limit and delay, and click **Start scraping**.

### 3. (Optional) Use as a library

```python
from scraper import ContactCrawler, dedupe

crawler = ContactCrawler("https://example.com", max_pages=25, delay=1.0)
contacts = dedupe(crawler.crawl())
for c in contacts:
    print(c.name, c.email, c.phone, c.source_url)
```

---

## 📸 Screenshots

Drop screenshots into `screenshots/` and they'll show here.

| Sidebar settings | Live progress | Results table |
| --- | --- | --- |
| ![sidebar](screenshots/sidebar.png) | ![progress](screenshots/progress.png) | ![results](screenshots/results.png) |

---

## ⚙️ Configuration

Everything is controlled through the sidebar:

| Setting | Default | Description |
| --- | --- | --- |
| Starting URL | — | The site to crawl. Crawler stays on this domain. |
| Max pages | 25 | Upper limit on pages visited (1–200). |
| Delay | 1.0 s | Pause between requests. Don't go below 0.5 s for small sites. |
| Timeout | 15 s | How long to wait for each page to load. |

---

## ☁️ Deploy to Streamlit Community Cloud

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in.
3. Click **New app**, pick your repo, set the main file to `app.py`.
4. Deploy. The public URL appears in seconds.

A theme is preconfigured in `.streamlit/config.toml` — tweak it to taste.

---

## ⚠️ Limitations

This scraper is intentionally simple, which means:

1. **Static HTML only.** Sites built with React, Vue, or Angular that load content via JavaScript will appear empty. For those, swap `requests` for [Playwright](https://playwright.dev/python/) or [Selenium](https://www.selenium.dev/) inside `scraper.py`.
2. **Name matching is heuristic.** Names are guessed by proximity to emails/phones. Expect blanks and the occasional wrong pairing on dense pages.
3. **No anti-scraping countermeasures.** Cloudflare challenges, rate limits, and login walls will block this. Use rotating proxies or an official API for those.
4. **Phone regex is permissive.** It may occasionally catch a year or ID number. Eyeball the CSV.
5. **One domain at a time.** External links are ignored. Run the scraper separately for each site.

---

## 🛡️ Responsible use

Web scraping sits in a grey area legally and ethically. Before you scrape:

- **Check `robots.txt`** at `<site>/robots.txt` and respect what it says.
- **Read the site's Terms of Service** — many explicitly prohibit scraping.
- **Throttle your requests.** Keep the delay ≥ 1 s for small sites.
- **Know your privacy obligations.** India's [DPDP Act](https://www.meity.gov.in/digital-personal-data-protection-act-2023), the EU's GDPR, California's CCPA, and similar laws regulate how you collect, store, and use personal contact data — even if it's "public". Scraping for personal outreach without consent can carry real penalties.
- **Don't sell or share** harvested contact lists.

The authors take no responsibility for misuse. You are responsible for ensuring your use of this tool is legal in your jurisdiction.

---

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Some ideas for PRs:
- JavaScript rendering via Playwright
- LinkedIn / social profile link extraction
- Better name matching (try [spaCy](https://spacy.io/) NER)
- Multi-domain support
- robots.txt auto-respect
- Export to JSON / Excel

---

## 📜 License

[MIT](LICENSE) — do what you want, no warranty.

---

## 🗒️ Changelog

See [CHANGELOG.md](CHANGELOG.md).
