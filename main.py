import os
from sqlmodel import SQLModel, Field, create_engine, Session, select
from typing import Optional, Generator
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from dotenv import load_dotenv

# load_dotenv()
# # reads .env file into environment variables

# DATABASE_URL = os.getenv("DATABASE_URL")
# if not DATABASE_URL:
#     raise RuntimeError("DATABASE_URL environment variable not set")

# engine = create_engine(DATABASE_URL)

# def create_db_and_tables():
#     SQLModel.metadata.create_all(engine)

# def get_session() -> Generator[Session, None, None]:
#     with Session(engine) as session:
#         yield session

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     create_db_and_tables()
#     yield

# class Catalogue(SQLModel, table=True):
#     id: Optional[int] = Field(default=None, primary_key=True)
#     title: str
#     done: bool = False


from sqlmodel import SQLModel, Field
from typing import Optional

# --- BASE PRODUCT ATTRIBUTES ---
class ProductBase(SQLModel):
    name: str = Field(index=True)
    price: float = Field(gt=0)
    category: str = Field(index=True)
    in_stock: bool = Field(default=True)

# --- DATABASE TABLE MODEL ---
class Product(ProductBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

# --- CREATE MODEL ---
class ProductCreate(ProductBase):
    pass

# --- UPDATE MODEL ---
class ProductUpdate(SQLModel):
    name: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    in_stock: Optional[bool] = None

from fastapi import FastAPI, HTTPException, status, Depends, Query
from sqlmodel import Session, select
from typing import List

# Assuming get_session dependency is defined elsewhere and imported
# from database import get_session

app = FastAPI(title="Product Catalogue API")


# --- PART B & C: GET /products (With Filtering) ---
@app.get("/products", response_model=List[Product], status_code=status.HTTP_200_OK)
async def list_products(
    category: Optional[str] = Query(default=None),
    in_stock: Optional[bool] = Query(default=None),
    session: Session = Depends(get_session)
):
    # Initialize the base query statement
    statement = select(Product)
    
    # Dynamically apply Part C filtering criteria using .where()
    if category is not None:
        statement = statement.where(Product.category == category)
        
    if in_stock is not None:
        statement = statement.where(Product.in_stock == in_stock)
        
    products = session.exec(statement).all()
    return products


# --- PART B: POST /products ---
@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
async def create_product(product_in: ProductCreate, session: Session = Depends(get_session)):
    db_product = Product.model_validate(product_in)
    session.add(db_product)
    session.commit()
    session.refresh(db_product)
    return db_product


# --- PART B: PUT /products/{id} (Partial Update) ---
@app.put("/products/{id}", response_model=Product, status_code=status.HTTP_200_OK)
async def update_product(
    id: int, 
    product_update: ProductUpdate, 
    session: Session = Depends(get_session)
):
    # Fetch existing product or raise 404
    db_product = session.get(Product, id)
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {id} not found."
        )
        
    # Extract sent data, ignoring omitted/None fields
    update_data = product_update.model_dump(exclude_unset=True)
    
    # Overwrite database record with new values
    for key, value in update_data.items():
        setattr(db_product, key, value)
        
    session.add(db_product)
    session.commit()
    session.refresh(db_product)
    return db_product
