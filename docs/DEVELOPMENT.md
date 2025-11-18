# Development Guide

Guide for developers who want to contribute to or customize the Log Analyzer.

## Development Setup

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Docker and Docker Compose
- Git

### Initial Setup

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/log-analyzer.git
cd log-analyzer
```

2. **Install dependencies**:
```bash
make install
# or manually:
cd frontend && npm install
cd ../backend && pip install -r requirements.txt
```

3. **Setup environment**:
```bash
cp backend/.env.example backend/.env
# Edit backend/.env as needed
```

4. **Start MongoDB**:
```bash
docker-compose -f docker-compose.dev.yml up mongodb -d
```

### Running Development Servers

**Option 1: All in Docker**
```bash
make dev
# or
docker-compose -f docker-compose.dev.yml up
```

**Option 2: Local Development (Recommended)**

Terminal 1 - Backend:
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 - Frontend:
```bash
cd frontend
npm run dev
```

Access:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Project Structure

### Frontend (`/frontend`)

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Header.jsx
│   │   ├── LoadingSpinner.jsx
│   │   ├── LogEntry.jsx
│   │   └── StatCard.jsx
│   ├── pages/              # Page components
│   │   ├── UploadPage.jsx
│   │   ├── ResultsPage.jsx
│   │   └── InsightsPage.jsx
│   ├── redux/              # State management
│   │   ├── store.js
│   │   └── logSlice.js
│   ├── styles/             # CSS styles
│   │   └── App.css
│   ├── utils/              # Utilities
│   ├── App.jsx             # Root component
│   └── main.jsx            # Entry point
├── index.html
├── vite.config.js
└── package.json
```

### Backend (`/backend`)

```
backend/
├── app/
│   └── main.py             # FastAPI application
├── models/
│   └── log_models.py       # Pydantic models
├── services/
│   ├── log_splitter.py     # Log parsing logic
│   ├── info_extractor.py   # Information extraction
│   └── summarizer.py       # Summary generation
├── utils/
│   ├── config.py           # Configuration
│   └── database.py         # MongoDB connection
└── requirements.txt
```

## Architecture

### Frontend Architecture

**State Management (Redux)**:
- `logSlice.js`: Manages log upload, analysis, and download state
- Actions: `uploadLog`, `fetchAnalysis`, `downloadProcessedLog`
- State: `currentLog`, `analysis`, `loading`, `error`

**Component Hierarchy**:
```
App
├── Header
└── Routes
    ├── UploadPage
    ├── ResultsPage
    │   ├── StatCard
    │   └── LogEntry
    └── InsightsPage
        └── LogEntry
```

### Backend Architecture

**Request Flow**:
```
Client Request
    ↓
FastAPI Endpoint
    ↓
Log Splitter (parse JSON)
    ↓
Info Extractor (extract insights)
    ↓
Summarizer (generate summary)
    ↓
MongoDB Storage
    ↓
Response to Client
```

**Service Layer**:
1. **LogSplitter**: Parses various JSON formats
2. **InformationExtractor**: Extracts errors, warnings, metrics
3. **LogSummarizer**: Generates human-readable summaries

## Adding New Features

### Frontend Feature

1. **Create Component**:
```jsx
// frontend/src/components/MyComponent.jsx
import React from 'react';

const MyComponent = ({ prop1, prop2 }) => {
  return (
    <div className="my-component">
      {/* component code */}
    </div>
  );
};

export default MyComponent;
```

2. **Add Redux Action** (if needed):
```javascript
// frontend/src/redux/logSlice.js
export const myNewAction = createAsyncThunk(
  'log/myAction',
  async (params, { rejectWithValue }) => {
    try {
      const response = await axios.get('/api/my-endpoint');
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data);
    }
  }
);
```

3. **Add Styling**:
```css
/* frontend/src/styles/App.css */
.my-component {
  background-color: var(--bg-secondary);
  padding: 12px;
}
```

### Backend Feature

1. **Add Service Function**:
```python
# backend/services/my_service.py
class MyService:
    def process(self, data):
        # processing logic
        return result
```

2. **Add Endpoint**:
```python
# backend/app/main.py
@app.post("/api/my-endpoint")
async def my_endpoint(data: MyModel):
    service = MyService()
    result = service.process(data)
    return result
```

