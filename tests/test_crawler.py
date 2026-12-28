import importlib
import json

import pytest

crawler = importlib.import_module("dsa_sf_baum.crawler.__main__")

LIST_PATH = "/SF_Erweitertekampfstilsonderfertigkeiten/alle-erw-kampfsonderfertigkeiten.html"
LIST_URL = crawler.BASE + LIST_PATH
DETAIL_URL = crawler.BASE + "/drehschlag.html"


def breadcrumb_html(
    active: str,
    *,
    category: str = "Erweiterte Kampfstilsonderfertigkeiten",
    parent: str = "Alle erw. Kampfsonderfertigkeiten",
) -> str:
    return f"""
    <div class="mod_breadcrumb block">
      <div class="breadcrumb_boxed"><div><ul>
        <li class="first"><a href="">DSA Regel-Wiki</a></li>
        <li class="sep">&rsaquo;</li>
        <li><a href="sonderfertigkeiten.html">Sonderfertigkeiten</a></li>
        <li class="sep">&rsaquo;</li>
        <li><a href="frefre.html">Profane Sonderfertigkeiten</a></li>
        <li class="sep">&rsaquo;</li>
        <li><a href="SF_Erweitertekampfstilsonderfertigkeiten.html">{category}</a></li>
        <li class="sep">&rsaquo;</li>
        <li><a href="SF_Erweitertekampfstilsonderfertigkeiten/alle-erw-kampfsonderfertigkeiten.html">{parent}</a></li>
        <li class="sep">&rsaquo;</li>
        <li class="active last">{active}</li>
      </ul></div></div>
    </div>
    """


def test_crawler_outputs_use_canonical_order():
    manifest = {
        "https://example.com/B.html": {"type": "detail", "title": "B"},
        "https://example.com/A.html": {"type": "detail", "title": "A"},
    }
    unknown = {
        "https://example.com/B.html": ["linked from B", "linked from A"],
        "https://example.com/A.html": ["linked from B"],
    }

    sorted_manifest, sorted_unknown = crawler.canonicalize_outputs(manifest, unknown)

    assert list(sorted_manifest) == [
        "https://example.com/A.html",
        "https://example.com/B.html",
    ]
    assert list(sorted_unknown) == [
        "https://example.com/A.html",
        "https://example.com/B.html",
    ]
    assert sorted_unknown["https://example.com/B.html"] == [
        "linked from A",
        "linked from B",
    ]


@pytest.mark.parametrize(
    "path",
    [
        "/betaeubendes-geschoss.html",
        "/durchbohrung.html",
        "/formationsattacke.html",
        "/formationsparade.html",
        "/sprung-vom-reittier.html",
        "/taktische-befehle.html",
        "/angetaeuschter-angriff.html",
        "/drehschlag.html",
    ],
)
def test_breadcrumb_fallback_replaces_plain_detail_page_allowlist(path):
    assert crawler.classify(path) == "unknown"
    assert crawler.classify_html(path, breadcrumb_html("Example")) == "detail"


def test_breadcrumb_fallback_ignores_list_and_unrelated_pages():
    list_html = breadcrumb_html(
        "Alle erw. Kampfsonderfertigkeiten",
        category="Profane Sonderfertigkeiten",
        parent="Erweiterte Kampfstilsonderfertigkeiten",
    )
    unrelated_html = breadcrumb_html(
        "Regeln",
        category="Sonderfertigkeiten",
        parent="Profane Sonderfertigkeiten",
    )

    assert crawler.classify_html("/new-list.html", list_html) == "unknown"
    assert crawler.classify_html("/new-page.html", unrelated_html) == "unknown"


def test_url_classification_precedes_breadcrumb_fallback():
    assert crawler.classify_html(LIST_PATH, breadcrumb_html("Drehschlag")) == "list"


def test_crawler_fetches_and_stores_unknown_breadcrumb_detail(tmp_path, monkeypatch):
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True)
    (raw_dir / "list.html").write_text(
        '<base href="https://dsa.ulisses-regelwiki.de/">'
        '<a href="drehschlag.html">Drehschlag</a>',
        encoding="utf-8",
    )
    manifest_path = tmp_path / "data" / "pages.json"
    unknown_path = tmp_path / "data" / "unclassified.json"
    manifest_path.write_text(
        json.dumps(
            {
                LIST_URL: {
                    "file": "data/raw/list.html",
                    "type": "list",
                    "title": "List",
                }
            }
        ),
        encoding="utf-8",
    )
    unknown_path.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(crawler, "ROOT", tmp_path)
    monkeypatch.setattr(crawler, "RAW_DIR", raw_dir)
    monkeypatch.setattr(crawler, "MANIFEST", manifest_path)
    monkeypatch.setattr(crawler, "UNCLASSIFIED", unknown_path)
    monkeypatch.setattr(crawler, "START_PAGES", [LIST_PATH])
    monkeypatch.setattr(crawler, "WORKERS", 1)
    calls = []

    def fake_fetch(url):
        calls.append(url)
        return "<h1>Drehschlag</h1>" + breadcrumb_html("Drehschlag")

    monkeypatch.setattr(crawler, "fetch", fake_fetch)

    crawler.main()

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    unknown = json.loads(unknown_path.read_text(encoding="utf-8"))
    assert manifest[DETAIL_URL]["type"] == "detail"
    assert (raw_dir / "drehschlag.html").exists()
    assert DETAIL_URL not in unknown
    assert calls == [DETAIL_URL]
