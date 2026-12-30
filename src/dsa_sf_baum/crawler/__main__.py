"""Crawls the DSA rule wiki overview pages and all linked special ability detail pages.

Usage: python -m crawler
Result: data/raw/*.html (raw pages, not versioned) and data/pages.json (manifest)
Resumable: pages already present in the manifest are reused; list pages are always
re-read from disk so missing detail pages are queued again after an interrupted run.
"""

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from html.parser import HTMLParser
from pathlib import Path

from dsa_sf_baum.paths import find_root
from dsa_sf_baum.talents import (
    TALENT_PATH,
    canonical_talent_url,
    is_talent_url,
    talent_name_from_url,
)

BASE = "https://dsa.ulisses-regelwiki.de"
HOST = "dsa.ulisses-regelwiki.de"
ROOT = find_root()
RAW_DIR = ROOT / "data" / "raw"
MANIFEST = ROOT / "data" / "pages.json"
UNCLASSIFIED = ROOT / "data" / "unclassified.json"
WORKERS = 4
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}

START_PAGES = [
    "/sf_kampfsonderfertigkeiten.html",
    "/SF_Kampfstilsonderfertigkeiten.html",
    "/SF_Erweitertekampfstilsonderfertigkeiten.html",
    "/talentauswahl.html",
]

# Pages that link to further lists and therefore keep the crawl going
LIST_PATTERNS = [
    re.compile(r"^/sf_kampfsonderfertigkeiten\.html$"),
    re.compile(r"^/SF_Kampfstilsonderfertigkeiten\.html$"),
    re.compile(r"^/SF_Erweitertekampfstilsonderfertigkeiten\.html$"),
    re.compile(r"^/talentauswahl\.html$"),
    re.compile(r"^/SF_Kampfstilsonderfertigkeiten/(bewaffnete|unbewaffnete)-kampfstile\.html$"),
    re.compile(r"^/SF_Erweitertekampfstilsonderfertigkeiten/alle-erw-kampfsonderfertigkeiten\.html$"),
    re.compile(r"^/SF_Erweitertekampfstilsonderfertigkeiten/erweiterte-kampfsonderfertigkeiten-fuer-[a-z-]+\.html$"),
]

# Pages that describe a single special ability (stored as detail pages)
DETAIL_PATTERNS = [
    re.compile(r"^/(KSF|KSDF|eKSF|EKS|ESF|ESK|KFS)_", re.IGNORECASE),
    re.compile(r"^/SF_DrachenkampfTaktik\.html$"),
    re.compile(r"^/sf_kampfsonderfertigkeiten/.+\.html$"),
    re.compile(r"^/SF_Kampfstilsonderfertigkeiten/(bewaffnete|unbewaffnete)-kampfstile/.+\.html$"),
    re.compile(r"^/geschuetze-bedienen\.html$"),
]

# Navigation and footer pages that are ignored
NAV_PAGES = {
    "regeln.html", "spezies.html", "kulturen.html", "professionen.html",
    "sonderfertigkeiten.html", "vor-und-nachteile.html", "magie.html",
    "goetterwirken.html", "ruestkammer.html", "bestiarium.html", "herbarium.html",
    "GifteundKrankheiten.html", "WdV18.html", "frefre.html", "kontakt.html",
    "impressum.html", "datenschutzerklaerung.html", "index.html", "kampftechnik.html", "",
}

LINK_RE = re.compile(r"<a\s+[^>]*href=[\"']([^\"']+)[\"'][^>]*>", re.IGNORECASE)
BASE_HREF_RE = re.compile(r'<base\s+href="([^"]+)"', re.IGNORECASE)
H1_RE = re.compile(r"<h[12][^>]*>(.*?)</h[12]>", re.DOTALL | re.IGNORECASE)
TAG_RE = re.compile(r"<[^>]+>")


def fetch(url: str) -> str:
    last_error = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=20) as response:
                return response.read().decode("utf-8", errors="replace")
        except Exception as error:  # noqa: BLE001 - retry any fetch error
            last_error = error
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"failed to fetch {url}: {last_error}")


