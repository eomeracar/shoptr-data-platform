IF OBJECT_ID(N'dbo.customers', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.customers(
        customer_id                     VARCHAR(32)             NOT NULL,
        customer_unique_id              VARCHAR(32)             NOT NULL,
        customer_zip_code_prefix        CHAR(5)                 NOT NULL,
        customer_city                   NVARCHAR(50)            NOT NULL,
        customer_state                  CHAR(2)                 NOT NULL,

        CONSTRAINT PK_customers PRIMARY KEY(customer_id)    
    )
END
GO