from database import init_db
from companies import (create_company, get_all_companies, get_company,
                       search_companies, update_company, delete_company)
from contacts import (create_contact, get_all_contacts, get_contact,
                      search_contacts, update_contact, unlink_company,
                      delete_contact, get_contacts_by_company)
from notes import (create_note, get_notes_for_contact, update_note, delete_note)


# ── DISPLAY HELPERS ────────────────────────────────────────────────────────────
# These functions handle printing — kept separate from logic functions.
# A function should do one thing. "Fetch data" and "print data" are two things.

def display_company(company):
    print(f"\n  [{company.id}] {company.name}")
    print(f"      Industry : {company.industry or '—'}")
    print(f"      Website  : {company.website  or '—'}")
    print(f"      Created  : {company.created_at.strftime('%Y-%m-%d')}")

def display_contact(contact):
    company_name = contact.company.name if contact.company else "—"
    print(f"\n  [{contact.id}] {contact.first_name} {contact.last_name}")
    print(f"      Email   : {contact.email   or '—'}")
    print(f"      Phone   : {contact.phone   or '—'}")
    print(f"      Company : {company_name}")
    print(f"      Created : {contact.created_at.strftime('%Y-%m-%d')}")

def display_note(note):
    print(f"\n  [{note.id}] {note.created_at.strftime('%Y-%m-%d %H:%M')}")
    print(f"      {note.body}")


# ── COMPANY MENU ───────────────────────────────────────────────────────────────

def company_menu():
    while True:
        print("\n── Companies ──────────────────────")
        print("  1. List all companies")
        print("  2. Search companies")
        print("  3. Add a company")
        print("  4. Edit a company")
        print("  5. Delete a company")
        print("  0. Back")
        choice = input("\nChoice: ").strip()

        if choice == "1":
            companies = get_all_companies()
            if not companies:
                print("No companies yet.")
            for c in companies:
                display_company(c)

        elif choice == "2":
            kw = input("Search keyword: ").strip()
            results = search_companies(kw)
            if not results:
                print("No matches found.")
            for c in results:
                display_company(c)

        elif choice == "3":
            name     = input("Company name (required): ").strip()
            industry = input("Industry (optional): ").strip() or None
            website  = input("Website (optional): ").strip() or None
            if name:
                create_company(name, industry, website)
            else:
                print("⚠️  Name is required.")

        elif choice == "4":
            cid = input("Company ID to edit: ").strip()
            if not cid.isdigit():
                print("⚠️  Please enter a valid number.")
                continue
            company = get_company(int(cid))
            if company:
                display_company(company)
                name     = input("New name     (Enter to keep current): ").strip() or None
                industry = input("New industry (Enter to keep current): ").strip() or None
                website  = input("New website  (Enter to keep current): ").strip() or None
                update_company(int(cid), name=name, industry=industry, website=website)

        elif choice == "5":
            cid = input("Company ID to delete: ").strip()
            if not cid.isdigit():
                print("⚠️  Please enter a valid number.")
                continue
            confirm = input(f"Delete company id={cid}? This cannot be undone. (y/n): ").strip().lower()
            if confirm == "y":
                delete_company(int(cid))

        elif choice == "0":
            break


# ── CONTACT MENU ───────────────────────────────────────────────────────────────

