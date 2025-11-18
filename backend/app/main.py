from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
import json
import io
from datetime import datetime
from typing import Optional
import uuid

from models.log_models import LogAnalysisResponse, LogStats, LogSummary, LogInsights, LogMetadata
from services.log_splitter import LogSplitter
from services.info_extractor import InformationExtractor
from services.summarizer import LogSummarizer
from utils.database import connect_to_mongo, close_mongo_connection, get_database
from utils.config import settings

# Initialize FastAPI app
app = FastAPI(
    title="Log Analyzer API",
    description="Intelligent log analysis and processing API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
log_splitter = LogSplitter()
info_extractor = InformationExtractor()
summarizer = LogSummarizer()

# In-memory storage (fallback if MongoDB is not available)
logs_storage = {}


@app.on_event("startup")
async def startup_event():
    """Initialize database connection on startup."""
    await connect_to_mongo()


@app.on_event("shutdown")
async def shutdown_event():
    """Close database connection on shutdown."""
    await close_mongo_connection()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Log Analyzer API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/api/logs/upload",
            "analysis": "/api/logs/{log_id}/analysis",
            "download": "/api/logs/{log_id}/download"
        }
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    db = get_database()
    db_status = "connected" if db is not None else "disconnected"

    return {
        "status": "healthy",
        "database": db_status,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/api/logs/upload", response_model=LogAnalysisResponse)
async def upload_log(file: UploadFile = File(...)):
    """
    Upload and analyze a log file.

    - Accepts JSON log files
    - Automatically splits and analyzes the log
    - Returns comprehensive analysis results
    """
    # Validate file type
    if not file.filename.endswith('.json'):
        raise HTTPException(status_code=400, detail="Only JSON files are supported")

    # Read file content
    try:
        content = await file.read()

        # Check file size
        if len(content) > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE} bytes"
            )

        content_str = content.decode('utf-8')
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be valid UTF-8 encoded JSON")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {str(e)}")

    # Generate log ID
    log_id = str(uuid.uuid4())

    # Process log
    try:
        # Step 1: Split log into segments
        raw_segments = log_splitter.split_log(content_str)
        segments = log_splitter.normalize_segments(raw_segments)

        # Step 2: Extract insights
        insights = info_extractor.extract_insights(segments)

        # Step 3: Generate summary
        summary = summarizer.generate_summary(segments, insights)

        # Step 4: Calculate statistics
        stats = LogStats(
            total_entries=len(segments),
            error_count=len(insights.get('errors', [])),
            warning_count=len(insights.get('warnings', [])),
            info_count=len([s for s in segments if s.get('level', '').upper() == 'INFO']),
            unique_sources=len(insights.get('sources', [])),
            anomaly_count=len(insights.get('anomalies', []))
        )

        # Create analysis result
        analysis = {
            'log_id': log_id,
            'stats': stats.dict(),
            'summary': summary,
            'insights': insights,
            'segments': segments
        }

        # Store in database or memory
        db = get_database()
        if db is not None:
            try:
                # Store in MongoDB
                await db.logs.insert_one({
                    '_id': log_id,
                    'metadata': {
                        'filename': file.filename,
                        'file_size': len(content),
                        'upload_timestamp': datetime.utcnow()
                    },
                    'analysis': analysis,
                    'raw_content': content_str if len(content_str) < 1000000 else None  # Only store if < 1MB
                })
            except Exception as e:
                print(f"Failed to store in MongoDB: {e}")
                logs_storage[log_id] = analysis
        else:
            # Store in memory
            logs_storage[log_id] = analysis

        return LogAnalysisResponse(**analysis)

    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid JSON format: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process log: {str(e)}"
        )


@app.get("/api/logs/{log_id}/analysis", response_model=LogAnalysisResponse)
async def get_analysis(log_id: str):
    """
    Get analysis results for a specific log.
    """
    # Try to get from database
    db = get_database()
    if db is not None:
        try:
            result = await db.logs.find_one({'_id': log_id})
            if result:
                analysis = result['analysis']
                return LogAnalysisResponse(**analysis)
        except Exception as e:
            print(f"Failed to retrieve from MongoDB: {e}")

    # Try in-memory storage
    if log_id in logs_storage:
        return LogAnalysisResponse(**logs_storage[log_id])

    raise HTTPException(status_code=404, detail="Log analysis not found")


@app.get("/api/logs/{log_id}/download")
async def download_processed_log(log_id: str):
    """
    Download processed log as JSON.
    """
    # Try to get from database
    db = get_database()
    if db is not None:
        try:
            result = await db.logs.find_one({'_id': log_id})
            if result:
                analysis = result['analysis']
                json_data = json.dumps(analysis, indent=2, default=str)
                return StreamingResponse(
                    io.BytesIO(json_data.encode()),
                    media_type="application/json",
                    headers={
                        "Content-Disposition": f"attachment; filename=processed_log_{log_id}.json"
                    }
                )
        except Exception as e:
            print(f"Failed to retrieve from MongoDB: {e}")

    # Try in-memory storage
    if log_id in logs_storage:
        json_data = json.dumps(logs_storage[log_id], indent=2, default=str)
        return StreamingResponse(
            io.BytesIO(json_data.encode()),
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=processed_log_{log_id}.json"
            }
        )

    raise HTTPException(status_code=404, detail="Log not found")


@app.delete("/api/logs/{log_id}")
async def delete_log(log_id: str):
    """
    Delete a log and its analysis.
    """
    # Try to delete from database
    db = get_database()
    if db is not None:
        try:
            result = await db.logs.delete_one({'_id': log_id})
            if result.deleted_count > 0:
                return {"message": "Log deleted successfully"}
        except Exception as e:
            print(f"Failed to delete from MongoDB: {e}")

    # Try in-memory storage
    if log_id in logs_storage:
        del logs_storage[log_id]
        return {"message": "Log deleted successfully"}

    raise HTTPException(status_code=404, detail="Log not found")


@app.get("/api/logs")
async def list_logs():
    """
    List all stored logs (metadata only).
    """
    logs = []

    # Try to get from database
    db = get_database()
    if db is not None:
        try:
            cursor = db.logs.find({}, {'_id': 1, 'metadata': 1, 'analysis.stats': 1})
            async for doc in cursor:
                logs.append({
                    'log_id': doc['_id'],
                    'metadata': doc['metadata'],
                    'stats': doc.get('analysis', {}).get('stats', {})
                })
        except Exception as e:
            print(f"Failed to list from MongoDB: {e}")

    # Add in-memory logs
    for log_id, analysis in logs_storage.items():
        logs.append({
            'log_id': log_id,
            'metadata': {'source': 'memory'},
            'stats': analysis.get('stats', {})
        })

    return {'logs': logs, 'count': len(logs)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=True
    )
