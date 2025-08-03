# Makefile for LinkedIn AI Agency Platform

.PHONY: help install test lint format clean run docker-build docker-run

help: ## Show this help message
	@echo "LinkedIn AI Agency Platform - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt

install-dev: ## Install development dependencies
	pip install -r requirements.txt
	pip install -e .

test: ## Run tests
	pytest tests/ -v --cov=. --cov-report=html

test-watch: ## Run tests in watch mode
	pytest tests/ -v --cov=. --cov-report=html -f

lint: ## Run linting
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
	mypy .

format: ## Format code
	black .
	isort .

clean: ## Clean up generated files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

run: ## Run the application
	python main.py

run-api: ## Run the API server
	python main.py --mode api

run-stage: ## Run a single stage (use STAGE=stage_name)
	python main.py --mode stage --stage $(STAGE)

docker-build: ## Build Docker image
	docker build -t linkedflow-ai .

docker-run: ## Run with Docker Compose
	docker-compose up -d

docker-stop: ## Stop Docker containers
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

setup: ## Initial setup
	mkdir -p logs uploads templates
	cp env.example .env
	@echo "Please edit .env with your configuration"

migrate: ## Run database migrations
	alembic upgrade head

seed: ## Seed database with sample data
	python scripts/seed_data.py

docs: ## Generate documentation
	mkdocs build

docs-serve: ## Serve documentation locally
	mkdocs serve

security-check: ## Run security checks
	bandit -r .
	safety check

performance-test: ## Run performance tests
	python scripts/performance_test.py

deploy: ## Deploy to production
	@echo "Deploying to production..."
	# Add deployment commands here

monitor: ## Monitor application
	@echo "Monitoring application..."
	# Add monitoring commands here 