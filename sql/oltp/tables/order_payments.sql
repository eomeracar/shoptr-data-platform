IF OBJECT_ID(N'dbo.order_payments', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.order_payments(
        order_id                            VARCHAR(32)                 NOT NULL,
        payment_sequential                  SMALLINT                    NOT NULL,
        payment_type                        VARCHAR(25)                 NOT NULL,
        payment_installments                TINYINT                     NOT NULL,
        payment_value                       DECIMAL(9,2)                NOT NULL,

        CONSTRAINT PK_order_payments PRIMARY KEY(order_id, payment_sequential),
        
        CONSTRAINT FK_order_payments_orders FOREIGN KEY (order_id)
        REFERENCES dbo.orders(order_id)
    )
END
GO