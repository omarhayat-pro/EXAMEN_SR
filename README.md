# Flask Web Application with Kubernetes Deployment

A complete web application with Flask backend, simple frontend, PostgreSQL database, Docker containers, and Kubernetes deployment with CI/CD pipeline using Jenkins.

## Project Structure

```
flask-k8s-app/
├── backend/                    # Flask backend application
│   ├── app.py                 # Main Flask application
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Backend container definition
│   └── tests/                # Backend tests
├── frontend/                  # Simple frontend application
│   ├── index.html            # Main HTML page
│   ├── styles.css            # CSS styles
│   ├── script.js             # JavaScript functionality
│   ├── Dockerfile            # Frontend container definition
│   └── nginx.conf            # Nginx configuration
├── k8s/                       # Kubernetes manifests
│   ├── namespace.yaml        # Kubernetes namespace
│   ├── postgres-pvc.yaml     # PostgreSQL persistent volume claim
│   ├── postgres-deployment.yaml  # PostgreSQL deployment
│   ├── postgres-service.yaml     # PostgreSQL service
│   ├── postgres-secret.yaml      # PostgreSQL credentials
│   ├── backend-deployment.yaml   # Flask backend deployment
│   ├── backend-service.yaml      # Flask backend service
│   ├── frontend-deployment.yaml  # Frontend deployment
│   └── frontend-service.yaml     # Frontend service
├── ansible/                   # Ansible automation
│   └── playbook.yml          # Ansible playbook for infrastructure setup
├── Jenkinsfile               # Jenkins CI/CD pipeline
├── docker-compose.yml        # Docker Compose for local development
└── README.md                 # This file
```

## Features

- **Flask Backend**: RESTful API with user and product management
- **PostgreSQL Database**: Persistent data storage
- **Simple Frontend**: HTML/CSS/JavaScript interface
- **Docker Containers**: Containerized applications
- **Kubernetes Deployment**: Scalable container orchestration
- **CI/CD Pipeline**: Automated build, test, and deployment with Jenkins
- **Infrastructure as Code**: Ansible playbook for automated setup

## Prerequisites

- Docker and Docker Compose
- Kubernetes cluster (minikube, kind, or cloud provider)
- Jenkins (can be installed via Ansible playbook)
- Ansible (for infrastructure setup)

## Quick Start

### 1. Local Development with Docker Compose

```bash
# Clone the repository
git clone <repository-url>
cd flask-k8s-app

# Start all services
docker-compose up -d

# Check services
docker-compose ps

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:5000
# API Documentation: http://localhost:5000/api/docs
```

### 2. Infrastructure Setup with Ansible

```bash
# Install Ansible if not already installed
pip install ansible

# Run the Ansible playbook to install Docker, Kubernetes, and Jenkins
ansible-playbook -i localhost, ansible/playbook.yml --connection=local

# Note: You may need to log out and back in for Docker group changes
```

### 3. Kubernetes Deployment

```bash
# Create the namespace
kubectl apply -f k8s/namespace.yaml

# Create PostgreSQL persistent volume and deployment
kubectl apply -f k8s/postgres-pvc.yaml
kubectl apply -f k8s/postgres-deployment.yaml
kubectl apply -f k8s/postgres-service.yaml

# Create PostgreSQL secret (update with your password)
kubectl create secret generic postgres-secret \
  --from-literal=password=your-secure-password \
  --namespace=flask-app

# Deploy backend and frontend
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/backend-service.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/frontend-service.yaml

# Check deployment status
kubectl get all -n flask-app

# Get the NodePort for frontend access
kubectl get service flask-frontend-service -n flask-app
```

### 4. Jenkins CI/CD Pipeline

1. Access Jenkins at `http://localhost:8080` (or your Jenkins server)
2. Create a new pipeline job
3. Configure the pipeline to use the Jenkinsfile from this repository
4. Set up required credentials:
   - `kubeconfig`: Kubernetes configuration file
   - `postgres-password`: PostgreSQL password
