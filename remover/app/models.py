from typing import Optional
from sqlmodel import SQLModel, Field, create_engine

class Credential(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str
    password: str
    user_id: str
    app_id: str
    active: bool = True

class Job(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str
    status: str
    result_url: Optional[str] = None

engine = create_engine("sqlite:///remover.db")

def init_db():
    SQLModel.metadata.create_all(engine)
