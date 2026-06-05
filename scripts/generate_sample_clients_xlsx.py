"""
Generate a sample Excel file with 250 CA-firm clients for import testing.

Output: sample_data/sample_clients_250.xlsx

Columns match modules/client_manager/schemas.py::ClientBase
- name, phone (required)
- email, pan, gstin, client_type, services, address, city, state, pincode, notes (optional)

PAN format:    AAAAA9999A
GSTIN format:  NN<PAN>NZN  (2-digit state code + PAN + entity# + 'Z' + checksum)
services:      comma-separated list from {gst, itr, tds, roc, audit, advisory}
client_type:   individual | proprietorship | partnership | llp | private_limited |
               public_limited | huf | trust | society
"""

from __future__ import annotations

import csv
import random
import string
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

random.seed(42)

OUT_DIR = Path(__file__).resolve().parent.parent / "sample_data"
OUT_PATH = OUT_DIR / "sample_clients_250.xlsx"
CSV_PATH = OUT_DIR / "sample_clients_250.csv"
NUM_CLIENTS = 250

# ---- name pools -------------------------------------------------------------

FIRST_NAMES = [
    "Rakesh", "Suresh", "Ramesh", "Amit", "Anil", "Vijay", "Sanjay", "Rajesh",
    "Manoj", "Pradeep", "Vikram", "Ashok", "Sunil", "Deepak", "Kiran", "Harish",
    "Mahesh", "Nitin", "Rohit", "Vivek", "Naresh", "Mukesh", "Gaurav", "Hitesh",
    "Jignesh", "Bhavesh", "Paresh", "Dinesh", "Sandip", "Chirag", "Tushar", "Kunal",
    "Priya", "Anjali", "Pooja", "Neha", "Sneha", "Riya", "Kavita", "Sunita",
    "Anita", "Geeta", "Meena", "Rekha", "Seema", "Vandana", "Aarti", "Shilpa",
    "Megha", "Divya", "Komal", "Nidhi", "Payal", "Reena", "Swati", "Radhika",
    "Arjun", "Karan", "Yash", "Aditya", "Rohan", "Siddharth", "Varun", "Akash",
]

LAST_NAMES = [
    "Patel", "Shah", "Mehta", "Modi", "Desai", "Joshi", "Sharma", "Verma",
    "Gupta", "Singh", "Agarwal", "Bansal", "Mittal", "Khanna", "Kapoor", "Malhotra",
    "Iyer", "Nair", "Menon", "Rao", "Reddy", "Naidu", "Kulkarni", "Deshpande",
    "Trivedi", "Pandya", "Vyas", "Bhatt", "Thakkar", "Doshi", "Parekh", "Sanghvi",
    "Jain", "Goyal", "Aggarwal", "Saxena", "Chopra", "Mahajan", "Arora", "Bhatia",
]

COMPANY_PREFIXES = [
    "Shree", "Shri", "Sai", "Krishna", "Ganesh", "Maruti", "Laxmi", "Ambika",
    "Aastha", "Aarav", "Nakshatra", "Radiant", "Skyline", "Apex", "Prime", "Crown",
    "Royal", "Elite", "Star", "Sunrise", "Sunshine", "Global", "Pacific", "Atlantic",
    "Orient", "Neptune", "Phoenix", "Titan", "Zenith", "Pinnacle", "Vertex", "Summit",
]

COMPANY_INDUSTRIES = [
    "Traders", "Enterprises", "Industries", "Exports", "Imports", "Steels",
    "Textiles", "Garments", "Foods", "Spices", "Pharma", "Chemicals", "Plastics",
    "Electronics", "Engineering", "Construction", "Infrastructure", "Realty",
    "Logistics", "Transport", "Services", "Solutions", "Systems", "Technologies",
    "Consultants", "Associates", "Agencies", "Distributors", "Suppliers", "Mart",
]

# ---- geography (city, state, state_code, pin_prefix) -----------------------

