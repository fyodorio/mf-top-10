# MFS-SHARED: State Shared Across Requests

> Anything that outlives a request can carry one user's data to another.

## Where it hides

A metaframework server is a long-lived process serving many users, fronted by caches it partly controls. Values can outlive the request that produced them in several places: module-scope variables, renderer contexts, batching and deduplication primitives, the framework's own data, fetch, payload, and `use cache` caches, incremental-regeneration stores, process-wide prototypes, and the browser and CDN caches the framework's response headers instruct.

Each of those is keyed, explicitly or implicitly. When the key omits something that changed the response — a cookie, an authorization header, a tenant or root parameter, a request body, a draft-mode flag, a rendering variant — or when two different inputs produce the same key, one user's response is served to another. When the framework itself writes a permissive cache directive, an application whose own headers are correct is still shared.

Often the trigger is a request variant that layers interpret differently ([`MFS-VARIANT`](layer-disagreement.md)); this area covers the persistence that turns that disagreement into cross-user disclosure, poisoning, or denial of service.

## Failure modes

- Holding per-request data in module scope, a shared renderer context, or a batching primitive, so concurrent requests from different users observe one another's values.
- CDN or framework cache keys that omit query strings, request headers, cookies, authorization state, locale, root or tenant parameters, RSC/data flags, request bodies, or rendering mode.
- Cache keys derived through a lossy encoding or weak hash, so distinct inputs collide.
- A response that changes by request header while `Vary`, `Cache-Control`, and CDN behavior do not partition it — including conditional-request and content-negotiation headers the application never reads.
- A framework, adapter, or cached route rule that writes or rewrites cache directives, replays `Set-Cookie`, or shares entries across methods.
- In-flight cache fills or revalidation shared between requests with different privileges, such as preview and published content.
- Cacheability decided by the deployment adapter, so the same code behaves differently per platform.
- Prototype pollution that changes built-ins for every later request on the process.
- Business-rule races: concurrent state changes that oversell stock, redeem a code twice, or bypass quotas.

## Prevention and verification priorities

1. Scope per-request state to the request. Treat any module-scope value, shared renderer, or batching primitive as a cross-user disclosure risk until proven otherwise.
2. Align cache keys with every request attribute that changes a response — cookies, authorization state, tenant and root parameters, request bodies, rendering variant — at the CDN, the proxy, and the framework's own caches. Disable shared caching where safe partitioning cannot be proved.
3. Read the cache directives on the deployed response, not the ones the application set; verify `Vary`, `Cache-Control`, redirect caching, and cache-buster behavior on the production CDN.
4. Default authenticated and server-function responses to `private, no-store`, and opt specific responses into sharing deliberately.
5. Test with concurrent requests from different identities against batched, streamed, and cached paths, and inspect both the origin response and the response served from cache.
6. After patching a cache defect, purge CDN, edge, and framework cache entries: poisoned or cross-user entries survive the upgrade.
7. Make state transitions atomic or idempotent with transactions, unique constraints, and idempotency keys.

## Verification checklist

Review items for this area are not yet written; see the [roadmap](../roadmap.md).

## Representative evidence

