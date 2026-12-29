# Questions your reviewer may ask

**Why governance?** To protect sensitive data, give each person only what they need, make ownership clear and keep changes traceable.

**What is the hierarchy?** Metastore > catalog > schema > table, view, function or volume.

**What is needed to read a table?** USE CATALOG, USE SCHEMA and SELECT.

**Are privileges inherited?** Yes, from catalog to schema to table. Revoking on a table does not remove a grant made on its schema.

**Grant versus row filter and mask?** A grant decides whether you can read the table. A filter decides which rows and a mask decides what column values you get.

**Why groups?** Access is managed once per role instead of once per person.

**Managed versus external table?** Unity Catalog manages the files of a managed table. An external table points to storage you manage.

**What is lineage used for?** Finding where data came from and what will break if a table changes.

**What would you improve?** ABAC policies, identity provider sync, CI/CD and alerts on audit events.
