# Weekly data update

## Summary

- Detail pages: 288 → 300 (+12, -0, 0 changed)
- Graph nodes: 357 → 363 (+6, -0)
- Graph edges: 883 → 913 (+30, -0)

## Added detail pages

- https://dsa.ulisses-regelwiki.de/talent.html?talent=%C3%9Cberreden (Überreden)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Einsch%C3%BCchtern (Einschüchtern)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Heilkunde+Wunden (Heilkunde Wunden)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=K%C3%B6rperbeherrschung (Körperbeherrschung)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Kraftakt (Kraftakt)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Kriegskunst (Kriegskunst)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Reiten (Reiten)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Selbstbeherrschung (Selbstbeherrschung)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Sinnessch%C3%A4rfe (Sinnesschärfe)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Tierkunde (Tierkunde)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Verbergen (Verbergen)
- https://dsa.ulisses-regelwiki.de/talent.html?talent=Willenskraft (Willenskraft)

## Added nodes

- CH (`attr:CH`)
- Einschüchtern (`skill:einschuechtern`)
- Heilkunde Wunden (`skill:heilkunde-wunden`)
- Kraftakt (`skill:kraftakt`)
- Überreden (`skill:ueberreden`)
- Willenskraft (`skill:willenskraft`)

## Added edges

- CH → Einschüchtern (attribute, and)
- CH → Reiten (attribute, and)
- CH → Tierkunde (attribute, and)
- CH → Überreden (attribute, and)
- CH → Willenskraft (attribute, and)
- FF → Heilkunde Wunden (attribute, and)
- GE → Körperbeherrschung (attribute, and)
- GE → Reiten (attribute, and)
- GE → Verbergen (attribute, and)
- IN → Einschüchtern (attribute, and)
- IN → Kriegskunst (attribute, and)
- IN → Sinnesschärfe (attribute, and)
- IN → Überreden (attribute, and)
- IN → Verbergen (attribute, and)
- IN → Willenskraft (attribute, and)
- KK → Kraftakt (attribute, and)
- KK → Reiten (attribute, and)
- KL → Heilkunde Wunden (attribute, and)
- KL → Kriegskunst (attribute, and)
- KL → Sinnesschärfe (attribute, and)
- KO → Körperbeherrschung (attribute, and)
- KO → Kraftakt (attribute, and)
- KO → Selbstbeherrschung (attribute, and)
- MU → Einschüchtern (attribute, and)
- MU → Kriegskunst (attribute, and)
- MU → Selbstbeherrschung (attribute, and)
- MU → Tierkunde (attribute, and)
- MU → Überreden (attribute, and)
- MU → Verbergen (attribute, and)
- MU → Willenskraft (attribute, and)

## Source consistency checks

- Parser review items: 4
- External nodes without crawled page: 1

### Missing source pages

