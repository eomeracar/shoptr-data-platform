IF OBJECT_ID(N'dbo.orders', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.orders(
        order_id                            VARCHAR(32)                 NOT NULL,
        customer_id                         VARCHAR(32)                 NOT NULL,
        order_status                        VARCHAR(25)                 NOT NULL,
        order_purchase_timestamp            DATETIME2(0)                NOT NULL,
        order_approved_at                   DATETIME2(0)                NULL,
        order_delivered_carrier_date        DATETIME2(0)                NULL,
        order_delivered_customer_date       DATETIME2(0)                NULL,
        order_estimated_delivery_date       DATETIME2(0)                NOT NULL,

        CONSTRAINT PK_orders PRIMARY KEY(order_id),
        
        CONSTRAINT FK_orders_customers FOREIGN KEY (customer_id)
        REFERENCES dbo.customers(customer_id)
    )
END
GO