CITY_STATE = [
    ("Mumbai",        "Maharashtra",     "27", "4000"),
    ("Pune",          "Maharashtra",     "27", "4110"),
    ("Nagpur",        "Maharashtra",     "27", "4400"),
    ("Nashik",        "Maharashtra",     "27", "4220"),
    ("Ahmedabad",     "Gujarat",         "24", "3800"),
    ("Surat",         "Gujarat",         "24", "3950"),
    ("Vadodara",      "Gujarat",         "24", "3900"),
    ("Rajkot",        "Gujarat",         "24", "3600"),
    ("Bengaluru",     "Karnataka",       "29", "5600"),
    ("Mysuru",        "Karnataka",       "29", "5700"),
    ("Mangaluru",     "Karnataka",       "29", "5750"),
    ("Hyderabad",     "Telangana",       "36", "5000"),
    ("Chennai",       "Tamil Nadu",      "33", "6000"),
    ("Coimbatore",    "Tamil Nadu",      "33", "6410"),
    ("Madurai",       "Tamil Nadu",      "33", "6250"),
    ("Kochi",         "Kerala",          "32", "6820"),
    ("Thiruvananthapuram", "Kerala",     "32", "6950"),
    ("Kolkata",       "West Bengal",     "19", "7000"),
    ("Howrah",        "West Bengal",     "19", "7110"),
    ("New Delhi",     "Delhi",           "07", "1100"),
    ("Gurugram",      "Haryana",         "06", "1220"),
    ("Faridabad",     "Haryana",         "06", "1210"),
    ("Noida",         "Uttar Pradesh",   "09", "2013"),
    ("Lucknow",       "Uttar Pradesh",   "09", "2260"),
    ("Kanpur",        "Uttar Pradesh",   "09", "2080"),
    ("Jaipur",        "Rajasthan",       "08", "3020"),
    ("Jodhpur",       "Rajasthan",       "08", "3420"),
    ("Udaipur",       "Rajasthan",       "08", "3130"),
    ("Indore",        "Madhya Pradesh",  "23", "4520"),
    ("Bhopal",        "Madhya Pradesh",  "23", "4620"),
    ("Chandigarh",    "Chandigarh",      "04", "1600"),
    ("Bhubaneswar",   "Odisha",          "21", "7510"),
    ("Patna",         "Bihar",           "10", "8000"),
    ("Guwahati",      "Assam",           "18", "7810"),
    ("Dehradun",      "Uttarakhand",     "05", "2480"),
]

# ---- street pools ----------------------------------------------------------

STREETS = [
    "MG Road", "Linking Road", "Ring Road", "Station Road", "Market Road",
    "Civil Lines", "Gandhi Nagar", "Nehru Place", "Indira Nagar", "Vikas Nagar",
    "Industrial Area", "SG Highway", "Outer Ring Road", "Park Street",
    "Brigade Road", "Anna Salai", "FC Road", "JM Road", "CG Road",
]

# ---- mapping client_type -> entity suffix on company name -------------------

ENTITY_SUFFIX = {
    "proprietorship": ["", " & Sons", " & Co"],
    "partnership":    [" & Associates", " & Co", " Brothers"],
    "llp":            [" LLP", " Consultants LLP", " Associates LLP"],
    "private_limited": [" Pvt Ltd", " Private Limited", " India Pvt Ltd"],
    "public_limited":  [" Ltd", " Limited", " India Ltd"],
    "huf":            [" HUF", " Family HUF"],
    "trust":          [" Trust", " Charitable Trust", " Educational Trust"],
    "society":        [" Society", " Welfare Society", " Cooperative Society"],
}

CLIENT_TYPE_WEIGHTS = [
    ("individual",       40),
    ("proprietorship",   18),
    ("partnership",      8),
    ("llp",              7),
    ("private_limited",  18),
    ("public_limited",   2),
    ("huf",              3),
    ("trust",            2),
    ("society",          2),
]

SERVICE_BUNDLES = {
    "individual":       [["itr"], ["itr", "tds"], ["itr", "advisory"]],
    "proprietorship":   [["gst", "itr"], ["gst", "itr", "tds"], ["gst", "itr", "advisory"]],
    "partnership":      [["gst", "itr", "tds"], ["gst", "itr", "audit"]],
    "huf":              [["itr"], ["itr", "advisory"]],
    "llp":              [["gst", "itr", "tds", "roc"], ["gst", "itr", "roc", "audit"]],
    "private_limited":  [["gst", "itr", "tds", "roc", "audit"], ["gst", "itr", "tds", "roc"]],
    "public_limited":   [["gst", "itr", "tds", "roc", "audit", "advisory"]],
    "trust":            [["itr", "audit"], ["itr", "audit", "advisory"]],
    "society":          [["itr", "audit"], ["gst", "itr", "audit"]],
}

