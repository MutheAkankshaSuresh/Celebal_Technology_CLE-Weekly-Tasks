# 🔐 Data Governance Fundamentals
**Groups · GRANT/REVOKE · Ownership · Tags · Column Masks · Row Filters · Lineage · Audit**
Celebal Technology · Databricks Free Edition (Serverless) · Unity Catalog · SQL + PySpark

## 📌 Table of Contents
1. Project Overview
2. Tasks and Where They Are Covered
3. Workflow
4. Project Structure
5. How to Run
6. Step-by-Step: Code and Results
7. Access Matrix
8. Key Learnings and Observations
9. Conclusion

## 🎯 Project Overview
A retail company holds customer PII, sales and salary data. This project builds a governed bronze, silver and gold lakehouse on synthetic data, so that each group sees only what it needs.

| Item | Value |
|---|---|
| Catalog | `retail_gov` |
| Schemas | `bronze`, `silver`, `gold`, `governance` |
| Groups | `grp_data_admins`, `grp_data_engineers`, `grp_data_analysts`, `grp_auditors` |
| Data | Synthetic customers, orders, employees |

## ✅ Tasks and Where They Are Covered
| # | Task | Notebook |
|---|---|---|
| T1 | Create groups | UI |
| T2 | GRANT and REVOKE on catalog, schema, table | 06 |
| T3 | Column masks and row filters | 05 |
| T4 | Comments and tags | 04 |
| T5 | Ownership, lineage, audit | 06, 07 |
| T6 | Access matrix and persona tests | This file, 08 |

## 🔄 Workflow
```mermaid
flowchart LR
  A[Setup] --> B[Bronze] --> C[Silver] --> D[Gold]
  D --> E[Comments and tags] --> F[Masks and filters] --> G[Grants and ownership] --> H[Lineage and audit] --> I[Validation]
```

## 📁 Project Structure
```
├── notebooks/
│   ├── 01_setup.sql
│   ├── 02_bronze_ingest.sql
│   ├── 03_silver_gold.sql
│   ├── 04_comments_tags.sql
│   ├── 05_masks_row_filters.sql
│   ├── 06_grants_ownership.sql
│   ├── 07_lineage_audit.sql
│   └── 08_validation.sql
├── screenshots/
└── README.md
```

## 🚀 How to Run
1. Import the notebooks into Databricks Free Edition and select Serverless.
2. Create the four groups (Settings > Identity and access). Add yourself to `grp_data_admins` only.
3. Create the catalog `retail_gov` in the Catalog UI with Default storage.
4. Run notebooks 01 to 08 in order.
5. Switch groups one at a time and run 08 again for each.

## 🧪 Step-by-Step: Code and Results
The numbers below are **expected results**, calculated from the data generation logic. Screenshots are the evidence of the actual run.

### Part 1 · Setup and Bronze (01, 02)
| Table | Expected rows | Note |
|---|---|---|
| bronze.customers | 205 | 5 duplicates, 4 missing emails |
| bronze.orders | 1,000 | 10 negative amounts |
| bronze.employees | 40 | |

📷 `screenshots/01_bronze_counts.png`

### Part 2 · Silver and Gold (03)
```sql
SELECT ... FROM (SELECT *, row_number() OVER (PARTITION BY customer_id ORDER BY ingested_at DESC) AS rn
                 FROM bronze.customers)
WHERE rn = 1 AND email IS NOT NULL;
```
| Table | Expected rows |
|---|---|
| silver.customers | 196 |
| silver.orders | 970 (10 negative and 20 without a valid customer removed) |
| silver.employees | 40 |
| gold.sales_summary | 220 |
| gold.customer_360 | 196 |

A `CHECK (amount > 0)` constraint is added in 03 and dropped in 05 before the row filter is applied. The `WHERE o.amount > 0` filter still removes bad rows at load time.

📷 `screenshots/02_silver_gold.png`

### Part 3 · Comments and Tags (04)
All 8 tables get a comment and three tags (`data_layer`, `data_domain`, `classification`). Sensitive columns get a `pii_type` tag.

📷 `screenshots/03_tags.png`

### Part 4 · Column Masks and Row Filters (05)
```sql
ALTER TABLE silver.customers ALTER COLUMN email SET MASK governance.mask_email;
ALTER TABLE silver.customers SET ROW FILTER governance.region_filter ON (region);
```
6 column masks and 4 row filters. Region access is read from `governance.region_access`.

| Rows visible | Admin / Engineer | Analyst (North, West) |
|---|---|---|
| silver.customers | 196 | 98 |
| silver.orders | 970 | 490 |
| gold.sales_summary | 220 | 110 |
| gold.customer_360 | 196 | 98 |

📷 `screenshots/04_masked_admin.png`, `05_masked_analyst.png`

### Part 5 · GRANT, REVOKE and Ownership (06)
```sql
GRANT SELECT ON TABLE retail_gov.silver.employees TO `grp_data_analysts`;
REVOKE SELECT ON TABLE retail_gov.silver.employees FROM `grp_data_analysts`;
ALTER TABLE retail_gov.silver.customers OWNER TO `grp_data_admins`;
```
Expected: the analyst grant on `silver.employees` appears, then disappears. Silver and gold tables are owned by `grp_data_admins`.

📷 `screenshots/06_grants.png`

### Part 6 · Lineage and Audit (07)
Lineage flows from bronze to silver to gold. View it in Catalog Explorer > `gold.customer_360` > Lineage. System tables may not be available in every workspace.

📷 `screenshots/07_lineage.png`

### Part 7 · Validation (08)
| Persona | Checks |
|---|---|
| Admin | All regions, raw email and salary, no duplicates or bad amounts, 6 masks, 4 filters |
| Engineer | All regions, partial email, PAN and salary hidden |
| Analyst | North and West only, email and phone hidden, bronze denied |
| Auditor | Silver and bronze reads denied |

📷 `screenshots/08_validation_<persona>.png`

## 🗂 Access Matrix
| Object | Admins | Engineers | Analysts | Auditors |
|---|---|---|---|---|
| bronze.* | All | Read, write, create | None | Metadata only |
| silver.customers, orders | All | Read, write, create | Read | Metadata only |
| silver.employees | All | Read, write, create | None | Metadata only |
| gold.* | All | Read, write, create | Read | Metadata only |

| Data | Admins | Engineers | Analysts |
|---|---|---|---|
| Email | Full | us***@example.com | *** |
| Phone | Full | ******1234 | *** |
| PAN (silver) | Full | XXXXXXXXXX | XXXXXXXXXX |
| Salary (silver) | Full | NULL | No access |

## 🧠 Key Learnings and Observations
- A grant decides whether a table can be read. Masks and filters decide what is seen in it.
- Masks do not carry over to a table built from a masked table, so gold.customer_360 has its own.
- Pipelines must run with full access, or filtered and masked values get written downstream.
- Bronze holds raw PII and is protected by grants only.

## 🏁 Conclusion
The project applies groups, least-privilege grants, ownership, classification, masking, row filtering and lineage to one retail dataset. Future work: ABAC policies with governed tags, identity provider sync and CI/CD.

**Submitted by:** [Your name] | **Institute:** [Your college] | **Program:** Celebal Technology | **Week:** [Week number]
