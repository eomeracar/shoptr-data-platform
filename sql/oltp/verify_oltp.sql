-- Verify the OLTP schema created by run_all.sql.
-- Run from the repo root: sqlcmd -S <server> -E -C -d ShopTR_OLTP -W -i sql/oltp/verify_oltp.sql
-- Example : sqlcmd -S localhost -E -C -d ShopTR_OLTP -W -i sql/oltp/verify_oltp.sql
-- Expected: 9 tables, 8 primary keys (geolocation has none, DD-I7), 6 foreign keys.
SET NOCOUNT ON;

-- 1. Tables with column count and primary key
SELECT
    t.name                              AS table_name,
    COUNT(c.column_id)                  AS column_count,
    pk.name                             AS pk_name
FROM sys.tables AS t
JOIN sys.columns AS c
    ON c.object_id = t.object_id
LEFT JOIN sys.key_constraints AS pk
    ON pk.parent_object_id = t.object_id
   AND pk.type = 'PK'
WHERE t.schema_id = SCHEMA_ID(N'dbo')
GROUP BY t.name, pk.name
ORDER BY t.name;

-- 2. Primary key columns, in key order
SELECT
    OBJECT_NAME(pk.parent_object_id)    AS table_name,
    pk.name                             AS pk_name,
    ic.key_ordinal                      AS key_position,
    c.name                              AS column_name
FROM sys.key_constraints AS pk
JOIN sys.index_columns AS ic
    ON ic.object_id = pk.parent_object_id
   AND ic.index_id = pk.unique_index_id
JOIN sys.columns AS c
    ON c.object_id = ic.object_id
   AND c.column_id = ic.column_id
WHERE pk.type = 'PK'
  AND pk.schema_id = SCHEMA_ID(N'dbo')
ORDER BY table_name, key_position;

-- 3. Foreign keys: child column -> parent column
SELECT
    fk.name                                             AS fk_name,
    OBJECT_NAME(fk.parent_object_id)                    AS child_table,
    COL_NAME(fkc.parent_object_id, fkc.parent_column_id)            AS child_column,
    OBJECT_NAME(fk.referenced_object_id)                AS parent_table,
    COL_NAME(fkc.referenced_object_id, fkc.referenced_column_id)    AS parent_column
FROM sys.foreign_keys AS fk
JOIN sys.foreign_key_columns AS fkc
    ON fkc.constraint_object_id = fk.object_id
WHERE fk.schema_id = SCHEMA_ID(N'dbo')
ORDER BY child_table, fk_name;
