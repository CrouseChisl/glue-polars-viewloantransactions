import duckdb
import random
from datetime import date, timedelta

# Connect to DuckDB (creates test.db if it doesn't exist)
connection_obj = duckdb.connect('test.duckdb')

# Drop the TEST table if it already exists (for clean setup)
connection_obj.execute("DROP TABLE IF EXISTS TEST")

# SQL query to create the table
# Note: PostDate and EffectiveDate use DuckDB's native DATE type
#       Column names with spaces/special characters are wrapped in double quotes
table_creation_query = """
    CREATE TABLE TEST (
        AccountNumber           VARCHAR(13) NOT NULL,
        PostDate                DATE NOT NULL,
        EffectiveDate           DATE,
        TransactionType         VARCHAR,
        Narrative               VARCHAR,
        CustomerAccountType     VARCHAR,
        SimplifiedDescription   VARCHAR,
        IDNumber                VARCHAR,
        StructureName           VARCHAR,
        StructCode              VARCHAR,
        PrevLevel               VARCHAR,
        Classification          VARCHAR,
        Induplum_1              VARCHAR,
        Induplum_2              VARCHAR,
        "Tax Category"                  VARCHAR,
        "Tax Grouping"                  VARCHAR,
        "Performance Group - Primary"   VARCHAR,
        "Performance Group - Summary"   VARCHAR,
        RevenueReversalInd      VARCHAR,
        IsCapitalArreasMovement VARCHAR,
        IsRollUp                VARCHAR,
        "Funder Category"       VARCHAR,
        "Tax Description (NEW)" VARCHAR,
        "Tax Grouping (NEW)"    VARCHAR
    );
"""

connection_obj.execute(table_creation_query)
print("Table is Ready")

# ── Seed data helpers ──────────────────────────────────────────────────────────

def random_date(start_year=2022, end_year=2025):
    """Returns a datetime.date object — DuckDB maps this natively to DATE."""
    start = date(start_year, 1, 1)
    end   = date(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))

def random_account_number():
    """13-character alphanumeric account number."""
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(random.choices(chars, k=13))

TRANSACTION_TYPES    = ["CREDIT", "DEBIT", "TRANSFER", "REVERSAL", "ADJUSTMENT"]
ACCOUNT_TYPES        = ["SAVINGS", "CHEQUE", "LOAN", "INVESTMENT", "CREDIT_CARD"]
CLASSIFICATIONS      = ["PERSONAL", "BUSINESS", "CORPORATE", "GOVERNMENT", "NON_PROFIT"]
STRUCTURE_NAMES      = ["StructA", "StructB", "StructC", "StructD", "StructE"]
STRUCT_CODES         = ["SC001", "SC002", "SC003", "SC004", "SC005"]
PREV_LEVELS          = ["L1", "L2", "L3", "L4"]
TAX_CATEGORIES       = ["VAT", "EXEMPT", "ZERO_RATED", "OUT_OF_SCOPE"]
TAX_GROUPINGS        = ["GROUP_A", "GROUP_B", "GROUP_C"]
PERF_GROUP_PRIMARY   = ["PG_RETAIL", "PG_CORPORATE", "PG_INVESTMENT", "PG_INSURANCE"]
PERF_GROUP_SUMMARY   = ["PGS_CORE", "PGS_ANCILLARY", "PGS_SPECIAL"]
FUNDER_CATEGORIES    = ["INTERNAL", "EXTERNAL", "THIRD_PARTY", "GOVERNMENT"]
TAX_DESCRIPTIONS_NEW = ["STD_VAT_2024", "EXEMPT_2024", "ZERO_2024", "SCOPE_OUT_2024"]
TAX_GROUPINGS_NEW    = ["NEW_GROUP_1", "NEW_GROUP_2", "NEW_GROUP_3"]
NARRATIVES           = [
    "Monthly service fee", "Interest payment", "Salary deposit",
    "Utility payment", "Insurance premium", "Loan repayment",
    "ATM withdrawal", "Online purchase", "Refund credit", "Balance transfer"
]

def bool_flag():
    return random.choice(["Y", "N"])

def generate_row():
    return (
        random_account_number(),                        # AccountNumber
        random_date(),                                  # PostDate       → date object
        random_date(),                                  # EffectiveDate  → date object
        random.choice(TRANSACTION_TYPES),               # TransactionType
        random.choice(NARRATIVES),                      # Narrative
        random.choice(ACCOUNT_TYPES),                   # CustomerAccountType
        f"Simplified_{random.randint(1, 50)}",          # SimplifiedDescription
        f"ID{random.randint(100000, 999999)}",          # IDNumber
        random.choice(STRUCTURE_NAMES),                 # StructureName
        random.choice(STRUCT_CODES),                    # StructCode
        random.choice(PREV_LEVELS),                     # PrevLevel
        random.choice(CLASSIFICATIONS),                 # Classification
        f"IND1_{random.randint(1, 10)}",                # Induplum_1
        f"IND2_{random.randint(1, 10)}",                # Induplum_2
        random.choice(TAX_CATEGORIES),                  # Tax Category
        random.choice(TAX_GROUPINGS),                   # Tax Grouping
        random.choice(PERF_GROUP_PRIMARY),              # Performance Group - Primary
        random.choice(PERF_GROUP_SUMMARY),              # Performance Group - Summary
        bool_flag(),                                    # RevenueReversalInd
        bool_flag(),                                    # IsCapitalArreasMovement
        bool_flag(),                                    # IsRollUp
        random.choice(FUNDER_CATEGORIES),               # Funder Category
        random.choice(TAX_DESCRIPTIONS_NEW),            # Tax Description (NEW)
        random.choice(TAX_GROUPINGS_NEW),               # Tax Grouping (NEW)
    )

# ── Insert 100 rows ────────────────────────────────────────────────────────────

rows = [generate_row() for _ in range(100)]

# DuckDB uses $1, $2, ... positional parameters (not ? like sqlite3)
insert_query = """
    INSERT INTO TEST VALUES (
        $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12,
        $13, $14, $15, $16, $17, $18, $19, $20, $21, $22, $23, $24
    )
"""

connection_obj.executemany(insert_query, rows)
print(f"Inserted {len(rows)} test rows successfully.")

# ── Quick sanity check ─────────────────────────────────────────────────────────

count = connection_obj.execute("SELECT COUNT(*) FROM TEST").fetchone()[0]
print(f"Total rows in TEST table: {count}")

# Confirm DATE types are stored correctly
print("\nColumn types for date columns:")
type_info = connection_obj.execute("""
    SELECT column_name, data_type
    FROM information_schema.columns
    WHERE table_name = 'TEST'
      AND column_name IN ('PostDate', 'EffectiveDate')
""").fetchall()
for col in type_info:
    print(f"  {col[0]}: {col[1]}")

print("\nSample rows (AccountNumber, PostDate, EffectiveDate, TransactionType):")
rows_sample = connection_obj.execute(
    "SELECT AccountNumber, PostDate, EffectiveDate, TransactionType FROM TEST LIMIT 5"
).fetchall()
for row in rows_sample:
    print(f"  {row}")

connection_obj.close()