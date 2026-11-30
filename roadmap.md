# Project Roadmap

This roadmap describes the first twelve months of work toward a maintained, evidence-led security guide for sites and applications built on metaframeworks. Dates are intentionally relative so that the sequence remains useful if the project starts later than expected.

## Operating principles

- Treat the guide as a narrowing of existing OWASP guidance — ASVS and WSTG first, then the Top 10, API Security Top 10, and Client-Side Security Risks — to the boundaries metaframeworks obscure. It is not a standard, a ranking, or a competing list.
- Do not order or rank the boundary areas until reviewed practitioner data justifies it, and say so if it never does.
- Make area boundaries, checklist mappings, evidence, decision records, source attribution, and release criteria public.
- Use a risk-based approach: consider assets, data sensitivity, application exposure, threat actors, deployment model, and business impact before selecting controls or testing depth.
- Prefer repeatable security activities: threat modeling, secure design review, code review, composition analysis, dynamic testing, and operational monitoring.
- Seek practical input from application developers, framework maintainers, security researchers, platform providers, and users of affected frameworks.

## Months 1–3: Establish the foundation

Publish and maintain the boundary areas, source catalog, roadmap, contribution process, and documentation license. Complete the [verification checklist](checklist.md) for every boundary area, using `MFB-ENTRY` and `MFB-VARIANT` as the pattern, with each item mapped to ASVS 5.0 and WSTG.

Agree scope boundaries in writing with the OWASP Top 10, API Security Top 10, Client-Side Security Risks, and ASVS projects, and offer a condensed Metaframework Security Cheat Sheet to the [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org) that links back to the checklist.

Create a living crosswalk from each boundary area to relevant CWEs, adjacent OWASP projects, framework features, and known advisory patterns. Record inclusion and exclusion decisions, especially where a risk could fit more than one area.

Define a minimum security review model for metaframework applications:

1. identify assets, actors, trust boundaries, public request variants, data flows, external dependencies, and deployment layers;
2. identify applicable boundary areas, checklist items, and abuse cases;
3. select reusable controls and verification activities appropriate to the risk; and
4. record gaps, remediation owners, and evidence of completion.

## Months 4–6: Establish the evidence model

Publish a data-call specification and a contributor-friendly evidence template. Do not publish numeric incidence, prevalence, or weighted ranking claims until the method, collection window, coverage, and limitations are documented. Record findings against checklist item IDs, so the data shows which checks find real problems and which are never exercised.

For each assessed application and reporting period, collect anonymized and deduplicated information about:

1. framework, major version, router and rendering modes, adapter, hosting model, and shared-cache presence;
2. number of applications tested and whether each mapped CWE was observed at least once;
3. assessment coverage for each boundary area and checklist item, so “not observed” is not interpreted as “not tested”;
4. finding source, such as design review, code review, SAST, SCA, dynamic testing, bug bounty, incident response, or framework advisory;
5. validated CWE, CVE/GHSA, CVSS, exploit prerequisites, affected request variants, and remediation state where available; and
6. a minimal de-identification model that does not collect secrets, customer data, exploit payloads, or unnecessary organization identifiers.

Define normalization rules for duplicate findings, affected versions, multi-CWE findings, and framework vulnerabilities that require application-specific preconditions. Define a review process for source quality, reproducibility, and conflicting classifications.

## Months 7–9: Validate with practitioners

