"""Frozen V1.1 catalog and historical mapping rules."""

from hashlib import sha256

CATEGORIES = {
    "Food & Drinks": ["Street Food, Snacks & Beverages", "Restaurants & Cafés", "Food Delivery"],
    "Groceries": ["Food Groceries", "Household Essentials"],
    "Transport": ["Metro", "Bus & Public Transport", "Taxi & Auto", "Fuel", "Vehicle Maintenance", "Parking & Tolls", "Fines & Penalties"],
    "Shopping": ["Clothing", "Footwear", "Electronics", "Accessories", "Personal Care", "Other Shopping"],
    "Entertainment": ["Movies", "Gaming", "Outings & Activities", "Events", "Other Entertainment"],
    "Education": ["Books & Study Materials", "Courses & Certifications", "Printouts & Photocopying", "Stationery"],
    "Health & Fitness": ["Medicines", "Doctor & Consultation", "Diagnostic Tests", "Fitness", "Other Health"],
    "Subscriptions": ["Streaming", "Software & Apps", "Memberships", "Other Subscriptions"],
    "Gifts & Donations": ["Gifts", "Donations"],
    "Housing & Bills": ["Rent", "Utilities", "Maintenance"],
    "Other": ["Miscellaneous"],
}

LEGACY_CATEGORIES = {
    "Food & Drinks": ["Groceries", "Food & Drinks"],
    "Transport": ["Public Transport", "Metro", "Fuel", "Taxi / Auto", "Parking", "Other"],
    "Housing": ["Rent", "Utilities", "Maintenance"],
    "Shopping": ["Clothing", "Electronics", "Personal Care", "Other"],
    "Health": ["Medicine", "Consultation", "Fitness"],
    "Education": ["Books", "Courses", "Supplies"],
    "Entertainment": ["Movies", "Games", "Outings"],
    "Subscriptions": ["Software", "Streaming", "Other"],
    "Other": ["Other"],
}

LEGACY_CATEGORIES["Food & Drinks"] += ["Meals", "Snacks", "Drinks"]
LEGACY_CATEGORIES["Transport"] += ["Taxi"]

RENAMED = {
    ("Transport", "Public Transport"): ("Transport", "Bus & Public Transport"),
    ("Transport", "Taxi"): ("Transport", "Taxi & Auto"),
    ("Transport", "Taxi / Auto"): ("Transport", "Taxi & Auto"),
    ("Transport", "Parking"): ("Transport", "Parking & Tolls"),
    ("Education", "Books"): ("Education", "Books & Study Materials"),
    ("Education", "Courses"): ("Education", "Courses & Certifications"),
    ("Health", "Medicine"): ("Health & Fitness", "Medicines"),
    ("Health", "Consultation"): ("Health & Fitness", "Doctor & Consultation"),
    ("Health", "Fitness"): ("Health & Fitness", "Fitness"),
    ("Entertainment", "Games"): ("Entertainment", "Gaming"),
    ("Entertainment", "Outings"): ("Entertainment", "Outings & Activities"),
    ("Subscriptions", "Software"): ("Subscriptions", "Software & Apps"),
    ("Food & Drinks", "Snacks"): ("Food & Drinks", "Street Food, Snacks & Beverages"),
    ("Food & Drinks", "Drinks"): ("Food & Drinks", "Street Food, Snacks & Beverages"),
}
RENAMED.update({("Housing", name): ("Housing & Bills", name)
                for name in LEGACY_CATEGORIES["Housing"]})


def key(category, subcategory):
    return category.strip().casefold(), subcategory.strip().casefold()


PAIRS = {key(category, subcategory): (category, subcategory)
         for category, subcategories in CATEGORIES.items()
         for subcategory in subcategories}
PAIRS.update({key(*old): new for old, new in RENAMED.items()})


def identity(table, row):
    description = row.get("name", "") if table == "subscriptions" else row.get("notes", "")
    date = row.get("start_date") if table == "subscriptions" else row.get("date")
    values = (table, row["id"], date, row["category"], row["subcategory"], description)
    return sha256("\x1f".join(map(str, values)).encode()).hexdigest()


# Record-specific decisions approved after reviewing the production snapshot.
REVIEWED = {
    '3a6142f9cc49665c516ab958a445eadeb08e0e4e218411b19baeb09eea6e8383': ('Food & Drinks', 'Street Food, Snacks & Beverages'),
    '0ec1bf9bea16ca35b3ff6d8c893ba9b8ce17babf90d96225d802b16982401dd6': ('Groceries', 'Food Groceries'),
    'af1bc099537d44d6414e90f9fe6a3c883d62b50d45b1143431a5eecfd40aee72': ('Food & Drinks', 'Street Food, Snacks & Beverages'),
    '4628a799b8a824a37f0b8bb72e3ecf50e3ea586ba676b0811abc00849feb44e3': ('Education', 'Printouts & Photocopying'),
    'd8503aa87af5581d39b3c214af4352df1eb6d0c4149a0f33448164247c9f63a7': ('Food & Drinks', 'Street Food, Snacks & Beverages'),
    'b96fb2b503409041275d68af32b6ea426812c9d01a606d20f2b84ce70b33669d': ('Subscriptions', 'Streaming'),
}


def historical_classification(table, row):
    pair = row["category"], row["subcategory"]
    return REVIEWED.get(identity(table, row)) or PAIRS.get(key(*pair))


def known_historical_pair(category, subcategory):
    return any(
        category.strip().casefold() == parent.casefold()
        and (not subcategory or subcategory.strip().casefold() in
             {option.casefold() for option in options})
        for parent, options in LEGACY_CATEGORIES.items()
    ) or subcategory in CATEGORIES.get(category, ())
