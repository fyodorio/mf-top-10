# Metaframework Application Security Guide — Index

This guide covers the security of sites and applications built full-stack on JavaScript and TypeScript [metaframeworks](https://metaframe.works/blog/what-is-a-metaframework/), including [Next.js](https://nextjs.org), [Nuxt](https://nuxt.com), [Astro](https://astro.build), [SvelteKit](https://svelte.dev/docs/kit/introduction), [React Router](https://reactrouter.com) and [Remix](https://remix.run), [TanStack Start](https://tanstack.com/start/latest), [Qwik City](https://qwik.dev) (Qwik Router from Qwik 2), [Quasar](https://quasar.dev), [SolidStart](https://start.solidjs.com), [Waku](https://waku.gg), [Analog](https://analogjs.org), [RedwoodSDK](https://rwsdk.com), [UmiJS](https://umijs.org), [Vike](https://vike.dev), [Fresh](https://usefresh.dev), and comparable systems. Its subject is the application a team builds and operates, not the framework itself. Framework advisories appear as evidence of where an application's boundaries can fail; fixing the frameworks is their maintainers' work.

The cited evidence is not distributed evenly across them, and the imbalance is partly a property of the ecosystem rather than of this document. Next.js, Nuxt, Astro, React Router, and SvelteKit publish advisories at a high rate; several actively developed frameworks on the [comparison list](https://metaframe.works/comparison/) have published none. An area evidenced only from one framework is a weaker claim than one evidenced across framework families, so the [references](references.md#scope-note-on-frameworks-cited) record which frameworks are in scope, which are excluded, and why.

These frameworks deliberately merge concerns that used to be separate: UI rendering, routing, data loading, server endpoints, build tooling, cache control, and deployment adapters. That integration is valuable, but it creates security boundaries which are easy to misunderstand or configure inconsistently. This guide narrows existing OWASP guidance to those boundaries — principally the [Application Security Verification Standard (ASVS)](https://owasp.org/www-project-application-security-verification-standard/) and the [Web Security Testing Guide (WSTG)](https://owasp.org/www-project-web-security-testing-guide/), alongside the [OWASP Top 10](https://owasp.org/www-project-top-ten/), [API Security Top 10](https://owasp.org/API-Security/), and [Client-Side Security Risks](https://owasp.org/www-project-top-10-client-side-security-risks/). It does **not** replace them or framework-specific security guidance.

## Status and intended use

This is a research-backed draft, not a quantified prevalence study, a ranking, or a standard. The boundary areas below are unordered.

Each area is defined by **where** a weakness hides in a metaframework application, not by **what kind** of weakness it is. The weakness classes — access control, injection, SSRF, misconfiguration — are already named by the OWASP Top 10, the API Security Top 10, and the Client-Side Security Risks project. This guide adds the other axis, and the [crosswalk](crosswalk.md) shows where the two meet. An area belongs here only if:

1. the boundary is created or hidden by the metaframework architecture, and would be visible in a separately built frontend and API;
2. published advisories evidence it in at least two metaframework families; and
3. folding it into an existing Top 10 category would lose the information about where to look.

Topics that fail the test — generic injection, authentication and sessions, logging, business-flow abuse, generic dependency hygiene — are left to the projects that own them, listed in [Covered elsewhere](covered-elsewhere.md).

The guide has three layers:

- **Boundary pages** explain each area: the boundary a metaframework obscures, its failure modes, prevention and verification priorities, CWE mappings, and representative advisory evidence.
- **The [verification checklist](checklist.md)** turns those pages into review items, each mapped to ASVS 5.0 requirements, WSTG tests, CWEs, and evidence, and tagged with how it can be checked: static analysis, configuration review, runtime testing, or manual review. `MFB-ENTRY` and `MFB-VARIANT` are complete as pilots; the other areas follow.
- **The [evidence ledger](data/evidence.toml)** assigns every advisory cited anywhere in the guide to one primary area. A build check fails if a cited advisory is missing from it, so nothing in the evidence base goes unclassified silently.

## Boundary areas

| Area | Principle |
|---|---|
| [MFB-ENTRY: The Request Surface the Framework Creates](boundaries/request-surface.md) | If the framework can call it, so can an attacker. |
| [MFB-VARIANT: Layers That Disagree About a Request](boundaries/layer-disagreement.md) | A rule only holds if every layer reads the request the way the rule does. |
| [MFB-EXPOSE: Data the Server Sends to the Client](boundaries/server-to-client-data.md) | Everything the server renders is published. |
| [MFB-SINK: What the Framework Writes and Runs in the Browser](boundaries/framework-output-sinks.md) | A framework API that writes markup is an output sink, and its escaping is part of your attack surface. |
| [MFB-SHARED: State Shared Across Requests](boundaries/shared-request-state.md) | Anything that outlives a request can carry one user's data to another. |
| [MFB-DEST: Destinations the Server Builds from a Request](boundaries/server-built-destinations.md) | Where the server connects, and where it sends the browser, is never taken from the request. |
| [MFB-TOOLCHAIN: Development, Build, and the Framework's Own Lifecycle](boundaries/toolchain-and-lifecycle.md) | The machinery that builds and serves the application during development is part of its attack surface, and so is the framework's release history. |

One principle applies to all of them: **verify the deployed combination.** Framework, bundler, build mode, adapter, runtime, CDN, and operating system each change security-relevant behavior, and the advisory record has examples of every one deciding whether a control ran. A control verified in development, or on a different target, is not verified.

Identifiers are stable names, not positions. Earlier drafts used ten numbered categories, `MFR01`–`MFR10`; the [changelog](CHANGELOG.md) maps them to these areas.

## Review profile legend

Each boundary page records two factors as review aids. They describe an area, not every weakness within it, and they are not a severity rating.

- **Detectability**: how readily an application owner can find the weakness with normal review and testing. `Easy` means routine tests or configuration inspection can reveal it; `Average` needs threat-model-aware tests; `Difficult` usually needs multi-layer, concurrency, cache, or production-like testing.
- **Technical impact**: representative worst credible impact to confidentiality, integrity, availability, or accountability. It is independent of a particular organization’s business impact.

Technical impact is deliberately **not** called severity. In common risk-rating practice, severity is a resulting rating for a particular finding after likelihood and impact are assessed in its real environment. Technical impact is one input to that assessment, and keeping the terms separate avoids implying that every instance of an area has the same severity.

The [CVE](https://www.cve.org)/[GHSA](https://github.com/advisories) lists in each boundary page are strong representative evidence for why the area matters. They are not complete use-case scenarios: an advisory documents a particular affected version and preconditions, while a scenario should demonstrate the reusable application-level misuse or attack path. Future revisions can add explicit attack scenarios alongside the evidence.

An entry cited by GHSA identifier alone simply has no CVE assigned, which is an administrative state rather than a judgement about its severity or exploitability. The evidence lists are also not ordered or filtered by observed exploitation; see [citing advisories](references.md#citing-advisories) for the convention and the sources to consult for that question.

## Applying the guide within an application security program

Use the guide to find where your framework places the boundaries that ASVS and your own security requirements assume, then verify that the controls hold there. Tailor it to the applications, data assets, threat actors, deployment models, and business tolerance for risk in scope, and integrate the activities into existing work rather than treating the checklist as a one-time exercise.

For each application or service, teams should:

1. **Inventory the request surface.** List the endpoints the framework creates from file conventions, server functions, modules, plugins, and adapters — from build output, not source — and every request variant each route answers: HTML, data, RSC/Flight, island, prefetch, action, locale, and error.
2. **Threat-model each boundary area against that inventory.** For each entry point and variant, ask who can invoke it, which layers interpret it, what it serializes to the client, what it writes into markup, what state outlives it, where it makes the server connect, and what of the toolchain is reachable. Write misuse cases for critical flows, including replay, concurrency, cross-tenant access, and cost amplification.
3. **State the policy explicitly.** Authorization, server–client data contracts, cache policy, egress allowlists, resource budgets, and origin trust are requirements to write down, not framework defaults to assume. Where a framework convention such as "server-only" exists in code, make it an enforceable check.
4. **Select checklist items** by the framework features in use, and verify them with the method each item's detectability tag names — on the deployed combination.
5. **Measure** coverage, findings, remediation, and recurring root causes, and record findings against checklist item IDs so the program can see which checks find real problems.

Type systems and generated code are not boundaries. TypeScript strictness helps make policy executable but does not enforce it at runtime, and generated or AI-assisted code that adds endpoints needs the same review, tests, and inventory updates as code written by hand.

See the [roadmap](roadmap.md) for the evidence model and planned work, [contribution guidance](contributing.md) to participate, [research references](references.md) for sources, and the [maintenance guide](maintenance.md) for how cited evidence is kept current.
