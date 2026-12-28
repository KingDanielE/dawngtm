import csv
import re
import unicodedata
from pathlib import Path


BASE = Path(__file__).resolve().parent
INPUT = BASE / "Complete-doctors-israel-list-final-enriched-emails.csv"
OUTPUT = BASE / "Complete-doctors-israel-list-final-enriched-emails-hebrew-names.csv"


COMMON_NAMES = {
    "aaron": "אהרן",
    "abbas": "עבאס",
    "abed": "עבד",
    "abd": "עבד",
    "abdalla": "עבדאללה",
    "abdallah": "עבדאללה",
    "abdullah": "עבדאללה",
    "abraham": "אברהם",
    "adam": "אדם",
    "adi": "עדי",
    "adina": "עדינה",
    "aharon": "אהרן",
    "ahmad": "אחמד",
    "ahmed": "אחמד",
    "aiman": "איימן",
    "alex": "אלכס",
    "alexander": "אלכסנדר",
    "alon": "אלון",
    "amir": "אמיר",
    "amit": "עמית",
    "anan": "ענאן",
    "andrey": "אנדריי",
    "anna": "אנה",
    "arik": "אריק",
    "ariel": "אריאל",
    "avi": "אבי",
    "avraham": "אברהם",
    "aviv": "אביב",
    "ayala": "איילה",
    "ayelet": "איילת",
    "barak": "ברק",
    "ben": "בן",
    "betty": "בטי",
    "bob": "בוב",
    "boris": "בוריס",
    "chen": "חן",
    "dalia": "דליה",
    "dan": "דן",
    "dana": "דנה",
    "daniel": "דניאל",
    "david": "דוד",
    "dave": "דייב",
    "dina": "דינה",
    "dov": "דב",
    "dror": "דרור",
    "edan": "עידן",
    "eden": "עדן",
    "eli": "אלי",
    "eliahu": "אליהו",
    "elias": "אליאס",
    "eliezer": "אליעזר",
    "eliyahu": "אליהו",
    "erez": "ארז",
    "eran": "ערן",
    "erez": "ארז",
    "eyal": "אייל",
    "farida": "פרידה",
    "firas": "פיראס",
    "gabriel": "גבריאל",
    "gabriella": "גבריאלה",
    "gadi": "גדי",
    "gal": "גל",
    "gil": "גיל",
    "gillian": "גיליאן",
    "haim": "חיים",
    "hala": "האלה",
    "hana": "חנה",
    "hanna": "חנה",
    "hila": "הילה",
    "igor": "איגור",
    "ilan": "אילן",
    "inna": "אינה",
    "isaac": "יצחק",
    "itzhak": "יצחק",
    "itzik": "איציק",
    "jacob": "יעקב",
    "jad": "ג'אד",
    "jerry": "ג'רי",
    "joel": "יואל",
    "jonathan": "יונתן",
    "joseph": "יוסף",
    "katerina": "קטרינה",
    "khaled": "חאלד",
    "leah": "לאה",
    "liat": "ליאת",
    "lilach": "לילך",
    "limor": "לימור",
    "mahmoud": "מחמוד",
    "mahmud": "מחמוד",
    "maha": "מהא",
    "majdi": "מג'די",
    "majd": "מג'ד",
    "malek": "מאלק",
    "marah": "מראח",
    "maria": "מריה",
    "michael": "מיכאל",
    "michal": "מיכל",
    "moshe": "משה",
    "muhammad": "מוחמד",
    "mohammad": "מוחמד",
    "mohammed": "מוחמד",
    "nadav": "נדב",
    "natalie": "נטלי",
    "nathan": "נתן",
    "nir": "ניר",
    "noa": "נועה",
    "noam": "נועם",
    "nurit": "נורית",
    "ofir": "אופיר",
    "ofri": "עופרי",
    "omer": "עומר",
    "ori": "אורי",
    "oren": "אורן",
    "orly": "אורלי",
    "osama": "אוסאמה",
    "pavel": "פאבל",
    "rachel": "רחל",
    "rafael": "רפאל",
    "rajaa": "רג'אא",
    "rami": "רמי",
    "ran": "רן",
    "reuven": "ראובן",
    "ron": "רון",
    "roy": "רועי",
    "sagi": "שגיא",
    "saeed": "סעיד",
    "saleh": "סאלח",
    "sara": "שרה",
    "shai": "שי",
    "shay": "שי",
    "shimon": "שמעון",
    "shimshon": "שמשון",
    "silvia": "סילביה",
    "tali": "טלי",
    "tamar": "תמר",
    "tal": "טל",
    "tomer": "תומר",
    "walid": "וליד",
    "ward": "ורד",
    "yael": "יעל",
    "yair": "יאיר",
    "yariv": "יריב",
    "yehuda": "יהודה",
    "yoav": "יואב",
    "yochanan": "יוחנן",
    "yochay": "יוחאי",
    "yossi": "יוסי",
    "yosef": "יוסף",
    "yotam": "יותם",
    "yulia": "יוליה",
    "ziv": "זיו",
}


COMMON_LAST_NAMES = {
    "adler": "אדלר",
    "assy": "אסי",
    "elimeleh": "אלימלך",
    "elimelech": "אלימלך",
    "gafanovich": "גפנוביץ'",
    "gammer": "גמר",
    "katz": "כץ",
    "lavi": "לביא",
    "limor": "לימור",
    "malatskey": "מלצקי",
    "markovich": "מרקוביץ'",
    "nassar": "נסאר",
    "oren": "אורן",
    "peled": "פלד",
    "raviv": "רביב",
    "rogalsky": "רוגלסקי",
    "shalman": "שלמן",
    "tyszler": "טיסלר",
}


