# MFS-EXPOSE: Data the Server Sends to the Client

> Everything the server renders is published.

## Review profile

- **Detectability:** Average
- **Technical impact:** Severe

## Where it hides

In a metaframework, server code and client code share a project, a language, often a file, and a type system, and the framework moves values between them for you: page props, loader data, hydration payloads, RSC/Flight payloads, server-island props, serialized error objects, inlined environment variables, and the client bundle itself. Each of those transfers publishes its contents to every visitor who can request the page, whatever the UI chooses to display.

The boundary is not only about secrets. Whole database records where a view model would do, internal identifiers, authorization state, business rules, server source, upstream error bodies, and response headers the framework uses internally all cross it by default if nothing selects what goes out.

Values that leak because a shared cache, renderer, or batching primitive mixed two users' requests belong to [`MFS-SHARED`](shared-request-state.md); development servers that publish source or environment belong to [`MFS-TOOLCHAIN`](toolchain-and-lifecycle.md).

## Failure modes

- Passing database records or session objects to client components instead of a minimal view model.
- Implicit serialization of properties that were never meant for a client component or hydration payload.
- Misclassifying environment variables, or importing server-only modules into client bundles — including through files the framework treats as shared, such as parameter matchers.
- Errors thrown during server rendering serialized into the page payload with their message, data, and upstream details, regardless of the custom error page.
- Source maps, server-function source, build metadata, or verbose errors published from a production build.
- A framework-internal response header that carries a copy of a protected value, such as an `HttpOnly` cookie, to the browser.
- Trusting client-held state or a hydrated authorization flag when making server-side decisions.

## Prevention and verification priorities

1. Define explicit response DTOs for every value passed to the client; select allowed fields rather than serializing model objects.
2. Keep secrets in server-only modules, and use the framework's build-time guard plus a test that greps the built client output for known secret names and values.
3. Classify every environment variable by exposure; use framework-supported public prefixes only for values safe to publish.
4. Make the server-rendering error path produce a generic payload. Test it by forcing an upstream failure and reading the serialized page data, not the rendered error page.
5. Inspect initial HTML, JSON/RSC/island payloads, client bundles, response headers, errors, and source maps as an unauthenticated and as a low-privilege user.
6. Re-authorize on the server; never accept a client-hydrated role, price, owner, or feature state as authoritative.

## Verification checklist

Review items for this area are not yet written; see the [roadmap](../roadmap.md).

## Relevant CWEs

- [CWE-200: Exposure of Sensitive Information to an Unauthorized Actor](https://cwe.mitre.org/data/definitions/200.html)
- [CWE-201: Exposure of Sensitive Information Through Sent Data](https://cwe.mitre.org/data/definitions/201.html)
- [CWE-209: Generation of Error Message Containing Sensitive Information](https://cwe.mitre.org/data/definitions/209.html)
- [CWE-213: Exposure of Sensitive Information Due to Incompatible Policies](https://cwe.mitre.org/data/definitions/213.html)
- [CWE-497: Exposure of Sensitive System Information to an Unauthorized Control Sphere](https://cwe.mitre.org/data/definitions/497.html)
- [CWE-522: Insufficiently Protected Credentials](https://cwe.mitre.org/data/definitions/522.html)

## Representative evidence

- [CVE-2025-55183](https://github.com/advisories/GHSA-w37m-7fhw-fmv9): affected React Server Components/Next.js server functions could disclose compiled server-function source and business logic.
- [CVE-2024-56159](https://github.com/advisories/GHSA-49w6-73cw-chjr): enabling sourcemaps in affected Astro releases published server source code, making a build-configuration option a disclosure boundary.
- [CVE-2026-128118](https://github.com/advisories/GHSA-m9j8-jcmv-hp69): SvelteKit 3's build-time guard against importing server-only modules into client code could fail for imports made through `src/params.js`, statically replacing server secrets into the client bundle. The application followed the framework's boundary convention; the framework's enforcement of it was the defect, and the result was a published artifact rather than a response.
- [CVE-2026-128075](https://github.com/advisories/GHSA-96x6-fvhx-49hg): Nuxt treated an unhandled error thrown during server rendering as one the application had raised for the client, and serialized its message and data into the page payload. A failed `$fetch` disclosed its internal URL, any credentials in the query string, and the upstream error body, whatever the application's custom error page rendered. The error path is a serialization path.
- [CVE-2026-119346](https://github.com/advisories/GHSA-f3mh-rxg3-f5g2): Next.js Edge runtime routes echoed cookies set through `NextResponse` in an internal `x-middleware-set-cookie` response header, readable by script, so an `HttpOnly` session cookie lost that protection. A framework-internal header that leaves the server.
- [CVE-2026-64643](https://github.com/advisories/GHSA-955p-x3mx-jcvp): affected Next.js App Router builds disclosed Server Action and `use cache` endpoint identifiers to unauthenticated clients. Primary evidence for [`MFS-ENTRY`](request-surface.md); cited here because the disclosure travelled in the client payload.

The primary evidence for this area is thinner than for the others: five records across four families. Most failures here are application code serializing too much, which produces findings in assessments rather than framework advisories. Practitioner data is the gap the [roadmap](../roadmap.md) evidence model is meant to fill.

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/), [A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/)
- **OWASP API Security Top 10:2023:** [API3:2023 Broken Object Property Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/)
- **OWASP Client-Side Security Risks (candidate list):** [C7 Sensitive Data Stored Client-Side](https://owasp.org/www-project-top-10-client-side-security-risks/), [C10 Including Proprietary Information on the Client-Side](https://owasp.org/www-project-top-10-client-side-security-risks/)
- **ASVS 5.0.0:** [3.3.4](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x12-V3-Web-Frontend-Security.md), [13.3.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [13.4.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [14.2.6](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x23-V14-Data-Protection.md), [15.3.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [16.5.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md)
- **OWASP WSTG:** [WSTG-ERRH-01 Testing for Improper Error Handling](https://github.com/OWASP/wstg/blob/master/document/12-Error_Handling/01-Improper_Error_Handling.md)
- **CWE:** [CWE-200](https://cwe.mitre.org/data/definitions/200.html), [CWE-201](https://cwe.mitre.org/data/definitions/201.html), [CWE-209](https://cwe.mitre.org/data/definitions/209.html), [CWE-497](https://cwe.mitre.org/data/definitions/497.html), [CWE-522](https://cwe.mitre.org/data/definitions/522.html)
- **Evidence base:** 5 advisories assigned to this area in the [ledger](../data/evidence.toml), from 4 metaframework families (Astro, Next.js, Nuxt, SvelteKit) and 1 composed or upstream components (React); 4 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [Research references](../references.md#server-to-client-data-mfs-expose)
