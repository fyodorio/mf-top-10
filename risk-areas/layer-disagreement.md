# MFS-VARIANT: Layers That Disagree About a Request

> A rule only holds if every layer reads the request the way the rule does.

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

## Representative evidence

Each pattern below lists a few advisories; the [references](../references.md#layer-disagreement-mfs-variant) hold the full list.

- **An alternate transport skips middleware.** A client-controlled internal header ([CVE-2025-29927](https://github.com/advisories/GHSA-f82v-jwr5-mffw)), segment prefetches ([CVE-2026-44575](https://github.com/advisories/GHSA-267c-6grr-h53f)), and locale-less data routes ([CVE-2026-44573](https://github.com/advisories/GHSA-36qx-fr4f-26g5)) reached Next.js pages past middleware; Nuxt island renders ignored `redirect` route rules ([GHSA-2fxj-c3j7-rr69](https://github.com/nuxt/nuxt/security/advisories/GHSA-2fxj-c3j7-rr69)).
- **The matcher and the router normalize paths differently.** Nuxt route rules were bypassed by case, percent-encoding, dot segments, `//`, and encoded slashes in a series of seven advisories including two incomplete fixes, starting with [CVE-2026-53721](https://github.com/advisories/GHSA-mm7m-92g8-7m47), [CVE-2026-71315](https://github.com/advisories/GHSA-hxvh-4h3w-prp9), and [CVE-2026-114131](https://github.com/advisories/GHSA-6gq8-jgmh-3ffp). Astro middleware decisions on `url.pathname` were bypassed by encoding, double encoding, and a decode limit ([CVE-2025-64765](https://github.com/advisories/GHSA-ggxq-hp9w-j794), [CVE-2025-66202](https://github.com/advisories/GHSA-whqg-ppgf-wp8c), [CVE-2026-59731](https://github.com/advisories/GHSA-vj59-8hwv-xxmv)), and by `base` stripping without a segment boundary ([CVE-2026-84376](https://github.com/advisories/GHSA-376h-93r7-7g6f)). Nitro's proxy rule validated a canonical path and forwarded the raw one ([GHSA-rhhp-7488-3qwf](https://github.com/nitrojs/nitro/security/advisories/GHSA-rhhp-7488-3qwf)); a Nuxt helper returned a different parameter from the one the router matched ([GHSA-w7gw-66vg-99gq](https://github.com/nuxt/nuxt/security/advisories/GHSA-w7gw-66vg-99gq)).
- **Headers the application never declared.** A deployment-adapter header let a client choose the path served ([CVE-2026-33768](https://github.com/advisories/GHSA-mr6q-rp88-fx84), Astro on Vercel); request metadata was trusted for pre-rendered data ([CVE-2025-43865](https://github.com/advisories/GHSA-cpj6-fhp6-mr6j), React Router).
- **The build or platform decides.** Turbopack with a single locale skipped middleware ([CVE-2026-64642](https://github.com/advisories/GHSA-6gpp-xcg3-4w24), Next.js); guard loaders ran in a different order in production ([GHSA-9824-6p99-rwwm](https://github.com/QwikDev/qwik/security/advisories/GHSA-9824-6p99-rwwm), Qwik); path checks disagreed with the filesystem on Windows ([CVE-2026-75604](https://github.com/advisories/GHSA-p293-qw3h-jr36), Next.js) and on case-sensitive filesystems ([CVE-2026-126364](https://github.com/advisories/GHSA-r3h5-4585-7x3w), Astro).
- **The proxy and the framework disagree about a response.** Mismatched framing let one client's response reach another behind a pipelining proxy ([CVE-2026-119348](https://github.com/advisories/GHSA-pc58-hwjq-p385), Next.js).

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/), [A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/)
- **OWASP API Security Top 10:2023:** [API5:2023 Broken Function Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa5-broken-function-level-authorization/), [API8:2023 Security Misconfiguration](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/)
- **ASVS 5.0.0:** [1.5.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [4.1.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x13-V4-API-and-Web-Service.md), [4.2.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x13-V4-API-and-Web-Service.md), [8.3.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x17-V8-Authorization.md)
- **OWASP WSTG:** [WSTG-ATHZ-02 Testing for Bypassing Authorization Schema](https://github.com/OWASP/wstg/blob/master/document/09-Authorization/02-Bypassing_Authorization_Schema.md), [WSTG-CONF-11 Test for Path Confusion](https://github.com/OWASP/wstg/blob/master/document/06-Configuration_and_Deployment_Management/11-Path_Confusion.md)
- **CWE:**
  - [CWE-22: Improper Limitation of a Pathname to a Restricted Directory](https://cwe.mitre.org/data/definitions/22.html)
  - [CWE-178: Improper Handling of Case Sensitivity](https://cwe.mitre.org/data/definitions/178.html)
  - [CWE-349: Acceptance of Extraneous Untrusted Data With Trusted Data](https://cwe.mitre.org/data/definitions/349.html)
  - [CWE-436: Interpretation Conflict](https://cwe.mitre.org/data/definitions/436.html)
  - [CWE-444: Inconsistent Interpretation of HTTP Requests](https://cwe.mitre.org/data/definitions/444.html)
  - [CWE-807: Reliance on Untrusted Inputs in a Security Decision](https://cwe.mitre.org/data/definitions/807.html)
  - [CWE-863: Incorrect Authorization](https://cwe.mitre.org/data/definitions/863.html)
- **Evidence base:** 25 advisories assigned to this area in the [ledger](../data/evidence.toml), from 5 metaframework families (Astro, Next.js, Nuxt, Qwik, React Router) and 1 composed or upstream component (Nitro); 17 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [zhero: Next.js and the corrupt middleware](https://zhero-web-sec.github.io/research-and-things/nextjs-and-the-corrupt-middleware)
- [zhero: React Router and the Remix’ed path](https://zhero-web-sec.github.io/research-and-things/react-router-and-the-remixed-path)
- [Research references](../references.md#layer-disagreement-mfs-variant)