PARTICLES = {
    "abu": "אבו",
    "al": "אל",
    "el": "אל",
    "ben": "בן",
    "bar": "בר",
    "ibn": "אבן",
    "de": "דה",
    "da": "דה",
    "van": "ואן",
    "von": "פון",
}


PATTERNS = [
    ("ovich", "וביץ'"),
    ("evich", "ביץ'"),
    ("vich", "ביץ'"),
    ("witz", "וויץ"),
    ("vitz", "ביץ"),
    ("tsch", "צ'"),
    ("sch", "ש"),
    ("sh", "ש"),
    ("ch", "ח"),
    ("kh", "ח"),
    ("tz", "צ"),
    ("ts", "צ"),
    ("zh", "ז'"),
    ("ph", "פ"),
    ("th", "ת"),
    ("ck", "ק"),
    ("qu", "קוו"),
    ("oo", "ו"),
    ("ou", "ו"),
    ("ee", "י"),
    ("ea", "י"),
    ("ei", "יי"),
    ("ey", "יי"),
    ("ay", "יי"),
    ("ai", "אי"),
    ("oy", "וי"),
    ("ya", "יה"),
    ("ye", "יה"),
    ("yo", "יו"),
    ("yu", "יו"),
    ("ia", "יה"),
    ("ie", "י"),
    ("io", "יו"),
]


LETTERS = {
    "a": "א",
    "b": "ב",
    "c": "ק",
    "d": "ד",
    "e": "",
    "f": "פ",
    "g": "ג",
    "h": "ה",
    "i": "י",
    "j": "ג'",
    "k": "ק",
    "l": "ל",
    "m": "מ",
    "n": "נ",
    "o": "ו",
    "p": "פ",
    "q": "ק",
    "r": "ר",
    "s": "ס",
    "t": "ט",
    "u": "ו",
    "v": "ב",
    "w": "ו",
    "x": "קס",
    "y": "י",
    "z": "ז",
}


FINAL_FORMS = {
    "כ": "ך",
    "מ": "ם",
    "נ": "ן",
    "פ": "ף",
    "צ": "ץ",
}


def normalize_token(value):
    return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()


def has_hebrew(value):
    return bool(re.search(r"[\u0590-\u05ff]", value or ""))


def apply_final_form(value):
    if not value:
        return value
    return value[:-1] + FINAL_FORMS.get(value[-1], value[-1])


def transliterate_token(token, is_first_name=False):
    if not token:
        return ""
    if has_hebrew(token):
        return token

    clean = normalize_token(token)
    clean = re.sub(r"[^a-z0-9]", "", clean)
    if not clean:
        return token

    if clean in COMMON_NAMES:
        return COMMON_NAMES[clean]
    if not is_first_name and clean in COMMON_LAST_NAMES:
        return COMMON_LAST_NAMES[clean]
    if clean in PARTICLES:
        return PARTICLES[clean]

    out = []
    i = 0
    previous = ""
    while i < len(clean):
        matched = False

        # Soft C/G before front vowels.
        if clean[i] == "c" and i + 1 < len(clean) and clean[i + 1] in "eiy":
            out.append("ס")
            i += 1
            matched = True
        elif clean[i] == "g" and i + 1 < len(clean) and clean[i + 1] in "eiy":
            out.append("ג'")
            i += 1
            matched = True

        if matched:
            previous = out[-1]
            continue

        for latin, hebrew in PATTERNS:
            if clean.startswith(latin, i):
                out.append(hebrew)
                i += len(latin)
                previous = hebrew
                matched = True
                break

        if matched:
            continue

        char = clean[i]
        hebrew = LETTERS.get(char, char)

        if i == 0:
            if char in {"e", "a"}:
                hebrew = "א"
            elif char in {"o", "u"}:
                hebrew = "או"

        # Reduce repeated consonants and omit weak internal e/a where Hebrew
        # spelling usually does not carry the vowel.
        if hebrew and hebrew != previous:
            if char == "a" and i not in (0, len(clean) - 1):
                next_char = clean[i + 1] if i + 1 < len(clean) else ""
                prev_char = clean[i - 1] if i > 0 else ""
                if prev_char not in "aeiouy" and next_char not in "aeiouy":
                    hebrew = ""
            out.append(hebrew)
            previous = hebrew

        i += 1

    result = "".join(out)
    if not is_first_name:
        result = apply_final_form(result)
    return result


def transliterate_name(value, is_first_name=False):
    value = (value or "").strip()
    if not value:
        return ""
    if has_hebrew(value):
        return value

    pieces = re.split(r"([ \-'])", value)
    converted = []
    for piece in pieces:
        if piece in {" ", "-", "'"}:
            converted.append(piece)
        else:
            converted.append(transliterate_token(piece, is_first_name=is_first_name))
    return "".join(converted).strip()


def main():
    with INPUT.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    for required in ("First Name", "Last Name"):
        if required not in fieldnames:
            raise ValueError(f"Missing required column: {required}")

    new_fields = []
    for field in fieldnames:
        new_fields.append(field)
        if field == "Last Name":
            new_fields.extend(["First Name Hebrew", "Last Name Hebrew"])

    for row in rows:
        row["First Name Hebrew"] = transliterate_name(row.get("First Name"), is_first_name=True)
        row["Last Name Hebrew"] = transliterate_name(row.get("Last Name"), is_first_name=False)

    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=new_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"output={OUTPUT}")
    print(f"rows={len(rows)}")
    print(f"columns={len(new_fields)}")


if __name__ == "__main__":
    main()