def file_name(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    name = re.sub(r"[^A-Za-z0-9_.-]+", "_", parsed.path.strip("/"))
    if parsed.query:
        name += "_" + re.sub(r"[^A-Za-z0-9_.-]+", "_", parsed.query)
    return name


def classify(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    if name in NAV_PAGES:
        return "navigation"
    if any(pattern.match(path) for pattern in LIST_PATTERNS):
        return "list"
    if any(pattern.match(path) for pattern in DETAIL_PATTERNS):
        return "detail"
    # Subdirectory pages of fighting styles / extended abilities: detail unless it is a list page
    if path.startswith("/SF_Kampfstilsonderfertigkeiten/") and path.count("/") == 2:
        return "detail"
    if path.startswith("/SF_Erweitertekampfstilsonderfertigkeiten/") and path.count("/") == 2:
        return "detail"
    return "unknown"


def classify_url(url: str) -> str:
    if is_talent_url(url):
        return "talent"
    return classify(urllib.parse.urlparse(url).path)


EXTENDED_ABILITY_BREADCRUMB_PATH = (
    "Erweiterte Kampfstilsonderfertigkeiten",
    "Alle erw. Kampfsonderfertigkeiten",
)


class _BreadcrumbParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[str] = []
        self._depth = 0
        self._current: list[str] | None = None
        self._current_is_separator = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = attributes.get("class", "").split()
        if tag == "div" and "mod_breadcrumb" in classes and self._depth == 0:
            self._depth = 1
            return
        if self._depth == 0:
            return
        if tag == "div":
            self._depth += 1
        elif tag == "li":
            self._current = []
            self._current_is_separator = "sep" in classes

    def handle_endtag(self, tag: str) -> None:
        if self._depth == 0:
            return
        if tag == "li" and self._current is not None:
            if not self._current_is_separator:
                text = " ".join("".join(self._current).split())
                if text:
                    self.items.append(text)
            self._current = None
            self._current_is_separator = False
        elif tag == "div":
            self._depth -= 1

    def handle_data(self, data: str) -> None:
        if self._depth and self._current is not None:
            self._current.append(data)


def breadcrumb_items(html: str) -> list[str]:
    parser = _BreadcrumbParser()
    parser.feed(html)
    parser.close()
    return parser.items


def classify_html(path: str, html: str) -> str:
    page_type = classify(path)
    if page_type != "unknown":
        return page_type
    items = breadcrumb_items(html)
    if len(items) >= 3 and tuple(items[-3:-1]) == EXTENDED_ABILITY_BREADCRUMB_PATH:
        return "detail"
    return "unknown"


def normalize_link(page_url: str, href: str, base_href: str | None) -> str | None:
    # the wiki sets <base href="https://dsa.ulisses-regelwiki.de/">, so relative
    # links always resolve from the domain root, not from the page's directory
    target = urllib.parse.urljoin(base_href or page_url, href)
    parsed = urllib.parse.urlparse(target)
    if parsed.netloc != HOST or not parsed.path.endswith(".html"):
        return None
    if parsed.path.lower() == TALENT_PATH:
        return canonical_talent_url(target)
    return urllib.parse.urlunparse(("https", parsed.netloc, parsed.path, "", "", ""))


def canonicalize_outputs(
    manifest: dict[str, dict], unknown: dict[str, list[str]]
) -> tuple[dict[str, dict], dict[str, list[str]]]:
    ordered_manifest = {url: manifest[url] for url in sorted(manifest)}
    ordered_unknown = {url: sorted(unknown[url]) for url in sorted(unknown)}
    return ordered_manifest, ordered_unknown


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict] = {}
    if MANIFEST.exists():
        raw_manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        # normalize entries written by earlier versions of the crawler
        type_map = {"liste": "list"}
        manifest = {
            url: {
                "file": entry.get("file") or entry.get("datei"),
                "type": type_map.get(entry.get("type") or entry.get("typ"), entry.get("type") or entry.get("typ")),
                "title": entry.get("title") or entry.get("titel"),
            }
            for url, entry in raw_manifest.items()
        }
    unknown: dict[str, list[str]] = {}
    if UNCLASSIFIED.exists():
        unknown = json.loads(UNCLASSIFIED.read_text(encoding="utf-8"))

    def save() -> None:
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        ordered_manifest, ordered_unknown = canonicalize_outputs(manifest, unknown)
        MANIFEST.write_text(json.dumps(ordered_manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        UNCLASSIFIED.write_text(json.dumps(ordered_unknown, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def has_raw(url: str) -> bool:
        entry = manifest.get(url)
        return bool(entry and (ROOT / entry["file"]).exists())

    def url_type(url: str) -> str:
        page_type = classify_url(url)
        if page_type == "unknown" and url in manifest:
            return manifest[url].get("type") or "unknown"
        return page_type

    def store_page(url: str, html: str, page_type: str) -> None:
        name = file_name(url)
        (RAW_DIR / name).write_text(html, encoding="utf-8")
        title_match = H1_RE.search(html)
        title = TAG_RE.sub("", title_match.group(1)).strip() if title_match else None
        if page_type == "talent":
            title = talent_name_from_url(url) or title
        manifest[url] = {
            "file": f"data/raw/{name}",
            "type": page_type,
            "title": title,
        }
        unknown.pop(url, None)
        save()

    def collect_links(url: str, html: str, queue: deque, queued: set[str], done_lists: set[str]) -> None:
        done_lists.add(url)
        base_match = BASE_HREF_RE.search(html)
        base_href = base_match.group(1) if base_match else None
        for link_match in LINK_RE.finditer(html):
            target = normalize_link(url, link_match.group(1), base_href)
            if target is None:
                continue
            target_type = url_type(target)
            if target_type == "list":
                if target not in done_lists and target not in queued:
                    queue.append(target)
                    queued.add(target)
            elif target_type in {"detail", "talent"}:
                if not has_raw(target) and target not in queued:
                    queue.append(target)
                    queued.add(target)
            elif target_type == "unknown":
                sources = unknown.setdefault(target, [])
                if f"linked from {url}" not in sources:
                    sources.append(f"linked from {url}")
                if target not in manifest and target not in queued:
                    queue.append(target)
                    queued.add(target)
        save()

    def collect_talent_links(url: str, html: str, queue: deque, queued: set[str]) -> None:
        base_match = BASE_HREF_RE.search(html)
        base_href = base_match.group(1) if base_match else None
        for link_match in LINK_RE.finditer(html):
            target = normalize_link(url, link_match.group(1), base_href)
            if target is None or url_type(target) != "talent":
                continue
            if not has_raw(target) and target not in queued:
                queue.append(target)
                queued.add(target)

    queue: deque[str] = deque(BASE + path for path in START_PAGES)
    queued = set(queue)
    done_lists: set[str] = set()

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {}
        while queue or futures:
            # fill the pool; list pages with raw data are processed from disk immediately
            while queue and len(futures) < WORKERS:
                url = queue.popleft()
                page_type = url_type(url)
                if page_type == "unknown" and url in manifest:
                    continue
                if has_raw(url):
                    html = (ROOT / manifest[url]["file"]).read_text(encoding="utf-8")
                    if page_type == "list":
                        collect_links(url, html, queue, queued, done_lists)
                    elif page_type in {"detail", "talent"}:
                        collect_talent_links(url, html, queue, queued)
                    continue
                futures[pool.submit(fetch, url)] = url
            if not futures:
                continue
            done, _ = wait(futures, return_when=FIRST_COMPLETED)
            for future in done:
                url = futures.pop(future)
                try:
                    html = future.result()
                except Exception as error:  # noqa: BLE001 - recorded, retried on next run
                    print(f"  ERROR {url}: {error}", flush=True)
                    unknown.setdefault(url, []).append(f"fetch error: {error}")
                    save()
                    continue
                page_type = "talent" if is_talent_url(url) else classify_html(urllib.parse.urlparse(url).path, html)
                if page_type == "unknown" and url in manifest:
                    page_type = manifest[url].get("type") or "unknown"
                print(f"  [{page_type:7s}] {url}", flush=True)
                if page_type == "unknown":
                    unknown.setdefault(url, [])
                    save()
                    continue
                if page_type not in {"detail", "list", "talent"}:
                    continue
                store_page(url, html, page_type)
                if page_type == "list":
                    collect_links(url, html, queue, queued, done_lists)
                else:
                    collect_talent_links(url, html, queue, queued)

    details = sum(1 for entry in manifest.values() if entry["type"] == "detail")
    talents = sum(1 for entry in manifest.values() if entry["type"] == "talent")
    lists = sum(1 for entry in manifest.values() if entry["type"] == "list")
    print(f"\nDone: {details} detail pages, {talents} talent pages, {lists} list pages, {len(unknown)} unclassified links")
    if unknown:
        print("See data/unclassified.json for links that could not be classified.")


if __name__ == "__main__":
    sys.exit(main())
