"""A4 end-to-end tests - Member B (Rohan): catalog and membership workflows.

Scenario B1 (success): add a book through the Books page, check every field
                       shows up in the catalog, then delete it and confirm
                       it is gone.
Scenario B2 (invalid input): try to register a member with a malformed email,
                       confirm the form is blocked and no member is created,
                       then correct the email and confirm registration works.

Each test uses a unique tag so it never depends on data from another test.
"""
import re

from playwright.sync_api import Page, expect


def book_row(page: Page, title: str):
    return page.get_by_role("row").filter(has_text=title)


def member_row(page: Page, name: str):
    return page.get_by_role("row").filter(has_text=name)


def test_add_book_then_delete_removes_it_from_catalog(page: Page, unique: str):
    """B1 - success: librarian adds a book, sees it listed, then deletes it."""
    title = f"E2E Catalog Book {unique}"
    author = f"Author {unique}"
    isbn = f"978-{unique}"

    page.goto("/")
    page.get_by_role("link", name="Manage Books").click()
    expect(page).to_have_url(re.compile(r"/ui/books$"))
    expect(page.get_by_role("heading", name="Books", exact=True)).to_be_visible()

    page.get_by_label("Title").fill(title)
    page.get_by_label("Author").fill(author)
    page.get_by_label("ISBN").fill(isbn)
    page.get_by_label("Total Copies").fill("3")
    page.get_by_role("button", name="Add Book").click()

    # Book is listed once with the values typed in, and all 3 copies available
    row = book_row(page, title)
    expect(row).to_have_count(1)
    cells = row.get_by_role("cell")
    expect(cells.nth(1)).to_have_text(title)
    expect(cells.nth(2)).to_have_text(author)
    expect(cells.nth(3)).to_have_text(isbn)
    expect(cells.nth(4)).to_have_text("3")   # Total
    expect(cells.nth(5)).to_have_text("3")   # Available

    # Delete it from the same row
    row.get_by_role("button", name="Delete").click()
    expect(page).to_have_url(re.compile(r"/ui/books$"))
    expect(book_row(page, title)).to_have_count(0)

    # Still gone after a fresh page load (deleted on the server, not just hidden)
    page.reload()
    expect(book_row(page, title)).to_have_count(0)


def test_register_member_with_invalid_email_is_blocked(page: Page, unique: str):
    """B2 - invalid input: malformed email must not create a member."""
    name = f"Invalid Email Member {unique}"

    page.goto("/ui/members")
    page.get_by_label("Name").fill(name)
    email = page.get_by_label("Email")
    email.fill("not-an-email")
    page.get_by_role("button", name="Add Member").click()

    # The browser refuses to submit: the email field is flagged invalid with a message
    assert email.evaluate("el => el.validity.valid") is False
    assert email.evaluate("el => el.validationMessage") != ""
    expect(page).to_have_url(re.compile(r"/ui/members$"))
    expect(member_row(page, name)).to_have_count(0)

    # Correcting the email lets the same form go through
    email.fill(f"member.{unique}@example.com")
    page.get_by_role("button", name="Add Member").click()
    row = member_row(page, name)
    expect(row).to_have_count(1)
    expect(row.get_by_role("cell").nth(2)).to_have_text(f"member.{unique}@example.com")
