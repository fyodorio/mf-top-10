# MFS-VARIANT: Layers That Disagree About a Request

> A rule only holds if every layer reads the request the way the rule does.

## Review profile

- **Detectability:** Difficult
- **Technical impact:** Severe

## Where it hides

A request to a metaframework application passes through several layers that each interpret it: CDN, reverse proxy, edge runtime, deployment adapter, middleware, route-rule matcher, router, renderer, the handler's own parameter helpers, and finally the filesystem. Each layer decides independently what path was requested, how it is decoded and normalized, which route and rendering mode it selects, and which headers matter.

When two layers disagree, a correct rule is skipped. Middleware approves `/appX/admin` while the router serves `/admin`; a matcher compares mixed-case keys while the router is case-insensitive; a prefetch, data, or island transport reaches a page through a path the middleware never matched; an adapter honours a header the application never declared; a proxy and the framework disagree about where one response ends.

This is distinct from a missing or wrong rule, which is [`MFS-ENTRY`](request-surface.md): here the rule exists, and the request reaches the resource without passing through it. When the disagreement makes a shared cache store the wrong thing, the impact belongs to [`MFS-SHARED`](shared-request-state.md); when it lets a request choose where the server connects or redirects, to [`MFS-DEST`](server-built-destinations.md).

## Failure modes

- Authorizing a page route in middleware but not its data route, prefetch or segment request, RSC/Flight request, island, action, locale variant, or alternate rendering route.
- Declaring a rule in a matcher that normalizes paths differently from the router — case, trailing slash, percent-encoding, double encoding, dot segments, backslashes, locale prefix, or base-path stripping without a segment boundary.
- Writing a rule against a decoded path while the router decodes a different number of times.
- Authorizing on one source of a route parameter and selecting the resource with another, when the framework's helpers can return different values for the same request.
- Accepting a path, route, rendering-mode, or handler override from a request header that the framework or deployment adapter reads but the application never declared — and that a client can set.
- Validating a canonicalized path and forwarding the raw one.
- A check written for one filesystem's semantics — case sensitivity, path separators — deployed on another.
- Assuming a rule verified under one bundler, build mode, or locale configuration behaves identically under another, or that development and production builds order guards the same way.
- A framework response whose framing does not match its body, desynchronizing a proxy that pipelines responses.

## Prevention and verification priorities

1. Resolve each request to one canonical form once, at the first trusted layer, and reject anything that does not round-trip. Authorize against the resolved resource rather than a path string.
2. Treat middleware and route rules as defense in depth. Repeat authorization at the data access point ([`MFS-ENTRY`](request-surface.md)), so a disagreement exposes nothing.
3. Enumerate every request variant per route — HTML, JSON and data, RSC/Flight, islands, prefetch, redirect, static, locale, error, and action or function transports — and include each in authorization tests.
4. Strip or overwrite framework-internal and adapter-specific headers at the edge. Treat a header the framework documents as internal as one an attacker will send.
5. Fuzz path matching with case, encoding, double encoding, dot segments, backslashes, control characters, and base-path variants, and compare what the matcher saw with what the handler served.
6. Run the same tests against the production build, on the deployment target, behind the production proxy — not only in development.

## Verification checklist

