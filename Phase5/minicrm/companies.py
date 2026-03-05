from database import Session
from models import Company


# ── CREATE ─────────────────────────────────────────────────────────────────────

def create_company(name, industry=None, website=None):
    """Add a new company to the database."""
    session = Session()
    try:
        company = Company(name=name, industry=industry, website=website)
        session.add(company)      # Stage the new object
        session.commit()          # Write it to the database
        session.refresh(company)  # Pull the auto-generated id back into the object
        print(f"✅ Created company: {company}")
        return company
    except Exception as e:
        session.rollback()        # Undo everything if something went wrong
        print(f"❌ Error creating company: {e}")
        return None
    finally:
        session.close()           # Always close the session when done


# ── READ ───────────────────────────────────────────────────────────────────────

def get_company(company_id):
    """Fetch a single company by its ID."""
    session = Session()
    try:
        company = session.get(Company, company_id)
        if not company:
            print(f"⚠️  No company found with id={company_id}")
        return company
    finally:
        session.close()


def get_all_companies():
    """Fetch every company in the database."""
    session = Session()
    try:
        companies = session.query(Company).order_by(Company.name).all()
        return companies
    finally:
        session.close()


def search_companies(keyword):
    """Search companies by name (case-insensitive partial match)."""
    session = Session()
    try:
        results = (
            session.query(Company)
            .filter(Company.name.ilike(f"%{keyword}%"))
            .all()
        )
        return results
    finally:
        session.close()


# ── UPDATE ─────────────────────────────────────────────────────────────────────

def update_company(company_id, name=None, industry=None, website=None):
    """Update one or more fields on a company."""
    session = Session()
    try:
        company = session.get(Company, company_id)
        if not company:
            print(f"⚠️  No company found with id={company_id}")
            return None

        # Only update fields that were actually passed in
        if name     is not None: company.name     = name
        if industry is not None: company.industry = industry
        if website  is not None: company.website  = website

        session.commit()
        session.refresh(company)
        print(f"✅ Updated company: {company}")
        return company
    except Exception as e:
        session.rollback()
        print(f"❌ Error updating company: {e}")
        return None
    finally:
        session.close()


# ── DELETE ─────────────────────────────────────────────────────────────────────

def delete_company(company_id):
    """Delete a company by its ID."""
    session = Session()
    try:
        company = session.get(Company, company_id)
        if not company:
            print(f"⚠️  No company found with id={company_id}")
            return False

        session.delete(company)
        session.commit()
        print(f"🗑️  Deleted company id={company_id}")
        return True
    except Exception as e:
        session.rollback()
        print(f"❌ Error deleting company: {e}")
        return False
    finally:
        session.close()