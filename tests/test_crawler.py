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
    assert manifest_path.read_text(encoding="utf-8").endswith("\n")
    assert unknown_path.read_text(encoding="utf-8").endswith("\n")


def test_talent_links_are_canonicalized_and_have_unique_files():
    url = crawler.normalize_link(
        DETAIL_URL,
        "talent.html?talent=K%C3%B6rperbeherrschung",
        None,
    )

    assert url == crawler.BASE + "/talent.html?talent=K%C3%B6rperbeherrschung"
    assert crawler.classify_url(url) == "talent"
    assert crawler.file_name(url) != crawler.file_name(
        crawler.BASE + "/talent.html?talent=Reiten"
    )
    assert crawler.normalize_link(
        DETAIL_URL,
        "talent.html?talent=Selbestbeherrschung",
        None,
    ) == crawler.BASE + "/talent.html?talent=Selbstbeherrschung"
    assert crawler.normalize_link(
        DETAIL_URL,
        "drehschlag.html?foo=bar",
        None,
    ) == DETAIL_URL


def test_talent_directory_is_start_page_list():
    assert "/talentauswahl.html" in crawler.START_PAGES
    assert crawler.classify("/talentauswahl.html") == "list"
    assert crawler.classify_html("/talentauswahl.html", "<html></html>") == "list"


def test_link_re_supports_single_quoted_hrefs():
    html = (
        "<a href='talent.html?talent=Fliegen'>Fliegen</a>"
        '<a href="drehschlag.html">Drehschlag</a>'
    )
    assert crawler.LINK_RE.findall(html) == [
        "talent.html?talent=Fliegen",
        "drehschlag.html",
    ]


def test_crawler_collects_all_talents_from_talent_directory(tmp_path, monkeypatch):
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True)
    directory_url = crawler.BASE + "/talentauswahl.html"
    talent_urls = [
        crawler.BASE + "/talent.html?talent=Fliegen",
        crawler.BASE + "/talent.html?talent=Fahrzeuge",
    ]
    (raw_dir / "talentauswahl.html").write_text(
        '<base href="https://dsa.ulisses-regelwiki.de/">'
        "<a href='talent.html?talent=Fliegen'>Fliegen</a>"
        "<a href='talent.html?talent=Fahrzeuge'>Fahrzeuge</a>",
        encoding="utf-8",
    )
    manifest_path = tmp_path / "data" / "pages.json"
    unknown_path = tmp_path / "data" / "unclassified.json"
    manifest_path.write_text(
        json.dumps(
            {
                directory_url: {
                    "file": "data/raw/talentauswahl.html",
                    "type": "list",
                    "title": "Talentauswahl",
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
    monkeypatch.setattr(crawler, "START_PAGES", ["/talentauswahl.html"])
    monkeypatch.setattr(crawler, "WORKERS", 1)

    def fake_fetch(url):
        return (
            '<div class="header">Talent</div>'
            '<div class="spalte1">Probe: </div><div>MU/IN/GE</div>'
        )

    monkeypatch.setattr(crawler, "fetch", fake_fetch)

    crawler.main()

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest[directory_url]["type"] == "list"
    for url in talent_urls:
        assert manifest[url]["type"] == "talent"
        assert (raw_dir / crawler.file_name(url)).exists()


def test_crawler_collects_talent_links_from_detail_pages(tmp_path, monkeypatch):
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True)
    detail_path = "/drehschlag.html"
    talent_url = crawler.BASE + "/talent.html?talent=K%C3%B6rperbeherrschung"
    (raw_dir / "drehschlag.html").write_text(
        '<a href="talent.html?talent=K%C3%B6rperbeherrschung">Körperbeherrschung</a>',
        encoding="utf-8",
    )
    manifest_path = tmp_path / "data" / "pages.json"
    unknown_path = tmp_path / "data" / "unclassified.json"
    manifest_path.write_text(
        json.dumps(
            {
                DETAIL_URL: {
                    "file": "data/raw/drehschlag.html",
                    "type": "detail",
                    "title": "Drehschlag",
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
    monkeypatch.setattr(crawler, "START_PAGES", [detail_path])
    monkeypatch.setattr(crawler, "WORKERS", 1)
    calls = []

    def fake_fetch(url):
        calls.append(url)
        return (
            '<div class="header">Körperbeherrschung</div>'
            '<div class="spalte1">Probe: </div><div>GE/GE/KO</div>'
        )

    monkeypatch.setattr(crawler, "fetch", fake_fetch)

    crawler.main()

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert calls == [talent_url]
    assert manifest[talent_url]["type"] == "talent"
    assert (raw_dir / crawler.file_name(talent_url)).exists()
