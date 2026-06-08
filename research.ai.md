# Doc Lock — Prior Art & Competitive Analysis

Research question: **Does a tool like `doc-lock` already exist?**

`doc-lock` is an "invisible dependency checker": a TOML config + lock file that fetches
file trees from multiple sources (git/ssh/http/filesystem), extracts string lists from
files (whole file / line ranges / byte ranges), passes them through a filter pipeline
(range, trim, regex match/inverse/remove/only, context lines, remove-empty, shell), then
asserts `equality` / `set-equality` / `count: N` across records. A lock file tracks the
VCS revision at which tracked values were last consistent, to detect silent drift. It is
read-only and never rewrites target files.

## Bottom line

**No shipping tool occupies doc-lock's exact niche.** The space is crowded with overlapping
partial solutions, but each closest competitor matches only 1–2 of doc-lock's three pillars,
never all three together:

- **(A) Cross-source / cross-repo value extraction**
- **(B) Relational assertions over extracted string sets** (`equality` / `set-equality` / `count: N`)
- **(C) A revision-aware content lock with read-only, "never rewrite" semantics**

## Coverage matrix

Legend: ✅ full · 🟡 partial/related · ❌ absent

| Tool | (A) Cross-source / multi-repo | (B) Relational assert (eq / set-eq / count) | (C) Revision-aware lock + read-only | What it actually is |
|---|---|---|---|---|
| **Cog** (cogapp) | ❌ local files | 🟡 `--check`/`--diff` = "output unchanged" | 🟡 `-c` checksum guard; **rewrites** with `-r` | Generates content from inline Python; CI check that gen output didn't drift |
| Python `doctest` / pytest | ❌ | ❌ runs code, matches stdout | ❌ | Execute docstring examples, diff output |
| Rust doctests / `mdbook test` | ❌ | ❌ compile+run, pass/panic | ❌ (`Cargo.lock` = deps) | Prove snippets compile & run |
| `byexample` | ❌ | ❌ run polyglot, diff output | ❌ | Literate testing of runtime output |
| `cram` / `prysk` | ❌ | ❌ run shell, match output | ❌ | CLI snapshot/functional tests |
| `mdsh` | 🟡 `<` include local | 🟡 `--frozen` byte-equal | ❌ **rewrites** | Markdown preprocessor, injects cmd output |
| `mdx` (OCaml) | ❌ local `file=`/`part=` | 🟡 executes + `.corrected` diff | ❌ **promote rewrites** | Closest doctest analog: local file→block sync |
| `entangled` | ❌ | ❌ neither | ❌ | Literate-programming bidirectional tangle |
| `configdrift` (named in search) | — | — | — | **Does not exist** (org + repo 404) |
| RepoFileSync / `repo-file-sync-action` | ✅ many repos | ❌ whole-file copy | ❌ **push/overwrite via PR** | Propagate canonical files to N repos |
| Renovate / Dependabot | 🟡 org-wide vs registry | ❌ semver only | ✅ lock + CLI/bot update | Dependency version bumping |
| pre-commit `check-*` hooks | ❌ single repo | ❌ syntax/format only | 🟡 pins hook versions | Git-hook orchestrator |
| `dotenv-linter` | ❌ | 🟡 `diff` = `.env` key set-eq only | ❌ | `.env` syntax/key linter |
| `oasdiff` / `openapi-diff` | 🟡 git-ref aware | ❌ OpenAPI-semantic only | ❌ | Breaking-change diff for OpenAPI |
| `Pact` | ✅ consumer/provider repos | ❌ runtime behavior | 🟡 broker versions (not file lock) | Runtime contract testing |
| `cookiecutter` | ❌ | ❌ generate-once | ❌ | One-shot scaffolder |
| `copier` | ❌ project↔1 template | ❌ re-applies template diff | 🟡 `.copier-answers.yml` = template ver | Template + `copier update` (merge/conflicts) |
| `cruft` | ❌ project↔1 template | ❌ drift-from-template only | 🟡 `.cruft.json` = template commit | cookiecutter lifecycle (`cruft check`) |
| Snapshot testing (jest/insta/syrupy) | ❌ same repo | 🟡 `equality` vs own snapshot | ✅ snapshot file + `-u`/accept | Capture own runtime output, fail on change |
| `grep` / `ripgrep` in CI | 🟡 if you clone | 🟡 presence/absence only | ❌ | Ad-hoc shell assertion |
| GitHub permalinks | 🟡 URL anywhere | ❌ no enforcement | ❌ (SHA immutable / branch silent) | Static line reference, no alerting |
| `semgrep` / `comby` | ❌ single repo AST | 🟡 intra-file pattern must/mustn't | ❌ | Structural lint/rewrite |

