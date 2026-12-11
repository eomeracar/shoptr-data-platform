IF OBJECT_ID(N'dbo.product_category_name_translation', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.product_category_name_translation(
        product_category_name                VARCHAR(50)                NOT NULL,
        product_category_name_english        VARCHAR(50)                NOT NULL,

        CONSTRAINT PK_product_category_name_translation PRIMARY KEY(product_category_name)    
    )
END
GO