- Matching style not in crawled pages: 'Weg des Offiziers' (https://dsa.ulisses-regelwiki.de/TSF_Weg_des_Offiziers.html)
- Weg des Offiziers (`sfext:https-dsa-ulisses-regelwiki-de-tsf-weg-des-offiziers-html`) references uncrawled page https://dsa.ulisses-regelwiki.de/TSF_Weg_des_Offiziers.html

### Parser conflicts

- Complex reference interpreted as ungeheuer-taktik-einzelne-spezies: 'SF Ungeheuer-Taktik'
- Generic style prerequisite without concrete style link: 'passende Kampfstilsonderfertigkeit' -> Kampfstil-Kombination
- Non-specific style prerequisite normalized: 'ein Kampfstil; Voraussetzungen für den zweiten Kampfstil müssen erfüllt sein'

## Post-processing rules

- Active rules: 17
- Fixed rules: 0

### Active rules

- `extract-html-title-for-missing-heading` — Use the HTML title element when a detail page has no usable h1/h2 heading or manifest title.
  - https://dsa.ulisses-regelwiki.de/SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/eidechsenkrieger-stil.html — `<title>Eidechsenkrieger-Stil - DSA Regel-Wiki</title>` (`eidechsenkrieger-missing-heading`, variant, open)
  - https://dsa.ulisses-regelwiki.de/SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/geisterkrieger-stil.html — `<title>Geisterkrieger-Stil - DSA Regel-Wiki</title>` (`geisterkrieger-missing-heading`, variant, open)
- `normalize-adersin-matching-style-link` — Correct the Alter Adersin-Stil link target when the wiki pairs its label with the Al’Drakorhim-Stil URL.
  - https://dsa.ulisses-regelwiki.de/ESK_Vorbeiziehen.html — `Alter Adersin-Stil` (`adersin-link-target-vorbeiziehen`, error, open)
  - https://dsa.ulisses-regelwiki.de/ESK_Windm%C3%BChle.html — `Alter Adersin-Stil` (`adersin-link-target-windmuehle`, error, open)
- `normalize-attribute-threshold-spacing` — Normalize compact attribute thresholds such as `KK15` to `KK 15`.
  - https://dsa.ulisses-regelwiki.de/ESK_Waffenwurf.html — `KK15` (`waffenwurf-kk15-spacing`, error, open)
  - https://dsa.ulisses-regelwiki.de/ESK_Windm%C3%BChle.html — `GE 15 oder KK15` (`windmuehle-kk15-spacing`, error, open)
  - https://dsa.ulisses-regelwiki.de/ESK_WuchtigerWurf.html — `KK15` (`wuchtiger-wurf-kk15-spacing`, error, open)
  - https://dsa.ulisses-regelwiki.de/ESK_Zertr%C3%BCmmern.html — `KK15` (`zertruemmern-kk15-spacing`, error, open)
- `normalize-composite-weapon-techniques` — Normalize OR forms of Schleudern/Wurfwaffen to the comma-separated canonical label.
  - https://dsa.ulisses-regelwiki.de/KSF_Schnellladen.html — `Schleudern oder Wurfwaffen` (`schnellladen-composite-weapon-label`, variant, open)
- `normalize-matching-style-field` — Normalize the paragraph form of the matching fighting style field.
  - https://dsa.ulisses-regelwiki.de/ESK_W%C3%BCrgegriff.html — `Passende Kampfstile: Unauer Schule · Zyklopäisches Ringen` (`wuergegriff-matching-style-paragraph`, variant, open)
- `normalize-meisterliches-ausweichen-technique-label` — Normalize the en-dash technique label for Meisterliches Ausweichen to `alle`.
  - https://dsa.ulisses-regelwiki.de/KSF_MeisterlichesAusweichen.html — `–` (`meisterliches-ausweichen-technique-label`, variant, open)
- `normalize-nahkampfkampftechniken` — Correct the duplicated word in `alle Nahkampfkampftechniken` to `alle Nahkampftechniken`.
  - https://dsa.ulisses-regelwiki.de/KSF_Gegenhalten.html — `alle Nahkampfkampftechniken, die über einen PA-Wert verfügen` (`gegenhalten-nahkampfkampftechniken`, error, open)
- `normalize-nahkampftechniken-mit-parade` — Use the canonical `alle Nahkampftechniken mit Parade` label for the PA-value variant.
  - https://dsa.ulisses-regelwiki.de/KSF_Gegenhalten.html — `die über einen PA-Wert verfügen` (`gegenhalten-nahkampftechniken-mit-parade`, variant, open)
- `normalize-praeziser-schuss-reference` — Expand the abbreviated `Präziser Schuss` stage references to the canonical `Präziser Schuss/Wurf` name.
  - https://dsa.ulisses-regelwiki.de/KSF_Pr%C3%A4ziserSchussWurf.html — `Präziser Schuss I` (`praeziser-schuss-wurf-short-name`, error, open)
- `normalize-sefirasab-matching-style-label` — Correct the truncated Sefirasab-Stil link text in the matching fighting style table.
  - https://dsa.ulisses-regelwiki.de/ESF_Versteckte_Klinge.html — `Sefirasab-Sti` (`sefirasab-stil-truncated-label`, error, open)
- `normalize-singular-technique-field` — Normalize the singular `Kampftechnik` field label to `Kampftechniken`.
  - https://dsa.ulisses-regelwiki.de/KSF_Aufmerksamkeit.html — `Kampftechnik: alle` (`aufmerksamkeit-singular-technique-field`, variant, open)
  - https://dsa.ulisses-regelwiki.de/KSF_BerittenerFlugkampf.html — `Kampftechnik: alle` (`berittener-flugkampf-singular-technique-field`, variant, open)
  - https://dsa.ulisses-regelwiki.de/KSF_Feindgesp%C3%BCr.html — `Kampftechnik: alle` (`feindgespuer-singular-technique-field`, variant, open)
  - https://dsa.ulisses-regelwiki.de/EKS_Frontalangriff.html — `Kampftechnik: Lanzen` (`frontalangriff-singular-technique-field`, variant, open)
  - https://dsa.ulisses-regelwiki.de/KSF_Heruntersto%C3%9Fen.html — `Kampftechnik: Stangenwaffen` (`herunterstossen-singular-technique-field`, variant, open)
  - https://dsa.ulisses-regelwiki.de/KSF_KampfimwASSER.html — `Kampftechnik: alle Nahkampftechniken` (`kampf-im-wasser-singular-technique-field`, variant, open)
  - https://dsa.ulisses-regelwiki.de/KSF_Pikenwall.html — `Kampftechnik: Stangenwaffen` (`pikenwall-singular-technique-field`, variant, open)
  - https://dsa.ulisses-regelwiki.de/sprung-vom-reittier.html — `Kampftechnik: alle Nahkampftechniken` (`sprung-vom-reittier-singular-technique-field`, variant, open)
- `normalize-stage-marker-comma` — Normalize a stage marker followed by a comma to the colon form expected by the parser.
  - https://dsa.ulisses-regelwiki.de/KSF_Belastungsgew%C3%B6hnung.html — `Stufe II,` (`belastungsgewoehnung-stage-separator`, error, open)
- `normalize-stage-marker-semicolon` — Normalize a stage marker followed by a semicolon to the colon form expected by the parser.
  - https://dsa.ulisses-regelwiki.de/KSF_Pr%C3%A4ziserSchussWurf.html — `Stufe II;` (`praeziser-schuss-wurf-stage-separator`, error, open)
- `normalize-talent-name` — Normalize known talent name aliases to their canonical wiki names.
  - https://dsa.ulisses-regelwiki.de/talent.html?talent=Selbestbeherrschung — `Selbestbeherrschung` (`selbestbeherrschung-talent-alias`, variant, open)
- `normalize-vinsalt-stil-technique-label` — Correct the Vinsalt-Stil technique label to `Zweihandschwerter` as confirmed by Kodex des Schwertes, page 331.
  - https://dsa.ulisses-regelwiki.de/SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/vinsalt-stil.html — `Armbrüste, Fechtwaffen, Zweihänder` (`vinsalt-stil-technique-label`, error, open)
- `normalize-weapon-restriction-techniques` — Normalize restricted collective weapon labels to the `alle (nur ...)` form.
  - https://dsa.ulisses-regelwiki.de/SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/ederion-stil.html — `alle Elfenwaffen` (`ederion-stil-technique-label`, variant, open)
  - https://dsa.ulisses-regelwiki.de/ESF_Meister_elfischer_Waffen.html — `alle - aber nur für Elfenwaffen` (`meister-elfischer-waffen-technique-label`, variant, open)
  - https://dsa.ulisses-regelwiki.de/ESF_Meister_zwergischer_Waffen.html — `alle - aber nur für Zwergenwaffen` (`meister-zwergischer-waffen-technique-label`, variant, open)
- `strip-trailing-parenthetical-for-link-resolution` — Normalize linked references with a trailing parenthetical suffix for exact anchor lookup.
  - https://dsa.ulisses-regelwiki.de/ESF_Antaeuschen.html — `Finte I/II/III (je nach Antäuschen-Stufe)` (`antaeuschen-finte-suffix`, variant, open)
  - https://dsa.ulisses-regelwiki.de/ESF_Nachladespezialist.html — `Schnellladen (der jeweiligen Kampftechnik)` (`nachladespezialist-schnellladen-suffix`, variant, open)

### Fixed rules

- None
