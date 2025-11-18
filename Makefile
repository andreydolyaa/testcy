.PHONY: help install dev build start stop restart logs clean test

help:
	@echo "Log Analyzer - Available Commands"
	@echo ""
	@echo "Development:"
	@echo "  make install    - Install all dependencies"
	@echo "  make dev        - Start development environment"
	@echo "  make dev-fe     - Start frontend dev server only"
	@echo "  make dev-be     - Start backend dev server only"
	@echo ""
	@echo "Production:"
	@echo "  make build      - Build Docker images"
	@echo "  make start      - Start production environment"
	@echo "  make stop       - Stop all services"
	@echo "  make restart    - Restart all services"
	@echo ""
	@echo "Utilities:"
	@echo "  make logs       - View logs"
	@echo "  make logs-fe    - View frontend logs"
	@echo "  make logs-be    - View backend logs"
	@echo "  make logs-db    - View MongoDB logs"
	@echo "  make clean      - Clean up containers and volumes"
	@echo "  make test       - Run tests"

install:
	@echo "Installing frontend dependencies..."
	cd frontend && npm install
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "✓ All dependencies installed"

dev:
	@echo "Starting development environment..."
	docker-compose -f docker-compose.dev.yml up

dev-fe:
	@echo "Starting frontend dev server..."
	cd frontend && npm run dev

dev-be:
	@echo "Starting backend dev server..."
	cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

build:
	@echo "Building Docker images..."
	docker-compose build

start:
	@echo "Starting production environment..."
	docker-compose up -d
	@echo "✓ Services started"
	@echo "Frontend: http://localhost"
	@echo "Backend API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

stop:
	@echo "Stopping services..."
	docker-compose down
	@echo "✓ Services stopped"

restart:
	@echo "Restarting services..."
	docker-compose restart
	@echo "✓ Services restarted"

logs:
	docker-compose logs -f

logs-fe:
	docker-compose logs -f frontend

logs-be:
	docker-compose logs -f backend

logs-db:
	docker-compose logs -f mongodb

clean:
	@echo "Cleaning up..."
	docker-compose down -v
	rm -rf frontend/node_modules
	rm -rf frontend/dist
	rm -rf backend/__pycache__
	rm -rf backend/**/__pycache__
	@echo "✓ Cleanup complete"

test:
	@echo "Running tests..."
	@echo "Frontend tests..."
	cd frontend && npm test || true
	@echo "Backend tests..."
	cd backend && python -m pytest || true
