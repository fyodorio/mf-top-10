# MFS-TOOLCHAIN: Development, Build, and the Framework's Own Lifecycle

> The machinery that builds and serves the application during development is part of its attack surface, and so is the framework's release history.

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

## Representative evidence

Each pattern below lists a few advisories; the [references](../references.md#toolchain-and-lifecycle-mfs-toolchain) hold the full list.

- **Development servers reachable from the web or the network.** Nuxt DevTools exposed command execution over the hot-reload socket ([CVE-2026-71319](https://github.com/advisories/GHSA-279x-mwfv-vcqv)); locality was inferred from headers or from `Host` matching `Origin`, which a rebound DNS name satisfies ([CVE-2026-72744](https://github.com/advisories/GHSA-7c4v-fwgw-9rf7), [CVE-2026-128072](https://github.com/advisories/GHSA-x2wv-5868-p7v2), Nuxt), including on a Next.js endpoint added for AI coding agents ([CVE-2026-94486](https://github.com/advisories/GHSA-39w2-rjm5-chcv)); Qwik's development image endpoints enabled SSRF and file writes by default ([GHSA-jwmj-4f62-cfw5](https://github.com/QwikDev/qwik/security/advisories/GHSA-jwmj-4f62-cfw5), [GHSA-pm8x-mx56-g395](https://github.com/QwikDev/qwik/security/advisories/GHSA-pm8x-mx56-g395)); the Astro development server allowed local file reads ([CVE-2025-64757](https://github.com/advisories/GHSA-x3h8-62x9-952g)).
- **Secrets in what the development server serves.** Quasar's development error page returned the whole process environment from a server bound to all interfaces ([CVE-2026-106106](https://github.com/advisories/GHSA-r5mf-4r5x-q78f)); `nuxt dev` placed a bundle with private runtime configuration and a session secret in a served directory ([CVE-2026-119199](https://github.com/advisories/GHSA-648h-gw55-m2g7), [CVE-2026-119201](https://github.com/advisories/GHSA-3xf4-9g3c-4h4w)), which a stray lockfile could widen to the home directory ([CVE-2026-128070](https://github.com/advisories/GHSA-mjrq-cffv-q4qc)); Quasar wrote development TLS keys readable by any local user ([CVE-2026-106105](https://github.com/advisories/GHSA-fh39-c73x-5pjv)).
- **Build steps as an attack surface.** Command injection from repository metadata ([CVE-2026-16492](https://github.com/advisories/GHSA-g3hq-vgww-mrhj), UmiJS); a build step that resolved an unpinned registry package outside the lockfile ([GHSA-4g84-qfwg-r9wx](https://github.com/QwikDev/qwik/security/advisories/GHSA-4g84-qfwg-r9wx), Qwik); links crawled during prerendering injected into generated deployment configuration ([CVE-2026-128122](https://github.com/advisories/GHSA-5wg4-q3ww-283h), [CVE-2026-128121](https://github.com/advisories/GHSA-jf9x-2fg2-hx4w), SvelteKit adapters).
- **Inherited and vendored components.** A React Server Components defect reached every Next.js App Router application ([CVE-2025-55182](https://github.com/advisories/GHSA-9qr9-h5gf-34mp)); a vendored deserializer did not appear in dependency inventories ([CVE-2026-42211](https://github.com/advisories/GHSA-49rj-9fvp-4h2h), React Router); a `libheif` defect inside `sharp` reached the image services of both Next.js and Astro ([GHSA-2xp9-vwfh-vxw4](https://github.com/advisories/GHSA-2xp9-vwfh-vxw4), [GHSA-26w7-cxv4-gfx2](https://github.com/advisories/GHSA-26w7-cxv4-gfx2); upstream [CVE-2026-84383](https://github.com/strukturag/libheif/security/advisories/GHSA-g89c-p67h-r497)).
- **The framework's own publishing and CI.** Credential-stealing malware was published across 42 `@tanstack/*` packages ([CVE-2026-45321](https://github.com/advisories/GHSA-g7cv-rxg3-hmpx)); Astro's and Waku's CI workflows allowed code execution ([GHSA-j47w-4mr3-8gq6](https://github.com/withastro/astro/security/advisories/GHSA-j47w-4mr3-8gq6), [GHSA-gr7v-jghp-mwvf](https://github.com/wakujs/waku/security/advisories/GHSA-gr7v-jghp-mwvf)).
- **Fixes that close the case, not the class.** Incomplete fixes followed in Nuxt ([CVE-2026-71315](https://github.com/advisories/GHSA-hxvh-4h3w-prp9)) and React Router ([CVE-2026-53669](https://github.com/advisories/GHSA-wrjc-x8rr-h8h6), [CVE-2026-55685](https://github.com/advisories/GHSA-chx6-hx7r-mcp5)); Nuxt 3, past end of life, kept appearing in advisories with no fix on its line ([CVE-2026-114130](https://github.com/advisories/GHSA-jjm6-p2m9-9w4x), [CVE-2026-119199](https://github.com/advisories/GHSA-648h-gw55-m2g7)).

Both advisories cited in this guide that appear in the [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) — [CVE-2025-55182](https://github.com/advisories/GHSA-9qr9-h5gf-34mp) and [CVE-2026-45321](https://github.com/advisories/GHSA-g7cv-rxg3-hmpx), as of 2026-11-23 — are in this area, and neither was a defect in application code.

<!-- related:start -->
## Related guidance

Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.

- **OWASP Top 10:2025:** [A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/), [A03 Software Supply Chain Failures](https://top10.owasp.org/2025/A03_2025-Software_Supply_Chain_Failures/), [A08 Software or Data Integrity Failures](https://top10.owasp.org/2025/A08_2025-Software_or_Data_Integrity_Failures/)
- **OWASP Client-Side Security Risks (candidate list):** [C4 Vulnerable and Outdated Components](https://owasp.org/www-project-top-10-client-side-security-risks/)
- **OWASP Top 10 CI/CD Security Risks:** [CICD-SEC-03 Dependency Chain Abuse](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-03-Dependency-Chain-Abuse), [CICD-SEC-04 Poisoned Pipeline Execution](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-04-Poisoned-Pipeline-Execution), [CICD-SEC-09 Improper Artifact Integrity Validation](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-09-Improper-Artifact-Integrity-Validation)
- **ASVS 5.0.0:** [13.3.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [13.4.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x22-V13-Configuration.md), [15.1.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.1.2](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.2.1](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.2.3](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [15.2.4](https://github.com/OWASP/ASVS/blob/v5.0.0_release/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md)
- **OWASP WSTG:** [WSTG-CONF-02 Test Application Platform Configuration](https://github.com/OWASP/wstg/blob/master/document/06-Configuration_and_Deployment_Management/02-Application_Platform_Configuration.md)
- **CWE:**
  - [CWE-215: Insertion of Sensitive Information Into Debugging Code](https://cwe.mitre.org/data/definitions/215.html)
  - [CWE-290: Authentication Bypass by Spoofing](https://cwe.mitre.org/data/definitions/290.html)
  - [CWE-306: Missing Authentication for Critical Functionality](https://cwe.mitre.org/data/definitions/306.html)
  - [CWE-489: Active Debug Code](https://cwe.mitre.org/data/definitions/489.html)
  - [CWE-494: Download of Code Without Integrity Check](https://cwe.mitre.org/data/definitions/494.html)
  - [CWE-506: Embedded Malicious Code](https://cwe.mitre.org/data/definitions/506.html)
  - [CWE-552: Files or Directories Accessible to External Parties](https://cwe.mitre.org/data/definitions/552.html)
  - [CWE-829: Inclusion of Functionality from Untrusted Control Sphere](https://cwe.mitre.org/data/definitions/829.html)
  - [CWE-1104: Use of Unmaintained Third Party Components](https://cwe.mitre.org/data/definitions/1104.html)
- **Evidence base:** 36 advisories assigned to this area in the [ledger](../data/evidence.toml), from 10 metaframework families (Astro, Next.js, Nuxt, Quasar, Qwik, React Router, SvelteKit, TanStack Start, UmiJS, Waku) and 2 composed or upstream components (color (npm), libheif); 16 more illustrate it as a secondary area.
<!-- related:end -->

## Sources

- [OWASP Node.js Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html)
- [Research references](../references.md#toolchain-and-lifecycle-mfs-toolchain)
