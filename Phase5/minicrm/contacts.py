from sqlalchemy.orm import joinedload
from database import Session
from models import Contact, Company


# ── CREATE ─────────────────────────────────────────────────────────────────────

def create_contact(first_name, last_name, email=None, phone=None, company_id=None):
    """Add a new contact, optionally linked to a company."""
    session = Session()
    try:
        # If a company_id was given, verify it actually exists first
        if company_id is not None:
            company = session.get(Company, company_id)
            if not company:
                print(f"⚠️  No company found with id={company_id}. Contact will be unlinked.")
                company_id = None

        contact = Contact(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            company_id=company_id   # This is just an integer (the FK column)
        )
        session.add(contact)
        session.commit()
        session.refresh(contact)
        print(f"✅ Created contact: {contact}")
        return contact
    except Exception as e:
        session.rollback()
        print(f"❌ Error creating contact: {e}")
        return None
    finally:
        session.close()


# ── READ ───────────────────────────────────────────────────────────────────────

def get_contact(contact_id):
    """Fetch a single contact by ID."""
    session = Session()
    try:
        contact = (
            session.query(Contact)
            .options(joinedload(Contact.company))
            .filter(Contact.id == contact_id)
            .first()
        )
        if not contact:
            print(f"⚠️  No contact found with id={contact_id}")
        return contact
    finally:
        session.close()


def get_all_contacts():
    """Fetch all contacts, joined with their company name."""
    session = Session()
    try:
        # .join() performs a SQL JOIN so we can access company data in one query.
        # outerjoin() means: include contacts even if they have no company (company_id is NULL).
        contacts = (
            session.query(Contact)
            .options(joinedload(Contact.company))
            .order_by(Contact.last_name, Contact.first_name)
            .all()
        )
        return contacts
    finally:
        session.close()


def get_contacts_by_company(company_id):
    """Fetch all contacts belonging to a specific company."""
    session = Session()
    try:
        contacts = (
            session.query(Contact)
            .options(joinedload(Contact.company))
            .filter(Contact.company_id == company_id)
            .order_by(Contact.last_name)
            .all()
        )
        return contacts
    finally:
        session.close()


def search_contacts(keyword):
    """Search contacts by first name, last name, or email."""
    session = Session()
    try:
        pattern = f"%{keyword}%"
        results = (
            session.query(Contact)
            .options(joinedload(Contact.company))
            .filter(
                Contact.first_name.ilike(pattern) |
                Contact.last_name.ilike(pattern)  |
                Contact.email.ilike(pattern)
            )
            .all()
        )
        return results
    finally:
        session.close()


# ── UPDATE ─────────────────────────────────────────────────────────────────────

def update_contact(contact_id, first_name=None, last_name=None,
                   email=None, phone=None, company_id=None):
    """Update one or more fields on a contact."""
    session = Session()
    try:
        contact = session.get(Contact, contact_id)
        if not contact:
            print(f"⚠️  No contact found with id={contact_id}")
            return None

        if first_name  is not None: contact.first_name  = first_name
        if last_name   is not None: contact.last_name   = last_name
        if email       is not None: contact.email       = email
        if phone       is not None: contact.phone       = phone
        if company_id  is not None: contact.company_id  = company_id

        session.commit()
        session.refresh(contact)
        print(f"✅ Updated contact: {contact}")
        return contact
    except Exception as e:
        session.rollback()
        print(f"❌ Error updating contact: {e}")
        return None
    finally:
        session.close()


def unlink_company(contact_id):
    """Remove a contact's association with their company."""
    session = Session()
    try:
        contact = session.get(Contact, contact_id)
        if not contact:
            print(f"⚠️  No contact found with id={contact_id}")
            return None

        # Explicitly set the FK to None — this is a deliberate "set to NULL"
        # and is different from "not passed", so we handle it separately.
        contact.company_id = None
        session.commit()
        session.refresh(contact)
        print(f"✅ Unlinked contact id={contact_id} from their company.")
        return contact
    except Exception as e:
        session.rollback()
        print(f"❌ Error unlinking contact: {e}")
        return None
    finally:
        session.close()


# ── DELETE ─────────────────────────────────────────────────────────────────────

def delete_contact(contact_id):
    """Delete a contact and all their notes (cascade)."""
    session = Session()
    try:
        contact = session.get(Contact, contact_id)
        if not contact:
            print(f"⚠️  No contact found with id={contact_id}")
            return False

        session.delete(contact)
        session.commit()
        # Notes are deleted automatically via cascade="all, delete-orphan"
        # which we set on the relationship in models.py
        print(f"🗑️  Deleted contact id={contact_id} and all associated notes.")
        return True
    except Exception as e:
        session.rollback()
        print(f"❌ Error deleting contact: {e}")
        return False
    finally:
        session.close()