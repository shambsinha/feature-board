# FeatureBoard

A feature request management system with user authentication, voting, commenting, and analytics dashboard.

## Tech Stack

### Backend
- Python 3.x
- Flask 3.0.0 (API framework)
- SQLAlchemy 2.0.23 (ORM)
- PostgreSQL (Neon cloud database)
- Pydantic 2.5.0 (validation)
- Flask-Session 0.5.0 (session management)
- bcrypt 4.1.2 (password hashing)
- pytest 7.4.3 (testing)

### Frontend
- React 18.2.0
- Axios (API client)
- PropTypes (validation)
- React Error Boundary (error handling)

## Architecture Overview

### Backend Architecture
- **Flask Application Factory Pattern**: `create_app()` function for testability
- **Blueprint-based Routing**: Modular route organization (auth, feature_requests, votes, comments, analytics)
- **SQLAlchemy ORM**: Database abstraction with relationship mapping
- **Pydantic Validation**: Request/response schema validation
- **Session Management**: Filesystem-based session storage for authentication

### Frontend Architecture
- **Functional Components**: React hooks (useState, useEffect) for state management
- **Component Composition**: Small, focused components with clear responsibilities
- **Prop Validation**: PropTypes for interface safety
- **Error Boundary**: Global error handling component
- **Axios Interceptors**: Centralized API communication with credentials

### Database Schema
- **Users**: id, username (unique), email (unique), password_hash, created_at
- **Feature Requests**: id, title, description, status, user_id (FK), created_at
- **Votes**: id, user_id (FK), feature_request_id (FK), created_at (unique constraint)
- **Comments**: id, content, user_id (FK), feature_request_id (FK), created_at

## Key Technical Decisions

### 1. Flask over Django
**Decision**: Chose Flask for its simplicity and flexibility.
**Tradeoff**: Less built-in functionality than Django, but more control over architecture.
**Rationale**: Project requirements were straightforward; Flask's minimal approach aligned with simplicity principle.

### 2. PostgreSQL over SQLite
**Decision**: Used PostgreSQL (Neon cloud) for production-ready database.
**Tradeoff**: More complex setup than SQLite, but provides better scalability and features.
**Rationale**: Professional requirements demanded a robust relational database with proper constraints.

### 3. Pydantic over Marshmallow
**Decision**: Used Pydantic for validation.
**Tradeoff**: Newer library with different learning curve, but better type safety and performance.
**Rationale**: Modern Python type hints integration and faster validation.

### 4. Filesystem Sessions over Redis
**Decision**: Used Flask-Session with filesystem storage.
**Tradeoff**: Not suitable for horizontal scaling, but simpler for single-server deployment.
**Rationale**: Simplified deployment; Redis would add infrastructure complexity.

### 5. Native React Hooks over Redux
**Decision**: Used useState/useEffect without state management library.
**Tradeoff**: Potential prop-drilling with deep component trees, but simpler code.
**Rationale**: State complexity didn't warrant Redux overhead; followed simplicity principle.

### 6. PropTypes over TypeScript
**Decision**: Used PropTypes for runtime validation.
**Tradeoff**: No compile-time type checking, but faster development and simpler setup.
**Rationale**: Project scope didn't justify TypeScript build complexity.

## Interface Safety

### Backend Validation
- All POST/PUT endpoints use Pydantic schemas
- Type constraints enforced at database level
- UNIQUE constraints prevent duplicate data
- Foreign key constraints ensure referential integrity
- Password hashing prevents plaintext storage

### Frontend Validation
- PropTypes validate component props
- Form validation before API calls
- Error boundaries catch component errors
- Axios error handling on all requests

## Change Resilience

### Modular Design
- Blueprints allow independent route development
- Components are self-contained with own styles
- Database schema uses migrations for safe updates
- API versioning ready via blueprint prefixes

### Testing Strategy
- Unit tests for business logic
- Integration tests for API endpoints
- Test fixtures for consistent test data
- >80% coverage on core features

## Observability

### Logging
- Structured logging with timestamps
- Request logging at INFO level
- Error logging with stack traces
- No naked except blocks

### Error Responses
- Structured JSON error format
- Appropriate HTTP status codes
- Detailed validation error messages
- Internal errors masked in production

## Weaknesses and Mitigations

