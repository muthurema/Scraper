"""Core scraping logic — usable as a library or from the CLI."""

from __future__ import annotations

import re
import time
from collections import deque
from dataclasses import dataclass, asdict
from typing import Callable, List, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


# ---- Patterns ----------------------------------------------------------------

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

PHONE_RE = re.compile(
    r"""(?x)
    (?<!\d)
    (
        \+?\d{1,3}[-.\s]?
        (?:\(?\d{2,4}\)?[-.\s]?){1,3}
        \d{3,4}[-.\s]?\d{3,4}
    )
    (?!\d)
    """
)

NAME_RE = re.compile(
    r"(?:(?:Dr|Mr|Mrs|Ms|Prof|Shri|Smt)\.?\s+)?"
    r"[A-Z][a-z]{1,20}(?:\s+[A-Z][a-z]{1,20}){1,3}"
)

BAD_EMAIL_DOMAINS = (
    "sentry.io", "wixpress.com", "example.com",
    "domain.com", "yourdomain.com", "email.com",
)
BAD_EMAIL_PREFIXES = ("noreply", "no-reply", "donotreply")

CONTACT_HINT_PATHS = (
    "contact", "about", "team", "people", "staff", "faculty",
    "directory", "leadership", "management", "members", "support",
)


# ---- Data --------------------------------------------------------------------

@dataclass
class Contact:
    name: str = ""
    organization: str = ""
    email: str = ""
    phone: str = ""
    source_url: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


# Callback signature: (pages_done, max_pages, current_url, contacts_so_far)
ProgressCallback = Callable[[int, int, str, int], None]


# ---- Helpers -----------------------------------------------------------------

def is_valid_email(email: str) -> bool:
    e = email.lower()
    if any(e.endswith("@" + d) or e.endswith("." + d) for d in BAD_EMAIL_DOMAINS):
        return False
    if any(e.startswith(p) for p in BAD_EMAIL_PREFIXES):
        return False
    if re.search(r"\.(png|jpg|jpeg|gif|svg|webp|ico)$", e):
        return False
    return True


def clean_phone(p: str) -> str:
    digits = re.sub(r"\D", "", p)
    if len(digits) < 8 or len(digits) > 15:
        return ""
    return p.strip()


def get_org_name(soup: BeautifulSoup) -> str:
    og = soup.find("meta", property="og:site_name")
    if og and og.get("content"):
        return og["content"].strip()
    if soup.title and soup.title.string:
        return soup.title.string.split("|")[0].split("-")[0].strip()
    return ""


def find_name_near(text: str, idx: int, window: int = 120) -> str:
    start = max(0, idx - window)
    end = min(len(text), idx + window)
    names = NAME_RE.findall(text[start:end])
    return names[0] if names else ""


# ---- Crawler -----------------------------------------------------------------

class ContactCrawler:
    """Crawl a single domain and collect contact records."""

    def __init__(
        self,
        start_url: str,
        max_pages: int = 25,
        delay: float = 1.0,
        timeout: int = 15,
        on_progress: Optional[ProgressCallback] = None,
        stop_flag: Optional[Callable[[], bool]] = None,
    ):
        self.start_url = start_url
        self.domain = urlparse(start_url).netloc
        self.max_pages = max_pages
        self.delay = delay
        self.timeout = timeout
        self.on_progress = on_progress
        self.stop_flag = stop_flag
        self.visited: set = set()
        self.contacts: List[Contact] = []
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; ContactScraper/1.0)"
        })

    # -- HTTP --
    def fetch(self, url: str) -> Optional[str]:
        try:
            resp = self.session.get(url, timeout=self.timeout)
            ctype = resp.headers.get("Content-Type", "")
            if resp.status_code == 200 and "text/html" in ctype:
                return resp.text
        except requests.RequestException:
            return None
        return None

    # -- Extraction --
    def extract(self, html: str, url: str) -> List[str]:
        soup = BeautifulSoup(html, "html.parser")
        org = get_org_name(soup)

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = soup.get_text(" ", strip=True)

        mailtos = {
            a["href"][7:].split("?")[0].strip()
            for a in soup.select("a[href^='mailto:']") if a.get("href")
        }
        tels = {
            a["href"][4:].strip()
            for a in soup.select("a[href^='tel:']") if a.get("href")
        }

        emails = (
            {e for e in EMAIL_RE.findall(text) if is_valid_email(e)}
            | {e for e in mailtos if is_valid_email(e)}
        )

        for email in emails:
            idx = text.find(email)
            self.contacts.append(Contact(
                name=find_name_near(text, idx) if idx >= 0 else "",
                organization=org,
                email=email,
                source_url=url,
            ))

        seen_phones = {c.phone for c in self.contacts if c.phone}
        for raw in PHONE_RE.findall(text):
            p = clean_phone(raw)
            if not p or p in seen_phones:
                continue
            idx = text.find(raw)
            self.contacts.append(Contact(
                name=find_name_near(text, idx) if idx >= 0 else "",
                organization=org,
                phone=p,
                source_url=url,
            ))
            seen_phones.add(p)

        for tel in tels:
            p = clean_phone(tel)
            if p and p not in seen_phones:
                self.contacts.append(Contact(
                    organization=org, phone=p, source_url=url,
                ))
                seen_phones.add(p)

        # Discover same-domain links
        links = []
        for a in soup.find_all("a", href=True):
            link = urljoin(url, a["href"]).split("#")[0]
            if urlparse(link).netloc == self.domain:
                links.append(link)
        return links

    def prioritize(self, links: List[str]) -> List[str]:
        priority, normal = [], []
        for link in links:
            low = link.lower()
            (priority if any(h in low for h in CONTACT_HINT_PATHS) else normal).append(link)
        return priority + normal

    # -- Main loop --
    def crawl(self) -> List[Contact]:
        queue = deque([self.start_url])
        while queue and len(self.visited) < self.max_pages:
            if self.stop_flag and self.stop_flag():
                break
            url = queue.popleft()
            if url in self.visited:
                continue
            self.visited.add(url)

            if self.on_progress:
                self.on_progress(len(self.visited), self.max_pages, url, len(self.contacts))

            html = self.fetch(url)
            if not html:
                continue
            new_links = self.extract(html, url)
            for link in self.prioritize(new_links):
                if link not in self.visited:
                    queue.append(link)
            time.sleep(self.delay)

        if self.on_progress:
            self.on_progress(len(self.visited), self.max_pages, "done", len(self.contacts))
        return self.contacts


# ---- Output helpers ----------------------------------------------------------

def dedupe(contacts: List[Contact]) -> List[Contact]:
    seen, out = set(), []
    for c in contacts:
        key = (c.email.lower(), c.phone)
        if key in seen or key == ("", ""):
            continue
        seen.add(key)
        out.append(c)
    return out


def to_csv_bytes(contacts: List[Contact]) -> bytes:
    """Serialize contacts to CSV bytes (handy for Streamlit downloads)."""
    import csv
    import io
    buf = io.StringIO()
    writer = csv.DictWriter(
        buf, fieldnames=["name", "organization", "email", "phone", "source_url"]
    )
    writer.writeheader()
    for c in contacts:
        writer.writerow(c.to_dict())
    return buf.getvalue().encode("utf-8")
