# Changelog

## Unreleased — restructure as a guide

The project is restructured from a ranked "Top 10 Metaframework Security Risks" list into the **Metaframework Application Security Guide**: seven unordered boundary areas, a verification checklist mapped to ASVS 5.0 and WSTG, a crosswalk to the other OWASP lists, and an evidence ledger that classifies every cited advisory. The research and the advisory evidence are unchanged; every advisory cited before the restructure is still cited.

### Why

The ten numbered categories followed the OWASP Top 10's weakness classes — access control, injection, SSRF, misconfiguration, supply chain, logging, design — with metaframework examples added. Eight of the ten overlapped an existing OWASP list, and several root causes were split across two categories, which produced the two open classification questions recorded in the roadmap. The guide now organizes by the place in a metaframework application where a weakness hides, and leaves the weakness classes to the projects that own them.

### Changed

- **Name and framing.** No Top 10, no priority order. The subject is stated explicitly as sites and applications built full-stack on metaframeworks, not the frameworks themselves.
- **Areas.** Ten categories became seven boundary areas. Old identifiers map as follows; the [evidence ledger](data/evidence.toml) records the new home of every individual advisory.

  | Before | After |
  |---|---|
  | `MFR01` Broken identity and access control | [`MFB-ENTRY`](boundaries/request-surface.md) for missing or wrong authorization at an endpoint; [`MFB-VARIANT`](boundaries/layer-disagreement.md) for correct rules skipped by path, header, or transport differences |
  | `MFR02` Server–client data boundary | [`MFB-EXPOSE`](boundaries/server-to-client-data.md); cross-user leaks through shared state to [`MFB-SHARED`](boundaries/shared-request-state.md) |
  | `MFR03` Injection and unsafe client-side execution | [`MFB-SINK`](boundaries/framework-output-sinks.md) for framework-owned sinks; generic injection to [Covered elsewhere](covered-elsewhere.md) |
  | `MFR04` SSRF and untrusted request origin | [`MFB-DEST`](boundaries/server-built-destinations.md) for outbound destinations and redirects; CSRF on server functions to `MFB-ENTRY` |
  | `MFR05` Routing, rendering, and cache variant confusion | `MFB-VARIANT` for interpretation differences; `MFB-SHARED` for cache keys and directives |
  | `MFR06` Resource consumption and concurrency | `MFB-ENTRY` for transport limits and process crashes; `MFB-SHARED` for races; business-flow abuse to Covered elsewhere |
  | `MFR07` Misconfiguration and development surfaces | [`MFB-TOOLCHAIN`](boundaries/toolchain-and-lifecycle.md); generic header configuration to Covered elsewhere |
  | `MFR08` Supply chain and build/runtime integrity | `MFB-TOOLCHAIN`; wire-format deserialization defects to `MFB-ENTRY` |
  | `MFR09` Logging, monitoring, and inventory | Endpoint inventory to `MFB-ENTRY`; logging and alerting to Covered elsewhere |
  | `MFR10` Insecure design and unsafe business flows | The method section of the [index](index.md#applying-the-guide-within-an-application-security-program); business flows to Covered elsewhere |

- **Inclusion test.** An area must be hidden by the metaframework architecture, evidenced in at least two metaframework families, and lose its "where" if folded into an existing Top 10 category. Every area currently has primary evidence from at least four families.
- **Cross-cutting principle.** "Verify the deployed combination" replaces the build-target and adapter observations previously scattered across categories.
- **Layout.** `risks/MFRnn-*.md` replaced by `boundaries/*.md`. References are grouped by area.
- **Risk factors.** Exploitability and Prevalence were removed from each page. Prevalence labels were stated hypotheses, and together the two factors read as a ranking input the project does not have data for. Detectability and Technical impact remain as a *review profile*.
- **OWASP Top 10 version.** Mappings now use the Top 10:2025.
- **Classification questions.** Both open questions in the roadmap are decided by the new structure and kept as decision records.

### Added

- [Verification checklist](checklist.md), generated from [`data/checklist/`](data/README.md). Items map to ASVS 5.0.0 requirements, WSTG tests, CWEs, API Security Top 10 2023 risks, and cited advisories, and carry a detectability tag (`static`, `config`, `runtime`, `manual`). `MFB-ENTRY` (10 items) and `MFB-VARIANT` (4 items) are complete as pilots.
- [Crosswalk](crosswalk.md) from each area to the Top 10:2025, API Security Top 10:2023, Client-Side Security Risks, Top 10 CI/CD Security Risks, ASVS, WSTG, and CWE, with evidence counts by area and framework family.
- [Covered elsewhere](covered-elsewhere.md), listing the topics deliberately left to other OWASP projects and what, if anything, this guide keeps of each.
- [Evidence ledger](data/evidence.toml) and `scripts/build-docs.py`, which fails if any cited advisory is unclassified, checks that each advisory always links to one URL, validates all identifiers, and regenerates the checklist, crosswalk, and related-guidance sections.
- A documented process for [adding or changing an area](roadmap.md#adding-or-changing-an-area).
