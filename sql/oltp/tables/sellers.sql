IF OBJECT_ID(N'dbo.sellers', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.sellers(
        seller_id                       VARCHAR(32)             NOT NULL,
        seller_zip_code_prefix          CHAR(5)                 NOT NULL,
        seller_city                     NVARCHAR(50)            NOT NULL,
        seller_state                    CHAR(2)                 NOT NULL,

        CONSTRAINT PK_sellers PRIMARY KEY(seller_id)    
    )
END
GO