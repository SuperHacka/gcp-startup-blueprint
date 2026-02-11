# GCP Startup Blueprint

A production-ready Google Cloud Platform blueprint for startups, featuring a modular Flask API deployed on Cloud Run with Infrastructure as Code (Terraform) and automated CI/CD.

## 🚀 Features

- **Modular Flask API** - Well-structured Python application with separation of concerns
- **Cloud Run Deployment** - Serverless, auto-scaling container deployment
- **Infrastructure as Code** - Terraform modules for reproducible infrastructure
- **CI/CD Pipeline** - Automated GitHub Actions workflows
- **Security Hardened** - Non-root containers, Workload Identity Federation
- **Performance Optimized** - Multi-stage Docker builds, CPU boost, health probes
- **Comprehensive Testing** - Unit tests with pytest
- **Production Ready** - Logging, monitoring, health checks

## 📋 Quick Start

### Prerequisites

- [Google Cloud Platform account](https://cloud.google.com/)
- [gcloud CLI](https://cloud.google.com/sdk/docs/install)
- [Terraform](https://www.terraform.io/downloads) >= 1.5
- [Docker](https://www.docker.com/get-started)
- [Python](https://www.python.org/downloads/) >= 3.12
- [Git](https://git-scm.com/)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/gcp-startup-blueprint.git
   cd gcp-startup-blueprint
   ```

2. **Set up Python environment**
   ```bash
   cd api
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt -r requirements-dev.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Run tests**
   ```bash
   pytest tests/ -v
   ```

### Deployment

See the comprehensive [Deployment Guide](docs/DEPLOYMENT.md) for detailed instructions on deploying to Google Cloud Platform.

## 📁 Project Structure

```
gcp-startup-blueprint/
├── api/                          # Flask application
│   ├── config/                   # Configuration management
│   ├── routes/                   # API routes (blueprints)
│   ├── services/                 # Business logic
│   ├── tests/                    # Unit tests
│   ├── app.py                    # Application factory
│   ├── Dockerfile                # Multi-stage optimized image
│   └── requirements.txt          # Python dependencies
├── infra/
│   └── terraform/                # Infrastructure as Code
│       ├── modules/              # Reusable Terraform modules
│       │   ├── artifact_registry/
│       │   ├── cloud_run/
│       │   └── service_account/
│       ├── envs/                 # Environment-specific configs
│       ├── main.tf               # Main infrastructure
│       └── ci_wif.tf             # CI/CD authentication
├── .github/
│   └── workflows/                # CI/CD pipelines
└── docs/                         # Documentation
```

## 📚 Documentation

- **[Deployment Guide](docs/DEPLOYMENT.md)** - Complete deployment instructions
- **[Architecture](docs/ARCHITECTURE.md)** - System architecture and design
- **[Development Guide](docs/DEVELOPMENT.md)** - Local development setup

## 🔒 Security

- Non-root Docker containers
- Workload Identity Federation (no service account keys)
- GitHub Secrets for sensitive data
- IAM principle of least privilege

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

## 🙋 Support

For issues and questions:
- Open an issue on GitHub
- Check the [troubleshooting section](docs/DEPLOYMENT.md#troubleshooting) in the deployment guide