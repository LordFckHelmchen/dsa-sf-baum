# Changelog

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