NOTES_POOL = [
    "Long-standing client since 2018.",
    "Prefers WhatsApp for communication.",
    "Quarterly GST filing — needs reminders 5 days prior.",
    "Books maintained in Tally — request backup monthly.",
    "Audit due in Q3.",
    "Referred by existing client.",
    "Email-based correspondence preferred.",
    "Documents collected via courier.",
    "Has multiple GSTINs across states — verify before filing.",
    "First-time client; onboarding in progress.",
    None, None, None,  # leave many blank
]

# ---- helpers ---------------------------------------------------------------


def random_pan() -> str:
    return (
        "".join(random.choices(string.ascii_uppercase, k=5))
        + "".join(random.choices(string.digits, k=4))
        + random.choice(string.ascii_uppercase)
    )


def random_gstin(state_code: str, pan: str) -> str:
    entity_no = str(random.randint(1, 9))
    checksum = random.choice(string.ascii_uppercase + string.digits)
    return f"{state_code}{pan}{entity_no}Z{checksum}"


def random_phone(used: set[str]) -> str:
    while True:
        # Indian mobile numbers start 6-9
        phone = str(random.randint(6, 9)) + "".join(random.choices(string.digits, k=9))
        if phone not in used:
            used.add(phone)
            return phone


def random_email(name: str, idx: int) -> str | None:
    # ~85% of clients have email
    if random.random() > 0.85:
        return None
    slug = (
        name.lower()
        .replace(" & co", "")
        .replace(" pvt ltd", "")
        .replace(" private limited", "")
        .replace(" limited", "")
        .replace(" ltd", "")
        .replace(" llp", "")
        .replace(" india", "")
        .replace(" ", ".")
        .replace("&", "and")
        .replace(",", "")
    )
    # strip non-[a-z0-9.] chars
    slug = "".join(ch for ch in slug if ch.isalnum() or ch == ".")
    domain = random.choice(["gmail.com", "yahoo.in", "outlook.com", "rediffmail.com", "hotmail.com"])
    return f"{slug}{idx}@{domain}"


def weighted_choice(items_with_weights):
    total = sum(w for _, w in items_with_weights)
    r = random.uniform(0, total)
    acc = 0
    for item, w in items_with_weights:
        acc += w
        if r <= acc:
            return item
    return items_with_weights[-1][0]


def make_individual_name() -> str:
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def make_company_name(ctype: str) -> str:
    base = f"{random.choice(COMPANY_PREFIXES)} {random.choice(LAST_NAMES)} {random.choice(COMPANY_INDUSTRIES)}"
    if random.random() < 0.3:
        # simpler form: just <Last> <Industry>
        base = f"{random.choice(LAST_NAMES)} {random.choice(COMPANY_INDUSTRIES)}"
    suffix = random.choice(ENTITY_SUFFIX.get(ctype, [""]))
    return (base + suffix).strip()


def make_huf_name() -> str:
    return f"{random.choice(LAST_NAMES)} Family"


# ---- generation ------------------------------------------------------------


