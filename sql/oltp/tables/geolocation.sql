IF OBJECT_ID(N'dbo.geolocation', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.geolocation(
        geolocation_zip_code_prefix         CHAR(5)                     NOT NULL,
        geolocation_lat                     DECIMAL(9,6)                NOT NULL,
        geolocation_lng                     DECIMAL(9,6)                NOT NULL,
        geolocation_city                    NVARCHAR(50)                NOT NULL,
        geolocation_state                   CHAR(2)                     NOT NULL
    )
END
GO