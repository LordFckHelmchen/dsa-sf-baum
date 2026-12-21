# DSA SF-Baum

Abhängigkeitsbaum der profanen Kampf-Sonderfertigkeiten aus dem [DSA Regel-Wiki](https://dsa.ulisses-regelwiki.de/) (Das Schwarze Auge, 5. Edition).

Das Projekt crawlt die offiziellen Regelwiki-Seiten, extrahiert die textuellen **Voraussetzungen** der Sonderfertigkeiten, wandelt sie in einen strukturierten Graphen um und erzeugt daraus eine interaktive HTML-Visualisierung.

## Funktionsweise

1. **Crawler** (`crawler/`): Sammelt von den Übersichtsseiten alle verlinkten Einzelseiten ein:
   - Kampfsonderfertigkeiten (`sf_kampfsonderfertigkeiten.html`)
   - Kampfstilsonderfertigkeiten (`SF_Kampfstilsonderfertigkeiten.html`, bewaffnet/unbewaffnet)
   - Erweiterte Kampfstilsonderfertigkeiten (`SF_Erweitertekampfstilsonderfertigkeiten.html`)
2. **Parser** (`parser/`): Extrahiert aus jeder Einzelseite Name, Stufe und Voraussetzungen und zerlegt den Text in strukturierte Kanten:
   - SF ↔ SF-Verweise (z. B. „Finte II" setzt „Finte I" voraus)
   - Stufenketten (I → II → III)
   - Attribute & Fertigkeiten (z. B. `GE ≥13`, `Körperbeherrschung ≥4`)
   - ODER-Verknüpfungen (z. B. `GE 15 oder KK 15`)
   - Nicht parsebare Texte landen in einer Prüfliste
3. **Generator** (`generator/`): Erzeugt aus dem Graphen eine selbstentzältende interaktive HTML-Datei (Netzgrafik mit D3, klickbare Nodes).

## Output

- `data/sf_graph.json` — Nodes und Edges als strukturierte Daten
- `dist/sf-baum.html` — interaktive Visualisierung (einzelne Datei, offline öffnen)
- `data/pruefliste.md` — nicht automatisch parsebare Voraussetzungen

## Verwendung

```bash
# Abhängigkeiten installieren (Python 3.10+)
pip install -r requirements.txt

# Crawlen, parsen, generieren
python -m crawler
python -m parser
python -m generator
```

## Hinweis

Nicht affiliated mit Ulisses Spiele. Alle Regeldaten © Ulisses Spiele GmbH, stammen aus dem öffentlichen DSA Regel-Wiki.
