# Changelog

All notable changes to the specification and packages are recorded here.
Packages follow [Semantic Versioning](https://semver.org/); the spec version is
in [`spec/VERSION`](spec/VERSION).

## Unreleased — spec 1.0.0-rc.1, packages 0.1.0

### Added
- Specification (`spec/SPEC.md`), word tables (`spec/data`) and 719 shared
  conformance vectors (`spec/vectors`).
- `words` (integers of any size, decimals, negatives, colloquial/formal style),
  `ordinal`, `year`, `date`, `currency` (taka/paisa, half-up rounding, cheque
  mode), `to_bn_digits` and `to_en_digits`.
- Ports for Python, JavaScript/TypeScript, PHP, C# and header-only C++17.
- `codegen/generate.py`, which generates every port's tables from `spec/data`.
- CI: a conformance matrix over all five ports, plus a codegen freshness check.
- Offline single-file demo in `web/index.html`.
