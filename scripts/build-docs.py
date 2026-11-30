#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Validate the guide's structured data and regenerate the documents built from it.

Sources (see data/README.md):
  data/areas.toml        risk areas and their mapping to other OWASP guidance
  data/evidence.toml     ledger assigning every cited advisory to an area
  data/checklist/*.toml  verification checklist items, one file per area

Generated:
  checklist.md           the verification checklist
  mapping.md           areas against the Top 10 lists, ASVS, WSTG, CWE, and evidence counts
  risk-areas/*.md        the "Related guidance" section between its marker comments

Checks, all of which fail the run:
  - every advisory linked in any document is in the ledger, and every ledger entry is linked;
  - one advisory is always linked to one URL;
  - area, mapping, and checklist identifiers are well formed and refer to things that exist;
  - checklist evidence is assigned, in the ledger, to the item's area.

Usage:
  python3 scripts/build-docs.py           # validate and regenerate
  python3 scripts/build-docs.py --check   # validate; fail if any generated text is stale
  python3 scripts/build-docs.py --json    # print all data as JSON, for tools

Requires Python 3.11+ (tomllib) and nothing else.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CHECKLIST = ROOT / "checklist.md"
MAPPING = ROOT / "mapping.md"
GENERATED = {CHECKLIST, MAPPING}

RELATED_START = "<!-- related:start -->"
RELATED_END = "<!-- related:end -->"

NON_AREAS = {"context", "excluded", "elsewhere", "unclassified"}
METAFRAMEWORKS = {
    "next": "Next.js", "nuxt": "Nuxt", "astro": "Astro", "sveltekit": "SvelteKit",
    "react-router": "React Router", "qwik": "Qwik", "quasar": "Quasar", "tanstack": "TanStack Start",
    "solidstart": "SolidStart", "waku": "Waku", "redwoodsdk": "RedwoodSDK", "analog": "Analog",
    "umijs": "UmiJS",
}
SUBSTRATES = {
    "react": "React", "nitro": "Nitro", "hono": "Hono", "solid": "Solid",
    "libheif": "libheif", "color": "color (npm)",
}

CHECKED_BY = {
    "static": "source code analysis can find it",
    "config": "inspecting framework, adapter, or hosting configuration can find it",
    "runtime": "needs requests against a running, production-like deployment",
    "manual": "needs a reviewer who understands the application's intent",
}
ITEM_FIELDS = ("id", "title", "verify", "why", "applies_to", "checked_by",
               "asvs", "wstg", "cwe", "owasp", "evidence")

TOP10 = {
    "A01": "Broken Access Control", "A02": "Security Misconfiguration",
    "A03": "Software Supply Chain Failures", "A04": "Cryptographic Failures", "A05": "Injection",
    "A06": "Insecure Design", "A07": "Authentication Failures",
    "A08": "Software or Data Integrity Failures", "A09": "Security Logging and Alerting Failures",
    "A10": "Mishandling of Exceptional Conditions",
}
API = {
    "API1": ("Broken Object Level Authorization", "0xa1-broken-object-level-authorization"),
    "API2": ("Broken Authentication", "0xa2-broken-authentication"),
    "API3": ("Broken Object Property Level Authorization", "0xa3-broken-object-property-level-authorization"),
    "API4": ("Unrestricted Resource Consumption", "0xa4-unrestricted-resource-consumption"),
    "API5": ("Broken Function Level Authorization", "0xa5-broken-function-level-authorization"),
    "API6": ("Unrestricted Access to Sensitive Business Flows", "0xa6-unrestricted-access-to-sensitive-business-flows"),
    "API7": ("Server Side Request Forgery", "0xa7-server-side-request-forgery"),
    "API8": ("Security Misconfiguration", "0xa8-security-misconfiguration"),
    "API9": ("Improper Inventory Management", "0xa9-improper-inventory-management"),
    "API10": ("Unsafe Consumption of APIs", "0xaa-unsafe-consumption-of-apis"),
}
CLIENTSIDE = {
    1: "Broken Client-side Access Control", 2: "DOM-based XSS", 3: "Sensitive Data Leakage",
    4: "Vulnerable and Outdated Components", 5: "Lack of Third-party Origin Control",
    6: "JavaScript Drift", 7: "Sensitive Data Stored Client-Side",
    8: "Client-side Security Logging and Monitoring Failures",
    9: "Not Using Standard Browser Security Controls",
    10: "Including Proprietary Information on the Client-Side",
}
CLIENTSIDE_URL = "https://owasp.org/www-project-top-10-client-side-security-risks/"
# id: (name, page slug on owasp.org/www-project-top-10-ci-cd-security-risks/)
CICD = {
    "CICD-SEC-01": ("Insufficient Flow Control Mechanisms", "CICD-SEC-01-Insufficient-Flow-Control-Mechanisms"),
    "CICD-SEC-02": ("Inadequate Identity and Access Management", "CICD-SEC-02-Inadequate-Identity-And-Access-Management"),
    "CICD-SEC-03": ("Dependency Chain Abuse", "CICD-SEC-03-Dependency-Chain-Abuse"),
    "CICD-SEC-04": ("Poisoned Pipeline Execution", "CICD-SEC-04-Poisoned-Pipeline-Execution"),
    "CICD-SEC-05": ("Insufficient PBAC", "CICD-SEC-05-Insufficient-PBAC"),
    "CICD-SEC-06": ("Insufficient Credential Hygiene", "CICD-SEC-06-Insufficient-Credential-Hygiene"),
    "CICD-SEC-07": ("Insecure System Configuration", "CICD-SEC-07-Insecure-System-Configuration"),
    "CICD-SEC-08": ("Ungoverned Usage of 3rd Party Services", "CICD-SEC-08-Ungoverned-Usage-of-3rd-Party-Services"),
    "CICD-SEC-09": ("Improper Artifact Integrity Validation", "CICD-SEC-09-Improper-Artifact-Integrity-Validation"),
    "CICD-SEC-10": ("Insufficient Logging and Visibility", "CICD-SEC-10-Insufficient-Logging-And-Visibility"),
}
# WSTG test ids used by this guide: (name, file in github.com/OWASP/wstg master/document/).
# Add an entry, checked against the file's own identifier, before citing a new test.
WSTG = {
    "WSTG-ATHZ-02": ("Testing for Bypassing Authorization Schema", "09-Authorization/02-Bypassing_Authorization_Schema.md"),
    "WSTG-ATHZ-03": ("Testing for Privilege Escalation", "09-Authorization/03-Privilege_Escalation.md"),
    "WSTG-ATHZ-04": ("Testing for Insecure Direct Object References", "09-Authorization/04-Insecure_Direct_Object_References.md"),
    "WSTG-CLNT-01": ("Testing for DOM-Based Cross Site Scripting", "15-Client-side/01-DOM-based_Cross_Site_Scripting.md"),
    "WSTG-CLNT-04": ("Testing for Client-side URL Redirect", "15-Client-side/04-Client-side_URL_Redirect.md"),
    "WSTG-CLNT-15": ("Testing for DOM Clobbering", "15-Client-side/15-DOM_Clobbering.md"),
    "WSTG-CONF-02": ("Test Application Platform Configuration", "06-Configuration_and_Deployment_Management/02-Application_Platform_Configuration.md"),
    "WSTG-CONF-11": ("Test for Path Confusion", "06-Configuration_and_Deployment_Management/11-Path_Confusion.md"),
    "WSTG-CONF-14": ("Test for Web Cache Poisoning", "06-Configuration_and_Deployment_Management/14-Web_Cache_Poisoning.md"),
    "WSTG-ERRH-01": ("Testing for Improper Error Handling", "12-Error_Handling/01-Improper_Error_Handling.md"),
    "WSTG-INJT-01": ("Testing for Reflected Cross Site Scripting", "11-Injection/01-Reflected_Cross_Site_Scripting.md"),
    "WSTG-INJT-02": ("Testing for Stored Cross Site Scripting", "11-Injection/02-Stored_Cross_Site_Scripting.md"),
    "WSTG-INJT-16": ("Testing for Host Header Injection", "11-Injection/16-Host_Header_Injection.md"),
    "WSTG-INJT-18": ("Testing for Server-Side Request Forgery", "11-Injection/18-Server-Side_Request_Forgery.md"),
    "WSTG-SESS-05": ("Testing for Cross Site Request Forgery", "10-Session_Management/05-Cross_Site_Request_Forgery.md"),
}
ASVS_VERSION = "5.0.0"
ASVS_TAG = "v5.0.0_release"
ASVS_CHAPTERS = {
    1: "0x10-V1-Encoding-and-Sanitization", 2: "0x11-V2-Validation-and-Business-Logic",
    3: "0x12-V3-Web-Frontend-Security", 4: "0x13-V4-API-and-Web-Service",
    5: "0x14-V5-File-Handling", 6: "0x15-V6-Authentication",
    7: "0x16-V7-Session-Management", 8: "0x17-V8-Authorization",
    9: "0x18-V9-Self-contained-Tokens", 10: "0x19-V10-OAuth-and-OIDC",
    11: "0x20-V11-Cryptography", 12: "0x21-V12-Secure-Communication",
    13: "0x22-V13-Configuration", 14: "0x23-V14-Data-Protection",
    15: "0x24-V15-Secure-Coding-and-Architecture",
    16: "0x25-V16-Security-Logging-and-Error-Handling", 17: "0x26-V17-WebRTC",
}

# Names of the CWE entries this guide cites, as published at cwe.mitre.org (CWE 4.x).
# Add an entry, copied from the CWE page, before citing a new weakness.
CWE_NAMES = {
    20: "Improper Input Validation",
    22: "Improper Limitation of a Pathname to a Restricted Directory",
    79: "Improper Neutralization of Input During Web Page Generation",
    94: "Improper Control of Generation of Code",
    116: "Improper Encoding or Escaping of Output",
    178: "Improper Handling of Case Sensitivity",
    200: "Exposure of Sensitive Information to an Unauthorized Actor",
    201: "Insertion of Sensitive Information Into Sent Data",
    209: "Generation of Error Message Containing Sensitive Information",
    213: "Exposure of Sensitive Information Due to Incompatible Policies",
    215: "Insertion of Sensitive Information Into Debugging Code",
    248: "Uncaught Exception",
    284: "Improper Access Control",
    285: "Improper Authorization",
    290: "Authentication Bypass by Spoofing",
    306: "Missing Authentication for Critical Functionality",
    349: "Acceptance of Extraneous Untrusted Data With Trusted Data",
    352: "Cross-Site Request Forgery",
    362: "Concurrent Execution using Shared Resource with Improper Synchronization",
    400: "Uncontrolled Resource Consumption",
    436: "Interpretation Conflict",
    441: "Unintended Proxy or Intermediary",
    444: "Inconsistent Interpretation of HTTP Requests",
    488: "Exposure of Data Element to Wrong Session",
    489: "Active Debug Code",
    494: "Download of Code Without Integrity Check",
    497: "Exposure of Sensitive System Information to an Unauthorized Control Sphere",
    502: "Deserialization of Untrusted Data",
    506: "Embedded Malicious Code",
    522: "Insufficiently Protected Credentials",
    524: "Use of Cache Containing Sensitive Information",
    525: "Use of Web Browser Cache Containing Sensitive Information",
    552: "Files or Directories Accessible to External Parties",
    601: "URL Redirection to Untrusted Site",
    639: "Authorization Bypass Through User-Controlled Key",
    749: "Exposed Dangerous Method or Function",
    770: "Allocation of Resources Without Limits or Throttling",
    789: "Memory Allocation with Excessive Size Value",
    807: "Reliance on Untrusted Inputs in a Security Decision",
    829: "Inclusion of Functionality from Untrusted Control Sphere",
    862: "Missing Authorization",
    863: "Incorrect Authorization",
    915: "Improperly Controlled Modification of Dynamically-Determined Object Attributes",
    918: "Server-Side Request Forgery",
    1059: "Insufficient Technical Documentation",
    1104: "Use of Unmaintained Third Party Components",
    1284: "Improper Validation of Specified Quantity in Input",
    1321: "Improperly Controlled Modification of Object Prototype Attributes",
    1336: "Improper Neutralization of Special Elements Used in a Template Engine",
}

AREA_ID = re.compile(r"^MFS-[A-Z]+$")
ITEM_ID = re.compile(r"^(MFS-[A-Z]+)-(\d{2})$")
ASVS_ID = re.compile(r"^(\d{1,2})\.\d{1,2}\.\d{1,2}$")
OWASP_ID = re.compile(r"^(API\d{1,2}):2023$")
ADVISORY_ID = re.compile(r"^(CVE-\d{4}-\d{4,7}|GHSA(-[23456789cfghjmpqrvwx]{4}){3})$")


def documents() -> list[pathlib.Path]:
    files = sorted(ROOT.glob("*.md")) + sorted(ROOT.glob("risk-areas/*.md"))
    return [f for f in files if f not in GENERATED]


def citations(errors: list[str]) -> dict[str, str]:
    """Map each advisory id to the one URL the documents link it with."""
    pattern = re.compile(r"\[((?:CVE-\d{4}-\d{4,7})|(?:GHSA(?:-[a-z0-9]{4}){3}))(?::[^\]]*)?\]\((https?://[^)\s]+)\)")
    urls: dict[str, str] = {}
    for path in documents():
        rel = path.relative_to(ROOT)
        for label, url in pattern.findall(path.read_text(encoding="utf-8")):
            if label in urls and urls[label] != url:
                errors.append(f"{rel}: {label} links to {url}, elsewhere to {urls[label]}")
            urls.setdefault(label, url)
    return urls


def load_toml(path: pathlib.Path, errors: list[str]) -> dict:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        errors.append(f"{path.relative_to(ROOT)}: {error}")
        return {}


def validate_asvs(where: str, values: list, errors: list[str]) -> None:
    for value in values:
        m = ASVS_ID.match(str(value))
        if not m or int(m.group(1)) not in ASVS_CHAPTERS:
            errors.append(f"{where}: ASVS {value!r} is not an ASVS {ASVS_VERSION} requirement id")


def load() -> tuple[dict, list[str]]:
    errors: list[str] = []
    cited = citations(errors)

    areas = load_toml(DATA / "areas.toml", errors).get("area", [])
    area_ids = [a.get("id") for a in areas]
    for area in areas:
        where = f"data/areas.toml {area.get('id')}"
        for key in ("id", "title", "page", "principle", "top10", "api", "clientside", "cicd", "asvs", "wstg", "cwe"):
            if key not in area:
                errors.append(f"{where}: missing {key}")
        if not AREA_ID.match(str(area.get("id"))):
            errors.append(f"{where}: id must look like MFS-NAME")
        if not (ROOT / area.get("page", "")).is_file():
            errors.append(f"{where}: page {area.get('page')!r} does not exist")
        else:
            text = (ROOT / area["page"]).read_text(encoding="utf-8")
            if not text.startswith(f"# {area['id']}: {area['title']}\n"):
                errors.append(f"{where}: page heading must be '# {area['id']}: {area['title']}'")
            if RELATED_START not in text or RELATED_END not in text:
                errors.append(f"{where}: page has no related-guidance markers")
        for value in area.get("top10", []):
            if value not in TOP10:
                errors.append(f"{where}: unknown Top 10:2025 id {value!r}")
        for value in area.get("api", []):
            if value not in API:
                errors.append(f"{where}: unknown API Security 2023 id {value!r}")
        for value in area.get("clientside", []):
            if value not in CLIENTSIDE:
                errors.append(f"{where}: unknown Client-Side Security Risks number {value!r}")
        for value in area.get("cicd", []):
            if value not in CICD:
                errors.append(f"{where}: unknown CI/CD Security Risks id {value!r}")
        validate_asvs(where, area.get("asvs", []), errors)
        for value in area.get("cwe", []):
            if value not in CWE_NAMES:
                errors.append(f"{where}: CWE-{value} is not in the CWE_NAMES table in scripts/build-docs.py")
        for value in area.get("wstg", []):
            if value not in WSTG:
                errors.append(f"{where}: WSTG {value!r} is not in the WSTG table in scripts/build-docs.py")
    if len(set(area_ids)) != len(area_ids):
        errors.append("data/areas.toml: duplicate area id")

    ledger = load_toml(DATA / "evidence.toml", errors).get("advisories", {})
    allowed = set(area_ids) | NON_AREAS
    for advisory, entry in ledger.items():
        where = f"data/evidence.toml {advisory}"
        if not ADVISORY_ID.match(advisory):
            errors.append(f"{where}: not a CVE or GHSA id")
        if entry.get("area") not in allowed:
            errors.append(f"{where}: area {entry.get('area')!r} is not an area id or one of {sorted(NON_AREAS)}")
        for value in entry.get("also", []):
            if value not in area_ids or value == entry.get("area"):
                errors.append(f"{where}: also {value!r} must be another area id")
        if entry.get("fw") not in METAFRAMEWORKS and entry.get("fw") not in SUBSTRATES:
            errors.append(f"{where}: fw {entry.get('fw')!r} is not a known framework or substrate")
        if entry.get("area") == "elsewhere" and not entry.get("ref"):
            errors.append(f"{where}: area 'elsewhere' needs a ref naming the guidance")
    for advisory in sorted(set(cited) - set(ledger)):
        errors.append(f"{advisory} is linked in the documents but missing from data/evidence.toml")
    for advisory in sorted(set(ledger) - set(cited)):
        errors.append(f"data/evidence.toml lists {advisory}, which no document links")

    checklist: dict[str, list[dict]] = {}
    seen: set[str] = set()
    for path in sorted((DATA / "checklist").glob("*.toml")):
        rel = path.relative_to(ROOT)
        data = load_toml(path, errors)
        area = data.get("area")
        if area not in area_ids:
            errors.append(f"{rel}: unknown area {area!r}")
            continue
        if path.stem != area:
            errors.append(f"{rel}: file name must be {area}.toml")
        items = data.get("item", [])
        for index, item in enumerate(items, 1):
            where = f"{rel} item {index}"
            missing = [key for key in ITEM_FIELDS if key not in item]
            if missing:
                errors.append(f"{where}: missing {', '.join(missing)}")
                continue
            match = ITEM_ID.match(item["id"])
            if not match or match.group(1) != area:
                errors.append(f"{where}: id {item['id']!r} must look like {area}-NN")
            elif item["id"] in seen:
                errors.append(f"{where}: duplicate id {item['id']}")
            seen.add(item["id"])
            for value in item["checked_by"]:
                if value not in CHECKED_BY:
                    errors.append(f"{item['id']}: checked_by {value!r} is not one of {sorted(CHECKED_BY)}")
            validate_asvs(item["id"], item["asvs"], errors)
            for value in item["wstg"]:
                if value not in WSTG:
                    errors.append(f"{item['id']}: WSTG {value!r} is not in the WSTG table in scripts/build-docs.py")
            for value in item["owasp"]:
                m = OWASP_ID.match(value)
                if not m or m.group(1) not in API:
                    errors.append(f"{item['id']}: {value!r} is not an API Security Top 10 2023 id")
            for value in item["cwe"]:
                if value not in CWE_NAMES:
                    errors.append(f"{item['id']}: CWE-{value} is not in the CWE_NAMES table in scripts/build-docs.py")
                if not isinstance(value, int):
                    errors.append(f"{item['id']}: CWE {value!r} must be a number")
            for value in item["evidence"]:
                entry = ledger.get(value)
                if value not in cited:
                    errors.append(f"{item['id']}: evidence {value} is not linked in any document")
                elif entry is None:
                    pass  # reported above
                elif area != entry.get("area") and area not in entry.get("also", []):
                    errors.append(f"{item['id']}: evidence {value} is assigned to {entry.get('area')} in the ledger, not {area}")
        # every mapping an item uses must also appear in its area's mapping, so the two never drift
        area_def = next((a for a in areas if a.get("id") == area), {})
        for item in items:
            for key, area_key, convert in (("asvs", "asvs", str), ("wstg", "wstg", str), ("cwe", "cwe", int),
                                           ("owasp", "api", lambda v: v.split(":")[0])):
                for value in item.get(key, []):
                    if convert(value) not in area_def.get(area_key, []):
                        errors.append(f"{item.get('id')}: {key} {value} is not in {area}'s mapping in data/areas.toml")
        checklist[area] = items

    return {"areas": areas, "ledger": ledger, "cited": cited, "checklist": checklist}, errors


# --- rendering ---------------------------------------------------------------------

def asvs_link(requirement: str) -> str:
    chapter = int(requirement.split(".")[0])
    url = f"https://github.com/OWASP/ASVS/blob/{ASVS_TAG}/5.0/en/{ASVS_CHAPTERS[chapter]}.md"
    return f"[{requirement}]({url})"


def link(label: str, url: str, title: str = "") -> str:
    """A Markdown link; `title` shows as a tooltip, so short labels stay readable."""
    return f'[{label}]({url} "{title}")' if title else f"[{label}]({url})"


def top10_link(code: str, short: bool = False) -> str:
    name = TOP10[code]
    url = f"https://top10.owasp.org/2025/{code}_2025-{name.replace(' ', '_')}/"
    return link(code, url, name) if short else link(f"{code} {name}", url)


def api_link(code: str, short: bool = False) -> str:
    name, slug = API[code]
    url = f"https://owasp.org/API-Security/editions/2023/en/{slug}/"
    return link(f"{code}:2023", url, name) if short else link(f"{code}:2023 {name}", url)


def clientside_link(number: int, short: bool = False) -> str:
    # The candidate list is one page without per-risk anchors.
    name = CLIENTSIDE[number]
    return link(f"C{number}", CLIENTSIDE_URL, name) if short else link(f"C{number} {name}", CLIENTSIDE_URL)


def cicd_link(code: str, short: bool = False) -> str:
    name, slug = CICD[code]
    url = f"https://owasp.org/www-project-top-10-ci-cd-security-risks/{slug}"
    return link(code, url, name) if short else link(f"{code} {name}", url)


def wstg_link(code: str, short: bool = True) -> str:
    name, path = WSTG[code]
    url = f"https://github.com/OWASP/wstg/blob/master/document/{path}"
    return link(code, url, name) if short else link(f"{code} {name}", url)


def cwe_link(number: int, named: bool = False) -> str:
    url = f"https://cwe.mitre.org/data/definitions/{number}.html"
    name = CWE_NAMES.get(number, "")
    return link(f"CWE-{number}: {name}", url) if named else link(f"CWE-{number}", url, name)


def joined(values, render) -> str:
    return ", ".join(render(v) for v in values) or "—"


def flat(text: str) -> str:
    return " ".join(text.split())


def evidence_stats(model: dict) -> dict[str, dict]:
    stats: dict[str, dict] = {}
    for area in model["areas"]:
        stats[area["id"]] = {"primary": [], "also": [], "fw": set(), "fw_all": set()}
    for advisory, entry in model["ledger"].items():
        if entry["area"] in stats:
            stats[entry["area"]]["primary"].append(advisory)
            stats[entry["area"]]["fw"].add(entry["fw"])
            stats[entry["area"]]["fw_all"].add(entry["fw"])
        for other in entry.get("also", []):
            stats[other]["also"].append(advisory)
            stats[other]["fw_all"].add(entry["fw"])
    return stats


def family_names(codes: set[str]) -> tuple[list[str], list[str]]:
    mf = sorted(METAFRAMEWORKS[c] for c in codes if c in METAFRAMEWORKS)
    sub = sorted(SUBSTRATES[c] for c in codes if c in SUBSTRATES)
    return mf, sub


def related_section(area: dict, stats: dict) -> str:
    s = stats[area["id"]]
    mf, sub = family_names(s["fw"])
    lines = [
        RELATED_START,
        "## Related guidance",
        "",
        "Generated from [`data/areas.toml`](../data/areas.toml); the [OWASP mapping](../mapping.md) shows all areas together.",
        "",
    ]
    if area["top10"]:
        lines.append("- **OWASP Top 10:2025:** " + ", ".join(top10_link(c) for c in area["top10"]))
    if area["api"]:
        lines.append("- **OWASP API Security Top 10:2023:** " + ", ".join(api_link(c) for c in area["api"]))
    if area["clientside"]:
        lines.append("- **OWASP Client-Side Security Risks (candidate list):** "
                     + ", ".join(clientside_link(n) for n in area["clientside"]))
    if area["cicd"]:
        lines.append("- **OWASP Top 10 CI/CD Security Risks:** " + ", ".join(cicd_link(c) for c in area["cicd"]))
    if area["asvs"]:
        lines.append(f"- **ASVS {ASVS_VERSION}:** " + ", ".join(asvs_link(r) for r in area["asvs"]))
    if area["wstg"]:
        lines.append("- **OWASP WSTG:** " + ", ".join(wstg_link(c, short=False) for c in area["wstg"]))
    if area["cwe"]:
        lines.append("- **CWE:**")
        lines += [f"  - {cwe_link(n, named=True)}" for n in sorted(area["cwe"])]
    evidence = (f"- **Evidence base:** {len(s['primary'])} advisories assigned to this area in the "
                f"[ledger](../data/evidence.toml), from {len(mf)} metaframework families ({', '.join(mf)})")
    if sub:
        noun = "component" if len(sub) == 1 else "components"
        evidence += f" and {len(sub)} composed or upstream {noun} ({', '.join(sub)})"
    evidence += f"; {len(s['also'])} more illustrate it as a secondary area."
    lines += [evidence, RELATED_END]
    return "\n".join(lines)


def render_pages(model: dict, stats: dict) -> dict[pathlib.Path, str]:
    out = {}
    for area in model["areas"]:
        path = ROOT / area["page"]
        text = path.read_text(encoding="utf-8")
        start = text.index(RELATED_START)
        end = text.index(RELATED_END) + len(RELATED_END)
        out[path] = text[:start] + related_section(area, stats) + text[end:]
    return out


def render_checklist(model: dict) -> str:
    cited = model["cited"]
    lines = [
        "<!-- Generated by scripts/build-docs.py from data/checklist/*.toml. Do not edit by hand. -->",
        "",
        "# Verification Checklist",
        "",
        "Review checks for sites and applications built full-stack on metaframeworks. Each item narrows an existing "
        f"[OWASP ASVS {ASVS_VERSION}](https://github.com/OWASP/ASVS/tree/{ASVS_TAG}/5.0) requirement, "
        "[WSTG](https://owasp.org/www-project-web-security-testing-guide/) test, or API Security Top 10 risk to the "
        "places a metaframework hides it. It does not replace them: verify the referenced requirements in full, and "
        "use these items to find the framework-specific places they must hold.",
        "",
        "Items are not ranked. Select them by the features your application uses, listed under *Applies to*.",
        "",
        "**Checked by** says how an item can be verified:",
        "",
    ]
    for key, meaning in CHECKED_BY.items():
        lines.append(f"- `{key}`: {meaning}.")
    lines += ["", "| Area | Items |", "|---|---|"]
    for area in model["areas"]:
        items = model["checklist"].get(area["id"], [])
        anchor = re.sub(r"[^\w\- ]", "", f"{area['id']}: {area['title']}".lower()).replace(" ", "-")
        label = f"[{area['id']}](#{anchor})" if items else area["id"]
        lines.append(f"| {label}: {area['title']} | {len(items) or 'not yet written'} |")
    lines += ["", "To add or change items, see [data/README.md](data/README.md).", ""]

    for area in model["areas"]:
        items = model["checklist"].get(area["id"], [])
        if not items:
            continue
        lines += [f"## {area['id']}: {area['title']}", "",
                  f"Background, failure modes, and evidence: [{area['id']}]({area['page']}).", "",
                  "| ID | Check | Checked by | ASVS |", "|---|---|---|---|"]
        for item in items:
            lines.append(f"| [{item['id']}](#{item['id'].lower()}) | {item['title']} | "
                         f"{', '.join(item["checked_by"])} | {joined(item['asvs'], asvs_link)} |")
        lines.append("")
        for item in items:
            lines += [f"### {item['id']}", "", f"**{item['title']}**", "", flat(item["verify"]), "",
                      f"*Why it matters here:* {flat(item['why'])}", "",
                      f"- **Applies to:** {', '.join(item['applies_to'])}",
                      f"- **Checked by:** {', '.join(item["checked_by"])}"]
            if item["asvs"]:
                lines.append(f"- **ASVS {ASVS_VERSION}:** {', '.join(asvs_link(r) for r in item['asvs'])}")
            if item["wstg"]:
                lines.append("- **WSTG:** " + ", ".join(wstg_link(c, short=False) for c in item["wstg"]))
            if item["owasp"]:
                lines.append("- **API Security Top 10:** " + ", ".join(api_link(v.split(":")[0]) for v in item["owasp"]))
            if item["cwe"]:
                lines.append("- **CWE:** " + ", ".join(cwe_link(n) for n in item["cwe"]))
            if item["evidence"]:
                lines.append("- **Evidence:** " + ", ".join(f"[{e}]({cited[e]})" for e in item["evidence"]))
            else:
                lines.append("- **Evidence:** application-level pattern; no framework advisory cited")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_mapping(model: dict, stats: dict) -> str:
    areas = model["areas"]
    lines = [
        "<!-- Generated by scripts/build-docs.py from data/areas.toml and data/evidence.toml. Do not edit by hand. -->",
        "",
        "# Mapping to OWASP Guidance",
        "",
        "This page links each risk area in this guide to the related entries in other OWASP projects — the Top 10, "
        "the API Security Top 10, Client-Side Security Risks, the CI/CD Security Risks, ASVS, and the Web Security "
        "Testing Guide — and to CWE. Standards bodies often call such a table a *crosswalk*.",
        "",
        "The two sides are not competing lists. The other projects classify vulnerabilities by **what kind** they "
        "are — access control, injection, SSRF. This guide classifies them by **where** they hide in a metaframework "
        "application. A single finding has both, so the tables let a reader start from either side: from a risk area "
        "to the requirements and tests that apply to it, or from a familiar OWASP category to the places in a "
        "metaframework application where it tends to occur. Topics this guide deliberately leaves to other projects "
        "are listed in [Covered elsewhere](covered-elsewhere.md).",
        "",
        "## Areas against other OWASP lists",
        "",
        "| Area | Top 10:2025 | API Security 2023 | Client-Side (candidates) | CI/CD Top 10 |",
        "|---|---|---|---|---|",
    ]
    for a in areas:
        lines.append(
            f"| [{a['id']}]({a['page']}) | {joined(a['top10'], lambda c: top10_link(c, True))} | "
            f"{joined(a['api'], lambda c: api_link(c, True))} | "
            f"{joined(a['clientside'], lambda n: clientside_link(n, True))} | "
            f"{joined(a['cicd'], lambda c: cicd_link(c, True))} |"
        )
    lines += ["", "Read across a row to find the lists an area narrows; down a column to find which areas hold a "
              "list's risks in a metaframework application.", ""]

    lines += ["### Keys", "", "**OWASP Top 10:2025**", ""]
    used = sorted({c for a in areas for c in a["top10"]})
    lines += [f"- {top10_link(c)}" for c in used] + ["", "**OWASP API Security Top 10:2023**", ""]
    used = sorted({c for a in areas for c in a["api"]}, key=lambda c: int(c[3:]))
    lines += [f"- {api_link(c)}" for c in used]
    lines += ["", f"**[OWASP Client-Side Security Risks]({CLIENTSIDE_URL})** — the project's published candidate "
              "list, numbered here C1–C10. It is a single page, so these links lead to the list itself.", ""]
    used = sorted({c for a in areas for c in a["clientside"]})
    lines += [f"- {clientside_link(n)}" for n in used]
    lines += ["", "**OWASP Top 10 CI/CD Security Risks**", ""]
    used = sorted({c for a in areas for c in a["cicd"]})
    lines += [f"- {cicd_link(c)}" for c in used]

    lines += ["", f"## Areas against ASVS {ASVS_VERSION}, WSTG, and CWE", "",
              "| Area | ASVS requirements | WSTG tests | CWE |", "|---|---|---|---|"]
    for a in areas:
        lines.append(f"| [{a['id']}]({a['page']}) | {', '.join(asvs_link(r) for r in a['asvs'])} | "
                     f"{joined(a['wstg'], wstg_link)} | {joined(a['cwe'], cwe_link)} |")
    lines += ["", "Item-level mappings are in the [verification checklist](checklist.md).", ""]

    lines += ["## Evidence by area", "",
              "Counts come from the [evidence ledger](data/evidence.toml), which assigns every advisory linked "
              "anywhere in this guide to one primary area. *Families* counts distinct metaframeworks among primary "
              "evidence; composed and upstream components (Nitro, Hono, React, native libraries) are listed "
              "separately because they reach an application through a metaframework rather than as one.", "",
              "| Area | Primary | Secondary | Families | Composed or upstream |", "|---|---|---|---|---|"]
    for a in areas:
        s = stats[a["id"]]
        mf, sub = family_names(s["fw"])
        lines.append(f"| [{a['id']}]({a['page']}) | {len(s['primary'])} | {len(s['also'])} | "
                     f"{len(mf)}: {', '.join(mf)} | {', '.join(sub) or '—'} |")
    other = collections.Counter(e["area"] for e in model["ledger"].values() if e["area"] in NON_AREAS)
    lines += ["", "Ledger entries that are not evidence for an area: "
              + ", ".join(f"{other.get(k, 0)} {k}" for k in sorted(NON_AREAS)) + ". "
              "An `unclassified` entry is an advisory that fits no area; the [roadmap](roadmap.md#adding-or-changing-an-area) "
              "describes when such entries justify a new one.", ""]
    unclassified = sorted(k for k, e in model["ledger"].items() if e["area"] == "unclassified")
    if unclassified:
        lines += ["### Unclassified", ""] + [f"- [{k}]({model['cited'][k]})" for k in unclassified] + [""]
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if generated text is out of date")
    parser.add_argument("--json", action="store_true", help="print all data as JSON")
    args = parser.parse_args()

    model, errors = load()
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    if args.json:
        json.dump({"asvs_version": ASVS_VERSION, "areas": model["areas"], "checklist": model["checklist"],
                   "evidence": model["ledger"], "urls": model["cited"]}, sys.stdout, indent=2)
        print()
        return 0

    stats = evidence_stats(model)
    outputs = {CHECKLIST: render_checklist(model), MAPPING: render_mapping(model, stats)}
    outputs.update(render_pages(model, stats))

    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    items = sum(len(v) for v in model["checklist"].values())
    summary = (f"{len(model['areas'])} areas, {len(model['ledger'])} advisories in the ledger, "
               f"{items} checklist items")
    if args.check:
        if stale:
            for path in stale:
                print(f"out of date: {path.relative_to(ROOT)}", file=sys.stderr)
            print("run python3 scripts/build-docs.py", file=sys.stderr)
            return 1
        print(f"all generated text is current ({summary})")
        return 0

    for path in stale:
        path.write_text(outputs[path], encoding="utf-8")
    print(f"wrote {len(stale)} file(s); {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
