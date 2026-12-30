import html as html_lib
import re
import urllib.parse

from dsa_sf_baum.postprocessing import apply_rules

BASE = "https://dsa.ulisses-regelwiki.de/"
TALENT_PATH = "/talent.html"
TAG_RE = re.compile(r"<[^>]+>")
HEADER_RE = re.compile(r'<div class="header">(.*?)</div>', re.DOTALL | re.IGNORECASE)


def talent_name_from_url(url: str) -> str:
    query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    return query.get("talent", [""])[0].strip()


def talent_url(name: str) -> str:
    return BASE + "talent.html?" + urllib.parse.urlencode({"talent": name.strip()})


def is_talent_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.path.lower() == TALENT_PATH and bool(talent_name_from_url(url))


def canonical_talent_url(url: str) -> str | None:
    if not is_talent_url(url):
        return None
    name, _ = apply_rules(talent_name_from_url(url), scope="talent_name")
    return talent_url(name)


def clean_fragment(fragment: str) -> str:
    text = html_lib.unescape(TAG_RE.sub("", fragment))
    return re.sub(r"\s+", " ", text).strip()


def talent_header(page_html: str) -> str | None:
    match = HEADER_RE.search(page_html)
    return clean_fragment(match.group(1)) if match else None


def talent_field(page_html: str, field: str) -> str | None:
    pattern = re.compile(
        r'<div class="spalte1">\s*' + re.escape(field) + r"\s*:?\s*</div>\s*<div>(.*?)</div>",
        re.DOTALL | re.IGNORECASE,
    )
    match = pattern.search(page_html)
    return clean_fragment(match.group(1)) if match else None


def probe_attributes(probe: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r"\b[A-Z]{2}\b", probe)))


def parse_talent_page(page_html: str, url: str) -> tuple[str, list[str]] | None:
    raw_name = talent_header(page_html) or talent_name_from_url(url)
    name, _ = apply_rules(raw_name, scope="talent_name")
    probe = talent_field(page_html, "Probe")
    if not name or not probe:
        return None
    attributes = probe_attributes(probe)
    if not attributes:
        return None
    return name, attributes
