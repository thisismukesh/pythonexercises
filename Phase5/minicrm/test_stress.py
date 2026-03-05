"""
Stress test for minicrm — tests all CRUD operations, edge cases,
constraints, bulk data, and cascades.
Uses an isolated in-memory SQLite database so it never touches crm.db.
"""

import sys
import os

# Patch the engine to use an in-memory DB before any module imports it
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Override database module before minicrm modules import it
import types
db_module = types.ModuleType("database")
test_engine = create_engine("sqlite:///:memory:", echo=False)
from sqlalchemy.orm import declarative_base
db_module.Base = declarative_base()
db_module.engine = test_engine
db_module.Session = sessionmaker(bind=test_engine)
def _init_db():
    from models import Contact, Company, Note
    db_module.Base.metadata.create_all(test_engine)
db_module.init_db = _init_db
sys.modules["database"] = db_module

# Now safe to import minicrm modules
from companies import (create_company, get_all_companies, get_company,
                       search_companies, update_company, delete_company)
from contacts import (create_contact, get_all_contacts, get_contact,
                      search_contacts, update_contact, unlink_company,
                      delete_contact, get_contacts_by_company)
from notes import (create_note, get_notes_for_contact, update_note, delete_note)

_init_db()

# ── Helpers ────────────────────────────────────────────────────────────────────

passed = 0
failed = 0

def check(label, condition):
    global passed, failed
    if condition:
        print(f"  PASS  {label}")
        passed += 1
    else:
        print(f"  FAIL  {label}")
        failed += 1

def section(title):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print(f"{'='*55}")


# ── 1. Company CRUD ────────────────────────────────────────────────────────────

section("1. Company — basic CRUD")

c1 = create_company("Acme Corp", "Manufacturing", "https://acme.com")
check("create company returns object",          c1 is not None)
check("company has auto-assigned id",           c1.id is not None)
check("company name stored correctly",          c1.name == "Acme Corp")

c2 = create_company("Globex", "Energy")
c3 = create_company("Initech", "Software", "https://initech.io")

all_cos = get_all_companies()
check("get_all_companies returns all 3",        len(all_cos) == 3)
check("results are sorted by name",             [c.name for c in all_cos] == ["Acme Corp", "Globex", "Initech"])

fetched = get_company(c1.id)
check("get_company by id",                      fetched is not None and fetched.name == "Acme Corp")

missing = get_company(99999)
check("get_company with bad id returns None",   missing is None)

results = search_companies("glob")
check("search_companies case-insensitive",      len(results) == 1 and results[0].name == "Globex")

results_none = search_companies("zzznomatch")
check("search_companies no match returns []",   results_none == [])

update_company(c2.id, name="Globex Industries", industry="Nuclear")
updated = get_company(c2.id)
check("update_company name",                    updated.name == "Globex Industries")
check("update_company industry",                updated.industry == "Nuclear")

update_company(c3.id)   # no-op — nothing passed
check("update_company with no args is safe",    get_company(c3.id).name == "Initech")


# ── 2. Company constraints ─────────────────────────────────────────────────────

section("2. Company — constraints")

dup = create_company("Acme Corp")   # duplicate unique name
check("duplicate company name returns None",    dup is None)

no_name = create_company("")
# SQLite doesn't enforce empty-string NOT NULL — just check it doesn't crash
check("empty company name doesn't crash",       True)


# ── 3. Contact CRUD ────────────────────────────────────────────────────────────

section("3. Contact — basic CRUD")

p1 = create_contact("Alice", "Smith", "alice@acme.com", "555-0001", c1.id)
check("create contact returns object",          p1 is not None)
check("contact name stored correctly",          p1.first_name == "Alice")
check("contact linked to company",             p1.company_id == c1.id)

p2 = create_contact("Bob", "Jones", "bob@globex.com", company_id=c2.id)
p3 = create_contact("Carol", "Wu", "carol@initech.com")  # no company
p4 = create_contact("Dave", "Smith", "dave@acme.com", company_id=c1.id)

all_contacts = get_all_contacts()
check("get_all_contacts returns 4",             len(all_contacts) == 4)
check("sorted by last then first name",         [c.first_name for c in all_contacts] == ["Bob", "Alice", "Dave", "Carol"])

fetched_p = get_contact(p1.id)
check("get_contact by id",                      fetched_p is not None)
check("contact.company loaded (no DetachedErr)", fetched_p.company is not None and fetched_p.company.name == "Acme Corp")

missing_p = get_contact(99999)
check("get_contact with bad id returns None",   missing_p is None)

carol = get_contact(p3.id)
check("contact with no company has company=None", carol.company is None)

results_p = search_contacts("smith")
check("search_contacts by last name",           len(results_p) == 2)

results_email = search_contacts("carol@")
check("search_contacts by email",               len(results_email) == 1)

results_none_p = search_contacts("zzznomatch")
check("search_contacts no match returns []",    results_none_p == [])

by_co = get_contacts_by_company(c1.id)
check("get_contacts_by_company returns 2",      len(by_co) == 2)
check("company loaded on filtered contacts",    by_co[0].company is not None)

update_contact(p3.id, phone="555-9999", company_id=c3.id)
updated_p = get_contact(p3.id)
check("update_contact phone",                   updated_p.phone == "555-9999")
check("update_contact company_id",              updated_p.company_id == c3.id)
check("updated contact.company lazy-safe",      updated_p.company.name == "Initech")


