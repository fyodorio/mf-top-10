# Data sources

The guide's structured data lives here. `scripts/build-docs.py` validates it and regenerates [`checklist.md`](../checklist.md), [`crosswalk.md`](../crosswalk.md), and the *Related guidance* section of each boundary page. Edit these files, never the generated text.

```bash
python3 scripts/build-docs.py           # validate and regenerate
python3 scripts/build-docs.py --check   # validate; fail if generated text is stale
python3 scripts/build-docs.py --json    # everything as JSON, for tools
```

The script needs Python 3.11 or later and no packages. Commit the sources and the regenerated files together.

## Why structured data

The guide is meant to be read by people and consumed by tools — test plans, review templates, and static or configuration checks that report findings against a stable item ID. Keeping the sources structured lets those uses share one definition, and lets the build reject a mapping, a checklist item, or a citation that does not resolve.

## `areas.toml`

One `[[area]]` per boundary area:

```toml
[[area]]
id = "MFB-ENTRY"                          # permanent; never reused
title = "The Request Surface the Framework Creates"
page = "boundaries/request-surface.md"   # must start with "# <id>: <title>" and hold the related-guidance markers
principle = "If the framework can call it, so can an attacker."
top10 = ["A01", "A08", "A10"]            # OWASP Top 10:2025
api = ["API1", "API5"]                   # API Security Top 10:2023
clientside = []                          # Client-Side Security Risks candidate numbers
cicd = []                                # Top 10 CI/CD Security Risks, e.g. "CICD-SEC-04"
asvs = ["8.2.1", "8.3.1"]                # ASVS 5.0.0 requirement ids
wstg = ["WSTG-ATHZ-02"]
cwe = [862, 863]
```

A crosswalk entry means the area narrows that item to the places a metaframework hides it. Map only what you have read in the source; the script checks identifiers exist, not that the mapping is right.

## `evidence.toml`

One entry per advisory linked anywhere in the documents:

```toml
[advisories]
"CVE-2026-27971" = { area = "MFB-ENTRY", fw = "qwik" }
"CVE-2025-55182" = { area = "MFB-ENTRY", also = ["MFB-TOOLCHAIN"], fw = "react" }
"CVE-2026-22817" = { area = "elsewhere", ref = "ASVS 5.0 V9 Self-contained Tokens", fw = "hono" }
```

- `area` is the primary area — the boundary the advisory's root cause crosses — or one of `context` (cited to explain a convention or the scope), `excluded` (named only to record that it is not cited), `elsewhere` (a weakness this guide leaves to other guidance; needs `ref`), or `unclassified` (fits no area yet; reviewed at each release).
- `also` lists further areas the advisory illustrates.
- `fw` is the framework family. Metaframeworks and the composed or upstream components the [scope note](../references.md#scope-note-on-frameworks-cited) admits are counted separately in the crosswalk.

When an advisory could belong to two areas, the primary area is the one whose *boundary* it crosses, not the one its impact resembles: a middleware bypass through path encoding is `MFB-VARIANT` even though the impact is broken access control.

## `checklist/MFB-*.toml`

One file per area, named after it:

```toml
area = "MFB-ENTRY"

[[item]]
id = "MFB-ENTRY-01"                      # area + two digits; never reused
title = "Every server entry point authorizes on its own"
verify = """What a reviewer confirms, stated so it can pass or fail."""
why = """What makes this boundary easy to miss in a metaframework application."""
applies_to = ["server functions and actions", "route handlers"]
detectability = ["static", "manual"]     # static | config | runtime | manual
asvs = ["8.2.1", "8.3.1"]                # ASVS 5.0.0 requirement ids
wstg = ["WSTG-ATHZ-02"]
cwe = [862]
owasp = ["API5:2023"]                    # API Security Top 10 2023 ids
evidence = ["CVE-2026-46342"]            # linked in the documents, and assigned to this area in the ledger
```

Every field is required; use an empty list where nothing applies.

- **One verifiable claim per item.** `verify` should let two reviewers reach the same pass or fail.
- **Narrow, don't restate.** If an ASVS requirement already says it in general terms, the item exists only to say *where* in a metaframework application it must hold. An item with no framework-specific `why` belongs in ASVS, not here.
- **Map to what you checked.** Cite an ASVS requirement only after reading it in the [5.0.0 release](https://github.com/OWASP/ASVS/tree/v5.0.0_release/5.0/en); cite a WSTG test only after confirming its identifier in the [WSTG repository](https://github.com/OWASP/wstg).
- **Evidence comes from the documents.** Cite an advisory in a boundary page or the [references](../references.md) first, following [citing advisories](../references.md#citing-advisories), and add it to the ledger; the script resolves each evidence ID to the URL already cited, so the [maintenance check](../maintenance.md) covers it.
- **Tag detectability honestly.** `static` means a rule over source code could plausibly find the problem, not that one exists.
- **IDs are permanent.** Retire an item with a note in the [changelog](../CHANGELOG.md); do not renumber or reuse its ID.