Run a structured public review of the boundary areas, checklist, and evidence model. Seek examples from [multiple framework families](https://metaframe.works/comparison/) and deployment patterns, including self-hosted Node servers, serverless/edge adapters, static generation, hybrid rendering, shared CDNs, and multi-tenant applications.

Prioritize gaps that are difficult to capture through automated testing:

- authorization decisions spanning pages, loaders, actions, data transports, islands, and middleware;
- serialization and server-to-client data exposure;
- cache-key and response-variant behavior across framework and CDN boundaries;
- business workflow abuse, concurrency, and cost amplification; and
- observability, endpoint inventory, and operational control failures.

Publish a review summary describing accepted, rejected, deferred, and unresolved proposals with rationale.

## Months 10–12: Prepare the first revision

Use reviewed evidence to revise area definitions, checklist items and their ASVS/WSTG mappings, CWE mappings, representative evidence, and prevention guidance. If data quality permits, publish aggregate prevalence and coverage measures alongside their limitations; otherwise publish none and state why.

Issue a versioned release containing:

- the revised index, boundary pages, and verification checklist;
- an updated research and evidence appendix;
- documented methodology and data limitations;
- a summary of material changes since the prior release; and
- a maintenance plan for the next review cycle.

## Continuous work

Maintain a public backlog, respond to evidence and correction submissions, review new framework advisories, and publish periodic status updates. Track project health through meaningful indicators: contributor diversity, evidence quality, framework coverage, review turnaround, release cadence, and unresolved research gaps.

Advisory records change after this project cites them: identifiers are assigned, records propagate between databases, exploitation status becomes known, and links rot. Re-check cited evidence on a schedule rather than assuming a published citation stays accurate — `scripts/check-advisories.py` automates the detection, and the [maintenance guide](maintenance.md) defines the checks and cadence.

Use findings and feedback to improve the project’s reusable guidance. The goal is not to maximize area count, checklist length, or vulnerability volume; it is to help teams apply the most useful controls at the right points in their software lifecycle.

## Adding or changing an area

The areas are not a fixed set, and their count is not a target. Every advisory the guide cites is assigned in the [evidence ledger](data/evidence.toml) to one primary area, to `elsewhere` with a reference to the guidance that owns it, or to `unclassified`. The build fails if a cited advisory has no entry, so the monthly sweep classifies each new advisory as it is added.

A new area is proposed when the `unclassified` entries, or the secondary assignments of existing ones, show a root cause that meets all three inclusion criteria in the [index](index.md#status-and-intended-use) — architecture-specific, evidenced in at least two metaframework families, and losing its "where" if folded into an existing Top 10 category. Merging, splitting, or retiring an area follows the same test in reverse. Area and checklist identifiers are never reused; changes are recorded in the [changelog](CHANGELOG.md) with a mapping from old identifiers to new ones.

Proposals are made in an issue, collected between releases, and decided at the next versioned release rather than mid-cycle, so that monthly maintenance never moves evidence between areas on its own.

Two candidates are being watched:

- **AI-agent development surfaces**, such as development-server endpoints added for coding agents, currently under `MFB-TOOLCHAIN` with one record.
- **The deployed combination** of bundler, adapter, runtime, and operating system, currently a principle that applies across areas. It becomes an area only if it produces failures that no other area's root cause explains.

## Decided classification questions

Two questions raised during maintenance in 2026 were resolved by the restructure into boundary areas, and are kept here as decision records.

### Access control or layer disagreement

Raised 2026-10-28. Correct authorization rules skipped because two layers interpreted a request differently — the Nuxt route-rule series from `CVE-2026-53721`, Astro's encoded-path middleware bypasses, Next.js prefetch variants — were cited under access control, and later records in the same series under routing, splitting one root cause across two categories.

Decided 2026-11-23: a missing or wrong rule belongs to `MFB-ENTRY`; a correct rule that a request reaches the resource without passing through belongs to `MFB-VARIANT`. The whole Nuxt series, seven records, now sits in `MFB-VARIANT`, and `CWE-178` moved with it.

### Server-function wire formats

Raised 2026-10-28. Payloads a framework deserializes for its own server-function or component protocol produced findings in five weakness categories — remote code execution, resource exhaustion, cross-site invocation, and design — and were classified by where the defect lived rather than by the boundary it crossed.

Decided 2026-11-23: the wire format is part of the request surface the framework creates, so these findings belong to `MFB-ENTRY` whatever their impact. Upstream runtime defects, such as React Server Components, keep `MFB-TOOLCHAIN` as a secondary area for the supply-chain point.

## Related documents

- [Index and boundary areas](index.md)
- [Verification checklist](checklist.md)
- [Crosswalk](crosswalk.md) and [Covered elsewhere](covered-elsewhere.md)
- [Contribution guidance](contributing.md)
- [Research references](references.md)
- [Maintenance guide](maintenance.md)
