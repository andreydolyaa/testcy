# API Documentation

Complete REST API documentation for the Log Analyzer backend.

## Base URL

```
http://localhost:8000/api
```

## Authentication

Currently, no authentication is required. For production, consider implementing JWT or OAuth2.

## Endpoints

### 1. Upload Log

Upload and analyze a JSON log file.

**Endpoint**: `POST /api/logs/upload`

**Request**:
```http
POST /api/logs/upload
Content-Type: multipart/form-data

file: <binary file data>
```

**Response** (200 OK):
```json
{
  "log_id": "uuid-string",
  "stats": {
    "total_entries": 1000,
    "error_count": 45,
    "warning_count": 120,
    "info_count": 835,
    "unique_sources": 5,
    "anomaly_count": 3
  },
  "summary": {
    "overview": "This log contains 1000 entries...",
    "key_findings": [
      "Found 45 connection error(s)",
      "System generated 120 warning message(s)"
    ],
    "anomalies": [
      "[HIGH] High error rate detected: 4.5%"
    ],
    "recommendations": [
      "Connection errors found - verify network stability"
    ]
  },
  "insights": {
    "errors": [...],
    "warnings": [...],
    "metrics": {...},
    "timestamps": [...],
    "sources": [...],
    "anomalies": [...]
  },
  "segments": [
    {
      "timestamp": "2024-01-01T10:00:00Z",
      "level": "ERROR",
      "message": "Connection failed",
      "source": "api-server"
    }
  ]
}
```

**Error Responses**:

400 Bad Request:
```json
{
  "detail": "Only JSON files are supported"
}
```

500 Internal Server Error:
```json
{
  "detail": "Failed to process log: <error message>"
}
```

### 2. Get Analysis

Retrieve analysis results for a specific log.

**Endpoint**: `GET /api/logs/{log_id}/analysis`

**Parameters**:
- `log_id` (path): UUID of the log

**Response** (200 OK):
Same as upload response

**Error Response** (404):
```json
{
  "detail": "Log analysis not found"
}
```

### 3. Download Processed Log

Download the processed log as a JSON file.

**Endpoint**: `GET /api/logs/{log_id}/download`

**Parameters**:
- `log_id` (path): UUID of the log

**Response** (200 OK):
- Content-Type: application/json
- Content-Disposition: attachment; filename=processed_log_{log_id}.json
- Body: JSON file with complete analysis

**Error Response** (404):
```json
{
  "detail": "Log not found"
}
```

### 4. Delete Log

Delete a log and its analysis.

**Endpoint**: `DELETE /api/logs/{log_id}`

**Parameters**:
- `log_id` (path): UUID of the log

**Response** (200 OK):
```json
{
  "message": "Log deleted successfully"
}
```

**Error Response** (404):
```json
{
  "detail": "Log not found"
}
```

### 5. List Logs

Get a list of all stored logs (metadata only).

**Endpoint**: `GET /api/logs`

**Response** (200 OK):
```json
{
  "logs": [
    {
      "log_id": "uuid-1",
      "metadata": {
        "filename": "app.log.json",
        "file_size": 1024000,
        "upload_timestamp": "2024-01-01T10:00:00Z"
      },
      "stats": {
        "total_entries": 1000,
        "error_count": 45
      }
    }
  ],
  "count": 1
}
```

### 6. Health Check

Check API and database health.

**Endpoint**: `GET /api/health`

**Response** (200 OK):
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-01T10:00:00Z"
}
```

### 7. Root

API information endpoint.

**Endpoint**: `GET /`

**Response** (200 OK):
```json
{
  "message": "Log Analyzer API",
  "version": "1.0.0",
  "endpoints": {
    "upload": "/api/logs/upload",
    "analysis": "/api/logs/{log_id}/analysis",
    "download": "/api/logs/{log_id}/download"
  }
}
```

## Data Models

### LogStats

```typescript
{
  total_entries: number      // Total number of log entries
  error_count: number        // Number of errors
  warning_count: number      // Number of warnings
  info_count: number         // Number of info messages
  unique_sources: number     // Number of unique sources
  anomaly_count: number      // Number of detected anomalies
}
```

### LogSummary

```typescript
{
  overview: string                 // High-level overview
  key_findings: string[]          // Array of key findings
  anomalies: string[]             // Array of anomaly descriptions
  recommendations: string[]       // Array of recommendations
}
```

### LogInsights

```typescript
{
  errors: Array<object>           // Error entries
  warnings: Array<object>         // Warning entries
  metrics: {
    numeric_values: object
    status_codes: object
    response_times: number[]
    counts: object
  }
  timestamps: string[]            // Unique timestamps
  sources: string[]               // Unique sources
  anomalies: Array<{
    type: string
    description: string
    severity: 'low' | 'medium' | 'high'
  }>
}
```

### LogSegment

```typescript
{
  timestamp?: string              // Normalized timestamp
  level?: string                  // Log level (ERROR, WARNING, INFO)
  message?: string                // Log message
  source?: string                 // Source/component
  [key: string]: any             // Original log fields preserved
}
```

## Error Codes

| Code | Description |
|------|-------------|
| 200  | Success |
| 400  | Bad Request - Invalid input |
| 404  | Not Found - Resource doesn't exist |
| 500  | Internal Server Error |

## Rate Limiting

Currently no rate limiting. For production, implement rate limiting based on IP or API key.

## File Size Limits

Default: 100MB (104,857,600 bytes)

Configure in `backend/.env`:
```env
MAX_FILE_SIZE=104857600
```

## CORS

Configured origins in `backend/.env`:
```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## Interactive Documentation

FastAPI provides interactive API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Example Usage

### Python

```python
import requests

# Upload log
with open('log.json', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/logs/upload',
        files={'file': f}
    )
    result = response.json()
    log_id = result['log_id']

# Get analysis
analysis = requests.get(
    f'http://localhost:8000/api/logs/{log_id}/analysis'
).json()

# Download processed log
response = requests.get(
    f'http://localhost:8000/api/logs/{log_id}/download'
)
with open('processed.json', 'wb') as f:
    f.write(response.content)
```

### cURL

```bash
# Upload
curl -X POST http://localhost:8000/api/logs/upload \
  -F "file=@log.json"

# Get analysis
curl http://localhost:8000/api/logs/{log_id}/analysis

# Download
curl -O http://localhost:8000/api/logs/{log_id}/download
```

### JavaScript

```javascript
// Upload
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('http://localhost:8000/api/logs/upload', {
  method: 'POST',
  body: formData
});
const result = await response.json();

// Get analysis
const analysis = await fetch(
  `http://localhost:8000/api/logs/${result.log_id}/analysis`
).then(r => r.json());

// Download
const blob = await fetch(
  `http://localhost:8000/api/logs/${result.log_id}/download`
).then(r => r.blob());
```

## Best Practices

1. **File Validation**: Always validate JSON before upload
2. **Error Handling**: Implement proper error handling for all API calls
3. **Timeouts**: Set appropriate timeouts for large file uploads
4. **Retries**: Implement retry logic for transient failures
5. **Monitoring**: Log all API calls for debugging and monitoring

## Changelog

### v1.0.0 (Current)
- Initial release
- Upload, analyze, download endpoints
- MongoDB integration
- In-memory fallback storage

## Future Enhancements

- Authentication and authorization
- Rate limiting
- Webhooks for async processing
- Batch upload support
- Real-time log streaming via WebSocket
- Query language for advanced filtering
