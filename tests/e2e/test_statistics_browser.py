from uuid import uuid4

from playwright.sync_api import expect, sync_playwright


BASE_URL = "http://127.0.0.1:8000"


def sign_in(page):
    username = f"stats_{uuid4().hex[:10]}"
    email = f"{username}@example.com"
    password = "TestPassword123!"

    registration = page.request.post(
        "/register",
        data={
            "username": username,
            "email": email,
            "password": password,
        },
    )

    assert registration.status == 201

    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Sign in").click()

    expect(page.locator("#login-message")).to_contain_text(
        username
    )

    page.get_by_role(
        "link", name="View my calculations"
    ).click()


def test_dashboard_displays_calculation_statistics():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)

        sign_in(page)

        page.get_by_label("First number").fill("10")
        page.get_by_label("Operation").select_option("Add")
        page.get_by_label("Second number").fill("5")

        page.get_by_role(
            "button", name="Add calculation", exact=True
        ).click()

        expect(page.locator("#calculation-list")).to_contain_text(
            "10 + 5 = 15"
        )

        page.get_by_role(
            "link", name="View calculation statistics"
        ).click()

        expect(page).to_have_url(f"{BASE_URL}/statistics")

        expect(page.locator("#total-calculations")).to_have_text("1")
        expect(page.locator("#average-a")).to_have_text("10.00")
        expect(page.locator("#average-b")).to_have_text("5.00")
        expect(page.locator("#average-result")).to_have_text("15.00")

        expect(page.locator("#most-used-operation")).to_have_text(
            "Addition"
        )

        expect(page.locator("#operation-breakdown")).to_contain_text(
            "1 (100%)"
        )

        with page.expect_response(
            "**/calculations/statistics"
        ) as response:
            page.get_by_role(
                "button", name="Refresh statistics"
            ).click()

        assert response.value.status == 200

        expect(page.locator("#statistics-message")).to_have_text(
            "Statistics are up to date."
        )

        page.get_by_role(
            "link", name="Back to calculation history"
        ).click()

        expect(page).to_have_url(f"{BASE_URL}/history")

        browser.close()


def test_dashboard_displays_empty_history():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)

        sign_in(page)

        page.get_by_role(
            "link", name="View calculation statistics"
        ).click()

        expect(page.locator("#statistics-message")).to_have_text(
            "No saved calculations yet. Add a calculation to get started."
        )

        expect(page.locator("#total-calculations")).to_have_text("0")
        expect(page.locator("#average-result")).to_have_text("—")

        browser.close()


def test_dashboard_redirects_signed_out_users():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)

        page.goto("/statistics")

        expect(page).to_have_url(f"{BASE_URL}/login")

        expect(
            page.get_by_role("button", name="Sign in")
        ).to_be_visible()

        browser.close()


def test_dashboard_displays_api_error():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)

        sign_in(page)

        page.route(
            "**/calculations/statistics",
            lambda route: route.fulfill(
                status=503,
                content_type="application/json",
                body='{"detail":"Service unavailable"}',
            ),
        )

        page.get_by_role(
            "link", name="View calculation statistics"
        ).click()

        expect(page.locator("#statistics-message")).to_have_text(
            "Unable to load statistics. Please try again."
        )

        expect(page.locator("#statistics-content")).to_be_hidden()

        browser.close()