3. **Add Model** (if needed):
```python
# backend/models/my_models.py
from pydantic import BaseModel

class MyModel(BaseModel):
    field1: str
    field2: int
```

## Testing

### Frontend Tests

```bash
cd frontend
npm test
```

Example test:
```javascript
// frontend/src/components/__tests__/Header.test.jsx
import { render, screen } from '@testing-library/react';
import Header from '../Header';

test('renders header title', () => {
  render(<Header />);
  expect(screen.getByText(/Log Analyzer/i)).toBeInTheDocument();
});
```

### Backend Tests

```bash
cd backend
pytest
```

Example test:
```python
# backend/tests/test_log_splitter.py
import pytest
from services.log_splitter import LogSplitter

def test_split_array():
    splitter = LogSplitter()
    logs = splitter.split_log('[{"msg": "test"}]')
    assert len(logs) == 1
    assert logs[0]['msg'] == 'test'
```

## Code Style

### Frontend

- Use functional components with hooks
- Follow React best practices
- Use ES6+ features
- Keep components small and focused
- Use meaningful variable names

```javascript
// Good
const handleFileUpload = async (file) => {
  try {
    await dispatch(uploadLog(file)).unwrap();
  } catch (error) {
    console.error('Upload failed:', error);
  }
};

// Bad
const h = (f) => {
  dispatch(uploadLog(f));
};
```

### Backend

- Follow PEP 8
- Use type hints
- Write docstrings
- Keep functions small and focused
- Use meaningful names

```python
# Good
def extract_errors(self, segments: List[Dict[str, Any]]) -> List[Any]:
    """Extract all error-related entries from log segments."""
    errors = []
    for segment in segments:
        if self._is_error(segment):
            errors.append(segment)
    return errors

# Bad
def ee(s):
    e = []
    for x in s:
        if x.get('level') == 'ERROR':
            e.append(x)
    return e
```

## Debugging

### Frontend Debugging

**Redux DevTools**:
```javascript
// Already configured in store.js
// Install Redux DevTools extension in browser
```

**Console Logging**:
```javascript
console.log('State:', state);
console.error('Error:', error);
```

**React DevTools**: Install browser extension

### Backend Debugging

**Logging**:
```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.error("Error message")
```

**FastAPI Debug Mode**:
```bash
uvicorn app.main:app --reload --log-level debug
```

**Python Debugger**:
```python
import pdb; pdb.set_trace()  # Set breakpoint
```

## Performance Optimization

### Frontend

1. **Code Splitting**: Use React.lazy for route-based splitting
2. **Memoization**: Use React.memo for expensive components
3. **Virtual Scrolling**: For large log lists
4. **Debouncing**: For search/filter inputs

### Backend

1. **Async Operations**: Use async/await for I/O operations
2. **Batch Processing**: Process logs in chunks
3. **Caching**: Cache frequently accessed data
4. **Database Indexing**: Add indexes to MongoDB collections

## Common Issues

### Port Already in Use

```bash
# Find process using port
lsof -i :3000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### MongoDB Connection Failed

```bash
# Check if MongoDB is running
docker ps | grep mongodb

# Restart MongoDB
docker-compose restart mongodb

# Check logs
docker-compose logs mongodb
```

### Frontend Not Hot Reloading

```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Import Errors in Python

```bash
# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## Git Workflow

1. **Create Branch**:
```bash
git checkout -b feature/my-feature
```

2. **Make Changes**:
```bash
git add .
git commit -m "feat: add new feature"
```

3. **Push Branch**:
```bash
git push origin feature/my-feature
```

4. **Create Pull Request** on GitHub

## Commit Message Convention

Use conventional commits:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Test changes
- `chore:` Build/config changes

Examples:
```
feat: add real-time log streaming
fix: resolve MongoDB connection timeout
docs: update API documentation
refactor: improve log splitting performance
```

## Deployment

See [EC2_DEPLOYMENT.md](EC2_DEPLOYMENT.md) for production deployment.

For staging:
```bash
docker-compose up -d
```

## Resources

- [React Documentation](https://react.dev/)
- [Redux Toolkit](https://redux-toolkit.js.org/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Docker Documentation](https://docs.docker.com/)

## Getting Help

- Check existing issues on GitHub
- Read API documentation: http://localhost:8000/docs
- Review code comments and docstrings
- Ask questions in discussions
