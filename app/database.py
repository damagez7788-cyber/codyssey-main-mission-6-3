"""Depends로 요청별 DB 세션을 열고 닫는다."""
import os
from pathlib import Path
from sqlalchemy import create_engine,event
from sqlalchemy.orm import DeclarativeBase,sessionmaker

class Base(DeclarativeBase):pass
DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///'+str(Path(__file__).resolve().parents[1]/'data.sqlite3'))
engine=create_engine(DATABASE_URL,connect_args={'check_same_thread':False})
@event.listens_for(engine,'connect')
def enable_foreign_keys(connection,record):connection.execute('PRAGMA foreign_keys=ON')
SessionLocal=sessionmaker(engine,expire_on_commit=False)
def get_db():
    with SessionLocal() as session:yield session
