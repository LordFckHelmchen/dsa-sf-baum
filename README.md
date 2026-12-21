# DSA SF-Baum

Abhängigkeitsbaum der profanen Kampf-Sonderfertigkeiten aus dem [DSA Regel-Wiki](https://dsa.ulisses-regelwiki.de/) (Das Schwarze Auge, 5. Edition).

Das Projekt crawlt die offiziellen Regelwiki-Seiten, extrahiert die textuellen **Voraussetzungen** der Sonderfertigkeiten, wandelt sie in einen strukturierten Graphen um und erzeugt daraus eine interaktive HTML-Visualisierung.

## Funktionsweise

1. **Crawler** (`crawler/`): Startet von den drei Übersichtsseiten
   - Kampfsonderfertigkeiten (`sf_kampfsonderfertigkeiten.html`)
   - Kampfstilsonderfertigkeiten (`SF_Kampfstilsonderfertigkeiten.html`, bewaffnet/unbewaffnet)
   - Erweiterte Kampfstilsonderfertigkeiten (`SF_Erweitertekampfstilsonderfertigkeiten.html`, inkl. aller Kampftechniken-Filter)

   und sammelt alle verlinkten Einzelseiten ein (286 Detailseiten). Der Crawl ist resume-fähig und speichert nach jeder Seite.
2. **Parser** (`parser/`): Extrahiert aus jeder Einzelseite Name, Stufe und Voraussetzungen und zerlegt den Text in strukturierte Kanten:
   - SF ↔ SF-Verweise (z. B. „Finte II" setzt „Finte I" voraus)
   - Stufenketten (I → II → III, auch implizite, falls die Vorstufe nicht explizit genannt wird)
   - Attribute & Fertigkeiten (z. B. `GE ≥13`, `Körperbeherrschung ≥4`)
   - ODER-Verknüpfungen (z. B. `GE 15 oder KK 15`)
   - Nicht auflösbare oder mehrdeutige Texte landen in der Prüfliste
3. **Generator** (`generator/`): Erzeugt eine selbstentzältende interaktive HTML-Datei mit D3 (lokal in `vendor/` eingebunden, funktioniert offline): zoombare Netzgrafik, Farbcodierung nach Knotentyp, Details-Panel pro Knoten, Filterfeld und statische Liste als No-JS-Fallback.

## Verwendung

Voraussetzung: [uv](https://docs.astral.sh/uv/) (Python 3.10+ wird automatisch verwendet). Die Projekt-Metadaten stehen in `pyproject.toml`, die Lock-Datei in `uv.lock`. Es gibt keine externen Laufzeit-Abhängigkeiten.

```bash
uv sync               # optional: legt die .venv an und installiert das Projekt
uv run python -m crawler     # lädt data/raw/ und data/pages.json
uv run python -m parser      # erzeugt data/sf_graph.json und data/review_list.md
uv run python -m generator   # erzeugt dist/sf-baum.html
```

`dist/`, `data/raw/` und `.venv/` sind nicht versioniert und werden bei Bedarf neu erzeugt.

## Output

- `data/sf_graph.json` — Nodes und Edges als strukturierte Daten (452 Nodes, 570 Kanten)
- `data/pages.json` — Manifest aller gecrawlten Seiten
- `data/review_list.md` — mehrdeutige bzw. nicht parsebare Voraussetzungen
- `data/unclassified.json` — Links, die keine SF-Einzelseiten sind (u. a. zwei im Wiki selbst defekte Links: `angetaeuschter-angriff.html`, `drehschalg.html`)
- `dist/sf-baum.html` — interaktive Visualisierung (einzelne Datei, offline öffnen)

## Hinweis

Nicht affiliated mit Ulisses Spiele. Alle Regeldaten © Ulisses Spiele GmbH, stammen aus dem öffentlichen DSA Regel-Wiki. D3.js steht unter der ISC-Lizenz (siehe Header in `vendor/d3.min.js`).
