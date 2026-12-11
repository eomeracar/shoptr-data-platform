# Data Dictionary — Olist source data (DD)

Profile of the 9 Olist CSV files in `data/olist/`, used as the OLTP source.
Numbers come from `src/shoptr/profiling.py` (`profile_table`, `count_duplicate_keys`, `count_orphan_keys`).

**Verification status**
- ✅ number reproduced by `profiling.py`
- 🔲 number from an AI check; not yet reproduced by our own script (must be ✅ before merge)

**Column notes**
- *Type* is the pandas type from `pd.read_csv` defaults. `str` columns that hold dates are marked *date as text*.
- `float64` with nulls in a count/size column means "integer with nulls" (pandas `int64` cannot hold `NaN`).
- *Unique* = `Series.is_unique`.

---

## 1. Overview

| Table | Rows | Primary key | Description |
|---|---:|---|---|
| `olist_customers_dataset` | 99,441 ✅ | `customer_id` | One row per order's customer record (see DD-I1). |
| `olist_geolocation_dataset` | 1,000,163 ✅ | none | Lat/lng samples per zip code prefix. |
| `olist_order_items_dataset` | 112,650 ✅ | (`order_id`, `order_item_id`) | One row per item in an order. |
| `olist_order_payments_dataset` | 103,886 ✅ | (`order_id`, `payment_sequential`) ✅ | One row per payment method used for an order. |
| `olist_order_reviews_dataset` | 99,224 ✅ | (`review_id`, `order_id`) | Customer satisfaction survey answers. |
| `olist_orders_dataset` | 99,441 ✅ | `order_id` | Order header with status and lifecycle timestamps. |
| `olist_products_dataset` | 32,951 ✅ | `product_id` | Product catalog with category and dimensions. |
| `olist_sellers_dataset` | 3,095 ✅ | `seller_id` | Sellers on the marketplace. |
| `product_category_name_translation` | 71 ✅ | `product_category_name` | Portuguese → English category names. |

---

## 2. Tables

### 2.1 `olist_customers_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `customer_id` | str | 0 | yes | PK | Customer record **per order**; a new value for every order. |
| `customer_unique_id` | str | 0 | no | | The real person. 96,096 distinct values ✅. |
| `customer_zip_code_prefix` | int64 | 0 | no | | First 5 digits of the zip code. Must be read as text (DD-I2). |
| `customer_city` | str | 0 | no | | City name, lowercase, no accents. |
| `customer_state` | str | 0 | no | | Two-letter state code (e.g. `SP`). |

### 2.2 `olist_geolocation_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `geolocation_zip_code_prefix` | int64 | 0 | no | | Zip code prefix; many rows per prefix. |
| `geolocation_lat` | float64 | 0 | no | | Latitude. |
| `geolocation_lng` | float64 | 0 | no | | Longitude. |
| `geolocation_city` | str | 0 | no | | City name; spelling not consistent (DD-I5). |
| `geolocation_state` | str | 0 | no | | Two-letter state code. |

### 2.3 `olist_order_items_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `order_id` | str | 0 | no | PK, FK → orders | Order the item belongs to. |
| `order_item_id` | int64 | 0 | no | PK | Item sequence number inside the order (1, 2, …). |
| `product_id` | str | 0 | no | FK → products | Product sold. |
| `seller_id` | str | 0 | no | FK → sellers | Seller who fulfilled the item. |
| `shipping_limit_date` | str | 0 | no | | Date as text. Deadline for the seller to hand over to the carrier. |
| `price` | float64 | 0 | no | | Item price (BRL). |
| `freight_value` | float64 | 0 | no | | Freight cost for the item (BRL). |

### 2.4 `olist_order_payments_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `order_id` | str | 0 | no | PK, FK → orders | Order paid. |
| `payment_sequential` | int64 | 0 | no | PK | Sequence when an order is paid with several methods. |
| `payment_type` | str | 0 | no | | `credit_card`, `boleto`, `voucher`, `debit_card`, `not_defined`. |
| `payment_installments` | int64 | 0 | no | | Number of installments. |
| `payment_value` | float64 | 0 | no | | Amount paid with this method (BRL). |

