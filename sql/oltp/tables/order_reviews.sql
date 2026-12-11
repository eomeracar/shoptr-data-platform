IF OBJECT_ID(N'dbo.order_reviews', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.order_reviews(
        review_id                           VARCHAR(32)                 NOT NULL,
        order_id                            VARCHAR(32)                 NOT NULL,
        review_score                        TINYINT                     NOT NULL,
        review_comment_title                NVARCHAR(50)                NULL,
        review_comment_message              NVARCHAR(255)               NULL,
        review_creation_date                DATETIME2(0)                NOT NULL,
        review_answer_timestamp             DATETIME2(0)                NOT NULL,

        CONSTRAINT PK_order_reviews PRIMARY KEY(review_id, order_id),
        
        CONSTRAINT FK_order_reviews_orders FOREIGN KEY (order_id)
        REFERENCES dbo.orders(order_id)
    )
END
GO