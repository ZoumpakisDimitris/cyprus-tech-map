"""Cyprus Registrar of Companies open data: download, load, classify.

Source: data.gov.cy dataset 1026 (CC BY 4.0). Files are versioned by name on data.gov.cy;
if a download 404s, check https://www.data.gov.cy/en/dataset/1026 and update FILES.

Privacy rule for this project: the officials file is read only to compute aggregate counts
(number of directors, whether every director is a mass-nominee firm). No person's name is
ever written to an output.
"""
import csv, os, re, collections, shutil, urllib.request

BASE = "https://www.data.gov.cy/sites/default/files/"
FILES = {"organisations": "organisations_103.csv", "offices": "registered_office_102.csv", "officials": "organisation_officials_89.csv"}
TYPE = {"C": "Company", "B": "Business name", "O": "Foreign company branch"}

STATUS = {  # Greek registry status -> (English, class)
    "Εγγεγραμμένη": ("Active", "active"),
    "Στάληκε επιστολή Υπενθύμισης": ("Strike-off reminder letter sent", "at_risk"),
    "Δημοσιεύτηκε η Τρίμηνη": ("Strike-off notice published", "at_risk"),
    "Υπο Διαχείριση": ("Under administration", "at_risk"),
    "Εκούσια Εκκαθάριση από Μετόχους": ("In members' voluntary liquidation", "winding_up"),
    "Εκούσια Εκκαθάριση από Πιστωτές": ("In creditors' voluntary liquidation", "winding_up"),
    "Εκκαθάριση με Διάταγμα Δικαστηρίου": ("Court-ordered liquidation", "winding_up"),
    "Διαγραμμένη": ("Struck off", "closed"),
    "Διάλυση λόγω Ολοκλήρωσης Εκούσιας Εκκαθάρισης": ("Dissolved (voluntary liquidation)", "closed"),
    "Διάλυση λόγω Ολοκλήρωσης Εκκαθάρισης": ("Dissolved (liquidation completed)", "closed"),
    "Διαλύθηκε λόγω συγχώνευσης": ("Dissolved (merger)", "closed"),
}

# Tech keywords in registered names. STRONG defines "tech-named"; WEAK widens the candidate net.
STRONG = re.compile(r"SOFT|TECHNOLOG|DIGITAL|CYBER|CLOUD|\bDATA\b|COMPUTER|INFORMATIC|TELECOM|NETWORK|FINTECH|BLOCKCHAIN|CRYPTO|\bGAMES?\b|GAMING|GAMEDEV|\bAPPS?\b|\bWEB\b|INTERNET|HOSTING|ROBOTIC|\bA\.?I\.?\b|\bIT\b|\bICT\b|ELECTRONIC|INFOTECH|DEVELOPERS? STUDIO|ΛΟΓΙΣΜΙΚ|ΠΛΗΡΟΦΟΡΙΚ|ΨΗΦΙΑΚ|ΤΕΧΝΟΛΟΓ|ΗΛΕΚΤΡΟΝΙΚ|ΔΙΚΤΥ|ΥΠΟΛΟΓΙΣΤ")
WEAK = re.compile(r"TECH|SYSTEMS|\bLABS?\b|\bCODE|\bDEV\b|INNOVAT|\bNET\b|\bPAY|PAYMENTS?|ANALYTIC|\bSMART\b|QUANT|ALGO|\bBYTE|\bBIT\b|PIXEL|\bAPP\b")
EXCLUDE = re.compile(r"BEAUTY|BARBER|HAIR|NAIL|SALON|SPA\b|ARCHITECT|ΑΡΧΙΤΕΚΤ|FILM|PHOTO|ΦΩΤΟΓΡΑΦ|DANCE|YOGA|PILATES|FITNESS|TATTOO|DENTAL|CLINIC|MEDICAL|CONSTRUCT|BUILDING|ΟΙΚΟΔΟΜ|ΚΑΤΑΣΚΕΥ|REAL ESTATE|PROPERT|ESTATE|DEVELOPERS? (LTD|LIMITED)|HOMES|VILLAS?|HOTEL|RESTAURANT|CAFE|BAKERY|FOOD|WINE|AUTO|MOTOR|CAR\b|CARS\b|TRUCK|SHIP|MARINE|YACHT|TRAVEL|TOURS|FASHION|BOUTIQUE|JEWEL|FLORIST|INSURANCE|AUDIT|ACCOUNT|LAW\b|LEGAL|ADVOCATES|ELECTRICAL|ΗΛΕΚΤΡΟΛΟΓ|PLUMB|SOLAR|ENERGY|PHOTOVOLTAIC|SECURITY SERVICES|ART STUDIO|DESIGN STUDIO|MUSIC|RECORDING|TV\b|RADIO|MEDIA STUDIO|CERAMIC|POTTERY|CONCRETE|ALUMIN|STEEL|AGRO|FARM|PET\b|DOG|VET\b|PHARM|COSMETIC|OPTIC|BANK|TRUST\b|FUND\b|HOLDINGS?\b|INVESTMENTS?\b|CAPITAL\b|SHIPPING|ΤΡΑΠΕΖ")
FAMILIES = [  # most specific first
    ("Crypto, fintech & AI", r"CRYPTO|BLOCKCHAIN|FINTECH|\bA\.?I\.?\b"), ("Games", r"\bGAMES?\b|GAMING|GAMEDEV"),
    ("Digital, web & apps", r"DIGITAL|\bWEB\b|INTERNET|\bAPPS?\b|HOSTING|CLOUD|ΨΗΦΙΑΚ"),
    ("Software & IT", r"SOFT|INFORMATIC|\bIT\b|\bICT\b|\bDATA\b|CYBER|INFOTECH|ΛΟΓΙΣΜΙΚ|ΠΛΗΡΟΦΟΡΙΚ"),
    ("Electronics & computers", r"ELECTRONIC|COMPUTER|ROBOTIC|ΗΛΕΚΤΡΟΝΙΚ|ΥΠΟΛΟΓΙΣΤ"),
    ("Telecom & networks", r"TELECOM|NETWORK|ΔΙΚΤΥ"), ("Technology (generic)", r"TECHNOLOG|ΤΕΧΝΟΛΟΓ")]
