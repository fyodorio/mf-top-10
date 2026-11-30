# MFS-DEST: Destinations the Server Builds from a Request

> Where the server connects, and where it sends the browser, is never taken from the request.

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

## Representative evidence

Each pattern below lists a few advisories; the [references](../references.md#server-built-destinations-mfs-dest) hold the full list.

- **The origin is rebuilt from `Host` and forwarding headers.** Next.js Server Actions, twice in the same class ([CVE-2024-34351](https://github.com/advisories/GHSA-fr5h-rqp8-mj6g), [CVE-2026-64649](https://github.com/advisories/GHSA-89xv-2m56-2m9x)); Astro error-page and image fetches ([CVE-2026-25545](https://github.com/advisories/GHSA-qq67-mvv5-fw3g), [CVE-2026-54299](https://github.com/advisories/GHSA-2pvr-wf23-7pc7), [GHSA-m8p5-r7qv-cx4c](https://github.com/withastro/astro/security/advisories/GHSA-m8p5-r7qv-cx4c)) and URL construction ([CVE-2025-64525](https://github.com/advisories/GHSA-hr2q-hp5q-x767)); absolute URLs in rendered pages ([CVE-2025-31137](https://github.com/advisories/GHSA-4q56-crqp-v477), React Router; [GHSA-666v-h3xv-69cv](https://github.com/QwikDev/qwik/security/advisories/GHSA-666v-h3xv-69cv), Qwik).
- **Framework features that fetch.** Nuxt Icon ([CVE-2024-42352](https://github.com/advisories/GHSA-cxgv-px37-4mp2)); Next.js image optimization through an allow-listed host ([CVE-2026-94483](https://github.com/advisories/GHSA-cjq9-62q9-8jv4)); an image CDN allowlist checked with an unanchored regular expression ([CVE-2026-102983](https://github.com/advisories/GHSA-4233-jc72-56c5), Astro on Netlify); SvelteKit prerendering and self-fetch redirects ([CVE-2025-67647](https://github.com/advisories/GHSA-j62c-4x62-9r35), [GHSA-prjg-x2qj-wj3g](https://github.com/sveltejs/kit/security/advisories/GHSA-prjg-x2qj-wj3g)); a RedwoodSDK realtime transport that let clients choose request destinations ([GHSA-8mxp-f253-7mw4](https://github.com/redwoodjs/sdk/security/advisories/GHSA-8mxp-f253-7mw4)).
- **Destinations built from paths and rules.** Prefix stripping without a path boundary turned a request path into an absolute URL, in middleware generated by Analog's build plugin ([GHSA-q7p4-cm8g-969j](https://github.com/analogjs/analog/security/advisories/GHSA-q7p4-cm8g-969j)); rewrite and redirect destinations taken from request input ([CVE-2026-64645](https://github.com/advisories/GHSA-p9j2-gv94-2wf4), Next.js).
- **Open redirects through normalization.** Backslashes and tabs ([GHSA-86w3-6rh7-mmxq](https://github.com/QwikDev/qwik/security/advisories/GHSA-86w3-6rh7-mmxq), Qwik); wildcard redirect rules ([GHSA-p4h3-4h99-9665](https://github.com/nuxt/nuxt/security/advisories/GHSA-p4h3-4h99-9665), Nuxt; [GHSA-pqxc-r4h5-jc95](https://github.com/nitrojs/nitro/security/advisories/GHSA-pqxc-r4h5-jc95), Nitro); paths beginning `//` ([CVE-2026-114060](https://github.com/advisories/GHSA-pfhg-q3qv-9q6r), SvelteKit); navigation and loader redirects ([CVE-2026-53669](https://github.com/advisories/GHSA-wrjc-x8rr-h8h6), [GHSA-7m2v-44vx-v55w](https://github.com/remix-run/react-router/security/advisories/GHSA-7m2v-44vx-v55w), React Router); a redirect helper ([CVE-2026-49456](https://github.com/advisories/GHSA-43fc-v873-qw85), Waku).

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/)
- **OWASP API Security Top 10:2023:** [API7:2023 Server Side Request Forgery](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/)
- **ASVS 5.0.0:** [1.3.6](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [3.7.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x12-V3-Web-Frontend-Security.md), [4.1.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x13-V4-API-and-Web-Service.md), [13.2.4](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [13.2.5](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [15.3.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md)
- **OWASP WSTG:** [WSTG-INJT-16 Testing for Host Header Injection](https://github.com/OWASP/wstg/blob/master/document/11-Injection/16-Host_Header_Injection.md), [WSTG-INJT-18 Testing for Server-Side Request Forgery](https://github.com/OWASP/wstg/blob/master/document/11-Injection/18-Server-Side_Request_Forgery.md), [WSTG-CLNT-04 Testing for Client-side URL Redirect](https://github.com/OWASP/wstg/blob/master/document/15-Client-side/04-Client-side_URL_Redirect.md)
- **CWE:**
  - [CWE-20: Improper Input Validation](https://cwe.mitre.org/data/definitions/20.html)
  - [CWE-441: Unintended Proxy or Intermediary](https://cwe.mitre.org/data/definitions/441.html)
  - [CWE-601: URL Redirection to Untrusted Site](https://cwe.mitre.org/data/definitions/601.html)
  - [CWE-918: Server-Side Request Forgery](https://cwe.mitre.org/data/definitions/918.html)
- **Evidence base:** 25 advisories assigned to this area in the [ledger](../data/evidence.toml), from 9 metaframework families (Analog, Astro, Next.js, Nuxt, Qwik, React Router, RedwoodSDK, SvelteKit, Waku) and 1 composed or upstream component (Nitro); 3 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- [Research references](../references.md#server-built-destinations-mfs-dest)
