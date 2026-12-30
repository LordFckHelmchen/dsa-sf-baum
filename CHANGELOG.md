# Changelog

## [0.4.0](https://github.com/LordFckHelmchen/dsa-sf-baum/compare/v0.3.0...v0.4.0) (2026-12-30)


### Features

* derive skill dependencies from talent pages ([#95](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/95)) ([9cc530d](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/9cc530db736e06f077b67326dd8bea2b7a25d7a3))


### Bug Fixes

* correct composite weapon filters ([#89](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/89)) ([cc79376](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/cc79376331150702ce83b37a1a852d66ac8f6416))
* correct Vinsalt-Stil technique source label ([#87](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/87)) ([bf6a042](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/bf6a042eba7ece379cef33af2fae52f8a3dbf8fc))
* normalize Meisterliches Ausweichen technique label ([#93](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/93)) ([099edef](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/099edef53ee0a9cd3b10e15ebac8b457ffcf27b7))
* parse singular technique fields ([#90](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/90)) ([e9a402b](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/e9a402bc9f3c95914f327775c5b95b8ac4ca424c))

## [0.3.0](https://github.com/LordFckHelmchen/dsa-sf-baum/compare/v0.2.0...v0.3.0) (2026-12-30)


### Features

* add combat technique graph filter ([#71](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/71)) ([75be84e](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/75be84e05df6b5a3e1ee8f455a56f267761c4bba))
* add radial dependency layout ([#74](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/74)) ([a413074](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/a4130748dce4ec1e8704884ca32325ed7536814b))
* align radial layout with prerequisites ([#77](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/77)) ([8da4d68](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/8da4d68285ed11d09d3de67838dea1680f935754))
* assign fixed radial rings by node type ([#84](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/84)) ([87d9597](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/87d95976a3636d124f1f2ccf42acaac58754e884))
* clarify graph legend and fighting style colors ([#86](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/86)) ([da55fbb](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/da55fbbc18e05a1ae8c3883ec83efb16b77ebc30))
* group attribute and skill levels ([#70](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/70)) ([e187d98](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/e187d983b8fa60ae3286a6e2aca29074cc85ac88)), closes [#50](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/50)
* make D3 force layout the default ([#76](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/76)) ([f4bc034](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/f4bc0343f9766d3f823fc1313c9792ec79b9c73b))
* make deterministic radial layout the default ([02970b4](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/02970b4455aa784283351fd783a031468672205b))
* make enables visibility selection-aware ([#78](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/78)) ([8a7ce34](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/8a7ce34c9057949bc1945223e135819086b5896d))
* order radial root nodes by type ([#82](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/82)) ([fb664f4](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/fb664f4420027373959523d354d9973f75bb3c2b))
* start SF layouts at ring one ([#81](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/81)) ([b671bb8](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/b671bb86a809085f341c5c4f43ea559762622e15))
* use D3 forces for radial layout ([#75](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/75)) ([d02144a](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/d02144a7f56df62e16ff7472c8549684b24859a2))


### Bug Fixes

* classify detail pages using breadcrumbs ([#69](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/69)) ([c64699b](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/c64699b9d9ed151f695dfff84ab94f2b042ff749))
* include enables in radial depth calculation ([#80](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/80)) ([14d241b](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/14d241b5da0e8c424d5bc888c46c10874941bd14))
* keep collective techniques out of base filters ([#72](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/72)) ([e9a428c](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/e9a428cf6782ca7256fef1bb026bc65cf6fffcda))
* move graph controls and details above graph ([#85](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/85)) ([ee4e22c](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/ee4e22cf881f74e10da70ffc9a474f04dcc60ebe))
* render implicit stage chains as prerequisites ([#73](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/73)) ([6edecd6](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/6edecd69e076c9424b15ad3711ebaf9dceaa1433))
* reset build count at release tags ([#67](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/67)) ([8e373b6](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/8e373b603c3f2cf420e417a2934dd4abaae1f5a9))
* resolve enables edge endpoints for rendering ([#79](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/79)) ([3a053f4](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/3a053f4280465cb27672fb81036a2ff052f490f2))

## [0.2.0](https://github.com/LordFckHelmchen/dsa-sf-baum/compare/v0.1.0...v0.2.0) (2026-12-27)


### Features

* add autosuggest dropdown to graph search ([#10](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/10)) ([29a5257](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/29a5257f83c8fb5b71b4726433b4a1512ff85544))
* add continuous build version to generated graph ([#13](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/13)) ([7382e91](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/7382e91c247137a65579ebaae159365b67b99426))
* add DSA special ability dependency tree (crawler, parser, D3 visualization) ([#1](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/1)) ([7cdf788](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/7cdf788b8ca8c30d44fa59757ece731eb6007bd4))
* add graph JSON Schema and clarification guidance ([#32](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/32)) ([c5130b9](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/c5130b9057652e59e888405ec5219abd129bb90a))
* add source-aware post-processing rules ([#33](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/33)) ([a27cb79](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/a27cb796ce630574ce49c0b6cf4e39eccc2d5b95))
* group matching fighting styles in details panel ([#20](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/20)) ([d277458](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/d2774587b4c14621ee802a638fc0ad4ae83858a6))
* improve graph layout and label decluttering ([#16](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/16)) ([a6b59f4](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/a6b59f4072428c7bf8ed7c674f238390e15b5d01))
* improve graph search, selection highlighting and layouts ([#6](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/6)) ([92f3671](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/92f3671d94e3f422a8377aa9885176f4fa985169))
* model extended combat abilities as enables edges ([#7](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/7)) ([f7b2bd6](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/f7b2bd6f5ff7587e9380d36cb48584819aa920c1))
* read matching fighting style tables as enables edges ([#19](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/19)) ([fad1776](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/fad1776e5cceca0e45815d8960bf382317c0a334))
* render directed edges with arrowheads ([#9](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/9)) ([e861309](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/e861309477f728fc2808d19cc245677e263b060f))
* select graph nodes when choosing search results ([#15](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/15)) ([af137da](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/af137da83c27bc0e9a9d5921041b7263acd6ef1f))
* show only selected and hover labels in hierarchical layout ([#17](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/17)) ([ab8ba1e](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/ab8ba1e75a1ea4c625706c5a994916ae54e39985))


### Bug Fixes

* canonicalize SF reference labels ([#38](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/38)) ([81ea595](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/81ea59521d2f11c55cca4cc42cf834fd67685860))
* close details popup when deselecting nodes ([#14](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/14)) ([a90908e](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/a90908e267d278a22552e1aea42b8d0fa9bcf0aa))
* correct Adersin matching style links ([#60](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/60)) ([9a066ca](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/9a066caee4afb4d7fc13f982b8b6d1993e04166a)), closes [#52](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/52)
* correct truncated Sefirasab source label ([#63](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/63)) ([8c0c95c](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/8c0c95c2b70e0c8b98acd683fea1a481c548a86e)), closes [#55](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/55)
* decode HTML entities in graph labels ([#62](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/62)) ([8ca1867](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/8ca186747ebb83d00844a83fa7b6c7fdddb56682)), closes [#54](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/54)
* expand multi-stage prerequisite references ([#27](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/27)) ([01450a2](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/01450a2a22646096bd5f5c450a665044c9eeb85c))
* handle non-specific style prerequisites ([#46](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/46)) ([798f641](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/798f64183903005c59da2a02c4b7aa78348d5afb)), closes [#39](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/39)
* keep relevant neighbor labels visible when selecting nodes ([#18](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/18)) ([d57776b](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/d57776b57c35250c9a1e198dde0ae8fd550b0418))
* normalize Belastungsgewoehnung stage marker ([#44](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/44)) ([4f33002](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/4f33002c563021a61834d6a76ae794413ba35161)), closes [#43](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/43)
* normalize Praeziser Schuss source variants ([#42](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/42)) ([ea5dd3a](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/ea5dd3a3ed15233d9d5e9074bd2820b9d045e79f))
* parse prerequisite fields separated by &lt;br&gt; tags ([#4](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/4)) ([64a5ece](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/64a5ece1d56954fcceaf459052290b250ca96630))
* preserve generic style prerequisite ([#51](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/51)) ([e59cf47](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/e59cf4709732796097913097504da0a7e0a12fc7)), closes [#39](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/39)
* recognize SF prefixes and slash OR separators ([#11](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/11)) ([8e7613f](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/8e7613fc2c253444f7f9ce294f323296694411f8))
* sort search suggestions alphabetically ([#36](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/36)) ([3481281](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/34812816852e5c1011ec56e8f12b948faf772fab)), closes [#34](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/34)
* split conjunctive prerequisites ([#35](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/35)) ([c83ed80](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/c83ed804f1a777602db5c9267a99eee8522a2808))
* stabilize weekly data diffs ([#24](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/24)) ([f8f0cfc](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/f8f0cfc4acc8324cb736647fdc095d49e319a626))
* use HTML titles for missing headings ([#61](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/61)) ([47c1205](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/47c12058ca17892bc84ef5177da6d0db57e3bed3)), closes [#53](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/53)


### Documentation

* add AGENTS.md with project conventions ([#2](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/2)) ([624ab0d](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/624ab0d57ef42d76d376f453addc160580d6e9aa))
* link GitHub Pages from README ([#26](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/26)) ([3b1697d](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/3b1697d814e7ac0c1445a2b18586a0f5b5c507e2))
* mandate parser root-cause classification ([#64](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/64)) ([7a74c06](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/7a74c06760d1bada47b08678bd691430986cdf54))
* switch repository documentation and generated output to English ([#3](https://github.com/LordFckHelmchen/dsa-sf-baum/issues/3)) ([b0c0b13](https://github.com/LordFckHelmchen/dsa-sf-baum/commit/b0c0b13933be05a19b58341c94c93d683efe82e7))