5. Run the pipeline

## API Endpoints

### Users
- `GET /api/users` - Get all users
- `GET /api/users/<id>` - Get user by ID
- `POST /api/users` - Create new user
- `PUT /api/users/<id>` - Update user
- `DELETE /api/users/<id>` - Delete user

### Products
- `GET /api/products` - Get all products
- `GET /api/products/<id>` - Get product by ID
- `POST /api/products` - Create new product
- `PUT /api/products/<id>` - Update product
- `DELETE /api/products/<id>` - Delete product

### Health Check
- `GET /api/health` - Backend health status
- `GET /health` - Frontend health status

## Configuration

### Environment Variables

**Backend:**
- `DATABASE_URL`: PostgreSQL connection string
- `FLASK_ENV`: Flask environment (development/production)
- `SECRET_KEY`: Flask secret key

**PostgreSQL:**
- `POSTGRES_DB`: Database name
- `POSTGRES_USER`: Database user
- `POSTGRES_PASSWORD`: Database password

**Frontend:**
- `API_URL`: Backend API URL

### Kubernetes Configuration

The application uses the following Kubernetes resources:
- Namespace: `flask-app`
- Deployments: `postgres`, `flask-backend`, `flask-frontend`
- Services: `postgres-service`, `flask-backend-service`, `flask-frontend-service`
- PersistentVolumeClaim: `postgres-pvc`
- Secret: `postgres-secret`

## Monitoring and Debugging

### Check Pod Status
```bash
kubectl get pods -n flask-app
kubectl describe pod <pod-name> -n flask-app
```

### View Logs
```bash
kubectl logs -f <pod-name> -n flask-app
```

### Port Forwarding for Debugging
```bash
# Forward backend service
kubectl port-forward service/flask-backend-service 5000:5000 -n flask-app

# Forward frontend service
kubectl port-forward service/flask-frontend-service 3000:80 -n flask-app
```

### Access Database
```bash
# Get PostgreSQL pod name
kubectl get pods -n flask-app -l app=postgres

# Connect to database
kubectl exec -it <postgres-pod-name> -n flask-app -- psql -U postgresuser -d flaskdb
```

## Security Considerations

- PostgreSQL credentials are stored as Kubernetes secrets
- Frontend uses Nginx with security headers
- Backend validates input data
- Container images are scanned for vulnerabilities in CI/CD pipeline
- Network policies can be added for additional security

## Scaling

### Horizontal Pod Autoscaling
```bash
# Enable autoscaling for backend
kubectl autoscale deployment flask-backend -n flask-app --cpu-percent=70 --min=2 --max=10

# Enable autoscaling for frontend
kubectl autoscale deployment flask-frontend -n flask-app --cpu-percent=70 --min=2 --max=10
```

### Manual Scaling
```bash
# Scale backend replicas
kubectl scale deployment flask-backend -n flask-app --replicas=5

# Scale frontend replicas
kubectl scale deployment flask-frontend -n flask-app --replicas=5
```

## Troubleshooting

### Common Issues

1. **Pods not starting**
   - Check pod logs: `kubectl logs <pod-name> -n flask-app`
   - Check events: `kubectl get events -n flask-app`
   - Check resource limits

2. **Database connection issues**
   - Verify PostgreSQL service is running
   - Check secret configuration
   - Verify network connectivity

3. **Frontend not loading**
   - Check frontend pod logs
   - Verify backend service is accessible
   - Check service endpoints

4. **Image pull errors**
   - Verify image names and tags
   - Check Docker registry access
   - Ensure images are built and available

### Performance Tuning

- Adjust resource requests and limits in deployment manifests
- Configure horizontal pod autoscaling
- Optimize database queries
- Use connection pooling for database connections

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Check the troubleshooting section
- Review Kubernetes and application logs
- Ensure all prerequisites are met
- Verify configuration settings# projetSystemeRepartie
# projetSystemeRepartie