### 2.5 `olist_order_reviews_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `review_id` | str | 0 | no | PK | Survey answer ID; can repeat across orders (DD-I3). |
| `order_id` | str | 0 | no | PK, FK → orders | Order reviewed. |
| `review_score` | int64 | 0 | no | | Score 1–5. |
| `review_comment_title` | str | 87,656 | no | | Optional comment title (Portuguese). |
| `review_comment_message` | str | 58,247 | no | | Optional comment text (Portuguese). |
| `review_creation_date` | str | 0 | no | | Date as text. Survey sent. |
| `review_answer_timestamp` | str | 0 | no | | Date as text. Survey answered. |

### 2.6 `olist_orders_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `order_id` | str | 0 | yes | PK | Order ID. |
| `customer_id` | str | 0 | yes | FK → customers | Customer record for this order (1:1, see DD-I1). |
| `order_status` | str | 0 | no | | `delivered`, `shipped`, `canceled`, `unavailable`, `invoiced`, `processing`, `created`, `approved`. |
| `order_purchase_timestamp` | str | 0 | no | | Date as text. Purchase time. |
| `order_approved_at` | str | 160 | no | | Date as text. Payment approval. |
| `order_delivered_carrier_date` | str | 1,783 | no | | Date as text. Handed to carrier. |
| `order_delivered_customer_date` | str | 2,965 | no | | Date as text. Delivered to customer. |
| `order_estimated_delivery_date` | str | 0 | no | | Date as text. Delivery date promised at purchase. |

### 2.7 `olist_products_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `product_id` | str | 0 | yes | PK | Product ID. |
| `product_category_name` | str | 610 | no | → translation (no FK, DL-003) | Category (Portuguese). |
| `product_name_lenght` | float64 | 610 | no | | Characters in the product name. Integer with nulls. Misspelled in source; `product_name_length` in OLTP (DD-I6). |
| `product_description_lenght` | float64 | 610 | no | | Characters in the description. Integer with nulls. Misspelled in source; `product_description_length` in OLTP (DD-I6). |
| `product_photos_qty` | float64 | 610 | no | | Number of photos. Integer with nulls. |
| `product_weight_g` | float64 | 2 | no | | Weight in grams. |
| `product_length_cm` | float64 | 2 | no | | Length in cm. |
| `product_height_cm` | float64 | 2 | no | | Height in cm. |
| `product_width_cm` | float64 | 2 | no | | Width in cm. |

### 2.8 `olist_sellers_dataset`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `seller_id` | str | 0 | yes | PK | Seller ID. |
| `seller_zip_code_prefix` | int64 | 0 | no | | Zip code prefix. Must be read as text (DD-I2). |
| `seller_city` | str | 0 | no | | City name. |
| `seller_state` | str | 0 | no | | Two-letter state code. |

### 2.9 `product_category_name_translation`
| Column | Type | Nulls | Unique | Key | Description |
|---|---|---:|---|---|---|
| `product_category_name` | str | 0 | yes | PK | Category (Portuguese). |
| `product_category_name_english` | str | 0 | yes | | Category (English). |

---

## 3. Relationships

Orphan check: child values (nulls excluded, as in SQL) missing from the parent. Source: `count_orphan_keys`.

| Child | Parent | Orphans |
|---|---|---:|
| `orders.customer_id` | `customers.customer_id` | 0 ✅ |
| `order_items.order_id` | `orders.order_id` | 0 ✅ |
| `order_items.product_id` | `products.product_id` | 0 ✅ |
| `order_items.seller_id` | `sellers.seller_id` | 0 ✅ |
| `order_payments.order_id` | `orders.order_id` | 0 ✅ |
| `order_reviews.order_id` | `orders.order_id` | 0 ✅ |
| `products.product_category_name` | `translation.product_category_name` | 13 ✅ (DD-I4) |

Reverse check: parents with no child rows (`count_orphan_keys` with `orders` as the child). These decide whether a relationship is "one or more" or "zero or more".

| Parent | Child | Parents without children |
|---|---|---:|
| `orders.order_id` | `order_items.order_id` | 775 ✅ |
| `orders.order_id` | `order_payments.order_id` | 1 ✅ |
| `orders.order_id` | `order_reviews.order_id` | 768 ✅ |

### ER sketch

Geolocation links to customers and sellers by zip code prefix only; it is not a key (many rows per prefix), so it is drawn as a loose link. Products link to the category translation by name, but without a foreign key in OLTP (DD-I4, DL-003), so that link is loose too. Solid lines are foreign keys in `ShopTR_OLTP`.

