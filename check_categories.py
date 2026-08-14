import pandas as pd

not_found = [
    "A.W. MELLISH LIMITED", "60 HOGARTH ROAD LIMITED", "ACCELERISE LTD",
    "5 MERCHANT SQUARE TENANT LIMITED", "1FORTIFID LTD", "AB3 PROPERTIES LTD",
    "AAUU LTD", "1-12 ELIZABETH COURT RTM CO LTD", "679-43 LIMITED",
    "ABDULRAQEB FOR GENERAL TRADING LTD", "ADCAST LIMITED",
    "9 HIGHCLIFFE ROAD MANAGEMENT COMPANY LTD", "A.L.G. PROPERTIES LIMITED",
    "ALBOE LTD", "ANDOVER MOTORCYCLES LIMITED", "AL-SUMOUD INVESTMENT UNION LTD",
    "AH AGGREGATES LIMITED", "AGENT SHIELD LTD", "AMCS TECHNOLOGIES (UK)",
    "ANOMALOUS TRADING (UK) LTD", "AMBERVERB LTD", "ADVERITATE",
    "ALDALE HOLDINGS LIMITED", "AMLGS INVESTMENTS LTD", "AP CLEANS LTD",
    "ALGAE WEED CONTROL LIMITED", "ALTERNATIVE FACTS RECORDS LIMITED",
    "AUTONOME SCIENCE AND HEALTH LIMITED", "ASORA GROUP LTD",
    "B. GASKELL (FOOTWEAR) LIMITED", "ASHOUR LIVING LTD",
    "ARK BUSINESS CONSULTING LTD", "ARENA FOR SELF REALIZATION LTD",
    "AWAKE DELIVERIES LTD", "BALDWIN PROPERTIES LLP",
]

df = pd.read_csv("data/sample_companies.csv")
df.columns = df.columns.str.strip()

matches = df[df["CompanyName"].str.strip().isin(not_found)]

print(matches[["CompanyName", "CompanyCategory", "Accounts.AccountCategory", "CompanyStatus"]])
print()
print(matches["Accounts.AccountCategory"].value_counts())
print()
print(f"Gasite in sample: {len(matches)} din {len(not_found)}")

ambiguous = matches[matches["Accounts.AccountCategory"].isin(["FULL", "AUDIT EXEMPTION SUBSIDIARY"])]
print(ambiguous[["CompanyName", "CompanyNumber", "Accounts.AccountCategory"]])