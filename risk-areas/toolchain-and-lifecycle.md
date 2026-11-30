# MFS-TOOLCHAIN: Development, Build, and the Framework's Own Lifecycle

> The machinery that builds and serves the application during development is part of its attack surface, and so is the framework's release history.

## Review profile

- **Detectability:** Average
- **Technical impact:** Severe

## Where it hides

A metaframework is not only a runtime dependency. It is also the development server every engineer runs, with devtools, hot-reload sockets, inspector RPC, error overlays, AI-agent endpoints, and a file server over the project; the build that executes plugins, compilers, adapters, and shell commands on developer machines and CI runners; and the generator of deployment artifacts such as route configuration, redirect files, and server bundles. Each of those handles secrets — environment files, cloud keys, registry tokens, session secrets — and each can be reached by something other than the developer: another local process, a LAN peer, a web page the developer visits, repository metadata, or a crawled link.

The framework is also the most privileged component the application installs, and its lifecycle shapes the application's exposure: upstream runtimes and native libraries it inherits, code it vendors without package identity, its own CI and publishing pipeline, fixes that close the reported case but not the class, and major lines that reach end of life while still receiving advisories.

Generic dependency hygiene — SCA, SBOMs, lockfiles, malicious-package detection for leaf dependencies — is covered by the [OWASP Top 10 and CI/CD Top 10](../covered-elsewhere.md). This area covers what the metaframework adds.

## Failure modes

**Development servers and tools**

- Development servers, devtools, inspector ports, hot-reload APIs, test routes, or AI-agent endpoints reachable from untrusted origins, LAN peers, or other local processes.
- Locality or origin decisions inferred from request headers such as `Sec-Fetch-Site`, `Origin`, `Referer`, or `Host`, which a non-browser client can omit and a DNS-rebinding page can satisfy, instead of from the peer address or an authenticated token.
- A development server that binds all interfaces by default while also serving a verbose error surface, so two individually defensible defaults combine into unauthenticated secret disclosure.
- Secrets copied into generated development artifacts — server bundles, derived keys — inside a directory the development server is allowed to serve, so a deny list that blocks the secret's source file does not block the artifact that now contains it.
- Development artifacts written to disk — TLS keys, caches, environment snapshots — with permissions any local user can read.
- Preview servers or production builds that still serve files through development-time file routes.

**Build and generated artifacts**

- Build-time tooling that executes shell commands built from repository metadata, filenames, or branch names, or resolves an unpinned package by name outside the lockfile.
- Deployment configuration generated from crawled or content-derived paths without escaping for its own syntax.
- Security-relevant behavior that differs by bundler, compiler, adapter, or runtime target, so configuration validated under one build pipeline is untested under the one deployed.

**Framework lifecycle and supply chain**

- A defect in an upstream runtime or a native library inside a prebuilt binary, inherited through a default framework feature.
- A vulnerable component vendored into the framework's source, so neither an SBOM nor an SCA scan keyed to package names reports the application as affected.
- A compromise of the framework's own publishing account or CI workflow, which dependency minimization in the application cannot mitigate.
- A security update that closes the reported case but not the underlying class, leaving a variant exploitable in a version the inventory reports as patched.
- A framework major version past end of life, which continues to receive disclosures but no fixes.

## Prevention and verification priorities

1. Bind development servers to loopback by default, authenticate every development control channel, and base any "local only" decision on the connecting peer address. Never expose development or preview servers publicly.
2. Keep production secrets out of development environments; give development its own credentials, origins, and data.
3. Verify that production builds have no development behavior: no devtools, verbose errors, source maps, test routes, or development file routes.
4. Pin build tooling, review build plugins and adapter-generated configuration as code, and run builds with least-privilege credentials.
5. Subscribe to the framework's own advisory feed, not only the GitHub Advisory Database. Track incomplete-fix follow-ups, and re-test the reported variant after upgrading rather than treating the version bump as proof.
6. Inventory native libraries and vendored code reached through framework features, such as image processing, and know which default features the application can disable.
7. Plan major-version upgrades before end of life, and treat an end-of-life line as unpatched.
8. Treat a framework publishing-pipeline compromise as a scenario the application must be able to detect and roll back from: prefer releases with provenance, and keep the ability to pin to a known-good version.

## Verification checklist

Review items for this area are not yet written; see the [roadmap](../roadmap.md).

## Relevant CWEs