**No row has ✅ in all three columns.** The combination is the whitespace doc-lock targets.

## Categories surveyed

### 1. Docs-in-sync / snippet-embedding (overlapping mechanism, generative not assertive)
- **Cog** (cogapp), **mdsh**, **mdx**, **embedme/SnippSync**, Grafana `cog` (codegen).
- These *inject/generate* content into docs and check it's current. Cog notably has a CI
  `--check` / `--diff` mode (verifies regenerated output is unchanged) and a `-c` checksum
  guard. Still **single-file, generative, local-only** — cannot compare a value in repo A to
  a value in repo B. doc-lock asserts that independently authored values agree without any
  file containing generator code.

### 2. Doctest / executable-documentation (assertion-based, single-repo, runtime output)
- Python `doctest` / pytest `--doctest-*`, Rust doctests, `mdbook test`, `byexample`,
  `cram`/`prysk`, `entangled`.
- Fundamentally "run the code, diff its output to inline expected text." Operate only on
  local files. None fetches from multiple sources, none does relational set/count assertions
  over extracted strings, none has a revision-aware lock. `mdx`'s `file=`/`part=` local
  file→block sync is the closest analog but is single-tree, local-only, in-place rewrite.

### 3. Config-drift / file-sync / cross-repo consistency
- `configdrift` (the search hit at `Coding-Dev-Tools/configdrift` **does not exist** — org and
  repo both 404; name-matches are infra/network config-hash differs).
- **RepoFileSync**, `repo-file-sync-action`, `files-sync-action`: genuine multi-repo, but
  **whole-file push/overwrite via PR** — cannot relate differently-formatted values.
- **Renovate / Dependabot**: the one real "lock file + CLI/bot update" match, but the lock is
  the package manager's (semver dependency versions to upgrade), not a record of internal
  tracked values + the revision they last matched.
- **pre-commit `check-*` hooks**: single-repo syntax/format validators; pins hook tool
  versions, not content state.
- **dotenv-linter**: `.env`-only; its `diff` does key set-equality between two `.env` files —
  closest to `set-equality` but restricted to dotenv key names, two files, local.
- **oasdiff / openapi-diff**: OpenAPI-semantic spec↔spec diff (can use git refs); not generic
  string equality, no lock.
- **Pact**: real cross-service (consumer/provider repos) but verifies **runtime behavior by
  executing tests**; broker stores versioned contracts, not a file-content lock.

### 4. Project templating / scaffolding (README's named substitute — verified inadequate for drift)
- **cookiecutter**: generate-once, no drift concept.
- **copier**: `copier update` re-applies template diffs (produces merge conflicts / `.rej`);
  `.copier-answers.yml` pins template version + answers (must not be hand-edited), not
  extracted values. `check-update` compares **version numbers only**.
- **cruft**: `.cruft.json` pins the template git commit; `cruft check` detects "project diverged
  from template@commit" and `cruft update` patches files. Closest Category-4 lock analog, but
  drift is always *relative to the single parent template*, resolved by *rewriting*.
- **yeoman**: creation-time generator only.
- All four *write/overwrite files*; "drift" always means "diverged from the one parent template,"
  never "these two peer sources disagree."

### 5. Pin/track a value & alert on change (closest to the lock-file + line-extraction idea)
- **No dominant purpose-built tool exists.** GitHub Marketplace returns **0 results for
  "assert file contains"**; the capability is assembled from primitives.
- **Snapshot testing** (jest `toMatchSnapshot`, `cargo insta`, `syrupy`): asserts equality vs a
  committed snapshot with CLI update (`-u`/accept) — strongest "lock + CLI update" analog — but
  the value is the test's **own runtime output in the same repo**, not strings from external sources.
