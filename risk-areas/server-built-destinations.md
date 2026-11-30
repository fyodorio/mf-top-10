# MFS-DEST: Destinations the Server Builds from a Request

> Where the server connects, and where it sends the browser, is never taken from the request.

## Review profile

- **Detectability:** Average
- **Technical impact:** Severe

## Where it hides

Metaframeworks make the server an HTTP client in many places the application did not write as fetch calls: image optimizers and icon fetchers, rewrites and proxy route rules, self-fetches during rendering and prerendering, error-page fetches, server actions that follow redirects, realtime transports, and adapters that reconstruct the request's absolute URL from `Host` and `X-Forwarded-*` headers. The same reconstruction feeds the redirects and absolute links the framework emits to the browser.

Wherever any part of that destination — scheme, host, port, path prefix — comes from the request, the attacker chooses where the server connects or where the browser is sent. Outbound, that is server-side request forgery against internal services and cloud metadata; toward the browser, it is open redirect and poisoned absolute URLs. Both have one root cause: the origin of a request, or of a destination, taken from input rather than configured.

Whether a request *should be accepted* from another origin — CSRF on server functions — is the inbound half of origin trust and belongs to [`MFS-ENTRY`](request-surface.md).

## Failure modes

- Fetching a user-provided URL for imports, images, icons, webhooks, previews, redirects, or AI retrieval.
- Trusting `Host`, `X-Forwarded-Host`, `X-Forwarded-Proto`, or port headers from arbitrary clients rather than a known proxy, so the framework's idea of its own origin is attacker-supplied.
- Building callback, redirect, fetch, or asset URLs from `request.url` without validating origin.
- Following redirect chains after validating only the initial URL, including in framework self-fetch fallbacks.
- Building a rewrite, redirect, or proxy destination from request input and relying on a hostname suffix, substring, or unanchored regular expression as though it were an origin allowlist.
- Matching or stripping a route prefix without requiring a path boundary, so a crafted path becomes an absolute URL and the handler's own fetch becomes the proxy.
- Redirect helpers and wildcard redirect rules that let `//`, backslash, or control-character prefixes produce a cross-origin `Location`.
- Omitting error, preview, prerender, and metadata rendering paths from the egress threat model because they are not product features.
- Exposing self-hosted framework servers directly, without ingress host validation and egress restrictions.

## Prevention and verification priorities

1. Configure the application's public origin explicitly; never derive it from request headers. Configure trusted proxies explicitly and validate allowed hosts at the ingress.
2. Use strict allowlists of destination origins, schemes, ports, and media types for every framework feature that fetches; resolve and re-check each redirect, or do not follow redirects.
3. Isolate outbound fetching in a restricted network path, block metadata and private-address access, and minimize its credentials.
4. Restrict redirect targets to relative paths or an origin allowlist, and validate after normalization.
5. Do not return raw internal fetch responses or timing details to the caller.
6. Test URL handling with encoded, scheme-relative, backslash, IPv6, credential, redirect-chain, DNS-rebinding, and forwarded-header cases, including on error and prerender paths.

## Verification checklist

Review items for this area are not yet written; see the [roadmap](../roadmap.md).

## Relevant CWEs

