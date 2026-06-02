# Product Catalogue with PostgreSQL

## Implement a persistent product catalogue using SQLModel and PostgreSQL.

- Define a SQLModel table class for Product with: auto-increment integer primary key, name (str), price (float), category (str), in_stock (bool, default True). Also define ProductCreate (no id) and ProductUpdate (all optional).

## Database CRUD Routes

Implement the following routes using session
- GET /products (list all)
- POST /products (create, return 201)
- PUT /products/{id} (partial update or 404).

Filtered List

Extend GET /products with two optional query parameters: category: Optional[str] = None and in_stock: Optional[bool] = None. Filter the database query accordingly. Use select(Product) with .where() clauses.