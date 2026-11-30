# MFS-SINK: What the Framework Writes and Runs in the Browser

> A framework API that writes markup is an output sink, and its escaping is part of your attack surface.

## Review profile

- **Detectability:** Average
- **Technical impact:** Severe

## Where it hides

Component frameworks escape interpolated text by default, and application teams learn to rely on it. But a metaframework writes a great deal of markup on the application's behalf, outside ordinary component interpolation: the document shell, `<head>` and metadata tags, serialized state inside `<script>` elements, slot and island wrappers, dynamic element names, prerendered meta tags, redirects, links, and the client router that runs after hydration. Each of those is an output context with its own escaping rules, implemented by the framework.

When the application passes request- or user-controlled data into one of those APIs — a title, a meta description, a slot name, a redirect target, a link `href`, a language code — it relies on the framework's escaping for that context. The advisory record shows that escaping failing in at least nine framework families, often in the documented, first-class API for the task. A sanitizing API's guarantee also does not always survive a second transport, such as an island render.

Generic injection that the application writes itself — SQL, commands, raw `innerHTML` — is covered by the [OWASP Top 10 Injection category and ASVS V1](../covered-elsewhere.md). This area covers the sinks the framework owns.

## Failure modes

- Passing untrusted data to head, meta, title, or language APIs that assemble markup by string interpolation.
- Assembling hydration bootstraps, serialized state, or component-transport payloads in a way that lets stored data close a `<script>` or comment context.
- Guarding an inline `<script>` or HTML context with a literal string check for a closing tag, which case variation, whitespace, or a self-closing form defeats.
- Letting untrusted input choose an element name, slot name, or component, explicitly or through attribute fallthrough of props the component never declared.
- Enabling a runtime template compiler or other code-generating option in a server-rendering path.
- Passing untrusted values to links, redirects, or navigation helpers that do not restrict the URL scheme, so `javascript:` URLs execute.
- A framework that opts out of the UI library's own sanitizer on the application's behalf, for example by marking rendered Markdown as trusted HTML.
- Trusting the client router and third-party client code without considering DOM clobbering of the globals they read.
- Passing untrusted data to `dangerouslySetInnerHTML`, `v-html`, `{@html}`, `innerHTML`, or an unsafe Markdown/MDX renderer, or assuming server-side rendering makes client-side XSS impossible.

## Prevention and verification priorities

1. Inventory every place the application passes request-, user-, or content-author-controlled data to a framework API that writes markup or URLs: head and meta APIs, slots, dynamic tags, redirects, links, prerender configuration, and Markdown pipelines.
2. Validate those values to a narrow format before they reach the framework (language codes, known titles, relative paths), rather than relying on the framework's escaping for that context.
3. Allow raw HTML only through a reviewed sanitizer with a narrow policy; never mark rendered content as trusted on the sanitizer's behalf.
4. Disable runtime template compilation in server-rendering paths.
5. Deploy a restrictive, nonce- or hash-based Content Security Policy, and test it against the framework's own inline scripts; it limits blast radius but does not fix injection.
6. Test server-rendered output, prerendered output, island responses, and client navigation with payloads that target each context: attribute names and values, `<script>` and comment bodies, `<style>`, URL schemes with control-character prefixes, and DOM-clobbering markup.
7. Track the framework's advisories for its rendering APIs; a fix in the core package does not always reach the UI-library integrations that write the same markup.

## Verification checklist

Review items for this area are not yet written; see the [roadmap](../roadmap.md).

## Relevant CWEs

