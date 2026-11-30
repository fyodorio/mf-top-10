# Metaframework Application Security Guide

## Summary

Full-stack [metaframeworks](index.md) — Next.js, Nuxt, Astro, SvelteKit, React Router, and their peers — make it easy to ship attack surface you never meant to ship: a server function that anyone on the internet can call, server-side data serialized into a page, a cache that serves one user's page to the next. The vulnerabilities themselves are familiar — broken access control, cross-site scripting, data exposure, server-side request forgery. What is new is **where they hide**.

[This guide](index.md) shows teams that build and review these applications where to look, what goes wrong there, and how to verify it does not — and links each of those places to the OWASP guidance they already use.

The subject is the application a team builds, not the framework. Framework advisories are used as evidence of where applications fail; fixing the frameworks is their maintainers' work.

## Why this work exists

Every vulnerability in this guide happens at a **trust boundary**: a point where a request, data, or code passes between parties that trust each other differently — the browser and the server, one user and another, the internet and an internal service, the developer's machine and the web. Security controls belong at those crossings.

In a traditional web application, the crossings are visible: the API is a separate deliverable with its own routes, contract, and review. A metaframework merges routing, rendering, data loading, server code, caching, and deployment into one project, and the crossings become implicit — a file name, a `"use server"` directive, an export, an adapter default. A page becomes an API, a component becomes a server endpoint, and an internal transport becomes a public request. The checks a team knows to write are easy to put in the wrong place, or to leave out.

OWASP's general guidance — the [Top 10](https://owasp.org/www-project-top-ten/), [ASVS](https://owasp.org/www-project-application-security-verification-standard/), the [API Security Top 10](https://owasp.org/API-Security/), and [Client-Side Security Risks](https://owasp.org/www-project-top-10-client-side-security-risks/) — explains each weakness well, but assumes the reviewer can see where those crossings are. This project focuses on that part: it identifies where metaframeworks hide those crossings, supports each area with advisories from several framework families, and turns the result into checks a reviewer can run.

## What it contains

- [Seven risk areas](index.md#risk-areas), unordered, each defined by where a weakness hides in a metaframework application rather than by weakness class. Each page covers failure modes, prevention and verification priorities, CWE mappings, and representative cross-framework advisory evidence.
- A [verification checklist](checklist.md) whose items map to [ASVS 5.0](https://github.com/OWASP/ASVS/tree/v5.0.0_release/5.0) requirements, [WSTG](https://owasp.org/www-project-web-security-testing-guide/) tests, and CWEs, and say whether each can be checked by static analysis, configuration review, runtime testing, or manual review. Two of the seven areas have checklist items so far; the rest are planned in the [roadmap](roadmap.md).
- A [mapping to other OWASP guidance](mapping.md) — the OWASP Top 10:2025, API Security Top 10, Client-Side Security Risks, and CI/CD Security Risks, and a list of topics [covered elsewhere](covered-elsewhere.md) that the guide deliberately leaves to those projects.
- An [evidence ledger](data/evidence.toml) assigning every cited advisory to an area, a [research reference catalog](references.md) with an explicit framework scope note, and [maintenance tooling](maintenance.md) that re-checks every citation on a stated cadence.

The checklist, mapping, and ledger are [structured data](data/README.md), so tools can consume them.

This is guidance and a starting point for a risk-based application security program — not a standard, a ranking, or a replacement for ASVS, the OWASP Top 10 lists, or framework-specific guidance.

The project is in active development. Completing the checklist, gathering practitioner evidence, and public review are planned in the [roadmap](roadmap.md).

## Read and participate

- [Read the index and risk areas](index.md)
- [Use the verification checklist](checklist.md)
- [See how the areas map to other OWASP lists](mapping.md)
- [View the project roadmap](roadmap.md)
- [Contribute research or improvements](contributing.md)
- [Review research references](references.md)
- [Maintain the evidence base](maintenance.md)
- License: documentation under [CC BY-SA 4.0](LICENSE); the tooling in `scripts/` under the [MIT License](scripts/LICENSE)
