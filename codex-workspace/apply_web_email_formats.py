import csv
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


BASE = Path(__file__).resolve().parent
INPUT = BASE / "Complete-doctors-israel-list-with-inferred-emails.csv"
OUTPUT = BASE / "Complete-doctors-israel-list-with-web-format-emails.csv"
SUMMARY = BASE / "web-format-email-fill-summary.csv"


def name_parts(value):
    value = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode("ascii")
    return re.findall(r"[a-z0-9]+", value.lower())


def joined(value, sep=""):
    return sep.join(name_parts(value))


def last_initials(value):
    return "".join(p[:1] for p in name_parts(value) if p)


def local_part(rule, first, last):
    f = joined(first)
    l = joined(last)
    l_hyphen = joined(last, "-")
    if not f or not l:
        return ""

    if rule == "first.last":
        return f"{f}.{l_hyphen or l}"
    if rule == "last_first":
        return f"{l}_{f}"
    if rule == "last_firstinitial":
        return f"{l}_{f[:1]}"
    if rule == "lastfirstinitial":
        return f"{l}{f[:1]}"
    if rule == "firstlastinitial":
        return f"{f}{l[:1]}"
    if rule == "first_lastinitial":
        return f"{f}_{l[:1]}"
    if rule == "firstinitiallast":
        return f"{f[:1]}{l}"
    if rule == "firstlast":
        return f"{f}{l}"
    if rule == "first_last2":
        return f"{f}{l[:2]}"
    if rule == "last":
        return l
    if rule == "first_last_initials":
        return f"{f}{last_initials(last)}"
    return ""