- [CWE-918: Server-Side Request Forgery](https://cwe.mitre.org/data/definitions/918.html)
- [CWE-441: Unintended Proxy or Intermediary](https://cwe.mitre.org/data/definitions/441.html)
- [CWE-601: URL Redirection to Untrusted Site](https://cwe.mitre.org/data/definitions/601.html)
- [CWE-20: Improper Input Validation](https://cwe.mitre.org/data/definitions/20.html)

## Representative evidence

**Origin reconstructed from `Host` and forwarding headers**

- [CVE-2024-34351](https://github.com/advisories/GHSA-fr5h-rqp8-mj6g) and [CVE-2026-64649](https://github.com/advisories/GHSA-89xv-2m56-2m9x): Next.js Server Actions performed SSRF through a modified `Host` header under self-hosted conditions, and the same class recurred two years later on custom servers. A design that delegates origin and egress trust to framework defaults keeps producing findings as the runtime changes; the application needs its own stated policy for which hosts the server may be told to contact.
- [CVE-2026-25545](https://github.com/advisories/GHSA-qq67-mvv5-fw3g) and [CVE-2026-54299](https://github.com/advisories/GHSA-2pvr-wf23-7pc7): Astro built an error-page fetch from an injected `Host` header, yielding full-read SSRF; [GHSA-m8p5-r7qv-cx4c](https://github.com/withastro/astro/security/advisories/GHSA-m8p5-r7qv-cx4c) is the third such case, in `@astrojs/node`'s default `/_image` endpoint, which used a request builder that skipped `security.allowedDomains`. The error path is easy to omit from an egress threat model precisely because it is not a feature.
- [CVE-2025-64525](https://github.com/advisories/GHSA-hr2q-hp5q-x767): Astro URL construction from untrusted forwarding headers enabled SSRF and middleware bypasses.
- [CVE-2025-31137](https://github.com/advisories/GHSA-4q56-crqp-v477) and [GHSA-666v-h3xv-69cv](https://github.com/QwikDev/qwik/security/advisories/GHSA-666v-h3xv-69cv): React Router and Qwik Router took their URL or SSR origin from `Host` and `X-Forwarded-Host`, so absolute URLs in rendered pages could point at an attacker's domain — and a cache that does not key on the header can store the result.

**Framework features that fetch**

- [CVE-2024-42352](https://github.com/advisories/GHSA-cxgv-px37-4mp2): Nuxt Icon path parsing enabled SSRF.
- [CVE-2026-94483](https://github.com/advisories/GHSA-cjq9-62q9-8jv4) and [CVE-2026-102983](https://github.com/advisories/GHSA-4233-jc72-56c5): Next.js Image Optimization SSRF through an allow-listed host, and an `@astrojs/netlify` Image CDN allowlist satisfied by an allowed origin appearing anywhere in the URL.
- [CVE-2025-67647](https://github.com/advisories/GHSA-j62c-4x62-9r35) and [GHSA-prjg-x2qj-wj3g](https://github.com/sveltejs/kit/security/advisories/GHSA-prjg-x2qj-wj3g): SvelteKit prerendering SSRF, and SSRF through redirects followed by server-side self-fetch fallbacks — where the fix stops following redirects but `adapter-node` deployments still need an explicit origin.
- [GHSA-8mxp-f253-7mw4](https://github.com/redwoodjs/sdk/security/advisories/GHSA-8mxp-f253-7mw4): RedwoodSDK's deprecated Realtime WebSocket transport let a connected client choose the destination of server-side requests, read the responses, and have the connection's cookies forwarded.

**Destinations built from paths and rules**

- [GHSA-q7p4-cm8g-969j](https://github.com/analogjs/analog/security/advisories/GHSA-q7p4-cm8g-969j): Analog's generated Nitro API middleware checked the path with `startsWith(apiPrefix)` and stripped it with `replace(apiPrefix, '')`, neither enforcing a path boundary. A path formed by concatenating `/api` with an absolute URL passed the check and, once stripped, was that URL, which was passed to `$fetch` or `proxyRequest`. The vulnerable code was generated by the adapter plugin rather than written by the application.
- [CVE-2026-64645](https://github.com/advisories/GHSA-p9j2-gv94-2wf4): a Next.js `rewrites()` or `redirects()` rule whose external destination hostname came from request input could be pointed at an arbitrary host despite the rule's hostname suffix — SSRF for rewrites, open redirect for redirects.

**Open redirects**

- [GHSA-86w3-6rh7-mmxq](https://github.com/QwikDev/qwik/security/advisories/GHSA-86w3-6rh7-mmxq), [GHSA-4355-7hm8-p747](https://github.com/QwikDev/qwik/security/advisories/GHSA-4355-7hm8-p747), and [GHSA-456c-5fgm-92x2](https://github.com/QwikDev/qwik/security/advisories/GHSA-456c-5fgm-92x2): three overlapping Qwik City records for backslash and tab normalization in redirects, after an incomplete fix.
- [GHSA-p4h3-4h99-9665](https://github.com/nuxt/nuxt/security/advisories/GHSA-p4h3-4h99-9665) and [GHSA-pqxc-r4h5-jc95](https://github.com/nitrojs/nitro/security/advisories/GHSA-pqxc-r4h5-jc95): wildcard `redirect` route rules in Nuxt's Vite server builder and in `nitropack` 2 emitted a cross-origin `Location` for `//` and backslash prefixes.
- [CVE-2026-114060](https://github.com/advisories/GHSA-pfhg-q3qv-9q6r): SvelteKit enhanced form actions redirected off-origin on paths beginning with `//`.
- [CVE-2026-53669](https://github.com/advisories/GHSA-wrjc-x8rr-h8h6), [GHSA-7m2v-44vx-v55w](https://github.com/remix-run/react-router/security/advisories/GHSA-7m2v-44vx-v55w), and [CVE-2026-49456](https://github.com/advisories/GHSA-43fc-v873-qw85): React Router external redirects through navigation and loader or action responses, and Waku's `unstable_redirect` helper.

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/)
- **OWASP API Security Top 10:2023:** [API7:2023 Server Side Request Forgery](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/)
- **ASVS 5.0.0:** [1.3.6](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [3.7.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x12-V3-Web-Frontend-Security.md), [4.1.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x13-V4-API-and-Web-Service.md), [13.2.4](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [13.2.5](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [15.3.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md)
- **OWASP WSTG:** [WSTG-INJT-16 Testing for Host Header Injection](https://github.com/OWASP/wstg/blob/master/document/11-Injection/16-Host_Header_Injection.md), [WSTG-INJT-18 Testing for Server-Side Request Forgery](https://github.com/OWASP/wstg/blob/master/document/11-Injection/18-Server-Side_Request_Forgery.md), [WSTG-CLNT-04 Testing for Client-side URL Redirect](https://github.com/OWASP/wstg/blob/master/document/15-Client-side/04-Client-side_URL_Redirect.md)
- **CWE:** [CWE-918](https://cwe.mitre.org/data/definitions/918.html), [CWE-601](https://cwe.mitre.org/data/definitions/601.html), [CWE-441](https://cwe.mitre.org/data/definitions/441.html)
- **Evidence base:** 25 advisories assigned to this area in the [ledger](../data/evidence.toml), from 9 metaframework families (Analog, Astro, Next.js, Nuxt, Qwik, React Router, RedwoodSDK, SvelteKit, Waku) and 1 composed or upstream components (Nitro); 3 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- [Research references](../references.md#server-built-destinations-mfs-dest)
