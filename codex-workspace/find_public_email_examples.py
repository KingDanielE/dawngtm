import csv
import html
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path


BASE = Path(__file__).resolve().parent
UNRESOLVED = BASE / "unresolved-email-organizations-summary.csv"
SOURCE = BASE / "Complete-doctors-israel-list.csv"
OUTPUT = BASE / "public-email-examples-by-organization.csv"

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
EMAIL_RE = re.compile(r"(?<![\w.+-])([A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,})(?![\w.-])", re.I)
GENERIC_LOCAL_RE = re.compile(
    r"^(info|contact|office|admin|support|service|services|help|mail|webmaster|"
    r"newsletter|noreply|no-reply|do-not-reply|jobs|hr|career|careers|"
    r"appointments|appointment|clinic|clinics|secretary|public|inquiries|"
    r"marketing|sales|billing|finance|donations|research|pr|media)$",
    re.I,
)


def fetch(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read(750_000)
        ctype = resp.headers.get("content-type", "")
    charset = "utf-8"
    m = re.search(r"charset=([\w.-]+)", ctype)
    if m:
        charset = m.group(1)
    try:
        return raw.decode(charset, errors="ignore")
    except LookupError:
        return raw.decode("utf-8", errors="ignore")


def normalize_text(value):
    value = html.unescape(value or "")
    value = re.sub(r"<script\b.*?</script>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<style\b.*?</style>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def tokens(value):
    value = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode("ascii")
    return [t for t in re.findall(r"[a-z0-9]+", value.lower()) if len(t) > 2]


def org_match_score(org, text, url):
    haystack = (text + " " + url).lower()
    toks = tokens(org)
    if not toks:
        return 0
    hits = sum(1 for t in set(toks) if t in haystack)
    return hits / max(1, len(set(toks)))


def is_generic(email):
    local = email.split("@", 1)[0].lower()
    local_base = re.sub(r"[\W_]+", "", local)
    return bool(GENERIC_LOCAL_RE.match(local) or GENERIC_LOCAL_RE.match(local_base))


def nearby_context(text, email):
    idx = text.lower().find(email.lower())
    if idx < 0:
        return ""
    start = max(0, idx - 120)
    end = min(len(text), idx + len(email) + 120)
    return text[start:end]


def bing_results(query, max_results=8):
    url = "https://www.bing.com/search?" + urllib.parse.urlencode({"q": query, "count": str(max_results)})
    page = fetch(url)
    found = []
    for m in re.finditer(r'<a href="(https?://[^"]+)"', page):
        href = html.unescape(m.group(1))
        if "bing.com" in urllib.parse.urlparse(href).netloc:
            continue
        if href not in found:
            found.append(href)
        if len(found) >= max_results:
            break
    return found


def read_inputs():
    unresolved = list(csv.DictReader(UNRESOLVED.open(newline="", encoding="utf-8-sig")))
    source_rows = list(csv.DictReader(SOURCE.open(newline="", encoding="utf-8-sig")))
    websites = defaultdict(set)
    for row in source_rows:
        org = (row.get("Company Name for Emails") or row.get("Company Name") or "").strip()
        site = (row.get("Website") or "").strip()
        if org and site:
            websites[org].add(site)
    return unresolved, websites


def candidate_queries(org, websites):
    qs = [
        f'"{org}" email',
        f'"{org}" "@"',
        f'"{org}" doctor email',
    ]
    for site in list(websites.get(org, []))[:2]:
        host = urllib.parse.urlparse(site).netloc.replace("www.", "")
        if host:
            qs.append(f'"{org}" "@{host}"')
            qs.append(f'site:{host} email "{org}"')
    return qs


def find_for_org(org, websites):
    visited = set()
    for query in candidate_queries(org, websites):
        try:
            urls = bing_results(query)
        except Exception:
            continue
        for url in urls:
            if url in visited:
                continue
            visited.add(url)
            try:
                page = fetch(url)
            except Exception:
                continue
            text = normalize_text(page)
            if org_match_score(org, text, url) < 0.25:
                continue
            emails = []
            for email in EMAIL_RE.findall(page):
                email = email.strip(".,;:()[]{}<>").lower()
                if is_generic(email):
                    continue
                if email.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".css", ".js")):
                    continue
                if email not in emails:
                    emails.append(email)
            if emails:
                email = emails[0]
                return {
                    "Example Email": email,
                    "Email Domain": email.split("@", 1)[1],
                    "Source URL": url,
                    "Search Query": query,
                    "Evidence Context": nearby_context(text, email),
                }
        time.sleep(0.4)
    return None


def main():
    unresolved, websites = read_inputs()
    records = []
    for i, row in enumerate(unresolved, start=1):
        org = row["Organization"].strip()
        result = find_for_org(org, websites)
        out = {
            "Organization": org,
            "Category": row["Category"],
            "Unresolved Rows": row["Unresolved Rows"],
            "Example Email": "",
            "Email Domain": "",
            "Source URL": "",
            "Search Query": "",
            "Evidence Context": "",
            "Status": "Not found",
        }
        if result:
            out.update(result)
            out["Status"] = "Found public non-generic email"
        records.append(out)
        print(f"{i}/{len(unresolved)} {org}: {out['Status']}")

    fields = [
        "Organization",
        "Category",
        "Unresolved Rows",
        "Status",
        "Example Email",
        "Email Domain",
        "Source URL",
        "Search Query",
        "Evidence Context",
    ]
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