Review items for this area, mapped to ASVS 5.0 and WSTG: [MFS-VARIANT checklist](../checklist.md#mfs-variant-layers-that-disagree-about-a-request).

## Relevant CWEs

- [CWE-436: Interpretation Conflict](https://cwe.mitre.org/data/definitions/436.html)
- [CWE-444: Inconsistent Interpretation of HTTP Requests](https://cwe.mitre.org/data/definitions/444.html)
- [CWE-178: Improper Handling of Case Sensitivity](https://cwe.mitre.org/data/definitions/178.html)
- [CWE-22: Improper Limitation of a Pathname to a Restricted Directory](https://cwe.mitre.org/data/definitions/22.html)
- [CWE-349: Acceptance of Extraneous Untrusted Data With Trusted Data](https://cwe.mitre.org/data/definitions/349.html)
- [CWE-807: Reliance on Untrusted Inputs in a Security Decision](https://cwe.mitre.org/data/definitions/807.html)
- [CWE-863: Incorrect Authorization](https://cwe.mitre.org/data/definitions/863.html)

## Representative evidence

- [CVE-2025-29927](https://github.com/advisories/GHSA-f82v-jwr5-mffw): Next.js middleware was skipped for requests carrying a client-controlled internal header — the case that made treating routing middleware as the only authorization boundary a recognized design risk.
- [CVE-2026-44575](https://github.com/advisories/GHSA-267c-6grr-h53f) and [CVE-2026-44573](https://github.com/advisories/GHSA-36qx-fr4f-26g5): App Router segment-prefetch variants, and locale-less Pages Router data routes, reached protected content past middleware.
- [CVE-2026-64642](https://github.com/advisories/GHSA-6gpp-xcg3-4w24): Next.js App Router applications built with Turbopack and a single configured locale bypassed middleware/proxy checks — the build pipeline decided whether an authorization rule ran at all. [GHSA-9824-6p99-rwwm](https://github.com/QwikDev/qwik/security/advisories/GHSA-9824-6p99-rwwm) is the same shape in Qwik Router: `q-loader` requests skipped guard loaders that sorted after the requested export, and export order differs between development and production builds.
- [CVE-2026-53721](https://github.com/advisories/GHSA-mm7m-92g8-7m47) and [CVE-2026-71315](https://github.com/advisories/GHSA-hxvh-4h3w-prp9): a case-sensitivity mismatch between the Nuxt router and the `routeRules` matcher silently dropped `appMiddleware` gates for mixed-case rule keys; the second is an incomplete-fix follow-up. Five further records extend the series through percent-encoding, case variants of other rule types, dot segments, leading `//`, and encoded slashes: [CVE-2026-114131](https://github.com/advisories/GHSA-6gq8-jgmh-3ffp), [CVE-2026-114132](https://github.com/advisories/GHSA-vjh5-4x84-xrqp), [CVE-2026-119200](https://github.com/advisories/GHSA-9v7c-q64q-vv33), [CVE-2026-128077](https://github.com/advisories/GHSA-r99w-jh2x-3mg9), and [CVE-2026-128071](https://github.com/advisories/GHSA-f3x9-2chm-73c8). Seven records over five months make it the largest single series in the evidence base.
- [CVE-2025-64765](https://github.com/advisories/GHSA-ggxq-hp9w-j794), [CVE-2025-66202](https://github.com/advisories/GHSA-whqg-ppgf-wp8c), and [CVE-2026-59731](https://github.com/advisories/GHSA-vj59-8hwv-xxmv): Astro middleware decisions based on `url.pathname` were bypassed by URL-encoded segments, then by double encoding, then through a decode-iteration limit interacting with a rewrite canonicalization mismatch. [CVE-2026-84376](https://github.com/advisories/GHSA-376h-93r7-7g6f) followed: with `base: "/app"`, a request to `/appX/admin` was routed to `/admin` while middleware still saw `/appX/admin`.
- [CVE-2026-33768](https://github.com/advisories/GHSA-mr6q-rp88-fx84): an `x-astro-path` header accepted by the `@astrojs/vercel` ISR function let an unauthenticated client override the path being served. The application did not define the header; the adapter did — so a route inventory that records paths without the headers that alter them is incomplete.
- [GHSA-w7gw-66vg-99gq](https://github.com/nuxt/nuxt/security/advisories/GHSA-w7gw-66vg-99gq): Nuxt's `getRouterParam` could return a different parameter from the one h3 matched when the path contained `%3F` — a parser differential inside the framework's own helpers.
- [GHSA-2fxj-c3j7-rr69](https://github.com/nuxt/nuxt/security/advisories/GHSA-2fxj-c3j7-rr69): Nuxt page server islands did not apply `redirect` route rules to `.server.vue` pages, so the island endpoint served the page the rule was meant to keep from rendering.
- [GHSA-rhhp-7488-3qwf](https://github.com/nitrojs/nitro/security/advisories/GHSA-rhhp-7488-3qwf): the `nitropack` 2 `proxy` route rule validated a canonicalized path and forwarded the raw one, so `/api//..%2fadmin` reached the upstream outside the configured prefix. Nitro is cited because Nuxt's route rules are Nitro's; see the [scope note](../references.md#scope-note-on-frameworks-cited).
- [CVE-2025-43865](https://github.com/advisories/GHSA-cpj6-fhp6-mr6j): React Router pre-render data could be spoofed through request metadata the router treated as trustworthy.
- [CVE-2026-75604](https://github.com/advisories/GHSA-p293-qw3h-jr36) and [CVE-2026-126364](https://github.com/advisories/GHSA-r3h5-4585-7x3w): unauthenticated remote code execution on Windows-hosted Next.js servers through path handling, and Astro's `/_image` containment check comparing paths case-insensitively on a case-sensitive filesystem. The framework and the filesystem disagreed; a test matrix limited to one operating system exercises neither.
- [CVE-2026-119348](https://github.com/advisories/GHSA-pc58-hwjq-p385): self-hosted Next.js forwarding an upstream response unchanged could emit framing that did not match the body, desynchronizing responses between clients behind an HTTP/1.1 proxy that pipelines them. The two layers that disagree are the framework and the proxy, about where a response ends.

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/), [A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/)
- **OWASP API Security Top 10:2023:** [API8:2023 Security Misconfiguration](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/)
- **ASVS 5.0.0:** [1.5.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [4.1.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x13-V4-API-and-Web-Service.md), [4.2.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x13-V4-API-and-Web-Service.md), [8.3.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x17-V8-Authorization.md)
- **OWASP WSTG:** [WSTG-ATHZ-02 Testing for Bypassing Authorization Schema](https://github.com/OWASP/wstg/blob/master/document/09-Authorization/02-Bypassing_Authorization_Schema.md), [WSTG-CONF-11 Test for Path Confusion](https://github.com/OWASP/wstg/blob/master/document/06-Configuration_and_Deployment_Management/11-Path_Confusion.md)
- **CWE:** [CWE-436](https://cwe.mitre.org/data/definitions/436.html), [CWE-444](https://cwe.mitre.org/data/definitions/444.html), [CWE-178](https://cwe.mitre.org/data/definitions/178.html), [CWE-22](https://cwe.mitre.org/data/definitions/22.html), [CWE-863](https://cwe.mitre.org/data/definitions/863.html)
- **Evidence base:** 25 advisories assigned to this area in the [ledger](../data/evidence.toml), from 5 metaframework families (Astro, Next.js, Nuxt, Qwik, React Router) and 1 composed or upstream components (Nitro); 17 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [zhero: Next.js and the corrupt middleware](https://zhero-web-sec.github.io/research-and-things/nextjs-and-the-corrupt-middleware)
- [zhero: React Router and the Remix’ed path](https://zhero-web-sec.github.io/research-and-things/react-router-and-the-remixed-path)
- [Research references](../references.md#layer-disagreement-mfs-variant)
