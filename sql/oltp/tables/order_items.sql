IF OBJECT_ID(N'dbo.order_items', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.order_items(
        order_id                            VARCHAR(32)                 NOT NULL,
        order_item_id                       SMALLINT                    NOT NULL,
        product_id                          VARCHAR(32)                 NOT NULL,
        seller_id                           VARCHAR(32)                 NOT NULL,
        shipping_limit_date                 DATETIME2(0)                NOT NULL,
        price                               DECIMAL(9,2)                NOT NULL,
        freight_value                       DECIMAL(9,2)                NOT NULL,

        CONSTRAINT PK_order_items PRIMARY KEY(order_id, order_item_id),
        
        CONSTRAINT FK_order_items_orders FOREIGN KEY (order_id)
        REFERENCES dbo.orders(order_id),
        
        CONSTRAINT FK_order_items_products FOREIGN KEY (product_id)
        REFERENCES dbo.products(product_id),
        
        CONSTRAINT FK_order_items_sellers FOREIGN KEY (seller_id)
        REFERENCES dbo.sellers(seller_id)
    )
END
GO