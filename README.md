# Metaframework Application Security Guide

## Summary

[This project](index.md) helps teams find, model, and verify the security boundaries that full-stack JavaScript and TypeScript [metaframeworks](https://metaframe.works/comparison/) hide in the sites and applications built with them. It maps those boundaries to existing OWASP guidance and turns them into framework-aware review activities.

The subject is the application, not the framework. Next.js, Nuxt, Astro, and their peers combine routing, rendering, data access, server capabilities, build tooling, caching, and deployment adapters in one project; the guide shows application developers and reviewers where that combination moves a trust boundary out of sight, and how to check that their controls still hold there.

## Why this work exists

General [web](https://owasp.org/www-project-top-ten/), [API](https://owasp.org/API-Security/), and [client-side](https://owasp.org/www-project-top-10-client-side-security-risks/) security guidance, and the [ASVS](https://owasp.org/www-project-application-security-verification-standard/) requirements behind them, are essential. But they assume a reviewer can see where the boundaries are. In applications built on [Next.js](https://nextjs.org), [Nuxt](https://nuxt.com), [Astro](https://astro.build), [SvelteKit](https://svelte.dev/docs/kit/introduction), [React Router](https://reactrouter.com), [TanStack Start](https://tanstack.com/start/latest), [Qwik City](https://qwik.dev), [Quasar](https://quasar.dev), and [SolidStart](https://start.solidjs.com), convenience features can turn a page into an API, a component into a server capability, or an internal transport into a public request variant.

The project identifies those patterns across framework families, connects them to established weakness taxonomies and published advisories, and provides prevention and verification guidance that teams can apply throughout design, development, deployment, and operations.

## What it contains

- [Seven boundary areas](index.md#boundary-areas), unordered, each defined by where a weakness hides in a metaframework application rather than by weakness class. Each page covers failure modes, prevention and verification priorities, CWE mappings, and representative cross-framework advisory evidence.
- A [verification checklist](checklist.md) whose items map to [ASVS 5.0](https://github.com/OWASP/ASVS/tree/v5.0.0_release/5.0) requirements, [WSTG](https://owasp.org/www-project-web-security-testing-guide/) tests, and CWEs, and say whether each can be checked by static analysis, configuration review, runtime testing, or manual review.
- A [crosswalk](crosswalk.md) to the OWASP Top 10:2025, API Security Top 10, Client-Side Security Risks, and CI/CD Security Risks, and a list of topics [covered elsewhere](covered-elsewhere.md) that the guide deliberately leaves to those projects.
- An [evidence ledger](data/evidence.toml) assigning every cited advisory to an area, a [research reference catalog](references.md) with an explicit framework scope note, and [maintenance tooling](maintenance.md) that re-checks every citation on a stated cadence.

The checklist, crosswalk, and ledger are [structured data](data/README.md), so tools can consume them.

This is guidance and a starting point for a risk-based application security program — not a standard, a ranking, or a replacement for ASVS, the OWASP Top 10 lists, or framework-specific guidance.

The first year focuses on completing the checklist, establishing the evidence model, validating both with practitioners, and publishing a versioned revision. See the [roadmap](roadmap.md).

## Read and participate

- [Read the index and boundary areas](index.md)
- [Use the verification checklist](checklist.md)
- [See how the areas map to other OWASP lists](crosswalk.md)
- [View the project roadmap](roadmap.md)
- [Contribute research or improvements](contributing.md)
- [Review research references](references.md)
- [Maintain the evidence base](maintenance.md)
- [Changelog](CHANGELOG.md)
- [License: CC BY-SA 4.0](LICENSE)