- [CWE-79: Improper Neutralization of Input During Web Page Generation](https://cwe.mitre.org/data/definitions/79.html)
- [CWE-116: Improper Encoding or Escaping of Output](https://cwe.mitre.org/data/definitions/116.html)
- [CWE-94: Improper Control of Generation of Code](https://cwe.mitre.org/data/definitions/94.html)
- [CWE-1336: Improper Neutralization of Special Elements Used in a Template Engine](https://cwe.mitre.org/data/definitions/1336.html)
- [CWE-601: URL Redirection to Untrusted Site](https://cwe.mitre.org/data/definitions/601.html)

## Representative evidence

**Head, metadata, and document shell**

- [CVE-2026-106102](https://github.com/advisories/GHSA-pq96-jpmf-w254): Quasar's SSR `getHead()` serialized meta, link, script, and title data into a raw HTML string with plain template interpolation. The sink is `useMeta()`, the documented way an application sets page metadata, so ordinary use of a first-class API produced the injection. Two further document-shell sinks followed in November: [GHSA-rxmf-c4rq-fwr6](https://github.com/quasarframework/quasar/security/advisories/GHSA-rxmf-c4rq-fwr6) (`<html lang>`) and [GHSA-m43j-pwxc-mfqv](https://github.com/quasarframework/quasar/security/advisories/GHSA-m43j-pwxc-mfqv) (`<style>`).
- [CVE-2026-114133](https://github.com/advisories/GHSA-xfq5-w38q-pc2x): Nuxt server islands rendered `useHeadSafe` input without sanitization — the guarantee of a sanitizing API did not survive the island transport.
- [CVE-2026-114061](https://github.com/advisories/GHSA-27mw-82g8-phjj): SvelteKit prerendering wrote an unescaped `cache-control` value into a generated `<meta http-equiv>` tag.

**Serialized state, slots, and tags**

- [CVE-2026-25148](https://github.com/advisories/GHSA-m6jq-g7gq-5w3c), [GHSA-95rh-5545-x9pq](https://github.com/QwikDev/qwik/security/advisories/GHSA-95rh-5545-x9pq), and [GHSA-p68f-fr8f-93g9](https://github.com/QwikDev/qwik/security/advisories/GHSA-p68f-fr8f-93g9): Qwik's SSR serialization of virtual nodes was unsafe; the fix escaped attribute values but not names, and Qwik 2's name guard then missed a carriage return. [GHSA-xjvj-9xf4-x9rm](https://github.com/QwikDev/qwik/security/advisories/GHSA-xjvj-9xf4-x9rm) and [GHSA-w326-c4gf-22j7](https://github.com/QwikDev/qwik/security/advisories/GHSA-w326-c4gf-22j7) are the same gap in an HTML comment and in the serialized-state `<script>`. The injection sits in the resumability transport rather than in a template.
- [CVE-2026-50146](https://github.com/advisories/GHSA-8hv8-536x-4wqp) and [CVE-2026-41067](https://github.com/advisories/GHSA-j687-52p2-xcff): an unescaped slot name, and an incomplete `</script>` guard in `define:vars`, produced XSS in Astro. The slot-name omission recurred in two UI-framework integrations the core fix did not reach: [CVE-2026-126363](https://github.com/advisories/GHSA-jmv2-qgxf-f995) and [CVE-2026-126362](https://github.com/advisories/GHSA-f4j9-crrj-867q). [CVE-2026-126361](https://github.com/advisories/GHSA-mh32-jxcr-mh9f) (dynamic tag names) and [CVE-2026-114128](https://github.com/advisories/GHSA-98hj-9722-w3j8) (dynamic children of `<script>` and `<style>`) complete the pattern.
- [CVE-2026-71318](https://github.com/advisories/GHSA-48hr-524c-v5w3): undeclared Nuxt island props reaching a polymorphic component root allowed instantiation of arbitrary elements or globally registered components.
- [CVE-2025-32388](https://github.com/advisories/GHSA-6q87-84jw-cjhp): tracked SvelteKit search-parameter names were serialized unsafely into server-rendered output.
- [CVE-2026-53666](https://github.com/advisories/GHSA-337j-9hxr-rhxg): React Router client-side constructor injection through SSR hydration, where attacker input could overwrite errors caught during SSR.
- [CVE-2026-102989](https://github.com/advisories/GHSA-qx66-fv34-fjm8): TanStack Start passed server-function payload fields into internal middleware state, and a response-shaped object left in the error path was served as an HTTP response from the application's origin — reflected XSS through the server-function transport.

**Content pipelines**

- [GHSA-h8wh-3724-5q95](https://github.com/analogjs/analog/security/advisories/GHSA-h8wh-3724-5q95): Analog rendered Markdown through a custom renderer that did not escape code blocks, then passed the result to Angular's `bypassSecurityTrustHtml()`. Angular's sanitizer would have neutralized the payload; the metaframework opted out of it on the application's behalf, in its default blog template.
- [CVE-2026-126365](https://github.com/withastro/astro/security/advisories/GHSA-ff38-p3qj-4pmf): `@astrojs/prism` returned code unescaped for any language Prism does not support, so a Markdoc code fence bypassed Markdoc's default `allowHTML: false`.

**Links, redirects, and the client runtime**

- [CVE-2026-114130](https://github.com/advisories/GHSA-jjm6-p2m9-9w4x): Nuxt `<NuxtLink>` executed a `javascript:` URL prefixed with an ASCII control character — an incomplete fix.
- [CVE-2026-53668](https://github.com/advisories/GHSA-jjmj-jmhj-qwj2), [GHSA-mjj8-rxh9-q8f5](https://github.com/remix-run/react-router/security/advisories/GHSA-mjj8-rxh9-q8f5), and [GHSA-x4p8-jm2x-69rq](https://github.com/QwikDev/qwik/security/advisories/GHSA-x4p8-jm2x-69rq): React Router and Qwik Router redirects that did not restrict the URL scheme produced XSS.
- [CVE-2024-47885](https://github.com/advisories/GHSA-m85w-3h95-hcf9): an Astro client-router DOM-clobbering gadget produced XSS when untrusted scriptless markup was present — the framework runtime is part of the application's attack surface. [CVE-2026-106101](https://github.com/advisories/GHSA-89vp-x45c-52cq) and [GHSA-6p98-c9vp-9m6w](https://github.com/quasarframework/quasar/security/advisories/GHSA-6p98-c9vp-9m6w) are the same gadget class in Quasar's `openURL()`, where the fix covered one global only.
- [CVE-2026-128116](https://github.com/advisories/GHSA-rqp5-r3wg-vg35): SvelteKit server-side route resolution could import a protocol-relative module URL during client navigation, running another origin's code in the application.
- [CVE-2026-44581](https://github.com/advisories/GHSA-ffhc-5mcf-pf4q): malformed request-derived CSP nonce data could result in stored XSS in Next.js App Router deployments behind shared caches — the browser control meant to limit injection became its vehicle.
- [CVE-2025-64764](https://zhero-web-sec.github.io/research-and-things/unlocking-reflected-xss-in-the-astro-framework): published Astro reflected-XSS research.

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A05 Injection](https://top10.owasp.org/2025/A05_2025-Injection/)
- **OWASP Client-Side Security Risks (candidate list):** [C2 DOM-based XSS](https://owasp.org/www-project-top-10-client-side-security-risks/), [C9 Not Using Standard Browser Security Controls](https://owasp.org/www-project-top-10-client-side-security-risks/)
- **ASVS 5.0.0:** [1.2.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [1.2.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [1.2.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [1.3.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [1.3.5](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [1.3.7](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [3.2.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x12-V3-Web-Frontend-Security.md), [3.2.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x12-V3-Web-Frontend-Security.md), [3.4.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x12-V3-Web-Frontend-Security.md), [3.7.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x12-V3-Web-Frontend-Security.md)
- **OWASP WSTG:** [WSTG-INJT-01 Testing for Reflected Cross Site Scripting](https://github.com/OWASP/wstg/blob/master/document/11-Injection/01-Reflected_Cross_Site_Scripting.md), [WSTG-INJT-02 Testing for Stored Cross Site Scripting](https://github.com/OWASP/wstg/blob/master/document/11-Injection/02-Stored_Cross_Site_Scripting.md), [WSTG-CLNT-01 Testing for DOM-Based Cross Site Scripting](https://github.com/OWASP/wstg/blob/master/document/15-Client-side/01-DOM-based_Cross_Site_Scripting.md), [WSTG-CLNT-04 Testing for Client-side URL Redirect](https://github.com/OWASP/wstg/blob/master/document/15-Client-side/04-Client-side_URL_Redirect.md), [WSTG-CLNT-15 Testing for DOM Clobbering](https://github.com/OWASP/wstg/blob/master/document/15-Client-side/15-DOM_Clobbering.md)
- **CWE:** [CWE-79](https://cwe.mitre.org/data/definitions/79.html), [CWE-94](https://cwe.mitre.org/data/definitions/94.html), [CWE-116](https://cwe.mitre.org/data/definitions/116.html), [CWE-601](https://cwe.mitre.org/data/definitions/601.html), [CWE-1336](https://cwe.mitre.org/data/definitions/1336.html)
- **Evidence base:** 34 advisories assigned to this area in the [ledger](../data/evidence.toml), from 9 metaframework families (Analog, Astro, Next.js, Nuxt, Quasar, Qwik, React Router, SvelteKit, TanStack Start); 3 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [Research references](../references.md#framework-output-sinks-mfs-sink)