FAMILY_ORDER = ["Electronics & computers", "Telecom & networks", "Technology (generic)", "Software & IT", "Digital, web & apps", "Games", "Crypto, fintech & AI"]
DIRECTOR = ("Διευθυντής", "Αντικαταστάτης Διευθυντής")
CORP = re.compile(r"\b(LIMITED|LTD|SERVICES|DIRECTORS|NOMINEES|MANAGEMENT|SECRETARIAL|CORPORATE|FIDUCIARY|TRUST|S\.A\.|INC|LLC|ΛΙΜΙΤΕΔ|ΛΤΔ)\b")
DISTRICTS = [("Λευκωσία", "Nicosia"), ("Λεμεσός", "Limassol"), ("Λάρνακα", "Larnaca"), ("Πάφος", "Paphos"), ("Αμμόχωστος", "Famagusta")]


def download(folder):
    os.makedirs(folder, exist_ok=True)
    for f in FILES.values():
        print("downloading", f)
        # data.gov.cy refuses Python's default User-Agent
        req = urllib.request.Request(BASE + f, headers={"User-Agent": "CyprusTechMap/1.0 (+https://github.com/ZoumpakisDimitris/cyprus-tech-map)"})
        with urllib.request.urlopen(req, timeout=300) as r, open(os.path.join(folder, f), "wb") as out:
            shutil.copyfileobj(r, out, 1 << 20)


def rows(folder, key):
    with open(os.path.join(folder, FILES[key]), encoding="utf-8-sig") as fh:
        yield from csv.DictReader(fh)


def iso(d):  # dd/mm/yyyy -> yyyy-mm-dd
    p = d.split("/")
    return f"{p[2]}-{p[1]}-{p[0]}" if len(p) == 3 and p[2].isdigit() else ""


def district(territory):
    return next((e for g, e in DISTRICTS if g in (territory or "")), "")


def keyword(name):
    n = name.upper()
    if EXCLUDE.search(n):
        return ""
    return "strong" if STRONG.search(n) else "weak" if WEAK.search(n) else ""


def family(name):
    n = name.upper()
    return next((f for f, p in FAMILIES if re.search(p, n)), "Other tech words")


def norm(n):
    """Loose name key for matching brands to registered names."""
    n = n.upper(); n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(r"\b(LIMITED|LTD|L\.T\.D|PLC|P\.L\.C|LLC|L\.L\.C|INC|CO|COMPANY|CYPRUS|CY|PUBLIC|GROUP|HOLDINGS?|THE|ΛΙΜΙΤΕΔ|ΛΤΔ|ΔΗΜΟΣΙΑ)\b", " ", n)
    return re.sub(r"[^A-Z0-9Α-Ω]", "", n)


def load(folder):
    """Return (entities, all_registrations_by_year, data_through).

    entities: {(reg_no, type_code): dict} for current names (NAME_STATUS_CODE ACR) of types C/B/O.
    """
    offices = {r["ADDRESS_SEQ_NO"]: r.get("TERRITORY", "") for r in rows(folder, "offices")}
    ents, by_year, latest = {}, collections.Counter(), ""
    for o in rows(folder, "organisations"):
        if o["NAME_STATUS_CODE"] != "ACR" or o["ORGANISATION_TYPE_CODE"] not in TYPE:
            continue
        inc = iso(o["REGISTRATION_DATE"])
        if inc:
            by_year[int(inc[:4])] += 1
            latest = max(latest, inc)
        st, cls = STATUS.get(o["ORGANISATION_STATUS"], (o["ORGANISATION_STATUS"], "other"))
        sd = iso(o["ORGANISATION_STATUS_DATE"])
        ents[(o["REGISTRATION_NO"], o["ORGANISATION_TYPE_CODE"])] = dict(
            registry_no=o["REGISTRATION_NO"], registry_type=o["ORGANISATION_TYPE_CODE"], name=o["ORGANISATION_NAME"].strip(),
            incorporated=inc, registry_status=st, status_class=cls, status_date=sd if cls != "active" else "",
            closed_year=sd[:4] if cls == "closed" and sd else "", office_district=district(offices.get(o["ADDRESS_SEQ_NO"], "")))
    return ents, by_year, latest


def boards(folder, wanted):
    """Aggregate board facts for the wanted entity keys. Returns {key: (n_directors, nominee_board)}."""
    count, per = collections.Counter(), collections.defaultdict(list)
    for r in rows(folder, "officials"):
        if r["OFFICIAL_POSITION"] not in DIRECTOR:
            continue
        p = r["PERSON_OR_ORGANISATION_NAME"].strip().upper()
        count[p] += 1
        k = (r["REGISTRATION_NO"], r["ORGANISATION_TYPE_CODE"])
        if k in wanted:
            per[k].append(p)
    mass = {p for p, n in count.items() if n >= 100 and CORP.search(p)}
    return {k: (len(v), all(p in mass for p in v)) for k, v in per.items()}
