"""Streamlit UI for the contact scraper."""

from urllib.parse import urlparse

import pandas as pd
import streamlit as st

from scraper import ContactCrawler, dedupe, to_csv_bytes


# ---- Page config -------------------------------------------------------------

st.set_page_config(
    page_title="Contact Scraper",
    page_icon="🕷️",
    layout="wide",
)

st.title("🕷️ Contact Scraper")
st.caption(
    "Crawl a website and pull out emails, phone numbers, and (best-guess) names. "
    "For research, lead-gen, and CRM seeding. Please respect the target site's "
    "robots.txt and applicable privacy laws."
)


# ---- Sidebar controls --------------------------------------------------------

with st.sidebar:
    st.header("⚙️ Settings")
    url = st.text_input(
        "Starting URL",
        placeholder="https://example.com",
        help="Crawler stays within this domain.",
    )
    max_pages = st.slider("Max pages to crawl", 1, 200, 25)
    delay = st.slider("Delay between requests (seconds)", 0.0, 5.0, 1.0, 0.5,
                      help="Be polite — small sites can be hurt by aggressive crawling.")
    timeout = st.slider("Request timeout (seconds)", 5, 60, 15)
    st.divider()
    st.markdown(
        "**Tip:** the crawler prioritises pages containing words like "
        "*contact*, *about*, *team*, *staff*, *faculty* — those are where "
        "people usually publish contact info."
    )


# ---- Input validation --------------------------------------------------------

def is_valid_url(u: str) -> bool:
    try:
        p = urlparse(u)
        return p.scheme in ("http", "https") and bool(p.netloc)
    except Exception:
        return False


# ---- Session state -----------------------------------------------------------

if "contacts" not in st.session_state:
    st.session_state.contacts = []
if "running" not in st.session_state:
    st.session_state.running = False


# ---- Run controls ------------------------------------------------------------

col1, col2 = st.columns([1, 1])
with col1:
    start = st.button("▶️ Start scraping", type="primary", use_container_width=True,
                      disabled=st.session_state.running)
with col2:
    clear = st.button("🗑️ Clear results", use_container_width=True,
                      disabled=st.session_state.running)

if clear:
    st.session_state.contacts = []
    st.rerun()


# ---- Crawl -------------------------------------------------------------------

if start:
    if not is_valid_url(url):
        st.error("Please enter a valid URL starting with http:// or https://")
        st.stop()

    st.session_state.running = True
    st.session_state.contacts = []

    progress_bar = st.progress(0.0, text="Starting…")
    status_box = st.empty()
    counter_box = st.empty()

    def on_progress(done, total, current_url, contact_count):
        frac = min(done / total, 1.0) if total else 0
        progress_bar.progress(frac, text=f"Crawling {done}/{total} pages")
        status_box.markdown(f"**Current page:** `{current_url}`")
        counter_box.markdown(f"**Contacts found so far:** {contact_count}")

    try:
        crawler = ContactCrawler(
            start_url=url,
            max_pages=max_pages,
            delay=delay,
            timeout=timeout,
            on_progress=on_progress,
        )
        raw = crawler.crawl()
        st.session_state.contacts = dedupe(raw)
        st.success(f"Done! Found {len(st.session_state.contacts)} unique contacts "
                   f"across {len(crawler.visited)} pages.")
    except Exception as e:
        st.error(f"Crawl failed: {e}")
    finally:
        st.session_state.running = False


# ---- Results -----------------------------------------------------------------

contacts = st.session_state.contacts
if contacts:
    df = pd.DataFrame([c.to_dict() for c in contacts])

    # Metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total contacts", len(df))
    m2.metric("With email", int((df["email"] != "").sum()))
    m3.metric("With phone", int((df["phone"] != "").sum()))
    m4.metric("With name", int((df["name"] != "").sum()))

    st.divider()

    # Filters
    f1, f2 = st.columns([2, 1])
    with f1:
        search = st.text_input("🔍 Filter rows (matches any field)", "")
    with f2:
        only_with_email = st.checkbox("Only rows with email", value=False)

    view = df.copy()
    if search:
        mask = view.apply(
            lambda r: r.astype(str).str.contains(search, case=False, na=False).any(),
            axis=1,
        )
        view = view[mask]
    if only_with_email:
        view = view[view["email"] != ""]

    st.dataframe(view, use_container_width=True, hide_index=True)

    # Downloads
    st.download_button(
        "⬇️ Download as CSV",
        data=to_csv_bytes(contacts),
        file_name="contacts.csv",
        mime="text/csv",
    )
else:
    st.info("👈 Enter a URL in the sidebar and click **Start scraping** to begin.")


# ---- Footer ------------------------------------------------------------------

st.divider()
st.caption(
    "Built with Streamlit + BeautifulSoup. "
    "Note: this works on static HTML only — JavaScript-rendered sites won't expose "
    "their contacts to this scraper. See the README for limitations."
)
