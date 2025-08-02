from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession,async_sessionmaker
from sqlalchemy.orm import sessionmaker ,declarative_base
from sqlalchemy import Column,String,Integer,Boolean,ForeignKey,BigInteger,DATE,DateTime
from config import DATABASE_URL
from datetime import datetime
engine = create_async_engine(DATABASE_URL)
Base = declarative_base()
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)



class User(Base):
    __tablename__='users'

    id=Column(Integer,primary_key=True,autoincrement=True)
    username=Column(String)
    tg_id=Column(BigInteger)
    phone=Column(String)
    is_admin=Column(Boolean,default=False)

class Feedback(Base):
    __tablename__='feedbacks'
    id=Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(BigInteger,ForeignKey("users.tg_id"))
    title=Column(String)
    description=Column(String)
    answer=Column(String)
    create_at=Column(DATE,default=datetime.now)
    is_answered=Column(Boolean,default=False)

