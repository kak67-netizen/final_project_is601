# Final Project · Calculation History and Statistics Dashboard

## Project Overview

This project builds on my Module 14 calculation history application by introducing a statistics dashboard. The application allows registered users to securely browse, read, edit, add, and delete their own calculations while viewing a statistical summary of their calculation history.

The application uses FastAPI, SQLAlchemy, PostgreSQL, Pydantic, HTML, CSS, and JavaScript. JWT authentication protects user-specific routes, while automated testing and GitHub Actions help maintain application reliability.

[Docker Hub Repository](https://hub.docker.com/r/keanek98/final_project_is601) · [GitHub Actions](https://github.com/kak67-netizen/final_project_is601/actions)

## Application Features

- User registration and login.
- Secure password hashing using Argon2.
- JWT-based authentication.
- Addition, subtraction, multiplication, and division.
- User-specific calculation history.
- Full BREAD functionality (Browse, Read, Edit, Add, Delete).
- Client-side and server-side input validation.
- Responsive calculation statistics dashboard.
- Automated unit, integration, and browser testing.
- Docker containerization and CI/CD automation.

## Advanced Feature: Calculation Statistics Dashboard

The statistics dashboard provides signed-in users with a summary of their saved calculations.

The dashboard displays:

- Total number of saved calculations.
- Average value of operand A.
- Average value of operand B.
- Average calculation result.
- Most frequently used operation.
- Number and percentage of calculations for each operation.
- A visual breakdown of operation usage.

Users can refresh their statistics or return to their calculation history to manage their records. Statistics reflect calculations that have been added, edited, or deleted.

The backend retrieves only calculations belonging to the authenticated user. Statistical averages are rounded to two decimal places. When no calculations exist, the dashboard displays an empty-history message instead of misleading averages.

This feature uses the existing calculation model and does not require changes to the database schema.

## Technologies Used

| Technology | Purpose |
| --- | --- |
| Python | Backend programming |
| FastAPI | REST API development |
| SQLAlchemy | Database modeling and queries |
| PostgreSQL | Persistent data storage |
| Pydantic | Data validation and response schemas |
| JWT | Authentication |
| Argon2 | Password hashing |
| HTML, CSS, JavaScript | Frontend development |
| Pytest | Unit and integration testing |
| Playwright | End-to-end browser testing |
| Docker and Docker Compose | Containerization |
| GitHub Actions | CI/CD automation |
| Trivy | Container security scanning |

## Run the Application Locally

Start Docker and open an Ubuntu or WSL terminal in the repository root. The web application uses port `8000`, and PostgreSQL uses port `5432`.

Clone the repository:

```bash
git clone https://github.com/kak67-netizen/final_project_is601.git
cd final_project_is601
```

On first setup, generate a local JWT signing key. If the project already has a working `JWT_SECRET_KEY` in `.env`, skip this command.

```bash
(umask 077 && printf '\nJWT_SECRET_KEY=%s\n' "$(openssl rand -hex 32)" >> .env)
```

Start the database, build the web image, create the database tables, and start the application:

```bash
docker compose up -d --wait db
docker compose run --rm --build web python -c "from app.database import engine; from app.models.calculation import Calculation; Calculation.metadata.create_all(bind=engine)"
docker compose up -d web
```

## Using the Application

1. Open [Register](http://localhost:8000/register) and create an account.
2. Open [Sign in](http://localhost:8000/login) and enter your credentials.
3. Click **View my calculations**.
4. Enter two numbers, select an operation, and click **Add calculation**.
5. Use **View**, **Edit**, or **Delete** to manage saved calculations.
6. Click **View calculation statistics** to access the statistics dashboard.
7. Review the statistical summary and operation breakdown.
8. Use the refresh button to retrieve updated statistics.

## Calculation API Endpoints

The browser sends the user's JWT with each protected calculation request.

Add and Edit accept numeric fields `a` and `b` and an operation type of `Add`, `Sub`, `Multiply`, or `Divide`.

For example:

```json
{
  "a": 8,
  "b": 2,
  "type": "Multiply"
}
```

This calculation produces a result of `16`. Division by zero is rejected.

| Operation | Endpoint | Behavior |
| --- | --- | --- |
| Browse | `GET /calculations` | Lists the authenticated user's calculations |
| Read | `GET /calculations/{id}` | Retrieves an individual calculation |
| Edit | `PUT /calculations/{id}` | Updates a calculation and recomputes its result |
| Add | `POST /calculations` | Creates a new calculation |
| Delete | `DELETE /calculations/{id}` | Deletes a calculation and returns HTTP 204 |
| Statistics | `GET /calculations/statistics` | Returns a statistical summary of the user's calculations |

[Interactive API Documentation](http://localhost:8000/docs)

## Security and Validation

The application implements several security measures:

- Passwords are hashed using Argon2.
- Protected calculation endpoints require a valid JWT.
- Database queries restrict calculation access to the authenticated user.
- Missing or invalid authentication tokens are rejected.
- Pydantic validates incoming request data.
- Invalid arithmetic operations and division by zero are rejected.
- The JWT signing key is stored in a local environment file excluded from version control.
- Signed-out users are redirected to the login page when accessing protected frontend functionality.

## Run the Tests Locally

Leave the web application and database running.

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
```

Create a dedicated testing database. Skip this command if `fastapi_test_db` already exists.

```bash
docker compose exec db createdb -U postgres fastapi_test_db
```

The integration test fixture drops its tables after testing. Using a separate database prevents the loss of application data.

Run the unit and integration tests:

```bash
docker compose exec -T \
  -e DATABASE_URL=postgresql://postgres:postgres@db:5432/fastapi_test_db \
  web python -m pytest tests/unit tests/integration -v
```

Run the Playwright browser tests:

```bash
python -m pytest tests/e2e -v
```

## Testing Results

All 65 automated tests passed during local testing.

| Test Category | Existing Tests | New Tests | Total Passed |
| --- | ---: | ---: | ---: |
| Unit | 26 | 4 | 30 |
| Integration | 16 | 5 | 21 |
| Playwright E2E | 10 | 4 | 14 |
| **Total** | **52** | **13** | **65** |

### Statistics Unit Tests

- Empty calculation history.
- Statistical accuracy with multiple calculations.
- Negative numeric values.
- Tied operation frequencies.

### Statistics Integration Tests

- Retrieving statistics for an empty history.
- Retrieving statistics for saved calculations.
- Verifying user data isolation.
- Rejecting unauthorized requests.
- Updating statistics after editing and deleting calculations.

### Statistics End-to-End Tests

- Displaying accurate calculation statistics.
- Displaying an empty-history message.
- Redirecting signed-out users.
- Handling a simulated API error.

Regression testing also verifies that existing authentication, arithmetic, and BREAD functionality continues to work after introducing the statistics feature.

## GitHub Actions and Docker Hub

The [CI/CD workflow](.github/workflows/ci.yml) is configured to:

1. Run unit and integration tests.
2. Run Playwright browser tests.
3. Build the Docker image.
4. Scan the image using Trivy.
5. Authenticate with Docker Hub.
6. Publish the image after a successful workflow on the main branch.

Docker image:

```text
keanek98/final_project_is601:latest
```

To download the published image:

```bash
docker pull keanek98/final_project_is601:latest
```

[View Docker Hub Repository](https://hub.docker.com/r/keanek98/final_project_is601)

## Author

Kyla Keane

IS601 - Web Systems Development

New Jersey Institute of Technology

Fall 2026