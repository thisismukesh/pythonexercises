from database import Session
from models import Note, Contact


# ── CREATE ─────────────────────────────────────────────────────────────────────

def create_note(contact_id, body):
    """Add a note to a contact's record."""
    session = Session()
    try:
        # Always verify the parent record exists before creating a child
        contact = session.get(Contact, contact_id)
        if not contact:
            print(f"⚠️  No contact found with id={contact_id}. Cannot create note.")
            return None

        note = Note(contact_id=contact_id, body=body)
        session.add(note)
        session.commit()
        session.refresh(note)
        print(f"✅ Note added to contact id={contact_id}")
        return note
    except Exception as e:
        session.rollback()
        print(f"❌ Error creating note: {e}")
        return None
    finally:
        session.close()


# ── READ ───────────────────────────────────────────────────────────────────────

def get_note(note_id):
    """Fetch a single note by ID."""
    session = Session()
    try:
        note = session.get(Note, note_id)
        if not note:
            print(f"⚠️  No note found with id={note_id}")
        return note
    finally:
        session.close()


def get_notes_for_contact(contact_id):
    """Fetch all notes for a specific contact, newest first."""
    session = Session()
    try:
        notes = (
            session.query(Note)
            .filter(Note.contact_id == contact_id)
            .order_by(Note.created_at.desc())   # .desc() = newest first
            .all()
        )
        return notes
    finally:
        session.close()


# ── UPDATE ─────────────────────────────────────────────────────────────────────

def update_note(note_id, body):
    """Edit the body of an existing note."""
    session = Session()
    try:
        note = session.get(Note, note_id)
        if not note:
            print(f"⚠️  No note found with id={note_id}")
            return None

        # Notes only have one editable field — body.
        # No need for the "if x is not None" pattern here.
        note.body = body
        session.commit()
        session.refresh(note)
        print(f"✅ Updated note id={note_id}")
        return note
    except Exception as e:
        session.rollback()
        print(f"❌ Error updating note: {e}")
        return None
    finally:
        session.close()


# ── DELETE ─────────────────────────────────────────────────────────────────────

def delete_note(note_id):
    """Delete a single note by ID."""
    session = Session()
    try:
        note = session.get(Note, note_id)
        if not note:
            print(f"⚠️  No note found with id={note_id}")
            return False

        session.delete(note)
        session.commit()
        print(f"🗑️  Deleted note id={note_id}")
        return True
    except Exception as e:
        session.rollback()
        print(f"❌ Error deleting note: {e}")
        return False
    finally:
        session.close()