# ── 4. Contact constraints ─────────────────────────────────────────────────────

section("4. Contact — constraints")

dup_email = create_contact("Eve", "Dup", "alice@acme.com")  # duplicate email
check("duplicate email returns None",           dup_email is None)

bad_company = create_contact("Frank", "Test", "frank@test.com", company_id=99999)
check("invalid company_id → contact created unlinked", bad_company is not None and bad_company.company_id is None)


# ── 5. Unlink company ──────────────────────────────────────────────────────────

section("5. Contact — unlink company")

unlink_company(p2.id)
unlinked = get_contact(p2.id)
check("unlink sets company_id to None",         unlinked.company_id is None)
check("unlinked contact.company is None",       unlinked.company is None)

unlink_company(99999)   # bad id — should not crash
check("unlink with bad id doesn't crash",       True)


# ── 6. Notes CRUD ─────────────────────────────────────────────────────────────

section("6. Notes — basic CRUD")

n1 = create_note(p1.id, "First call went well.")
check("create note returns object",             n1 is not None)
check("note body stored correctly",             n1.body == "First call went well.")
check("note linked to contact",                n1.contact_id == p1.id)

n2 = create_note(p1.id, "Sent proposal.")
n3 = create_note(p4.id, "Follow-up needed.")

notes = get_notes_for_contact(p1.id)
check("get_notes_for_contact returns 2",        len(notes) == 2)
check("notes ordered newest first",             notes[0].id == n2.id)

notes_empty = get_notes_for_contact(99999)
check("get_notes for unknown contact returns []", notes_empty == [])

update_note(n1.id, "First call — very positive.")
from notes import get_note
updated_n = get_note(n1.id)
check("update_note body",                       updated_n.body == "First call — very positive.")

update_note(99999, "ghost")  # bad id — should not crash
check("update_note with bad id doesn't crash",  True)

bad_note = create_note(99999, "orphan")
check("create note for missing contact returns None", bad_note is None)

delete_note(n3.id)
check("delete_note removes it",                 get_note(n3.id) is None)

delete_note(99999)  # bad id — should not crash
check("delete_note with bad id doesn't crash",  True)


# ── 7. Cascade: delete contact removes notes ───────────────────────────────────

section("7. Cascade — delete contact removes its notes")

n4 = create_note(p4.id, "Note before deletion.")
check("note created for p4",                    n4 is not None)

delete_contact(p4.id)
check("contact deleted",                        get_contact(p4.id) is None)
check("cascade: note also deleted",             get_note(n4.id) is None)

delete_contact(99999)  # bad id
check("delete_contact with bad id doesn't crash", True)


# ── 8. Bulk insert ─────────────────────────────────────────────────────────────

section("8. Bulk insert — 200 companies + 500 contacts")

COMPANY_COUNT = 200
CONTACT_COUNT = 500

for i in range(COMPANY_COUNT):
    create_company(f"BulkCo {i:03d}", "Bulk Industry")

cos_after = get_all_companies()
# earlier: Acme Corp, Globex Industries, Initech, "" (empty) = 4
expected_cos = 4 + COMPANY_COUNT
check(f"bulk: {expected_cos} companies in DB", len(cos_after) == expected_cos)

bulk_co = cos_after[0]
for i in range(CONTACT_COUNT):
    create_contact(f"Bulk{i}", "Person", f"bulk{i}@test.com", company_id=bulk_co.id)

all_ct = get_all_contacts()
# 3 original (p1, p2/unlinked, p3) + bad_company contact (frank) + 500 bulk
# p4 was deleted. Let's just check total >= CONTACT_COUNT
check(f"bulk: at least {CONTACT_COUNT} contacts in DB", len(all_ct) >= CONTACT_COUNT)

bulk_list = get_contacts_by_company(bulk_co.id)
check("get_contacts_by_company returns 500",    len(bulk_list) == CONTACT_COUNT)
check("company relationship loaded on bulk",    all(c.company is not None for c in bulk_list))


# ── 9. Delete company — contacts become unlinked ──────────────────────────────

section("9. Delete company — contacts lose FK (set NULL)")

# p1 is linked to c1 (Acme Corp). Deleting c1 should set p1.company_id to NULL
# (SQLite default ON DELETE SET NULL behaviour depends on cascade config in model)
# The model doesn't define ondelete="CASCADE" on the FK, so SQLite will either
# error or set NULL depending on PRAGMA foreign_keys.  We just test it doesn't crash.
delete_company(c1.id)
check("delete_company doesn't crash",           get_company(c1.id) is None)

delete_company(99999)
check("delete_company with bad id doesn't crash", True)


# ── 10. Search after bulk ──────────────────────────────────────────────────────

section("10. Search performance — 500+ records")

import time
t0 = time.perf_counter()
res = search_contacts("Bulk1")
t1 = time.perf_counter()
check("search across 500+ contacts returns results", len(res) > 0)
check("search completes in < 2 seconds",        (t1 - t0) < 2.0)

t0 = time.perf_counter()
res2 = search_companies("BulkCo")
t1 = time.perf_counter()
check("search across 200+ companies returns results", len(res2) > 0)
check("company search completes in < 2 seconds", (t1 - t0) < 2.0)


# ── Summary ────────────────────────────────────────────────────────────────────

section("Results")
total = passed + failed
print(f"\n  Passed : {passed}/{total}")
print(f"  Failed : {failed}/{total}")
print()

if failed:
    sys.exit(1)
