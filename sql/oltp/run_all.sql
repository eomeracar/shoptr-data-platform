-- Run from the repo root: sqlcmd -S <server> -E -C -i sql/oltp/run_all.sql
-- example sqlcmd -S localhost -E -C -i sql/oltp/run_all.sql
:on error exit
:r sql/oltp/00_create_database.sql
USE ShopTR_OLTP;
GO

:r sql/oltp/tables/customers.sql
:r sql/oltp/tables/sellers.sql
:r sql/oltp/tables/orders.sql
:r sql/oltp/tables/geolocation.sql
:r sql/oltp/tables/products.sql
:r sql/oltp/tables/product_category_name_translation.sql
:r sql/oltp/tables/order_items.sql
:r sql/oltp/tables/order_reviews.sql
:r sql/oltp/tables/order_payments.sql