RULES = {
    "Maccabi Health care Services": ("last_firstinitial", "mac.org.il", "Maccabi Healthcare Services", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4158396/"),
    "Macabi": ("last_firstinitial", "mac.org.il", "Maccabi Healthcare Services", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4158396/"),
    "מכבי שירותי בריאות": ("last_firstinitial", "mac.org.il", "Maccabi Healthcare Services", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4158396/"),

    "Beilinson": ("last_first", "clalit.org.il", "Beilinson / Rabin Medical Center", "https://hospitals.clalit.co.il/rabin/en/departments/cardiothoracic_surgery/Pages/cardiothoracic_surgery_beilinson.aspx"),
    "Beilinson Innovation": ("last_first", "clalit.org.il", "Beilinson / Rabin Medical Center", "https://hospitals.clalit.co.il/rabin/en/departments/cardiothoracic_surgery/Pages/cardiothoracic_surgery_beilinson.aspx"),

    "Wolfson Medical Center": ("last", "wmc.gov.il", "Wolfson Medical Center", "https://pubmed.ncbi.nlm.nih.gov/41297106/"),
    "Hadassa Medical centers the hebrew university jerusalem": ("firstlastinitial", "hadassah.org.il", "Hadassah Medical Center", "https://pubmed.ncbi.nlm.nih.gov/38412918/"),
    "Hadassah": ("firstlastinitial", "hadassah.org.il", "Hadassah Medical Center", "https://pubmed.ncbi.nlm.nih.gov/38412918/"),
    "Hadassah Hospital": ("firstlastinitial", "hadassah.org.il", "Hadassah Medical Center", "https://pubmed.ncbi.nlm.nih.gov/38412918/"),
    "Soroka Medical Center": ("lastfirstinitial", "clalit.org.il", "Soroka Medical Center", "https://pubmed.ncbi.nlm.nih.gov/34716061/"),
    "Carmel Medical Center": ("last_first", "clalit.org.il", "Carmel Medical Center", "https://www.weizmann.ac.il/cytokine/michal-rahat"),
    "carmel": ("last_first", "clalit.org.il", "Carmel Medical Center", "https://www.weizmann.ac.il/cytokine/michal-rahat"),
    "HYMC ISRAEL": ("firstlastinitial", "hy.health.gov.il", "Hillel Yaffe Medical Center", "https://clinicaltrials.gov/study/NCT03017157"),
    "hillel yafe medical center&private clinic in tel aviv": ("firstlastinitial", "hy.health.gov.il", "Hillel Yaffe Medical Center", "https://clinicaltrials.gov/study/NCT03017157"),
    "Ministry of Health Israel": ("first.last", "moh.gov.il", "Ministry of Health Israel", "https://pubmed.ncbi.nlm.nih.gov/32069745/"),
    "Ministery of Health": ("first.last", "moh.gov.il", "Ministry of Health Israel", "https://pubmed.ncbi.nlm.nih.gov/32069745/"),
    "Shamir Medical Center": ("first_last2", "shamir.gov.il", "Shamir Medical Center", "https://pubmed.ncbi.nlm.nih.gov/31901127/"),
    "Assaf HaRofeh Medical Center": ("first_last2", "shamir.gov.il", "Shamir Medical Center", "https://pubmed.ncbi.nlm.nih.gov/31901127/"),
    "Assuta Hospital Ramat HaHayal": ("first_last2", "shamir.gov.il", "Shamir Medical Center", "https://pubmed.ncbi.nlm.nih.gov/31901127/"),
    "Kaplan Medical Center": ("first_last2", "clalit.org.il", "Kaplan Medical Center", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12844243/"),
    "KAPLAN GENERAL HOSPITAL": ("first_last2", "clalit.org.il", "Kaplan Medical Center", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12844243/"),
    "Schneider Children's Medical Center of Israel": ("firstinitiallast", "clalit.org.il", "Schneider Children's Medical Center of Israel", "https://pubmed.ncbi.nlm.nih.gov/15521675/"),
    "Schneider Regional Medical Center": ("firstinitiallast", "clalit.org.il", "Schneider Children's Medical Center of Israel", "https://pubmed.ncbi.nlm.nih.gov/15521675/"),
    "Schneiders Childrens Hospital": ("firstinitiallast", "clalit.org.il", "Schneider Children's Medical Center of Israel", "https://pubmed.ncbi.nlm.nih.gov/15521675/"),
    "Sheba Medical Center": ("first.last", "sheba.health.gov.il", "Sheba Medical Center", "https://pubmed.ncbi.nlm.nih.gov/35961830/"),
    "Emek Medical Center": ("firstlast", "clalit.org.il", "Emek Medical Center", "https://pubmed.ncbi.nlm.nih.gov/42120689/"),
    "Meir": ("firstlast", "clalit.org.il", "Emek Medical Center", "https://pubmed.ncbi.nlm.nih.gov/42120689/"),
    "Mayanei Hayeshua Medical Center": ("firstlastinitial", "mhmc.co.il", "Mayanei Hayeshua Medical Center", "https://pubmed.ncbi.nlm.nih.gov/42259434/"),
    "MHMC": ("firstlastinitial", "mhmc.co.il", "Mayanei Hayeshua Medical Center", "https://pubmed.ncbi.nlm.nih.gov/42259434/"),
    "Samson Assuta Ashdod Public Hospital": ("firstlastinitial", "assuta.co.il", "Samson Assuta Ashdod Public Hospital", "https://pubmed.ncbi.nlm.nih.gov/39358057/"),
    "Clalit Health Services": ("firstlastinitial", "clalit.org.il", "Clalit Health Services", "https://pmc.ncbi.nlm.nih.gov/articles/PMC13074005/"),
    "קופת חולים כללית מרכז": ("firstlastinitial", "clalit.org.il", "Clalit Health Services", "https://pmc.ncbi.nlm.nih.gov/articles/PMC13074005/"),
    "kupat holim": ("firstlastinitial", "clalit.org.il", "Clalit Health Services", "https://pmc.ncbi.nlm.nih.gov/articles/PMC13074005/"),
    "Tel Aviv Medical Center": ("firstlastinitial", "tlvmc.gov.il", "Tel Aviv Medical Center", "https://pubmed.ncbi.nlm.nih.gov/31988018/"),
    "Tel Aviv Sourasky Medical Center's Dana-Dwek Children's Hospital": ("firstlastinitial", "tlvmc.gov.il", "Tel Aviv Medical Center", "https://pubmed.ncbi.nlm.nih.gov/31988018/"),
    "Meuhedet Health Services": ("first_lastinitial", "meuhedet.co.il", "Meuhedet Health Services", "https://pubmed.ncbi.nlm.nih.gov/36174365/"),
    "Meuchedet Sick fund": ("first_lastinitial", "meuhedet.co.il", "Meuhedet Health Services", "https://pubmed.ncbi.nlm.nih.gov/36174365/"),
    "Shaare Zedek Medical Center Jerusalem": ("firstinitiallast", "szmc.org.il", "Shaare Zedek Medical Center Jerusalem", "https://pubmed.ncbi.nlm.nih.gov/40816062/"),
    "Laniado Hospital": ("firstinitiallast", "laniado.org.il", "Laniado Hospital", "https://pubmed.ncbi.nlm.nih.gov/35926665/"),
    "Tel Aviv University": ("first_last_initials", "tauex.tau.ac.il", "Tel Aviv University", "https://cbrc.tau.ac.il/We-are-CBRC"),

    # These were format-only sources, not public individual examples.
    "013 Netvision": ("last", "netvision.net.il", "013 Netvision format source", "https://leadiq.com/c/013-netvision/5a1d962a2300005e0084cd3e/email-format"),
    "Terem": ("first_last", "terem.com", "Terem format source", "https://www.signalhire.com/companies/terem/email-format"),
}


def main():
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames

    filled_by_org = Counter()
    skipped_by_org = Counter()
    generated = set()

    for row in rows:
        if (row.get("Email") or "").strip():
            continue
        org = (row.get("Company Name for Emails") or row.get("Company Name") or "").strip()
        rule_info = RULES.get(org)
        if not rule_info:
            skipped_by_org[org] += 1
            continue

        rule, domain, source_org, source_url = rule_info
        local = local_part(rule, row.get("First Name"), row.get("Last Name"))
        if not local:
            skipped_by_org[org] += 1
            continue

        email = f"{local}@{domain}".lower()
        row["Email"] = email
        row["Email Status"] = "Inferred from web-sourced format - unverified"
        row["Primary Email Source"] = f"Codex inferred using {source_org} public email format: {rule}"
        row["Primary Email Verification Source"] = source_url
        row["Email Confidence"] = "Web-format inferred"
        row["Primary Email Catch-all Status"] = "Unknown"
        row["Primary Email Last Verified At"] = ""
        filled_by_org[org] += 1
        generated.add(email)

    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    with SUMMARY.open("w", newline="", encoding="utf-8-sig") as f:
        fields = ["Organization", "Rule", "Domain", "Source Organization", "Source URL", "Filled Rows", "Skipped Remaining Rows"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for org, count in filled_by_org.most_common():
            rule, domain, source_org, source_url = RULES[org]
            writer.writerow({
                "Organization": org,
                "Rule": rule,
                "Domain": domain,
                "Source Organization": source_org,
                "Source URL": source_url,
                "Filled Rows": count,
                "Skipped Remaining Rows": skipped_by_org.get(org, 0),
            })

    remaining = sum(1 for r in rows if not (r.get("Email") or "").strip())
    print(f"output={OUTPUT}")
    print(f"summary={SUMMARY}")
    print(f"newly_filled={sum(filled_by_org.values())}")
    print(f"remaining_blanks={remaining}")
    print(f"organizations_filled={len(filled_by_org)}")
    print(f"duplicate_generated_emails={sum(n - 1 for n in Counter(generated).values() if n > 1)}")


if __name__ == "__main__":
    main()
