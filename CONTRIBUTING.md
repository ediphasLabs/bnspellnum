# Contributing to bnspellnum

Thanks for helping. bnspellnum is small on purpose: one specification and five
thin ports that must agree byte-for-byte. Most contributions fall into one of
the cases below.

## Ground rules

1. **Spec first.** Never change output in a port without first changing
   [`spec/SPEC.md`](spec/SPEC.md) and adding vectors to [`spec/vectors/`](spec/vectors/).
2. **Never hand-edit generated tables.** Edit `spec/data/*.json` and run
   `python codegen/generate.py`. CI fails if a generated file is stale.
3. **No runtime dependencies** in any package.
4. **Keep ports parallel.** Use the same internal helper names
   (`parse_number`, `cardinal`, `increment`, `year_words` …) and the same
   order of operations, so a reviewer can diff one port against another.
5. **Don't guess spellings.** If you are unsure about a Bangla form, open a
   spelling report with a source instead of changing it in a PR.

## Reporting a spelling

Open a [spelling report](https://github.com/ediphasLabs/bnspellnum/issues/new?template=spelling.yml)
with the number, the form you expect, and a source (dictionary, textbook,
style guide). Spelling changes change output, so they need a new major
spec version.

## Adding a test vector

Vectors are plain JSON, shared by every port:

```json
{ "input": 1250000, "options": {}, "expected": "বারো লাখ পঞ্চাশ হাজার" }
{ "input": "1.2.3", "options": {}, "error": "InvalidInput" }
```

- Put the case in the file for its function (`cardinal.json`, `currency.json` …).
  `errors.json` mixes functions, so each case there has a `"function"` key.
- Use a JSON integer only when it fits in a signed 64-bit integer; use a
  string otherwise (and for anything with a fraction).
- Option keys are snake_case (`negative_style`); each test runner maps them to
  its language's naming.
- `date` inputs are `[day, month]` or `[day, month, year]`.
- Write Bangla in NFC. `python codegen/generate.py` validates the data files,
  and the Python test suite will catch a non-NFC expectation.

Then run every port's tests (below). A new vector that fails in one port is a
bug in that port, or a gap in the spec.

## Changing a word

1. Edit the relevant file in `spec/data/`.
2. `python codegen/generate.py`
3. Update any vectors whose output changes, and `SPEC.md § 10` if it is a
   spelling decision.
4. Run all test suites and commit the data, generated files and vectors together.

## Running the tests

From the repository root:

```bash
# codegen
python codegen/generate.py --check

# Python
cd packages/python && python -m venv .venv && .venv/bin/pip install -e ".[test]" && .venv/bin/pytest tests src

# JavaScript / TypeScript
cd packages/js && npm ci && npm run typecheck && npm test

# PHP
cd packages/php && composer install && vendor/bin/phpunit

# C#
cd packages/csharp && dotnet test

# C++
cd packages/cpp && cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure
```

Rebuild the documentation site after changing the JS package or the docs
content (`docs/build.py`). GitHub Pages serves `docs/` from `main`:

```bash
cd packages/js && npm run build && cd ../.. && python docs/build.py
python -m http.server 8765 --directory docs   # preview at http://localhost:8765
```

## Adding a language

A new port is welcome if it can be installed from its ecosystem's usual
package manager with no native build step.

1. Add an emitter to `codegen/generate.py` and a target path in `TARGETS`.
2. Create `packages/<lang>/` with:
   - the generated tables file;
   - a port of `SPEC.md` (§ 2 parsing, § 4 cardinal, then the other functions);
   - a test runner that reads `spec/vectors/*.json` directly and fails on any
     mismatch, plus a check that more than 500 cases were found.
3. Add a job to `.github/workflows/conformance.yml`.
4. Add the language to the root README and to `docs/build.py` (a page and the install tabs).

The digit-string algorithm means no big-integer support is needed: only the
last seven digits are ever turned into a machine integer.

## Releases

Each package is versioned and released on its own, from a tag:

| Package | Tag | Workflow |
|---|---|---|
| Python | `py-vX.Y.Z` | `release-python.yml` (PyPI trusted publishing) |
| JS | `js-vX.Y.Z` | `release-js.yml` (npm trusted publishing, with provenance) |
| PHP | `php-vX.Y.Z` | `release-php.yml` (split to `ediphasLabs/bnspellnum-php`; needs `PHP_SPLIT_TOKEN`) |
| C# | `cs-vX.Y.Z` | `release-csharp.yml` (NuGet trusted publishing) |
| C++ | `cpp-vX.Y.Z` | `release-cpp.yml` (GitHub release tarball) |

Bump the version in the package manifest first; each workflow checks that the
tag matches. The spec has its own version in `spec/VERSION`. Any change to
output bumps its major version, and each package README states which spec
version it implements.

## Pull requests

- Keep PRs focused, and use a commit message that says what changed and why.
- Include vectors for any behaviour change.
- CI must be green: all five ports and the codegen check.

By contributing you agree that your contributions are licensed under the MIT License.
