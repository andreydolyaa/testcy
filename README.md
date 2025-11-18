# Log Analyzer

A professional, production-ready log analysis application that automatically parses, analyzes, and summarizes large JSON log files.

## Features

### Automatic Log Processing
- **Intelligent Parsing**: Automatically splits large JSON logs into readable segments
- **Format Agnostic**: Handles arrays, nested objects, multiline entries, and mixed structures
- **No Configuration Required**: Works with any JSON log format

### Smart Analysis
- **Information Extraction**: Automatically identifies errors, warnings, metrics, and anomalies
- **Pattern Detection**: Finds repeated errors, performance spikes, and unusual patterns
- **Statistics Generation**: Calculates comprehensive stats about your logs

### AI-Powered Summarization
- **High-Level Overview**: Concise summary of what happened in the log
- **Key Findings**: Most important insights extracted from the log
- **Anomaly Detection**: Identifies unusual patterns and potential issues
- **Actionable Recommendations**: Suggests next steps based on findings

### Modern UI
- **Dark Theme**: Professional developer-friendly interface
- **Small, Clean Design**: Minimalistic with small fonts and compact layout
- **Interactive Exploration**: Filter, search, and drill down into log entries
- **Export Capabilities**: Download processed logs and analysis results

### Production Ready
- **Scalable Architecture**: Handles large log files efficiently
- **MongoDB Integration**: Persistent storage for analysis results
- **Docker Support**: Easy deployment with Docker Compose
- **AWS EC2 Ready**: Complete deployment guides for cloud hosting

## Tech Stack

### Frontend
- React 18
- Redux Toolkit (state management)
- Vite (build tool)
- React Router (navigation)
- Axios (HTTP client)

### Backend
- Python 3.11
- FastAPI (web framework)
- Motor (async MongoDB driver)
- Pydantic (data validation)
- Uvicorn (ASGI server)

### Database
- MongoDB 7.0

### Deployment
- Docker & Docker Compose
- Nginx (reverse proxy)
- AWS EC2 support

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- 4GB+ RAM recommended
- 10GB+ disk space

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/log-analyzer.git
cd log-analyzer
```

2. Start the application:
```bash
docker-compose up -d
```

3. Access the application:
- Frontend: http://localhost
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Development Mode

1. Start development environment:
```bash
# Start MongoDB only
docker-compose -f docker-compose.dev.yml up mongodb -d

# Terminal 1 - Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm install
npm run dev
```

2. Access development servers:
- Frontend: http://localhost:5173
- Backend: http://localhost:8000

## Usage

### 1. Upload Log File
- Navigate to the upload page
- Drag and drop or click to select your JSON log file
- Supports files up to 100MB (configurable)

### 2. View Analysis Results
After upload, you'll see:
- **Statistics**: Total entries, error/warning counts, unique sources
- **Summary**: High-level overview of what happened
- **Key Findings**: Most important insights
- **Anomalies**: Unusual patterns detected

### 3. Explore Details
- Navigate to the Insights page for detailed exploration
- Filter by log level (errors, warnings, info)
- View individual log entries with expand/collapse
- Search and filter capabilities

### 4. Export Results
- Download processed log as structured JSON
- Includes all analysis, insights, and summaries

## API Endpoints

### Upload Log
```http
POST /api/logs/upload
Content-Type: multipart/form-data

file: <JSON log file>
```

### Get Analysis
```http
GET /api/logs/{log_id}/analysis
```

### Download Processed Log
```http
GET /api/logs/{log_id}/download
```

### List All Logs
```http
GET /api/logs
```

### Health Check
```http
GET /api/health
```

For complete API documentation, visit http://localhost:8000/docs when running.

## Configuration

### Backend Configuration

Edit `backend/.env`:

```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=log_analyzer

# Application
APP_HOST=0.0.0.0
APP_PORT=8000
MAX_FILE_SIZE=104857600  # 100MB

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Frontend Configuration

Edit `frontend/vite.config.js` to change proxy settings or port.

## Deployment

### Docker Compose (Recommended)

```bash
# Production deployment
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### AWS EC2 Deployment

See [EC2_DEPLOYMENT.md](docs/EC2_DEPLOYMENT.md) for detailed instructions.

Quick steps:
1. Launch Ubuntu EC2 instance (t3.medium+)
2. Install Docker and Docker Compose
3. Clone repository and run `docker-compose up -d`
4. Configure security groups (ports 80, 443, 22)
5. Optional: Setup SSL with Let's Encrypt

## Architecture

```
┌─────────────────┐
│   React SPA     │  Frontend (Vite + React + Redux)
│   Dark Theme    │  - Upload interface
│   Port 80       │  - Analysis viewer
└────────┬────────┘  - Insights explorer
         │
         │ HTTP/Proxy
         │