def contact_menu():
    while True:
        print("\n── Contacts ───────────────────────")
        print("  1. List all contacts")
        print("  2. Search contacts")
        print("  3. Add a contact")
        print("  4. Edit a contact")
        print("  5. Unlink contact from company")
        print("  6. Delete a contact")
        print("  7. View contacts by company")
        print("  0. Back")
        choice = input("\nChoice: ").strip()

        if choice == "1":
            contacts = get_all_contacts()
            if not contacts:
                print("No contacts yet.")
            for c in contacts:
                display_contact(c)

        elif choice == "2":
            kw = input("Search keyword: ").strip()
            results = search_contacts(kw)
            if not results:
                print("No matches found.")
            for c in results:
                display_contact(c)

        elif choice == "3":
            first = input("First name (required): ").strip()
            last  = input("Last name  (required): ").strip()
            if not first or not last:
                print("⚠️  First and last name are required.")
                continue
            email      = input("Email (optional): ").strip() or None
            phone      = input("Phone (optional): ").strip() or None
            company_id = input("Company ID (optional): ").strip()
            company_id = int(company_id) if company_id.isdigit() else None
            create_contact(first, last, email, phone, company_id)

        elif choice == "4":
            cid = input("Contact ID to edit: ").strip()
            if not cid.isdigit():
                print("⚠️  Please enter a valid number.")
                continue
            contact = get_contact(int(cid))
            if contact:
                display_contact(contact)
                first      = input("New first name  (Enter to keep): ").strip() or None
                last       = input("New last name   (Enter to keep): ").strip() or None
                email      = input("New email       (Enter to keep): ").strip() or None
                phone      = input("New phone       (Enter to keep): ").strip() or None
                company_id = input("New company ID  (Enter to keep): ").strip()
                company_id = int(company_id) if company_id.isdigit() else None
                update_contact(int(cid), first_name=first, last_name=last,
                               email=email, phone=phone, company_id=company_id)

        elif choice == "5":
            cid = input("Contact ID to unlink: ").strip()
            if cid.isdigit():
                unlink_company(int(cid))

        elif choice == "6":
            cid = input("Contact ID to delete: ").strip()
            if not cid.isdigit():
                print("⚠️  Please enter a valid number.")
                continue
            confirm = input(f"Delete contact id={cid} and all their notes? (y/n): ").strip().lower()
            if confirm == "y":
                delete_contact(int(cid))

        elif choice == "7":
            cid = input("Company ID: ").strip()
            if not cid.isdigit():
                print("⚠️  Please enter a valid number.")
                continue
            contacts = get_contacts_by_company(int(cid))
            if not contacts:
                print("No contacts found for that company.")
            for c in contacts:
                display_contact(c)

        elif choice == "0":
            break


# ── NOTES MENU ─────────────────────────────────────────────────────────────────

def notes_menu():
    while True:
        print("\n── Notes ──────────────────────────")
        print("  1. View notes for a contact")
        print("  2. Add a note to a contact")
        print("  3. Edit a note")
        print("  4. Delete a note")
        print("  0. Back")
        choice = input("\nChoice: ").strip()

        if choice == "1":
            cid = input("Contact ID: ").strip()
            if not cid.isdigit():
                print("⚠️  Please enter a valid number.")
                continue
            notes = get_notes_for_contact(int(cid))
            if not notes:
                print("No notes for this contact.")
            for n in notes:
                display_note(n)

        elif choice == "2":
            cid  = input("Contact ID: ").strip()
            body = input("Note: ").strip()
            if cid.isdigit() and body:
                create_note(int(cid), body)

        elif choice == "3":
            nid  = input("Note ID to edit: ").strip()
            body = input("New note text: ").strip()
            if nid.isdigit() and body:
                update_note(int(nid), body)

        elif choice == "4":
            nid = input("Note ID to delete: ").strip()
            if not nid.isdigit():
                print("⚠️  Please enter a valid number.")
                continue
            confirm = input(f"Delete note id={nid}? (y/n): ").strip().lower()
            if confirm == "y":
                delete_note(int(nid))

        elif choice == "0":
            break


# ── MAIN MENU ──────────────────────────────────────────────────────────────────

def main():
    init_db()   # Create tables if they don't exist yet
    print("\n Welcome to Mini CRM")

    while True:
        print("\n══════════════════════════════════")
        print("  1. Companies")
        print("  2. Contacts")
        print("  3. Notes")
        print("  0. Quit")
        print("══════════════════════════════════")
        choice = input("Choice: ").strip()

        if   choice == "1": company_menu()
        elif choice == "2": contact_menu()
        elif choice == "3": notes_menu()
        elif choice == "0":
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()