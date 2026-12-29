# Access Matrix

## Object privileges
| Object | grp_data_admins | grp_data_engineers | grp_data_analysts | grp_auditors |
|---|---|---|---|---|
| Catalog retail_gov | ALL PRIVILEGES | USE CATALOG | USE CATALOG | BROWSE |
| bronze.* | All (inherited) | Read, write, create | None | Metadata only |
| silver.customers, silver.orders | Owner | Read, write | Read | Metadata only |
| silver.employees | Owner | Read, write | None | Metadata only |
| gold.* | Owner | Read, write | Read | Metadata only |
| governance.* | All (inherited) | None | None | Metadata only |

Note: the admin group owns the silver and gold tables. It also holds ALL PRIVILEGES on the catalog.

## What each group sees
| Data | Admins | Engineers | Analysts |
|---|---|---|---|
| Email | Full | us***@example.com | *** |
| Phone | Full | ******1234 | *** |
| PAN (silver.customers) | Full | XXXXXXXXXX | XXXXXXXXXX |
| Salary (silver.employees) | Full | NULL | No access |
| Regions | All | All | North and West |

Full name is tagged as PII but left visible so analysts can identify customers. Review this with the data owner.
