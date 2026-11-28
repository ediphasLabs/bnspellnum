# Changelog

All notable changes to the specification and packages are recorded here.
Packages follow [Semantic Versioning](https://semver.org/); the spec version is
in [`spec/VERSION`](spec/VERSION).

## JS 0.1.1 — 2026-11-28 (spec 1.0.0)

- No code changes. The package README and homepage now point to the documentation
  site, and this is the first release published from CI with npm trusted publishing.

## 0.1.0 — 2026-11-28 (spec 1.0.0)

First release on PyPI, npm, Packagist, NuGet and GitHub Releases (C++).

### Spec
- Frozen at 1.0.0. Spelling decisions signed off: উন‑ prefix (উনত্রিশ …
  উননব্বই), আঠাশ, অষ্টআশি, and a formal 0–99 table identical to the colloquial one.

### Added
- Specification (`spec/SPEC.md`), word tables (`spec/data`) and 719 shared
  conformance vectors (`spec/vectors`).
- `words` (integers of any size, decimals, negatives, colloquial/formal style),
  `ordinal`, `year`, `date`, `currency` (taka/paisa, half-up rounding, cheque
  mode), `to_bn_digits` and `to_en_digits`.
- Ports for Python, JavaScript/TypeScript, PHP, C# and header-only C++17.
- `codegen/generate.py`, which generates every port's tables from `spec/data`.
- CI: a conformance matrix over all five ports, plus a codegen freshness check.
- Documentation website with a live playground at https://ediphaslabs.github.io/bnspellnum/ (`docs/`).
