<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Wolf Garbe, founder of SeekStorm and FAROO. Advancing search: from novel algorithms, through hardware-level engineering, to systems in production. The graphic shows SeekStorm, SymSpell, PruningRadixTrie and FAROO as neighbors in a vector space, around the terms search, algorithms, architecture and speed." src="assets/banner-light.svg" width="100%">
</picture>

I work on what happens between a keystroke and a result: correcting the query, completing it, and finding the answer. My search engines began with Bingooo, a federated one, and FAROO, a peer-to-peer one. Today it is SeekStorm, an open-source search engine in Rust.

[SeekStorm](https://seekstorm.com) · [Blog](https://seekstorm.com/blog/) · [LinkedIn](https://www.linkedin.com/in/wolfgarbe/) · [Twitter](https://twitter.com/seekstorm) · [Bluesky](https://bsky.app/profile/wolfgarbe.bsky.social)

| Project | What it is | Headline result | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Stars&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|---|
| [**SeekStorm**](https://github.com/SeekStorm/SeekStorm) | Sub-millisecond vector & lexical search: in-process library & multi-tenancy server ([Rust](https://github.com/SeekStorm/SeekStorm)) | 11.2× lower average latency than Lucene | <a href="https://github.com/SeekStorm/SeekStorm/stargazers"><img src="https://img.shields.io/github/stars/SeekStorm/SeekStorm?style=flat-square&amp;label=&amp;color=2b3440&amp;logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBvbHlnb24gZmlsbD0iI2ZmYzgzZCIgcG9pbnRzPSIxMi4wLDEuOCAxNC43LDkuMSAyMi41LDkuNCAxNi40LDE0LjIgMTguNSwyMS43IDEyLjAsMTcuNCA1LjUsMjEuNyA3LjYsMTQuMiAxLjUsOS40IDkuMyw5LjEiLz48L3N2Zz4%3D" height="26" alt="GitHub stars"></a> |
| [**SeekStorm SaaS**](https://seekstorm.com) | Affordable, high-performance search as a service | Same index in library, server and cloud | |
| [**SymSpell**](https://github.com/wolfgarbe/SymSpell) | Spelling correction & fuzzy search ([C#](https://github.com/wolfgarbe/SymSpell), [Rust](https://github.com/wolfgarbe/symspell_rs)) | 1 million times faster than Norvig's algorithm | <a href="https://github.com/wolfgarbe/SymSpell/stargazers"><img src="https://img.shields.io/github/stars/wolfgarbe/SymSpell?style=flat-square&amp;label=&amp;color=2b3440&amp;logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBvbHlnb24gZmlsbD0iI2ZmYzgzZCIgcG9pbnRzPSIxMi4wLDEuOCAxNC43LDkuMSAyMi41LDkuNCAxNi40LDE0LjIgMTguNSwyMS43IDEyLjAsMTcuNCA1LjUsMjEuNyA3LjYsMTQuMiAxLjUsOS40IDkuMyw5LjEiLz48L3N2Zz4%3D" height="26" alt="GitHub stars"></a> |
| [**PruningRadixTrie**](https://github.com/wolfgarbe/PruningRadixTrie) | Prefix search & auto-complete ([C#](https://github.com/wolfgarbe/PruningRadixTrie), [Rust](https://github.com/wolfgarbe/pruning_radix_trie_rs)) | Up to 1000× faster than a radix trie | <a href="https://github.com/wolfgarbe/PruningRadixTrie/stargazers"><img src="https://img.shields.io/github/stars/wolfgarbe/PruningRadixTrie?style=flat-square&amp;label=&amp;color=2b3440&amp;logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBvbHlnb24gZmlsbD0iI2ZmYzgzZCIgcG9pbnRzPSIxMi4wLDEuOCAxNC43LDkuMSAyMi41LDkuNCAxNi40LDE0LjIgMTguNSwyMS43IDEyLjAsMTcuNCA1LjUsMjEuNyA3LjYsMTQuMiAxLjUsOS40IDkuMyw5LjEiLz48L3N2Zz4%3D" height="26" alt="GitHub stars"></a> |
| [**WordSegmentationTM**](https://github.com/wolfgarbe/WordSegmentationTM) | Fast word segmentation of noisy text ([C#](https://github.com/wolfgarbe/WordSegmentationTM), [article](https://seekstorm.com/blog/fast-word-segmentation-noisy-text/)) | 2× faster than dynamic programming, constant memory | <a href="https://github.com/wolfgarbe/WordSegmentationTM/stargazers"><img src="https://img.shields.io/github/stars/wolfgarbe/WordSegmentationTM?style=flat-square&amp;label=&amp;color=2b3440&amp;logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBvbHlnb24gZmlsbD0iI2ZmYzgzZCIgcG9pbnRzPSIxMi4wLDEuOCAxNC43LDkuMSAyMi41LDkuNCAxNi40LDE0LjIgMTguNSwyMS43IDEyLjAsMTcuNCA1LjUsMjEuNyA3LjYsMTQuMiAxLjUsOS40IDkuMyw5LjEiLz48L3N2Zz4%3D" height="26" alt="GitHub stars"></a> |
| [**FAROO**](https://seekstorm.com/about) | Peer-to-peer web search engine, London-based and venture-backed | Fully decentralized crawling, indexing and ranking | |
| [**Bingooo**](https://link.springer.com/article/10.1007/BF03250815) | Federated search engine with topic-focused agents (2001) | Web and deep web as one virtual database | |
| [**Visual SimNet**](https://scispace.com/papers/simnet-ein-werkzeug-fur-modellierung-und-simulation-auf-3q7s2rzg1j) | Petri net editor and simulator in Turbo Pascal (1994) | Stochastic, weighted and colored nets | |

<a href="https://github.com/SeekStorm/SeekStorm">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/seekstorm-dark.svg">
    <img alt="SeekStorm: open-source vector, lexical and hybrid search in Rust, as an in-process library or multi-tenancy server. Average query latency on 5 million Wikipedia documents: SeekStorm 256 µs, Infino 967, Tantivy 1,906, Lucene 2,869. P99: SeekStorm 1,822 µs, Infino 9,988, Tantivy 22,016, Lucene 36,225. Vector search takes 188 µs at 95% recall on SIFT1M." src="assets/seekstorm-light.svg" width="100%">
  </picture>
</a>

<a href="https://seekstorm.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/seekstorm-saas-dark.svg">
    <img alt="SeekStorm SaaS: affordable, high-performance search as a service, in production since 2020. The same binary index runs in the library, the self-hosted server and the managed cloud, with no re-indexing. Clients for Python, TypeScript, Rust, C# and Java." src="assets/seekstorm-saas-light.svg" width="100%">
  </picture>
</a>

<a href="https://github.com/wolfgarbe/SymSpell">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/symspell-dark.svg">
    <img alt="SymSpell: fuzzy search and spelling correction that generates only deletes instead of deletes, transposes, replaces and inserts, cutting edit candidates from Norvig's O((A·l)^d) to O(l^d), independent of alphabet size A, where l is the word length and d the maximum edit distance. An average 5-letter word has about 3 million possible spelling errors within distance 3, but only 25 deletes cover them all. 1,000,000 times faster than Norvig's algorithm and 1,870 times faster than a BK-tree at edit distance 3; 33 µs per word at edit distance 2. The diagram shows all 25 deletes of the word storm, and how the typo strom meets it at stom and strm." src="assets/symspell-light.svg" width="100%">
  </picture>
</a>

<a href="https://github.com/wolfgarbe/PruningRadixTrie">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/pruningradixtrie-dark.svg">
    <img alt="PruningRadixTrie: a radix trie for prefix search and auto-complete, up to 1000 times faster than an ordinary one. The diagram shows a real top-10 lookup for the prefix m in a dictionary of 6 million terms: 110 candidates are checked instead of 459,735." src="assets/pruningradixtrie-light.svg" width="100%">
  </picture>
</a>

<a href="https://github.com/wolfgarbe/WordSegmentationTM">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wordsegmentationtm-dark.svg">
    <img alt="WordSegmentationTM: fast word segmentation of noisy text using a Triangular Matrix approach. Chinese, Japanese, Korean, Thai and Javanese are written without spaces between words, so text has to be segmented into words before indexing. Linear runtime, constant memory, 2 times faster than dynamic programming. The diagram shows every substring of thequickbrownfox in a triangle, with the best split: the, quick, brown, fox." src="assets/wordsegmentationtm-light.svg" width="100%">
  </picture>
</a>

<a href="https://techcrunch.com/2007/09/17/techcrunch-40-session-1-search-discovery/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/faroo-dark.svg">
    <img alt="FAROO, TechCrunch 40 Finalist, 1 of 40 chosen from over 700 applicants: a London-based, venture-backed, fully decentralized peer-to-peer web search engine. Crawling, indexing and ranking were distributed across its peers, reported at nearly 2 million in 2010. The illustration shows a query crossing a globe of peers." src="assets/faroo-light.svg" width="100%">
  </picture>
</a>

<a href="https://link.springer.com/article/10.1007/BF03250815">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/bingooo-dark.svg">
    <img alt="Bingooo (2001): a federated search engine that uses topic-focused agents to transform both the World Wide Web and the deep web into a virtual database. The illustration shows agents collecting from web pages and deep web databases into one table." src="assets/bingooo-light.svg" width="100%">
  </picture>
</a>

<a href="https://scispace.com/papers/simnet-ein-werkzeug-fur-modellierung-und-simulation-auf-3q7s2rzg1j">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/visual-simnet-dark.svg">
    <img alt="Visual SimNet (1994): a stochastic, weighted, colored Petri net editor and simulator, written in Turbo Pascal. The drawing shows its DOS window with a small net: jobs arrive, wait in a queue, are processed and finish." src="assets/visual-simnet-light.svg" width="100%">
  </picture>
</a>

<sub>Graphics drawn by <a href="scripts/render.py">scripts/render.py</a>. Sources: <a href="https://github.com/SeekStorm/SeekStorm#benchmarks">SeekStorm benchmarks</a>, <a href="https://github.com/wolfgarbe/SymSpell#performance-single-term">SymSpell performance</a>, <a href="https://seekstorm.com/blog/pruning-radix-trie/">PruningRadixTrie article</a>, <a href="https://seekstorm.com/blog/fast-word-segmentation-noisy-text/">word segmentation article</a>, <a href="https://thenextweb.com/news/p2p-search-is-here-but-who-will-use-it">FAROO in The Next Web, 2010</a>.</sub>
