from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///remover.db")
SessionLocal = sessionmaker(bind=engine)
