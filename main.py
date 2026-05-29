import os
from sqlmodel import SQLModel, Field, create_engine, Session, select
from typing import Optional, Generator
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from dotenv import load_dotenv

load_dotenv()
# reads .env file into environment variables

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable not set")

engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

class Catalogue(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    done: bool = False