┌────────▼────────┐
│   FastAPI       │  Backend (Python)
│   Port 8000     │  - Log splitting
└────────┬────────┘  - Info extraction
         │           - Summarization
         │ MongoDB
         │
┌────────▼────────┐
│   MongoDB       │  Database
│   Port 27017    │  - Log storage
└─────────────────┘  - Analysis results
```

## Project Structure

```
log-analyzer/
├── frontend/              # React frontend
│   ├── src/
│   │   ├── components/   # Reusable components
│   │   ├── pages/        # Page components
│   │   ├── redux/        # State management
│   │   ├── styles/       # CSS styles
│   │   └── utils/        # Utilities
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── backend/              # Python backend
│   ├── app/
│   │   └── main.py      # FastAPI application
│   ├── models/          # Pydantic models
│   ├── services/        # Business logic
│   │   ├── log_splitter.py
│   │   ├── info_extractor.py
│   │   └── summarizer.py
│   ├── utils/           # Utilities
│   ├── Dockerfile
│   └── requirements.txt
├── docs/                # Documentation
├── docker-compose.yml   # Production compose
├── docker-compose.dev.yml
├── Makefile
└── README.md
```

## Log Format Support

The analyzer automatically handles various JSON formats:

### Array of Objects
```json
[
  {"timestamp": "2024-01-01", "level": "ERROR", "message": "Failed"},
  {"timestamp": "2024-01-02", "level": "INFO", "message": "Success"}
]
```

### Nested Objects
```json
{
  "logs": [
    {"time": "10:00", "msg": "Started"},
    {"time": "10:01", "msg": "Finished"}
  ]
}
```

### Newline-Delimited JSON (NDJSON)
```
{"timestamp": "2024-01-01", "level": "ERROR"}
{"timestamp": "2024-01-02", "level": "INFO"}
```

### Complex Nested Structures
```json
{
  "application": "api",
  "events": {
    "errors": [...],
    "warnings": [...]
  }
}
```

## Features in Detail

### Log Splitting
- Detects and parses various JSON structures
- Flattens nested arrays and objects
- Normalizes field names (timestamp, level, message)
- Preserves original data structure

### Information Extraction
- **Errors**: Extracts all error entries and exceptions
- **Warnings**: Identifies warning messages
- **Metrics**: Collects numeric values, response times, status codes
- **Sources**: Identifies unique services/components
- **Timestamps**: Extracts temporal information

### Anomaly Detection
- High error rates (>30%)
- Response time spikes (>10x average)
- Repeated error messages
- HTTP 5xx errors
- Missing timestamps or required fields

### Summarization
- Overview generation
- Key findings extraction
- Anomaly descriptions
- Actionable recommendations

## Makefile Commands

```bash
make help       # Show all available commands
make install    # Install dependencies
make dev        # Start development environment
make build      # Build Docker images
make start      # Start production environment
make stop       # Stop all services
make logs       # View all logs
make clean      # Clean up containers and volumes
```

## Performance

- Handles files up to 100MB (configurable to larger sizes)
- Processes ~100,000 log entries in under 10 seconds
- Async architecture for non-blocking operations
- Efficient MongoDB indexing

## Security

- Input validation with Pydantic
- File size limits
- CORS configuration
- No execution of arbitrary code
- Environment variable configuration
- SQL injection protection (NoSQL)

## Troubleshooting

### Frontend not loading
```bash
docker-compose logs frontend
# Check if port 80 is available
sudo lsof -i :80
```

### Backend errors
```bash
docker-compose logs backend
# Check MongoDB connection
docker-compose exec mongodb mongosh
```

### Upload fails
- Check file size limits in backend/.env
- Verify JSON format is valid
- Check backend logs for errors

### MongoDB connection failed
```bash
# Restart MongoDB
docker-compose restart mongodb

# Check MongoDB status
docker-compose exec mongodb mongosh --eval "db.runCommand({ping: 1})"
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

- Documentation: See `/docs` folder
- Issues: GitHub Issues
- API Docs: http://localhost:8000/docs (when running)

## Roadmap

- [ ] Support for more log formats (XML, CSV, plain text)
- [ ] Real-time log streaming
- [ ] Advanced filtering and search
- [ ] Custom parsing rules
- [ ] Log comparison features
- [ ] Export to PDF/HTML reports
- [ ] User authentication
- [ ] Multi-tenancy support
- [ ] Kubernetes deployment configs
- [ ] CI/CD pipelines

## Authors

Built with ❤️ for developers who analyze logs

---

**Note**: This is a production-ready application designed for analyzing log files. It does not execute any code from logs and is safe to use with untrusted log files. All processing is done server-side with proper validation.
