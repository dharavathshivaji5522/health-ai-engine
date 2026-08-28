.PHONY: help install setup test test-coverage run-backend run-frontend run-dev seed docker-up docker-down

help:
	@echo "Healthcare Document Intelligence Engine"
	@echo "Available commands:"
	@echo "  make install      - Install backend and frontend dependencies"
	@echo "  make setup        - Initialize database and seed synthetic Patient P001"
	@echo "  make test         - Run pytest test suite"
	@echo "  make run-backend  - Start FastAPI backend dev server"
	@echo "  make run-frontend - Start React Vite frontend dev server"
	@echo "  make seed         - Seed synthetic patient P001 and documents"
	@echo "  make docker-up    - Run application in Docker Compose"
	@echo "  make docker-down  - Stop Docker Compose containers"

install:
	python -m pip install -r requirements.txt
	cd frontend && npm install

setup:
	python -m backend.database.init_db

seed:
	python -m data.synthetic.seed_data

test:
	pytest -v tests/

test-coverage:
	pytest --cov=backend tests/

run-backend:
	uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm run dev

docker-up:
	docker-compose up --build -d

docker-down:
	docker-compose down