- **grep/ripgrep in CI**: presence/absence of a pattern in one file; no baseline state, no
  cross-source comparison without bespoke scripting.
- **GitHub permalinks**: SHA links are immutable (won't reflect drift); branch links move
  silently. No mechanism fails when referenced lines change — exactly the silent drift doc-lock
  targets.
- **semgrep / comby**: structural patterns within a single repo's AST ("must/must not exist");
  not cross-source value equality.

## The closest three, and exactly how doc-lock differs

1. **Cog (`--check`)** — closest on the "fail-CI-if-drifted" idea, but **generative and
   single-file**: verifies one file's regenerated output is unchanged. doc-lock is **read-only
   and cross-source**, asserting independently authored values agree.
2. **cruft / copier** — closest on "lock file + CLI update," but the lock pins a **single parent
   template's revision** and drift is resolved by **rewriting/patching files**. doc-lock pins the
   revision where **peer values across sources last matched**, with **no master** and **no file
   modification**.
3. **Snapshot testing** — closest on "assert a value, update via CLI," but compares a value to
   **its own earlier copy in the same repo**. doc-lock compares **N live values from N external
   sources to each other**, none designated "the original."

## Validated gaps doc-lock would uniquely fill

- **Peer-to-peer value equality across independent sources.** Everything else is anchored to a
  single origin (template, canonical file, prior snapshot, one file's AST). Nothing expresses
  "env-var list in repo A `set-equals` the documented list in repo B `equals` the constant served
  at HTTP endpoint C."
- **Read-only drift detection + a revision-pinned content lock.** Sync tools enforce by
  overwriting; templating tools by patching; Pact by running services. doc-lock occupies the empty
  middle: non-mutating, format-agnostic, and able to answer "when did these silently diverge?"
- **A composable extract → filter → assert pipeline over arbitrary file slices.** No surveyed tool
  combines line/byte-range extraction + a filter chain (range/trim/regex families/context/shell) +
  declarative `equality` / `set-equality` / `count: N` in one config.

## Honest caveats (objectivity)

- **The niche is genuinely under-served, but also not large.** "Assert file contains" returning 0
  Marketplace actions and the line-pin category being all DIY cuts both ways: it's an unfilled gap
  *and* a signal of limited demand. Most teams solve invisible-dependency drift with a custom CI
  grep or a single-domain tool (oasdiff, dotenv-linter) and accept the rest. doc-lock's pitch is
  "one declarative engine instead of N bespoke scripts" — real, but it competes against "good
  enough" free primitives.
- **doc-lock is currently incomplete/non-functional** (per its own README). This analysis compares
  doc-lock's *design/intent* against competitors' *shipping* features. A shipped Cog/cruft/semgrep
  beats an unshipped doc-lock today regardless of niche fit.
- **The `sh:`/shell filter overlaps heavily with grep-in-CI.** doc-lock's differentiator is the
  cross-source comparison + lock layer wrapped *around* such primitives, not the primitives
  themselves — worth being clear-eyed about when positioning.

## References

- Cog: https://nedbatchelder.com/code/cog/ · https://cog.readthedocs.io/en/latest/running.html
- byexample: https://byexamples.github.io/byexample/
- prysk: https://github.com/prysk/prysk · cram: https://bitheap.org/cram/
- mdsh: https://github.com/zimbatm/mdsh · mdx: https://github.com/realworldocaml/mdx
- entangled: https://entangled.github.io
- copier: https://copier.readthedocs.io/en/stable/updating/
- cruft: https://github.com/cruft/cruft
- cookiecutter: https://cookiecutter.readthedocs.io/en/stable/
- RepoFileSync: https://repofilesync.com · repo-file-sync-action: https://github.com/BetaHuhn/repo-file-sync-action
- Renovate: https://docs.renovatebot.com · Dependabot: dependabot.yml
- pre-commit: https://pre-commit.com · hooks: https://github.com/pre-commit/pre-commit-hooks
- dotenv-linter: https://github.com/dotenv-linter/dotenv-linter
- oasdiff: https://github.com/oasdiff/oasdiff
- Pact: https://docs.pact.io
- semgrep: https://semgrep.dev/docs/writing-rules/rule-syntax · comby: https://github.com/comby-tools/comby
- GitHub permalinks: https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files
