import csv
import re
import unicodedata
from collections import Counter
from pathlib import Path


BASE = Path(__file__).resolve().parent
INPUT = BASE / "Complete-doctors-israel-list-with-web-format-emails.csv"
OUTPUT = BASE / "Complete-doctors-israel-list-final-enriched-emails.csv"
SUMMARY = BASE / "final-enriched-email-summary.csv"


def name_parts(value):
    value = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode("ascii")
    return re.findall(r"[a-z0-9]+", value.lower())


def joined(value, sep=""):
    return sep.join(name_parts(value))


def local_part(rule, first, last):
    f = joined(first)
    l = joined(last)
    l_dot = joined(last, ".")
    l_hyphen = joined(last, "-")

    # Avoid manufacturing addresses from initials-only or missing names.
    if len(f) < 2 or len(l) < 2:
        return ""

    if rule == "first.last":
        return f"{f}.{l_hyphen or l_dot or l}"
    if rule == "last-first":
        return f"{l_hyphen or l}-{f}"
    if rule == "lastfirstinitial":
        return f"{l}{f[:1]}"
    if rule == "firstlast":
        return f"{f}{l}"
    if rule == "first_last":
        return f"{f}_{l}"
    if rule == "firstinitiallast":
        return f"{f[:1]}{l}"
    return ""


# These rules come from missing-email-format-research.csv. Lower-confidence
# rules are still marked explicitly as unverified in the output.
RULES = {
    "Hadassah Medical Center": {
        "rule": "last-first",
        "domain": "hadassah.org.il",
        "source_org": "Hadassah Medical Center",
        "source_url": "https://www.signalhire.com/companies/hadassah-medical-center/email-format",
        "confidence": "Web-format inferred - conflicting source",
    },
    "Terem": {
        "rule": "first_last",
        "domain": "terem.com",
        "source_org": "Terem",
        "source_url": "https://www.signalhire.com/companies/terem/email-format",
        "confidence": "Web-format inferred",
    },
    "Hospital for Special Surgery": {
        "rule": "lastfirstinitial",
        "domain": "hss.edu",
        "source_org": "Hospital for Special Surgery",
        "source_url": "https://leadiq.com/c/hospital-for-special-surgery/5a1d850b24000024005fa8c5/email-format",
        "confidence": "Web-format inferred",
    },
    "Tzafon Medical Center": {
        "rule": "firstlast",
        "domain": "tzmc.gov.il",
        "source_org": "Tzafon Medical Center",
        "source_url": "https://prospeo.io/c/tzafon-medical-center",
        "confidence": "Web-format inferred",
    },
    "Poria": {
        "rule": "firstlast",
        "domain": "tzmc.gov.il",
        "source_org": "Tzafon Medical Center / Poria",
        "source_url": "https://prospeo.io/c/tzafon-medical-center",
        "confidence": "Web-format inferred",
    },
    "Ben-Gurion University of the Negev": {
        "rule": "first.last",
        "domain": "bgu.ac.il",
        "source_org": "Ben-Gurion University of the Negev",
        "source_url": "https://leadiq.com/c/ben-gurion-university-of-the-negev/5a1d8ae9240000240065700e/email-format",
        "confidence": "Web-format inferred",
    },
    "Bar-Ilan University": {
        "rule": "first.last",
        "domain": "biu.ac.il",
        "source_org": "Bar-Ilan University",
        "source_url": "https://leadiq.com/c/bar-ilan-university/5a1d8abc240000240064d4f7/email-format",
        "confidence": "Web-format inferred",
    },
    "Ariel University": {
        "rule": "firstlast",
        "domain": "ariel.ac.il",
        "source_org": "Ariel University",
        "source_url": "https://prospeo.io/c/ariel-university",
        "confidence": "Web-format inferred",
    },
    "Al-Quds University": {
        "rule": "first.last",
        "domain": "alquds.edu",
        "source_org": "Al-Quds University",
        "source_url": "https://www.signalhire.com/companies/al-quds-university/email-format",
        "confidence": "Web-format inferred",
    },
    "An Najah National University": {
        "rule": "first.last",
        "domain": "najah.edu",
        "source_org": "An Najah National University",
        "source_url": "https://prospeo.io/c/an-najah-national-university-nablus",
        "confidence": "Web-format inferred",
    },
    "Ministry of Education": {
        "rule": "firstinitiallast",
        "domain": "education.gov.il",
        "source_org": "Ministry of Education Israel",
        "source_url": "https://www.signalhire.com/companies/ministry-of-education-israel/email-format",
        "confidence": "Web-format inferred",
    },
}


def main():
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames

    filled_by_org = Counter()
    skipped_by_org = Counter()

    for row in rows:
        if (row.get("Email") or "").strip():
            continue

        org = (row.get("Company Name for Emails") or row.get("Company Name") or "").strip()
        rule_info = RULES.get(org)
        if not rule_info:
            skipped_by_org[org] += 1
            continue

        local = local_part(rule_info["rule"], row.get("First Name"), row.get("Last Name"))
        if not local:
            skipped_by_org[org] += 1
            continue

        row["Email"] = f"{local}@{rule_info['domain']}".lower()
        row["Email Status"] = "Inferred from researched web format - unverified"
        row["Primary Email Source"] = (
            f"Codex inferred using {rule_info['source_org']} email format: {rule_info['rule']}"
        )
        row["Primary Email Verification Source"] = rule_info["source_url"]
        row["Email Confidence"] = rule_info["confidence"]
        row["Primary Email Catch-all Status"] = "Unknown"
        row["Primary Email Last Verified At"] = ""
        filled_by_org[org] += 1

    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    with SUMMARY.open("w", newline="", encoding="utf-8-sig") as f:
        fields = [
            "Organization",
            "Rule",
            "Domain",
            "Source Organization",
            "Source URL",
            "Email Confidence",
            "Filled Rows",
            "Skipped Remaining Rows",
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for org, count in filled_by_org.most_common():
            rule_info = RULES[org]
            writer.writerow({
                "Organization": org,
                "Rule": rule_info["rule"],
                "Domain": rule_info["domain"],
                "Source Organization": rule_info["source_org"],
                "Source URL": rule_info["source_url"],
                "Email Confidence": rule_info["confidence"],
                "Filled Rows": count,
                "Skipped Remaining Rows": skipped_by_org.get(org, 0),
            })

    remaining = sum(1 for row in rows if not (row.get("Email") or "").strip())
    print(f"output={OUTPUT}")
    print(f"summary={SUMMARY}")
    print(f"newly_filled={sum(filled_by_org.values())}")
    print(f"remaining_blanks={remaining}")
    print(f"organizations_filled={len(filled_by_org)}")


if __name__ == "__main__":
    main()