```mermaid
erDiagram
    customers ||--|| orders : "places (1 record per order)"
    orders ||--o{ order_items : contains
    orders ||--o{ order_payments : "paid by"
    orders ||--o{ order_reviews : "reviewed in"
    products ||--o{ order_items : "sold as"
    sellers ||--o{ order_items : fulfils
    product_category_name_translation |o..o{ products : "translates (no FK)"
    geolocation }o..o{ customers : "zip prefix"
    geolocation }o..o{ sellers : "zip prefix"

    customers {
        str customer_id PK "one per order"
        str customer_unique_id "the real person (DD-I1)"
        str customer_zip_code_prefix
    }
    orders {
        str order_id PK
        str customer_id FK
        str order_status
    }
    order_items {
        str order_id PK,FK
        int order_item_id PK
        str product_id FK
        str seller_id FK
    }
    order_payments {
        str order_id PK,FK
        int payment_sequential PK
    }
    order_reviews {
        str review_id PK
        str order_id PK,FK
    }
    products {
        str product_id PK
        str product_category_name
    }
    sellers {
        str seller_id PK
        str seller_zip_code_prefix
    }
    product_category_name_translation {
        str product_category_name PK
    }
    geolocation {
        str geolocation_zip_code_prefix
    }
```

---

## 4. Suspected data issues

| ID | Issue | Evidence (check → result) | Impact |
|---|---|---|---|
| DD-I1 | `customer_id` is per order, not per person. | `customers` rows = `orders` rows = 99,441 ✅; `orders.customer_id` unique ✅; `count_distinct` → 96,096 ✅ | Customer dimension must use `customer_unique_id`, or repeat-customer metrics are wrong. |
| DD-I2 | Zip code prefixes lose leading zeros when read as numbers. | `count_values_with_length` (read as text): all 99,441 values have 5 chars ✅; `count_values_below` (read as int, < 10000): 23,995 have 4 digits ✅ | Read as text; store as `CHAR(5)`. |
| DD-I3 | `review_id` is not unique; an order can have several reviews. | `count_duplicate_keys(["review_id"])` → 814 ✅; `(["order_id"])` → 551 ✅; `(["review_id","order_id"])` → 0 ✅ | PK is (`review_id`, `order_id`); review facts need deduplication rules. |
| DD-I4 | Categories missing from the translation table. | `count_orphan_keys` → 13 ✅ rows; `find_orphan_values` → categories `pc_gamer`, `portateis_cozinha_e_preparadores_de_alimentos` ✅ | No FK in OLTP; source kept as-is (DL-003). English category is NULL for these products; the DWH maps them to a fallback such as "Unknown". |
| DD-I5 | Inconsistent city spelling (accents). | `count_value` on `geolocation_city`: `sao paulo` 135,800 ✅, `são paulo` 24,918 ✅ | Normalize city names before grouping. |
| DD-I6 | Misspelled column names (`lenght`). | Column list of `olist_products_dataset` ✅ | Renamed to `*_length` when loading into OLTP (DL-003); the CSV loader maps the names. |
| DD-I7 | Geolocation has duplicate rows and no key. | `count_duplicate_keys` (all columns) → 261,831 ✅; `count_distinct` → 19,015 distinct prefixes ✅ | Aggregate to one row per prefix before joining. |
| DD-I8 | Some zip prefixes have no geolocation. | `count_orphan_keys` → customers: 278 ✅, sellers: 7 ✅ rows whose prefix is not in geolocation | Lat/lng NULL for those rows. |
| DD-I9 | Delivered orders without a delivery date. | `count_nulls_where`: `order_status == "delivered"` and `order_delivered_customer_date` null → 8 ✅ | Delivery-time metrics must exclude or flag them. |
| DD-I10 | Dates stored as text. | All timestamp columns read as `str` ✅ | Parse explicitly; store as `DATETIME2`. |
| DD-I11 | Geolocation points outside Brazil. | `count_rows_outside_ranges`: lat outside −33.8…5.3 or lng outside −74.0…−34.7 (approximate Brazil bounding box) → 42 ✅ rows | Kept in OLTP (DL-003); exclude or flag in the DWH before using coordinates. |
| DD-I12 | Payments with 0 installments. | `count_value`: `payment_installments == 0` → 2 ✅ rows | Kept in OLTP (DL-003); installment metrics must treat 0 as invalid. |
| DD-I13 | Payments with type `not_defined`. | `count_value`: `payment_type == "not_defined"` → 3 ✅ rows | Kept in OLTP (DL-003); exclude or map to "Unknown" in payment reports. |
