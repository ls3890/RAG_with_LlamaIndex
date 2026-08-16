# System Architecture & Technical Decisions

## Database Architecture
- **Decision:** Selected PostgreSQL as the main relational database for persistent storage.
- **ORM:** Entity Framework Core will be used for data access.
- **Migrations:** All DB structure changes must be applied using automatic migrations during deployment.

## Environment Variables
- `DATABASE_URL`: PostgreSQL connection string.
- `API_TIMEOUT`: Set to 30 seconds for all external HTTP services.

## Warnings & Constraints
- **CRITICAL:** Do not modify the authentication middleware logic in `AuthService.cs` without prior security review.
- All database queries handling user parameters must use parameterized queries to prevent SQL injection.