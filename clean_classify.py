"""Clean the openFDA food-enforcement CSV and classify the free-text 'reason_for_recall'.
Run:  python clean_classify.py     (needs recalls_raw.csv in the same folder; writes recalls_clean.csv)
"""
import re
import pandas as pd

df = pd.read_csv("recalls_raw.csv", dtype=str)

# ---------------------------------------------------------------- 1) dates
for c in ["recall_initiation_date", "center_classification_date", "termination_date", "report_date"]:
    df[c] = pd.to_datetime(df[c], format="%Y%m%d", errors="coerce")
df["year"] = df["recall_initiation_date"].dt.year
df["month"] = df["recall_initiation_date"].dt.to_period("M").dt.to_timestamp()
df["days_to_classification"] = (df["center_classification_date"] - df["recall_initiation_date"]).dt.days

# ---------------------------------------------------------------- 2) simple fields
df["class_num"] = df["classification"].map({"Class I": 1, "Class II": 2, "Class III": 3})
df["is_class_I"] = (df["classification"] == "Class I").astype(int)
df["voluntary_mandated"] = df["voluntary_mandated"].fillna("Unknown")
df["state"] = df["state"].fillna("Unknown")
df["country"] = df["country"].fillna("Unknown")
df["reason_for_recall"] = df["reason_for_recall"].fillna("").str.replace(r"\s+", " ", regex=True).str.strip()
df = df.drop_duplicates(subset="recall_number", keep="first")

# ---------------------------------------------------------------- 3) reason classification (keyword rules, case-insensitive)
RULES = {
    "Pathogen / microbial contamination": r"listeria|salmonella|e\.? ?coli|stec|o157|clostridi|botulin|cronobacter|sakazakii|norovirus|hepatitis a|staphyl|bacillus cereus|vibrio|cyclospora|campylobacter|shigella|pathogen|burkholderia|enterobacter|klebsiella|pseudomonas|bacteria|bacterial|microbial|microbiolog|microorganism|coliform|post-process contamination",
    "Undeclared colour / additive": r"fd&c|color additive|colour additive|colorant|tartrazine|carmine|cochineal|annatto|titanium dioxide|caramel colo|\blake\b|unapproved colo|undeclared colo|not listed.{0,30}colo|artificial colo",
    "Undeclared allergen": r"undeclared (?!drug|sildenafil|tadalafil)|allergen|may contain (?:milk|egg|peanut|tree nut|soy|wheat|fish|shellfish|sesame)|(?:milk|egg|peanut|tree ?nut|soy|wheat|sesame|shellfish|crustacean|salmon|almond|walnut|pecan|cashew)[^.]{0,40}(?:not declared|not listed|not on the label)|does not declare|did not declare|fails? to declare|failed to declare|not declare|same equipment|cross.?contact|cross.?contamination|sulfite|sulphite|peanut|tree nut",
    "Foreign material": r"foreign|metal|glass|plastic|wood|stone|rubber|fragment|bone|insect|rodent|pest|hair|particle|shard|wire|screw|bolt|splinter|contain(?:s|ed)? pieces|steel|moth|larva|weevil",
    "Chemical contamination": r"pesticide|aflatoxin|mycotoxin|ochratoxin|patulin|\blead\b|arsenic|cadmium|mercury|heavy metal|melamine|histamine|scombro|residue|antibiotic|chloramphenicol|nitrofuran|chemical|cleaning (?:agent|solution)|sanitiz|lubricant|toxin|acrylamide|ethylene oxide|nitrite|pfoa|pfos|elevated levels|above the (?:fda|limit)",
    "Process / temperature / sterility": r"temperature|underprocess|under-process|process(?:ing)? (?:deviation|error|control)|inadequate|improper|acidified|ph (?:level|above|below)|sterility|sterile|refrigerat|not (?:been )?(?:held|stored|cooked|pasteuriz)|pasteuriz|cooling|thermal|commercial(?:ly)? steril|swollen|bloat|leak|seal|water activity|spoil|\bmold|\bmould|yeast|rancid|off-odor|off odor",
    "GMP / sanitation violation": r"gmp|good manufacturing|insanitary|unsanitary|sanitation|filth|consent decree|injunction|inspection|haccp|not manufactured under",
    "Unapproved ingredient / drug": r"sildenafil|tadalafil|vardenafil|sibutramine|drug|pharmaceutical|unapproved|not approved|adulterat|steroid|phenolphthalein|banned|cyclamate|saccharin",
    "Labeling / packaging error": r"label|mislabel|misbrand|packag|wrong|incorrect|mix-?up|mixed|expiration|expir|nutrition|ingredient (?:list|statement)|english|barcode|upc|net weight|net quantity|date code|lot code|printed",
}
COLOUR = r"fd&c|color additive|colour additive|colorant|tartrazine|carmine|cochineal|annatto|titanium dioxide|caramel colo|\blake\b|unapproved colo|undeclared colo|artificial colo"
PRIORITY = list(RULES)

low = df["reason_for_recall"].str.lower()
flags = pd.DataFrame({k: low.str.contains(v, regex=True) for k, v in RULES.items()})
df["is_colour_related"] = low.str.contains(COLOUR, regex=True).astype(int)

def primary(row):
    for k in PRIORITY:
        if row[k]:
            return k
    return "Other / unclear"

df["hazard_category"] = flags.apply(primary, axis=1)
df["hazard_count"] = flags.sum(axis=1)
for k in RULES:
    df["f_" + re.sub(r"[^a-z]+", "_", k.lower()).strip("_")] = flags[k].astype(int)

keep = ["recall_number", "event_id", "recall_initiation_date", "year", "month", "center_classification_date", "termination_date",
        "days_to_classification", "status", "classification", "class_num", "is_class_I", "voluntary_mandated", "recalling_firm",
        "city", "state", "country", "product_description", "product_quantity", "reason_for_recall", "hazard_category",
        "hazard_count", "is_colour_related"] + [c for c in df.columns if c.startswith("f_")]
df[keep].to_csv("recalls_clean.csv", index=False)
print("rows:", len(df)); print(df["hazard_category"].value_counts()); print("colour-related:", int(df.is_colour_related.sum()))
