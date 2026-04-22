# FeatureBoard Coding Standards

## Principles
1. **Simplicity**: Simple code over clever code
2. **Readability**: Code should be self-documenting
3. **Correctness**: Prevent invalid states at boundaries
4. **Safety**: Validate all inputs and handle errors
5. **Testability**: Write tests alongside implementation

## Backend Standards

### Python Style
- Follow PEP 8 guidelines
- Use descriptive variable names
- Maximum line length: 100 characters
- Use type hints where appropriate
- Docstrings for all public functions

### Flask Routes
- Use blueprints for route organization
- Validate inputs with Pydantic schemas
- Log all requests (INFO) and errors (ERROR)
- Return structured JSON responses
- Close database sessions explicitly
- Never use naked except blocks

### Database
- Use SQLAlchemy ORM
- Define relationships explicitly
- Enforce constraints at database level
- Use transactions for multi-step operations
- Handle connection errors gracefully

### Error Handling
```python
try:
    # Operation
except ValidationError as e:
    logger.error(f"Validation error: {e}")
    return jsonify({"error": "Invalid input", "details": e.errors()}), 400
except SpecificException as e:
    logger.error(f"Specific error: {e}")
    return jsonify({"error": "Descriptive message"}), appropriate_code
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    return jsonify({"error": "Internal server error"}), 500
```

## Frontend Standards

### React Style
- Use functional components with hooks
- Props validation with PropTypes
- Co-locate CSS with components
- Use descriptive component names
- Keep components under 200 lines

### State Management
- Use useState for local state
- Use useEffect for side effects
- Only use Context/Redux for >3 level prop-drilling
- Avoid prop-drilling when possible

### Error Handling
- Global Error Boundary component
- All API calls have .catch() handlers
- Display user-friendly error messages
- Log errors to console for debugging

### Component Structure
```javascript
import React, { useState, useEffect } from 'react';
import PropTypes from 'prop-types';
import './Component.css';

function Component({ prop1, prop2 }) {
  const [state, setState] = useState(initial);
  
  useEffect(() => {
    // Side effects
  }, [dependencies]);
  
  const handleEvent = () => {
    // Event handling with error catching
  };
  
  return (
    <div className="component">
      {/* JSX */}
    </div>
  );
}

Component.propTypes = {
  prop1: PropTypes.type.isRequired,
  prop2: PropTypes.type
};

export default Component;
```

## Testing Standards

### Backend Tests
- Use pytest framework
- Test all API endpoints
- Test validation logic
- Test error cases
- Use fixtures for test data
- Mock external dependencies

### Test Structure
```python
def test_feature_success():
    # Arrange
    # Act
    # Assert

def test_feature_failure():
    # Test error cases
```

## Security Standards

### Authentication
- Hash passwords with bcrypt
- Use HTTPS in production
- Secure session cookies
- Implement rate limiting
- Validate all inputs

### API Security
- Use CORS properly
- Validate request bodies
- Sanitize database queries (use ORM)
- Implement rate limiting
- Log authentication attempts

## Documentation Standards

### Code Comments
- Comment "why", not "what"
- Document non-obvious logic
- Keep comments up to date
- Remove obsolete comments

### README Sections
1. Project description
2. Tech stack
3. Architecture overview
4. Setup instructions
5. API documentation
6. Testing guide
7. Deployment notes

## Git Workflow

### Commit Messages
- Use present tense: "Add feature" not "Added feature"
- Be descriptive: "Add user authentication with bcrypt" not "Add auth"
- Reference issues if applicable

### Branch Strategy
- main: Production-ready code
- feature/*: New features
- bugfix/*: Bug fixes
- refactor/*: Code refactoring

## Code Review Checklist
- [ ] Code follows style guidelines
- [ ] Error handling is comprehensive
- [ ] Inputs are validated
- [ ] Tests are included
- [ ] Documentation is updated
- [ ] No hardcoded credentials
- [ ] Logging is appropriate
- [ ] Security best practices followed