- [CWE-489: Active Debug Code](https://cwe.mitre.org/data/definitions/489.html)
- [CWE-215: Insertion of Sensitive Information Into Debugging Code](https://cwe.mitre.org/data/definitions/215.html)
- [CWE-306: Missing Authentication for Critical Function](https://cwe.mitre.org/data/definitions/306.html)
- [CWE-290: Authentication Bypass by Spoofing](https://cwe.mitre.org/data/definitions/290.html)
- [CWE-552: Files or Directories Accessible to External Parties](https://cwe.mitre.org/data/definitions/552.html)
- [CWE-829: Inclusion of Functionality from Untrusted Control Sphere](https://cwe.mitre.org/data/definitions/829.html)
- [CWE-494: Download of Code Without Integrity Check](https://cwe.mitre.org/data/definitions/494.html)
- [CWE-506: Embedded Malicious Code](https://cwe.mitre.org/data/definitions/506.html)
- [CWE-1104: Use of Unmaintained Third Party Components](https://cwe.mitre.org/data/definitions/1104.html)

## Representative evidence

**Development servers and tools**

- [CVE-2026-71319](https://github.com/advisories/GHSA-279x-mwfv-vcqv): an unauthenticated Nuxt DevTools RPC method over the Vite hot-reload socket allowed arbitrary command execution on a developer machine, reachable from a local process, a LAN peer, or a malicious site visited while the development server ran. Earlier Nuxt devtools and test-mode cases: [CVE-2024-23657](https://github.com/advisories/GHSA-rcvg-rgf7-pppv), [CVE-2024-34344](https://github.com/advisories/GHSA-v784-fjjh-f8r4), and [CVE-2025-24360](https://github.com/advisories/GHSA-2452-6xj8-jh47), whose development CORS defaults exposed local source to a malicious origin.
- [CVE-2026-72744](https://github.com/advisories/GHSA-7c4v-fwgw-9rf7) and [CVE-2026-128072](https://github.com/advisories/GHSA-x2wv-5868-p7v2): a Nuxt development endpoint treated a request lacking `Sec-Fetch-Site`, `Origin`, and `Referer` as local, and a same-origin check compared `Host` with `Origin`, which a rebound hostname satisfies. [CVE-2026-94486](https://github.com/advisories/GHSA-39w2-rjm5-chcv) is the same missing check on a Next.js development-server Model Context Protocol endpoint added for AI coding agents.
- [CVE-2026-106106](https://github.com/advisories/GHSA-r5mf-4r5x-q78f): Quasar's development SSR/SSG error page serialized every `process.env` variable, request header, and cookie into the response, and the development server binds `0.0.0.0` by default — so one unauthenticated `GET` returned the developer's cloud keys, registry tokens, and database URLs. The page's `</script>` guard was also defeatable.
- [CVE-2026-119199](https://github.com/advisories/GHSA-648h-gw55-m2g7), [CVE-2026-119201](https://github.com/advisories/GHSA-3xf4-9g3c-4h4w), and [CVE-2026-119198](https://github.com/advisories/GHSA-x287-wcfc-q46c): `nuxt dev` wrote its server bundle, with private `runtimeConfig` inlined, and a generated `appSecret` into a directory Vite was allowed to serve, and a client error report naming an absolute path made the server return that file. Vite's deny list blocks `.env`, not the bundle containing values read from it. [CVE-2026-128070](https://github.com/advisories/GHSA-mjrq-cffv-q4qc) widened the served directory to any parent holding a stray lockfile — after `npm install` in the home directory, `nuxt dev --host` served `~/.ssh`.
- [CVE-2025-64757](https://github.com/advisories/GHSA-x3h8-62x9-952g) and [CVE-2025-64745](https://github.com/advisories/GHSA-w2vj-39qv-7vh7): arbitrary local file read through the Astro development server, and reflected XSS on its error page.
- [GHSA-jwmj-4f62-cfw5](https://github.com/QwikDev/qwik/security/advisories/GHSA-jwmj-4f62-cfw5), [GHSA-5fj8-c8mx-6xrm](https://github.com/QwikDev/qwik/security/advisories/GHSA-5fj8-c8mx-6xrm), and [GHSA-pm8x-mx56-g395](https://github.com/QwikDev/qwik/security/advisories/GHSA-pm8x-mx56-g395): Qwik's Vite plugin enabled an `/__image_info` endpoint usable as an SSRF proxy and an `/__image_fix` endpoint that wrote arbitrary files, both by default and without origin validation.
- [CVE-2026-106105](https://github.com/advisories/GHSA-fh39-c73x-5pjv): Quasar cached development TLS private keys with permissions any local user could read.
- [CVE-2026-114063](https://github.com/sveltejs/kit/security/advisories/GHSA-xgrj-p7pg-6vm3): SvelteKit's `vite preview` path traversal on Windows.

**Build and generated artifacts**

- [CVE-2026-16492](https://github.com/advisories/GHSA-g3hq-vgww-mrhj): OS command injection in a UmiJS Git file helper, reached through repository metadata during a build rather than through an HTTP request.
- [GHSA-4g84-qfwg-r9wx](https://github.com/QwikDev/qwik/security/advisories/GHSA-4g84-qfwg-r9wx): during a server build with a stale `dist/`, Qwik's `check-client` ran `npx run build.client`, which under npm can fetch and execute a registry package named `run` — outside the lockfile, the SBOM, and any install-script policy, with the permissions of the developer or CI runner.
- [CVE-2026-128122](https://github.com/advisories/GHSA-5wg4-q3ww-283h) and [CVE-2026-128121](https://github.com/advisories/GHSA-jf9x-2fg2-hx4w): links crawled during SvelteKit prerendering could inject rules into the `_redirects` file `adapter-cloudflare` generates, and prerendered paths were interpreted as regular expressions in the Vercel route configuration.
- [CVE-2026-106109](https://github.com/advisories/GHSA-q9mq-245r-4g93) and [GHSA-f8wh-5425-35vx](https://github.com/quasarframework/quasar/security/advisories/GHSA-f8wh-5425-35vx): Quasar build cleanup could recursively remove unsafely configured output directories, and Icon Genie installed vulnerable image-processing dependencies.

**Inherited, vendored, and upstream components**

- [CVE-2025-55182](https://github.com/advisories/GHSA-9qr9-h5gf-34mp): a critical React Server Components deserialization defect reached every Next.js App Router deployment through its server-function endpoint (see [`MFS-ENTRY`](request-surface.md)). It is one of two advisories cited in this guide that appear in the [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), added 2025-12-05 with known ransomware-campaign use. An upstream runtime defect in a shared serialization protocol has the widest blast radius, because every application on the runtime inherits it regardless of its own code. [GHSA-673q-mjm6-r5xr](https://github.com/advisories/GHSA-673q-mjm6-r5xr) and its upstream record [CVE-2026-126187](https://github.com/advisories/GHSA-xqc2-xf4c-x3h3) are a later case of the same kind, with no workaround.
- [CVE-2026-42211](https://github.com/advisories/GHSA-49rj-9fvp-4h2h): unauthenticated remote code execution in React Router through a *vendored* copy of `turbo-stream` v2. A vendored component does not appear in the dependency graph under its own name.
- [GHSA-2xp9-vwfh-vxw4](https://github.com/advisories/GHSA-2xp9-vwfh-vxw4) and [GHSA-26w7-cxv4-gfx2](https://github.com/advisories/GHSA-26w7-cxv4-gfx2): a heap overflow in `libheif` ([CVE-2026-84383](https://github.com/strukturag/libheif/security/advisories/GHSA-g89c-p67h-r497)), reached through `sharp`, produced unauthenticated remote code execution in both Next.js Image Optimization and Astro's default image service. The vulnerable code is a C library inside prebuilt binaries, so a dependency inventory names `sharp` and never `libheif`. [CVE-2026-96889](https://github.com/advisories/GHSA-2464-fhr4-w9xw), [CVE-2026-119347](https://github.com/advisories/GHSA-7qx7-33qx-rqx2), and [CVE-2026-94545](https://github.com/advisories/GHSA-vcvr-r3jv-pc5j) are further native and upstream defects Next.js image features inherited.

**Publishing and CI**

- [CVE-2026-45321](https://github.com/advisories/GHSA-g7cv-rxg3-hmpx): malware published across 42 `@tanstack/*` packages exfiltrated cloud credentials, GitHub tokens, and SSH keys — through the metaframework's own publishing pipeline, the packages a project installs deliberately and trusts most. It is the second KEV-listed advisory in this guide, added 2026-05-27 with known ransomware-campaign use. Both KEV entries are framework-supply-chain cases, and neither was an application-code defect. [CVE-2025-59143](https://github.com/advisories/GHSA-qrmh-qg46-72pp) is the leaf-dependency contrast: malware in `color@5.0.1` through an npm account takeover.
- [GHSA-j47w-4mr3-8gq6](https://github.com/withastro/astro/security/advisories/GHSA-j47w-4mr3-8gq6) and [GHSA-gr7v-jghp-mwvf](https://github.com/wakujs/waku/security/advisories/GHSA-gr7v-jghp-mwvf): arbitrary code execution in Astro's Changesets workflow, and code injection into Waku's canary CI workflow through an issue comment. A framework's CI is an upstream build input for every application that installs a release it produced.

**Fixes that close the case, not the class**

- [CVE-2026-71315](https://github.com/advisories/GHSA-hxvh-4h3w-prp9): published as an incomplete fix for a Nuxt route-rule bypass; an inventory recording a patched version is not evidence that the weakness is closed. The series it belongs to is in [`MFS-VARIANT`](layer-disagreement.md).
- [CVE-2026-53669](https://github.com/advisories/GHSA-wrjc-x8rr-h8h6) and [CVE-2026-55685](https://github.com/advisories/GHSA-chx6-hx7r-mcp5): two of four advisories in React Router's 2026-07-22 release that were follow-ups to earlier incomplete fixes, one published six months after the original. An upgrade performed in good faith can leave a variant open for months.
- [CVE-2026-114130](https://github.com/advisories/GHSA-jjm6-p2m9-9w4x) and [CVE-2026-119199](https://github.com/advisories/GHSA-648h-gw55-m2g7): two of five Nuxt advisories published in October 2026 that affect Nuxt 3 and are fixed only in Nuxt 4; Nuxt 3 reached end of life on 2026-07-31. Five of the eight November Nuxt advisories repeated the pattern, including [CVE-2026-128076](https://github.com/advisories/GHSA-hf59-9xwc-2g4p) and [CVE-2026-128071](https://github.com/advisories/GHSA-f3x9-2chm-73c8), incomplete fixes for advisories Nuxt 3 had been patched for. An SCA tool reports such an application as vulnerable with no upgrade within its major version to offer.

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/), [A03 Software Supply Chain Failures](https://top10.owasp.org/2025/A03_2025-Software_Supply_Chain_Failures/), [A08 Software or Data Integrity Failures](https://top10.owasp.org/2025/A08_2025-Software_or_Data_Integrity_Failures/)
- **OWASP Client-Side Security Risks (candidate list):** [C4 Vulnerable and Outdated Components](https://owasp.org/www-project-top-10-client-side-security-risks/)
- **OWASP Top 10 CI/CD Security Risks:** [CICD-SEC-03 Dependency Chain Abuse](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-03-Dependency-Chain-Abuse), [CICD-SEC-04 Poisoned Pipeline Execution](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-04-Poisoned-Pipeline-Execution), [CICD-SEC-09 Improper Artifact Integrity Validation](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-09-Improper-Artifact-Integrity-Validation)
- **ASVS 5.0.0:** [13.3.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [13.4.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [15.1.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.1.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.2.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.2.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.2.4](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md)
- **OWASP WSTG:** [WSTG-CONF-02 Test Application Platform Configuration](https://github.com/OWASP/wstg/blob/master/document/06-Configuration_and_Deployment_Management/02-Application_Platform_Configuration.md)
- **CWE:** [CWE-489](https://cwe.mitre.org/data/definitions/489.html), [CWE-506](https://cwe.mitre.org/data/definitions/506.html), [CWE-494](https://cwe.mitre.org/data/definitions/494.html), [CWE-829](https://cwe.mitre.org/data/definitions/829.html), [CWE-1104](https://cwe.mitre.org/data/definitions/1104.html), [CWE-552](https://cwe.mitre.org/data/definitions/552.html), [CWE-306](https://cwe.mitre.org/data/definitions/306.html)
- **Evidence base:** 36 advisories assigned to this area in the [ledger](../data/evidence.toml), from 10 metaframework families (Astro, Next.js, Nuxt, Quasar, Qwik, React Router, SvelteKit, TanStack Start, UmiJS, Waku) and 2 composed or upstream components (color (npm), libheif); 16 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [OWASP Node.js Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html)
- [Research references](../references.md#toolchain-and-lifecycle-mfs-toolchain)
