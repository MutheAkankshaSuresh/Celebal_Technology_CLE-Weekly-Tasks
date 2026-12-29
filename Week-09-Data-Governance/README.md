# Retail Data Governance with Unity Catalog

A governed medallion lakehouse on Databricks Free Edition, built on synthetic retail data.

## Problem
A retail company holds customer PII, sales and salary data. Without governance anyone with access can read everything, nobody knows who owns a table, and changes cannot be traced.

## Solution
| Requirement | Implementation | Notebook |
|---|---|---|
| Groups | 4 account groups | UI (step 2) |
| Ownership | Silver and gold tables owned by a group | 06 |
| GRANT / REVOKE | Catalog, schema and table level | 06 |
| Comments and tags | Tables and sensitive columns | 04 |
| Column masks | Email, phone, PAN, salary | 05 |
| Row filters | Region based, driven by a mapping table | 05 |
| Lineage and audit | Catalog Explorer, system tables, history | 07 |
| Testing | Persona based PASS/FAIL checks | 08 |

## Architecture
```mermaid
flowchart LR
  G[Synthetic data] --> B[Bronze: raw]
  B --> S[Silver: clean]
  S --> Au[Gold: reporting]
  Gov[Governance: masks, filters, mapping] -.-> S
  Gov -.-> Au
```

## How to execute

### 1. Account and import
1. Sign up for Databricks Free Edition and open the workspace.
2. Workspace > your user folder > Import. Upload the 8 `.sql` files from `notebooks/`.
3. Attach each notebook to Serverless compute.

### 2. Create groups
1. Click your profile > Settings > Identity and access > Groups > Manage.
2. Add group > **Add new**. Create `grp_data_admins`, `grp_data_engineers`, `grp_data_analysts`, `grp_auditors`.
3. Add yourself to `grp_data_admins` only.

Use these exact names. Do not use the built-in `admins` or `users` groups.

### 3. Create the catalog
Catalog > + > Create a catalog > name `retail_gov`, type Standard, Default storage.
Creating it in the UI avoids the "Metastore storage root URL does not exist" error that SQL or the API can give.

### 4. Run notebooks in order
| Notebook | Expected result |
|---|---|
| 01_setup | Four schemas created |
| 02_bronze_ingest | 205 customers, 1000 orders, 40 employees |
| 03_silver_gold | Clean silver tables and two gold tables |
| 04_comments_tags | Comments and tags visible in Catalog Explorer |
| 05_masks_row_filters | Masks and filters applied |
| 06_grants_ownership | Grants listed; the revoked grant disappears |
| 07_lineage_audit | Governance metadata, lineage, history |
| 08_validation | All checks PASS for admin |

Order matters: the pipeline runs before masks are applied. To re-run everything, be in `grp_data_admins` and start again from 01 (it drops the four project schemas).

### 5. Test each persona
1. Remove yourself from `grp_data_admins` and add yourself to `grp_data_engineers`.
2. Wait a few minutes, then start a new compute session.
3. Run 08_validation and take a screenshot.
4. Repeat for `grp_data_analysts` and `grp_auditors`.
5. Move back to `grp_data_admins`.

If you can add a second user to the workspace, test with that account for stronger proof.

### 6. View lineage and owners
Catalog > retail_gov > gold > customer_360 > Lineage > See lineage graph. The Overview tab shows owner, comment and tags. The Permissions tab shows grants.

## Screenshots to submit (save in `screenshots/`)
1. Groups page
2. Catalog tree with all schemas
3. Table overview with comment, tags and owner
4. Permissions tab
5. Lineage graph
6. Same query as admin, engineer and analyst
7. Validation results for each persona

## Design decisions
- Grants go to groups, so joining or leaving needs no SQL change.
- Analysts have no bronze access because it holds raw PII.
- Masks are set again on gold.customer_360, because a table built from another does not get its masks.
- Region rules live in a table, so access changes need no function rewrite.

## Limitations and future work
- Data is synthetic and small.
- Bronze is protected by grants only, not masks.
- On a full Databricks workspace: use ABAC policies with governed tags to apply masks across many tables, sync groups from an identity provider, and deploy with CI/CD.
