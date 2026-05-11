# Changelog

All notable changes to this project will be documented in this file.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Playwright backend for JavaScript-rendered sites
- `robots.txt` auto-respect
- spaCy-based name extraction

## [0.1.0] — 2026-05-11

### Added
- Streamlit frontend with live progress, filters, and CSV download
- BFS crawler with same-domain scoping and contact-page prioritisation
- Email extraction (text + `mailto:`) with junk filtering
- Phone extraction (text + `tel:`) with international and Indian format support
- Heuristic name detection near contact info
- Organisation auto-detection from page metadata
- Dataclass-based contact records
- CLI-friendly scraper module reusable as a library
- MIT license, contributing guide, README, `.gitignore`