### 1. Filesystem Session Storage
**Weakness**: Not suitable for multi-server deployments.
**Mitigation**: Documented in README; can migrate to Redis for scaling.

### 2. No Rate Limiting
**Weakness**: Vulnerable to brute force attacks.
**Mitigation**: Documented as future enhancement; bcrypt slows password attempts.

### 3. No Email Verification
**Weakness**: Users can register with fake emails.
**Mitigation**: Documented as optional enhancement; not core requirement.

### 4. Basic Error Messages
**Weakness**: Generic error messages may leak information.
**Mitigation**: Production should use environment-specific error detail levels.

### 5. No API Versioning
**Weakness**: Breaking changes would affect all clients.
**Mitigation**: Blueprint structure allows easy versioning addition.

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the Flask server:
```bash
python app.py
```

The backend will start on `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the React development server:
```bash
npm start
```

The frontend will start on `http://localhost:3000`

## Running Tests

### Backend Tests

```bash
cd backend
pytest
```

## API Endpoints

Interactive API documentation available at: http://localhost:5000/api/docs

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/me` - Get current user

### Feature Requests
- `POST /api/feature-requests/` - Create feature request
- `GET /api/feature-requests/` - Get all (supports search, filter, sort)
- `GET /api/feature-requests/<id>` - Get specific feature request
- `PUT /api/feature-requests/<id>` - Update feature request

### Votes
- `POST /api/votes/` - Vote for feature request
- `GET /api/votes/feature/<id>` - Get votes for feature request

### Comments
- `POST /api/comments/` - Add comment to feature request
- `GET /api/comments/feature/<id>` - Get comments for feature request

### Analytics
- `GET /api/analytics/dashboard` - Get dashboard statistics

### Users
- `POST /api/users/` - Create user
- `GET /api/users/<id>` - Get user by ID

## Database Schema

### Users
- id (Integer, Primary Key)
- username (String, Unique, Not Null)
- email (String, Unique, Not Null)
- password_hash (String, Not Null)
- created_at (DateTime)

### Feature Requests
- id (Integer, Primary Key)
- title (String, Not Null)
- description (String, Not Null)
- status (String, Default: 'open')
- user_id (Integer, Foreign Key)
- created_at (DateTime)

### Votes
- id (Integer, Primary Key)
- user_id (Integer, Foreign Key)
- feature_request_id (Integer, Foreign Key)
- created_at (DateTime)
- UNIQUE constraint on (user_id, feature_request_id) to prevent duplicate votes

### Comments
- id (Integer, Primary Key)
- content (String, Not Null)
- user_id (Integer, Foreign Key)
- feature_request_id (Integer, Foreign Key)
- created_at (DateTime)

## Error Handling

- Backend: Returns 400 Bad Request with JSON error payload for validation failures
- Frontend: Global Error Boundary catches React errors; all Axios calls have .catch() blocks
- All errors are logged with stack traces for debugging

## Professional Features

1. **Search & Filter**: Real-time search by title/description, filter by status, sort by date/title/status
2. **Comment System**: Users can comment on feature requests with real-time updates
3. **Analytics Dashboard**: Visual stats, status distribution, top voted features, recent activity
4. **API Documentation**: Interactive Swagger UI at `/api/docs`
5. **Authentication**: Secure login/register with bcrypt password hashing
6. **Session Management**: Persistent user sessions across requests

## AI Usage

This project was developed with AI assistance (Claude) following strict guidelines:

### AI Guidance Files
- `.claude.md` - Project-specific AI instructions
- `CODING_STANDARDS.md` - Coding standards and patterns
- All generated code was reviewed and verified before integration

### AI Constraints
- No deprecated libraries
- No hardcoded credentials
- No skipped validation
- No ignored error handling
- No unnecessary complexity

### Verification
- All code reviewed for security issues
- Tests written for new functionality
- Tradeoffs documented in code and README
- Error handling verified to be comprehensive

## Future Extensions

1. **Email Notifications**: Notify users of status changes
2. **User Profiles**: Dedicated user profile pages
3. **Real-time Updates**: WebSocket integration for live updates
4. **File Uploads**: Attach images/documents to feature requests
5. **Admin Panel**: Admin interface for managing requests
6. **API Rate Limiting**: Protect against abuse
7. **Email Verification**: Verify user email addresses
8. **OAuth Integration**: Google/GitHub login options

## License

MIT License
