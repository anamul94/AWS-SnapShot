.PHONY: help setup install run clean test

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Create virtual environment and install dependencies
	@echo "Creating virtual environment..."
	python3 -m venv venv
	@echo "Virtual environment created successfully!"
	@echo ""
	@echo "Activating virtual environment and installing dependencies..."
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r requirements.txt
	@echo ""
	@echo "Setup complete!"
	@echo "Please copy .env.example to .env and configure your AWS credentials:"
	@echo "  cp .env.example .env"
	@echo "  nano .env  # or use your preferred editor"

install: ## Install/update dependencies in existing venv
	. venv/bin/activate && pip install -r requirements.txt

run: ## Run the Streamlit application
	@if [ ! -f .env ]; then \
		echo "Error: .env file not found!"; \
		echo "Please copy .env.example to .env and configure your AWS credentials:"; \
		echo "  cp .env.example .env"; \
		exit 1; \
	fi
	. venv/bin/activate && streamlit run app.py

run-dev: ## Run the Streamlit application in development mode
	. venv/bin/activate && streamlit run app.py --server.runOnSave true

run-port: ## Run on custom port (usage: make run-port PORT=8080)
	. venv/bin/activate && streamlit run app.py --server.port $(PORT)

test: ## Run tests
	. venv/bin/activate && pytest

test-connection: ## Test AWS connection and credentials
	. venv/bin/activate && python test_connection.py

test-credentials: ## Quick test of .env credentials loading
	. venv/bin/activate && python test_credentials.py

debug-credentials: ## Detailed credential debugging tool
	. venv/bin/activate && python debug_credentials.py

verify-keys: ## Verify access keys directly
	. venv/bin/activate && python verify_keys.py

clean: ## Remove virtual environment and cache files
	rm -rf venv
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +

activate: ## Show command to activate virtual environment
	@echo "Run this command to activate the virtual environment:"
	@echo "  source venv/bin/activate"
