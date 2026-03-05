from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base

# --- COMPANY MODEL ---
# A company can have many contacts. (One-to-Many)
class Company(Base):
    __tablename__ = "companies"  # The actual table name in the database

    # --- Columns ---
    id         = Column(Integer, primary_key=True)  # Auto-increments with each new row
    name       = Column(String(100), nullable=False, unique=True)
    industry   = Column(String(100))
    website    = Column(String(200))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # --- Relationship ---
    # This is NOT a column in the DB. It's a Python-level link that lets you do:
    # company.contacts → returns a list of Contact objects belonging to this company.
    # back_populates="company" means the Contact model has a matching .company attribute.
    contacts = relationship("Contact", back_populates="company")

    def __repr__(self):
        return f"<Company id={self.id} name='{self.name}'>"


# --- CONTACT MODEL ---
# A contact belongs to one company. A contact can have many notes.
class Contact(Base):
    __tablename__ = "contacts"

    # --- Columns ---
    id         = Column(Integer, primary_key=True)
    first_name = Column(String(50), nullable=False)
    last_name  = Column(String(50), nullable=False)
    email      = Column(String(100), unique=True)
    phone      = Column(String(20))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # --- Foreign Key ---
    # This IS a real column in the DB. It stores the id of the related company.
    # It can be NULL — a contact doesn't have to belong to a company.
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)

    # --- Relationships ---
    # .company  → gives you the full Company object this contact belongs to
    # .notes    → gives you a list of Note objects written about this contact
    company = relationship("Company", back_populates="contacts")
    notes   = relationship("Note", back_populates="contact", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Contact id={self.id} name='{self.first_name} {self.last_name}'>"


# --- NOTE MODEL ---
# A note belongs to one contact. Simple log of interactions.
class Note(Base):
    __tablename__ = "notes"

    # --- Columns ---
    id         = Column(Integer, primary_key=True)
    body       = Column(Text, nullable=False)    # Text holds long strings, unlike String
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # --- Foreign Key ---
    # Every note MUST belong to a contact (nullable=False)
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)

    # --- Relationship ---
    # .contact → gives you the Contact object this note was written about
    contact = relationship("Contact", back_populates="notes")

    def __repr__(self):
        return f"<Note id={self.id} contact_id={self.contact_id}>"