# Development Guide

This guide helps you set up your local development environment and contribute to the project.

## Prerequisites

- Python 3.12 or higher
- Docker Desktop
- Git
- A code editor (VS Code recommended)

## Initial Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/gcp-startup-blueprint.git
cd gcp-startup-blueprint
```

### 2. Set Up Python Virtual Environment

```bash
cd api

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt
```

### 3. Configure Environment Variables

```bash
# Copy example file
cp .env.example .env

# Edit .env with your settings
# For local development, defaults should work
```

## Running the Application

### Option 1: Run Directly with Python

```bash
cd api
python app.py
```

The application will start on `http://localhost:8080`

### Option 2: Run with Docker

```bash
# Build the image
docker build -t api:local ./api

# Run the container
docker run -p 8080:8080 -e PORT=8080 api:local
```

### Option 3: Run with Docker Compose (Future)

```bash
docker-compose up
```

## Testing the Application

### Access the Endpoints

```bash
# Health check
curl http://localhost:8080/healthz

# Readiness check
curl http://localhost:8080/readyz

# Detailed health
curl http://localhost:8080/health

# Home endpoint
curl http://localhost:8080/

# Ping endpoint
curl http://localhost:8080/ping
```

## Running Tests

### Run All Tests

```bash
cd api
pytest tests/ -v
```

### Run with Coverage

```bash
pytest tests/ --cov=. --cov-report=html
```

View coverage report: Open `htmlcov/index.html` in your browser

### Run Specific Test File

```bash
pytest tests/test_health.py -v
```

### Run Specific Test

```bash
pytest tests/test_health.py::TestHealthEndpoints::test_health_check -v
```

## Code Quality

### Format Code with Black

```bash
cd api
black .
```

### Lint with Flake8

```bash
flake8 .
```

### Type Check with MyPy

```bash
mypy .
```

### Pre-commit Hooks (Optional)

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Project Structure

```
api/
├── config/              # Configuration management
│   ├── __init__.py
│   └── settings.py      # Environment configs
├── routes/              # API routes (Flask blueprints)
│   ├── __init__.py
│   ├── api.py          # Main API routes
│   └── health.py       # Health check routes
├── services/            # Business logic
│   ├── __init__.py
│   └── health_service.py
├── tests/               # Unit tests
│   ├── __init__.py
│   ├── conftest.py     # Pytest configuration
│   ├── test_api.py
│   └── test_health.py
├── app.py               # Application factory
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
└── .env.example
```

## Adding New Features

### 1. Create a New Route

Create `api/routes/your_feature.py`:

```python
from flask import Blueprint, jsonify

your_feature_bp = Blueprint("your_feature", __name__)

@your_feature_bp.route("/your-endpoint", methods=["GET"])
def your_endpoint():
    return jsonify({"message": "Hello"}), 200
```

### 2. Register the Blueprint

In `api/app.py`:

```python
from routes.your_feature import your_feature_bp

def create_app(env=None):
    # ... existing code ...
    app.register_blueprint(your_feature_bp)
    return app
```

### 3. Add Tests

Create `api/tests/test_your_feature.py`:

```python
def test_your_endpoint(client):
    response = client.get("/your-endpoint")
    assert response.status_code == 200
```

### 4. Run Tests

```bash
pytest tests/test_your_feature.py -v
```

## Working with Environment Variables

### Local Development

Edit `api/.env`:

```bash
ENV=development
LOG_LEVEL=DEBUG
PORT=8080
```

### Accessing in Code

```python
from config.settings import get_config

config = get_config()
print(config.ENV)  # 'development'
print(config.LOG_LEVEL)  # 'DEBUG'
```

## Docker Development

### Build Optimized Image

```bash
docker build -t api:latest ./api
```

### Check Image Size

```bash
docker images api:latest
# Should be ~150MB
```

### Run with Environment Variables

```bash
docker run -p 8080:8080 \
  -e PORT=8080 \
  -e ENV=development \
  -e LOG_LEVEL=DEBUG \
  api:latest
```

### Debug Inside Container

```bash
# Run with shell
docker run -it --entrypoint /bin/bash api:latest

# Inside container:
python -c "from app import create_app; app = create_app(); print(app.config)"
```

## Terraform Development

### Format Terraform Files

```bash
cd infra/terraform
terraform fmt -recursive
```

### Validate Configuration

```bash
terraform init -backend=false
terraform validate
```

### Plan Changes

```bash
terraform plan -var-file=envs/dev.tfvars
```

## Common Development Tasks

### Add a New Python Dependency

```bash
# Install it
pip install package-name

# Add to requirements.txt
pip freeze | grep package-name >> requirements.txt

# Or just edit requirements.txt manually
```

### Update All Dependencies

```bash
pip install --upgrade -r requirements.txt -r requirements-dev.txt
pip freeze > requirements.txt
```

### Clear Python Cache

```bash
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

## Debugging

### Debug Mode

Set `DEBUG=True` in your `.env` or:

```bash
ENV=development python app.py
```

### View Logs

Logs are output to stdout with timestamps:

```
2024-02-11 12:00:00 - app - INFO - Application starting in development mode
```

### Python Debugger

Add breakpoint in code:

```python
import pdb; pdb.set_trace()
```

Or use VS Code debugger with this `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Flask",
      "type": "python",
      "request": "launch",
      "module": "flask",
      "env": {
        "FLASK_APP": "app.py",
        "FLASK_ENV": "development"
      },
      "args": ["run", "--host=0.0.0.0", "--port=8080"],
      "jinja": true,
      "cwd": "${workspaceFolder}/api"
    }
  ]
}
```

## Git Workflow

### Feature Branch

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes
git add .
git commit -m "Add your feature"

# Push to GitHub
git push origin feature/your-feature-name

# Create pull request on GitHub
```

### Commit Messages

Follow conventional commits:

- `feat: Add new endpoint`
- `fix: Fix health check bug`
- `docs: Update README`
- `refactor: Reorganize routes`
- `test: Add API tests`
- `chore: Update dependencies`

## Troubleshooting

### Port Already in Use

```bash
# Windows
netstat -ano | findstr :8080
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8080 | xargs kill -9
```

### Import Errors

```bash
# Ensure you're in the right directory
cd api

# Reinstall dependencies
pip install -r requirements.txt
```

### Docker Build Failures

```bash
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -t api:latest ./api
```

## Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Docker Documentation](https://docs.docker.com/)
- [Python Best Practices](https://docs.python-guide.org/)
