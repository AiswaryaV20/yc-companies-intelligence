from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from urllib.parse import quote_plus

from db.models import Base

load_dotenv()

password = quote_plus(os.getenv("DB_PASSWORD"))

DB_URL = (
    f"postgresql+psycopg://{os.getenv('DB_USER')}:"
    f"{password}@"
    f"{os.getenv('DB_HOST')}:"
    f"{os.getenv('DB_PORT')}/"
    f"{os.getenv('DB_NAME')}"
)

engine = create_engine(DB_URL, echo=True)

def init_db():
    Base.metadata.create_all(engine)
    print("✅ All tables created successfully")

if __name__ == "__main__":
    init_db()
