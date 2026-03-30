import json
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase


def get_engin():
    with open('settings_marketnet.json','r') as f:
        config = json.load(f)

    url = URL.create(
        drivername="postgresql+psycopg",
        username=config['user'],
        password=config['password'],
        host=config['host'],
        port=config['port'],
        database=config['db_name']
    )

    return create_engine(url,echo=True)


engine = get_engin()

SessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine)

class Base(DeclarativeBase):
    pass