def generate_clients():
    used_phones: set[str] = set()
    used_pans: set[str] = set()
    rows = []

    for i in range(1, NUM_CLIENTS + 1):
        ctype = weighted_choice(CLIENT_TYPE_WEIGHTS)

        if ctype == "individual":
            name = make_individual_name()
        elif ctype == "huf":
            name = make_huf_name() + random.choice(ENTITY_SUFFIX["huf"])
        else:
            name = make_company_name(ctype)

        phone = random_phone(used_phones)

        # PAN: ~90% present for individuals, ~98% for entities (HUF/companies)
        has_pan_prob = 0.90 if ctype == "individual" else 0.98
        pan: str | None = None
        if random.random() < has_pan_prob:
            while True:
                candidate = random_pan()
                if candidate not in used_pans:
                    used_pans.add(candidate)
                    pan = candidate
                    break

        city, state, state_code, pin_prefix = random.choice(CITY_STATE)
        pincode = pin_prefix + str(random.randint(10, 99))

        # GSTIN: only for entities that file GST + have PAN
        gstin: str | None = None
        if pan and ctype not in ("individual", "huf") and random.random() < 0.85:
            gstin = random_gstin(state_code, pan)
        elif pan and ctype == "huf" and random.random() < 0.10:
            gstin = random_gstin(state_code, pan)

        email = random_email(name, i)

        services_bundle = random.choice(SERVICE_BUNDLES.get(ctype, [["itr"]]))
        # drop GST from services if no GSTIN — keep data consistent
        if gstin is None and "gst" in services_bundle:
            services_bundle = [s for s in services_bundle if s != "gst"] or ["itr"]
        services = ",".join(services_bundle)

        address = f"{random.randint(1, 250)}, {random.choice(STREETS)}"
        notes = random.choice(NOTES_POOL)

        rows.append({
            "name": name,
            "phone": phone,
            "email": email or "",
            "pan": pan or "",
            "gstin": gstin or "",
            "client_type": ctype,
            "services": services,
            "address": address,
            "city": city,
            "state": state,
            "pincode": pincode,
            "notes": notes or "",
        })

    return rows


# ---- write workbook --------------------------------------------------------


COLUMNS = [
    ("name",        28),
    ("phone",       14),
    ("email",       32),
    ("pan",         12),
    ("gstin",       18),
    ("client_type", 16),
    ("services",    26),
    ("address",     28),
    ("city",        16),
    ("state",       16),
    ("pincode",     10),
    ("notes",       40),
]


def write_xlsx(rows):
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Clients"

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_align = Alignment(horizontal="center", vertical="center")

    for col_idx, (name, width) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=name)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.freeze_panes = "A2"

    for row_idx, row in enumerate(rows, start=2):
        for col_idx, (name, _) in enumerate(COLUMNS, start=1):
            ws.cell(row=row_idx, column=col_idx, value=row[name])

    # ---- instructions sheet ----
    info = wb.create_sheet("README")
    info.column_dimensions["A"].width = 18
    info.column_dimensions["B"].width = 90

    info_rows = [
        ("Field",        "Notes"),
        ("name",         "Required. 2-200 chars."),
        ("phone",        "Required. 10-15 digits, optional leading +. Must be unique per tenant."),
        ("email",        "Optional. Valid email if present."),
        ("pan",          "Optional. Format AAAAA9999A (5 letters + 4 digits + 1 letter). Unique per tenant."),
        ("gstin",        "Optional. 15-char GSTIN (state_code + PAN + entity# + Z + checksum)."),
        ("client_type",  "individual | proprietorship | partnership | llp | private_limited | public_limited | huf | trust | society"),
        ("services",     "Comma-separated. Options: gst, itr, tds, roc, audit, advisory"),
        ("address",      "Optional. Up to 500 chars."),
        ("city",         "Optional. Up to 100 chars."),
        ("state",        "Optional. Up to 100 chars."),
        ("pincode",      "Optional. Up to 10 chars."),
        ("notes",        "Optional. Up to 2000 chars."),
    ]
    for r_idx, (a, b) in enumerate(info_rows, start=1):
        ac = info.cell(row=r_idx, column=1, value=a)
        bc = info.cell(row=r_idx, column=2, value=b)
        if r_idx == 1:
            ac.font = header_font
            bc.font = header_font
            ac.fill = header_fill
            bc.fill = header_fill
        bc.alignment = Alignment(wrap_text=True, vertical="top")

    wb.save(OUT_PATH)


def write_csv(rows):
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    columns = [name for name, _ in COLUMNS]
    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in columns})


def main() -> None:
    rows = generate_clients()
    try:
        write_xlsx(rows)
        print(f"Wrote {len(rows)} clients to {OUT_PATH}")
    except PermissionError:
        print(f"!! Skipped {OUT_PATH} — file is open in another program")
    write_csv(rows)
    print(f"Wrote {len(rows)} clients to {CSV_PATH}")


if __name__ == "__main__":
    main()
