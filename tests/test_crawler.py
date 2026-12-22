import importlib

crawler = importlib.import_module("dsa_sf_baum.crawler.__main__")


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
