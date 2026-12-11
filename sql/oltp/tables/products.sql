IF OBJECT_ID(N'dbo.products', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.products(
        product_id                          VARCHAR(32)                 NOT NULL,
        product_category_name               VARCHAR(50)                 NULL,
        product_name_length                 SMALLINT                    NULL,
        product_description_length          SMALLINT                    NULL,
        product_photos_qty                  SMALLINT                    NULL,      
        product_weight_g                    INT                         NULL,
        product_length_cm                   SMALLINT                    NULL,
        product_height_cm                   SMALLINT                    NULL,
        product_width_cm                    SMALLINT                    NULL,

        CONSTRAINT PK_products PRIMARY KEY(product_id)    
    )
END
GO