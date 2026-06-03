.PHONY: install test lint clean dev help

# Default target
help:
	@echo "LockLens Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  install  - Install locklens in development mode"
	@echo "  dev      - Install with dev dependencies"
	@echo "  test     - Run the test suite"
	@echo "  lint     - Run linting checks"
	@echo "  clean    - Remove build artifacts and cache"
	@echo "  uninstall- Uninstall locklens"

# Install in development mode
install:
	pip install -e .

# Install with dev dependencies
dev:
	pip install -e ".[dev]"

# Run tests
test:
	python -m pytest tests/ -v --tb=short

# Run tests with coverage
test-cov:
	python -m pytest tests/ -v --cov=locklens --cov-report=term-missing

# Run linting (using built-in compile check)
lint:
	python -m py_compile locklens/cli.py
	python -m py_compile locklens/core/parser.py
	python -m py_compile locklens/core/analyzer.py
	python -m py_compile locklens/core/scanner.py
	python -m py_compile locklens/core/visualizer.py
	python -m py_compile locklens/core/reporter.py
	python -m py_compile locklens/core/differ.py
	python -m compileall locklens/ -q
	@echo "Lint passed!"

# Clean build artifacts
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/ 2>/dev/null || true
	@echo "Clean complete!"

# Uninstall
uninstall:
	pip uninstall locklens -y
