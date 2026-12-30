-- Sample tables shaped like SAP S/4HANA Materials Management.
-- Names follow the usual MM objects. The rows are synthetic.
-- This is not an HCLTech export and not a live SAP client.

CREATE TABLE t001w (
    werks TEXT PRIMARY KEY,
    name1 TEXT NOT NULL,
    city TEXT NOT NULL,
    role TEXT NOT NULL
);

CREATE TABLE lfa1 (
    lifnr TEXT PRIMARY KEY,
    name1 TEXT NOT NULL,
    land1 TEXT NOT NULL,
    category TEXT NOT NULL
);

CREATE TABLE mara (
    matnr TEXT PRIMARY KEY,
    maktx TEXT NOT NULL,
    mtart TEXT NOT NULL,
    matkl TEXT NOT NULL,
    meins TEXT NOT NULL,
    category TEXT NOT NULL,
    completeness_pct REAL NOT NULL,
    missing_fields TEXT NOT NULL
);

CREATE TABLE marc (
    matnr TEXT NOT NULL,
    werks TEXT NOT NULL,
    minbe REAL NOT NULL,
    eisbe REAL NOT NULL,
    plifz INTEGER NOT NULL,
    PRIMARY KEY (matnr, werks)
);

CREATE TABLE mard (
    matnr TEXT NOT NULL,
    werks TEXT NOT NULL,
    lgort TEXT NOT NULL,
    labst REAL NOT NULL,
    stock_value REAL NOT NULL,
    last_issue_date TEXT,
    PRIMARY KEY (matnr, werks, lgort)
);

CREATE TABLE eban (
    banfn TEXT NOT NULL,
    bnfpo TEXT NOT NULL,
    matnr TEXT NOT NULL,
    werks TEXT NOT NULL,
    menge REAL NOT NULL,
    badat TEXT NOT NULL,
    ebeln TEXT,
    PRIMARY KEY (banfn, bnfpo)
);

CREATE TABLE ekko (
    ebeln TEXT PRIMARY KEY,
    lifnr TEXT NOT NULL,
    bedat TEXT NOT NULL,
    bsart TEXT NOT NULL,
    ekorg TEXT NOT NULL,
    waers TEXT NOT NULL
);

CREATE TABLE ekpo (
    ebeln TEXT NOT NULL,
    ebelp TEXT NOT NULL,
    matnr TEXT NOT NULL,
    werks TEXT NOT NULL,
    menge REAL NOT NULL,
    netpr REAL NOT NULL,
    eindt TEXT NOT NULL,
    confirmation_date TEXT,
    category TEXT NOT NULL,
    banfn TEXT,
    PRIMARY KEY (ebeln, ebelp)
);

CREATE TABLE ekbe (
    ebeln TEXT NOT NULL,
    ebelp TEXT NOT NULL,
    belnr TEXT NOT NULL,
    bewtp TEXT NOT NULL,
    budat TEXT NOT NULL,
    menge REAL NOT NULL,
    wrbtr REAL NOT NULL
);

CREATE TABLE mseg (
    mblnr TEXT NOT NULL,
    zeile TEXT NOT NULL,
    bwart TEXT NOT NULL,
    matnr TEXT NOT NULL,
    werks TEXT NOT NULL,
    menge REAL NOT NULL,
    budat TEXT NOT NULL,
    ebeln TEXT,
    PRIMARY KEY (mblnr, zeile)
);

CREATE TABLE stock_snapshot (
    year_month TEXT NOT NULL,
    werks TEXT NOT NULL,
    category TEXT NOT NULL,
    stock_value REAL NOT NULL,
    stockouts INTEGER NOT NULL,
    sku_locations INTEGER NOT NULL,
    PRIMARY KEY (year_month, werks, category)
);

CREATE TABLE exceptions (
    exception_id TEXT PRIMARY KEY,
    year_month TEXT NOT NULL,
    werks TEXT NOT NULL,
    matnr TEXT,
    ebeln TEXT,
    lifnr TEXT,
    family TEXT NOT NULL,
    code TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE sla_targets (
    kpi_id TEXT PRIMARY KEY,
    kpi_name TEXT NOT NULL,
    target_value REAL NOT NULL,
    unit TEXT NOT NULL,
    definition TEXT NOT NULL
);