Each pattern below lists a few advisories; the [references](../references.md#shared-request-state-mfs-shared) hold the full list.

- **The request context is lost.** SvelteKit's `query.batch()` merged concurrent requests from different users ([GHSA-hgv7-v322-mmgr](https://github.com/advisories/GHSA-hgv7-v322-mmgr)); Next.js shared in-flight `use cache` fills between Draft Mode and public requests ([CVE-2026-94544](https://github.com/advisories/GHSA-3w37-wq28-93x7)); `hono/jsx`, which Astro can compose, did not isolate rendering context ([CVE-2026-59896](https://github.com/advisories/GHSA-hvrm-45r6-mjfj)); a Qwik City parser variant overwrote built-ins for the whole process ([GHSA-cvf2-p22x-xw37](https://github.com/QwikDev/qwik/security/advisories/GHSA-cvf2-p22x-xw37)).
- **Cache keys miss a dimension.** Nuxt cached `_payload.json` with no user dimension ([CVE-2026-71316](https://github.com/advisories/GHSA-wm8w-6qjm-cv43)); a Next.js server-side `fetch` cache ignored request bodies ([CVE-2026-64648](https://github.com/advisories/GHSA-68g3-v927-f742)); Next.js Cache Components omitted root parameters, which can identify tenants ([CVE-2026-103004](https://github.com/advisories/GHSA-h694-7cp9-m8p3), [CVE-2026-119790](https://github.com/advisories/GHSA-mfr8-8qww-v76h)).
- **Cache keys collide.** Invalid UTF-8 ([CVE-2026-64647](https://github.com/advisories/GHSA-4633-3j49-mh5q), Next.js), a 32-bit hash ([GHSA-83pw-83rq-5gh2](https://github.com/analogjs/analog/security/advisories/GHSA-83pw-83rq-5gh2), Analog), unescaped serialization of props ([CVE-2026-128076](https://github.com/advisories/GHSA-hf59-9xwc-2g4p), Nuxt), and binary arguments ([CVE-2026-119349](https://github.com/advisories/GHSA-rhh4-g77r-r9qj), Next.js).
- **A variant is cached under the canonical key.** Next.js rendering-mode, RSC, and redirect responses ([CVE-2024-46982](https://github.com/advisories/GHSA-gp8f-8m3g-qvj9), [CVE-2026-44576](https://github.com/advisories/GHSA-wfc6-r584-vfw7), [CVE-2026-44572](https://github.com/advisories/GHSA-3g8h-86w9-wvmq)); Nuxt payloads ([CVE-2025-27415](https://github.com/advisories/GHSA-jvhm-gjrh-3h93)); React Router SPA mode ([CVE-2025-43864](https://github.com/advisories/GHSA-f46r-rw29-r322)); an Astro response to a malformed `if-match` header ([CVE-2026-41322](https://github.com/advisories/GHSA-c57f-mm3j-27q9)).
- **The framework writes the cache directive.** Quasar's default server marked every production response `public` for decades ([GHSA-j5fg-jh38-f8q6](https://github.com/quasarframework/quasar/security/advisories/GHSA-j5fg-jh38-f8q6)); Nitro's route cache, behind Nuxt's `cache`, `swr`, and `isr` rules, overrode `private` and replayed `Set-Cookie` ([GHSA-39r7-wfcx-99xg](https://github.com/nitrojs/nitro/security/advisories/GHSA-39r7-wfcx-99xg)); a deployment adapter decided cacheability ([CVE-2026-27118](https://github.com/advisories/GHSA-9pq4-5hcf-288c), SvelteKit on Vercel); server-function responses carried no directive at all ([GHSA-72w2-pxqp-6q93](https://github.com/solidjs/solid-start/security/advisories/GHSA-72w2-pxqp-6q93), SolidStart); a composed cache middleware ignored `Vary` ([CVE-2026-44457](https://github.com/advisories/GHSA-p77w-8qqv-26rm), Hono).
- **Races.** A Next.js race condition led to cache poisoning ([CVE-2025-32421](https://github.com/advisories/GHSA-qpjv-v59x-3qc4)).

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/), [A06 Insecure Design](https://top10.owasp.org/2025/A06_2025-Insecure_Design/)
- **OWASP API Security Top 10:2023:** [API8:2023 Security Misconfiguration](https://owasp.org/API-Security/editions/2023/en/0xa8-security-misconfiguration/)
- **ASVS 5.0.0:** [14.2.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x23-V14-Data-Protection.md), [14.2.5](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x23-V14-Data-Protection.md), [14.3.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x23-V14-Data-Protection.md), [15.3.6](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.4.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.4.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md)
- **OWASP WSTG:** [WSTG-CONF-14 Test for Web Cache Poisoning](https://github.com/OWASP/wstg/blob/master/document/06-Configuration_and_Deployment_Management/14-Web_Cache_Poisoning.md)
- **CWE:**
  - [CWE-362: Concurrent Execution using Shared Resource with Improper Synchronization](https://cwe.mitre.org/data/definitions/362.html)
  - [CWE-488: Exposure of Data Element to Wrong Session](https://cwe.mitre.org/data/definitions/488.html)
  - [CWE-524: Use of Cache Containing Sensitive Information](https://cwe.mitre.org/data/definitions/524.html)
  - [CWE-525: Use of Web Browser Cache Containing Sensitive Information](https://cwe.mitre.org/data/definitions/525.html)
  - [CWE-1321: Improperly Controlled Modification of Object Prototype Attributes](https://cwe.mitre.org/data/definitions/1321.html)
- **Evidence base:** 28 advisories assigned to this area in the [ledger](../data/evidence.toml), from 9 metaframework families (Analog, Astro, Next.js, Nuxt, Quasar, Qwik, React Router, SolidStart, SvelteKit) and 2 composed or upstream components (Hono, Nitro); 7 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [zhero: Next.js, cache, and chains](https://zhero-web-sec.github.io/research-and-things/nextjs-cache-and-chains-the-stale-elixir)
- [zhero: Nuxt payload cache poisoning](https://zhero-web-sec.github.io/research-and-things/nuxt-show-me-your-payload)
- [Research references](../references.md#shared-request-state-mfs-shared)
