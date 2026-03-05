from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# --- 1. The Engine ---
# This is your connection to the database.
# "sqlite:///crm.db" means: use SQLite, create a file called crm.db
# in the same folder as this script.
engine = create_engine("sqlite:///crm.db", echo=False)
# echo=True would print every SQL query SQLAlchemy runs — useful for debugging.

# --- 2. The Base ---
# All our model classes will inherit from this.
# It's what links a Python class to a database table.
Base = declarative_base()

# --- 3. The Session Factory ---
# A session is like a "workspace" for database operations.
# You stage changes in a session, then commit them to actually save.
Session = sessionmaker(bind=engine)

# --- 4. init_db() ---
# Call this once at startup. It looks at all classes that inherit
# from Base and creates their corresponding tables if they don't exist yet.
# It's safe to call every time — it won't overwrite existing tables.
def init_db():
    from models import Contact, Company, Note  # import here to avoid circular imports
    Base.metadata.create_all(engine)
    print("Database initialized.")