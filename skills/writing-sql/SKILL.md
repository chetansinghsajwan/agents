---
name: writing-sql
description: Writes, changes and reviews SQL queries, including unions, joins and CTEs. Use when writing, editing or reviewing SQL, a query, a view or a Databricks transform. General naming, comment and layout rules are in the writing-code skill. ERD diagrams of a query are in the building-sql-erd-html skill.
---

# Writing SQL

If a repo has its own SQL conventions (docs/style-guide.md), read them first and follow them where they conflict.

## Writing a union

- List the columns explicitly, in the same order, in every branch of `UNION` and `UNION ALL`. Never use `SELECT *` in a branch.
- Never use `UNION BY NAME` to skip the explicit list.
