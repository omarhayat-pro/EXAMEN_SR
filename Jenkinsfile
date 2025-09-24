pipeline {
    agent any
    
    environment {
        DOCKER_REGISTRY = 'localhost:5000'
        APP_NAME = 'flask-app'
        KUBECONFIG = credentials('kubeconfig')
        POSTGRES_PASSWORD = credentials('postgres-password')
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.GIT_COMMIT = sh(returnStdout: true, script: 'git rev-parse HEAD').trim()
                    env.BUILD_VERSION = "${env.BUILD_NUMBER}-${env.GIT_COMMIT.take(7)}"
                }
            }
        }
        
        stage('Build Backend') {
            steps {
                dir('backend') {
                    script {
                        def backendImage = docker.build("flask-backend:${env.BUILD_VERSION}")
                        backendImage.tag("flask-backend:latest")
                        
                        // Push to registry if available
                        try {
                            docker.withRegistry("http://${DOCKER_REGISTRY}") {
                                backendImage.push("${env.BUILD_VERSION}")
                                backendImage.push("latest")
                            }
                        } catch (Exception e) {
                            echo "Registry not available, using local images: ${e.message}"
                        }
                    }
                }
            }
        }
        
        stage('Build Frontend') {
            steps {
                dir('frontend') {
                    script {
                        def frontendImage = docker.build("flask-frontend:${env.BUILD_VERSION}")
                        frontendImage.tag("flask-frontend:latest")
                        
                        // Push to registry if available
                        try {
                            docker.withRegistry("http://${DOCKER_REGISTRY}") {
                                frontendImage.push("${env.BUILD_VERSION}")
                                frontendImage.push("latest")
                            }
                        } catch (Exception e) {
                            echo "Registry not available, using local images: ${e.message}"
                        }
                    }
                }
            }
        }
        
        stage('Test Backend') {
            steps {
                dir('backend') {
                    sh '''
                        python3 -m venv venv
                        source venv/bin/activate
                        pip install -r requirements.txt
                        python -m pytest tests/ -v --junitxml=test-results.xml
                    '''
                }
            }
            post {
                always {
                    junit 'backend/test-results.xml'
                }
            }
        }
        
        stage('Security Scan') {
            parallel {
                stage('Backend Security') {
                    steps {
                        dir('backend') {
                            sh '''
                                # Install safety for dependency vulnerability scanning
                                pip install safety
                                safety check --json > safety-report.json || true
                            '''
                        }
                    }
                }
                
                stage('Container Security') {
                    steps {
                        script {
                            try {
                                sh '''
                                    # Install Trivy for container scanning
                                    curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b /usr/local/bin
                                    
                                    # Scan backend container
                                    trivy image --format json --output backend-trivy-report.json flask-backend:${env.BUILD_VERSION} || true
                                    
                                    # Scan frontend container
                                    trivy image --format json --output frontend-trivy-report.json flask-frontend:${env.BUILD_VERSION} || true
                                '''
                            } catch (Exception e) {
                                echo "Security scanning tools not available: ${e.message}"
                            }
                        }
                    }
                }
            }
        }
        
        stage('Deploy to Kubernetes') {
            steps {
                script {
                    // Create namespace if it doesn't exist
                    sh 'kubectl create namespace flask-app --dry-run=client -o yaml | kubectl apply -f -'
                    
                    // Create or update secrets
                    sh """
                        kubectl create secret generic postgres-secret \
                            --from-literal=password=${POSTGRES_PASSWORD} \
                            --namespace=flask-app \
                            --dry-run=client -o yaml | kubectl apply -f -
                    """
                    
                    // Apply Kubernetes manifests
                    sh '''
                        # Apply persistent volume claim
                        kubectl apply -f k8s/postgres-pvc.yaml
                        
                        # Wait for PVC to be bound
                        kubectl wait --for=condition=Bound pvc/postgres-pvc -n flask-app --timeout=300s
                        
                        # Apply PostgreSQL deployment and service
                        kubectl apply -f k8s/postgres-deployment.yaml
                        kubectl apply -f k8s/postgres-service.yaml
                        
                        # Wait for PostgreSQL to be ready
                        kubectl wait --for=condition=available deployment/postgres -n flask-app --timeout=300s
                        
                        # Apply backend deployment and service
                        kubectl apply -f k8s/backend-deployment.yaml
                        kubectl apply -f k8s/backend-service.yaml
                        
                        # Wait for backend to be ready
                        kubectl wait --for=condition=available deployment/flask-backend -n flask-app --timeout=300s
                        
                        # Apply frontend deployment and service
                        kubectl apply -f k8s/frontend-deployment.yaml
                        kubectl apply -f k8s/frontend-service.yaml
                        
                        # Wait for frontend to be ready
                        kubectl wait --for=condition=available deployment/flask-frontend -n flask-app --timeout=300s
                    '''
                }
            }
        }
        
        stage('Health Check') {
            steps {
                script {
                    // Get the NodePort for the frontend service
                    def frontendPort = sh(
                        returnStdout: true,
                        script: "kubectl get service flask-frontend-service -n flask-app -o jsonpath='{.spec.ports[0].nodePort}'"
                    ).trim()
                    
                    echo "Frontend is accessible on NodePort: ${frontendPort}"
                    
                    // Wait for services to be ready and perform health checks
                    sh '''
                        # Get backend service endpoint
                        BACKEND_URL=$(kubectl get service flask-backend-service -n flask-app -o jsonpath='{.spec.clusterIP}')
                        
                        # Wait for backend to respond
                        timeout 300 bash -c 'until curl -f http://${BACKEND_URL}:5000/api/health; do sleep 5; done'
                        
                        echo "Backend health check passed"
                        
                        # Get frontend service endpoint
                        FRONTEND_URL=$(kubectl get service flask-frontend-service -n flask-app -o jsonpath='{.spec.clusterIP}')
                        
                        # Wait for frontend to respond
                        timeout 300 bash -c 'until curl -f http://${FRONTEND_URL}:80/health; do sleep 5; done'
                        
                        echo "Frontend health check passed"
                    '''
                }
            }
        }
        
        stage('Integration Tests') {
            steps {
                sh '''
                    # Get backend service endpoint
                    BACKEND_URL=$(kubectl get service flask-backend-service -n flask-app -o jsonpath='{.spec.clusterIP}')
                    
                    # Test API endpoints
                    echo "Testing API endpoints..."
                    
                    # Test users endpoint
                    curl -f http://${BACKEND_URL}:5000/api/users || exit 1
                    
                    # Test products endpoint
                    curl -f http://${BACKEND_URL}:5000/api/products || exit 1
                    
                    echo "Integration tests passed"
                '''
            }
        }
        
        stage('Cleanup Old Resources') {
            steps {
                script {
                    // Keep only the last 3 successful builds
                    sh '''
                        # Cleanup old deployments (keep last 3)
                        kubectl get deployments -n flask-app -o jsonpath='{.items[*].metadata.name}' | \
                        tr ' ' '\\n' | grep -E '^(flask-backend|flask-frontend)-' | \
                        head -n -3 | xargs -r kubectl delete deployment -n flask-app
                        
                        # Cleanup old services (keep last 3)
                        kubectl get services -n flask-app -o jsonpath='{.items[*].metadata.name}' | \
                        tr ' ' '\\n' | grep -E '^(flask-backend|flask-frontend)-' | \
                        head -n -3 | xargs -r kubectl delete service -n flask-app
                    '''
                }
            }
        }
    }
    
    post {
        always {
            // Clean up workspace
            cleanWs()
        }
        
        success {
            echo "Pipeline completed successfully!"
            script {
                def frontendPort = sh(
                    returnStdout: true,
                    script: "kubectl get service flask-frontend-service -n flask-app -o jsonpath='{.spec.ports[0].nodePort}'"
                ).trim()
                
                echo "Application deployed successfully!"
                echo "Frontend is accessible on NodePort: ${frontendPort}"
                echo "Backend API is accessible internally via ClusterIP"
            }
        }
        
        failure {
            echo "Pipeline failed!"
            script {
                // Get logs for debugging
                sh '''
                    echo "=== Backend Logs ==="
                    kubectl logs -n flask-app -l app=flask-backend --tail=50 || true
                    
                    echo "=== Frontend Logs ==="
                    kubectl logs -n flask-app -l app=flask-frontend --tail=50 || true
                    
                    echo "=== PostgreSQL Logs ==="
                    kubectl logs -n flask-app -l app=postgres --tail=50 || true
                '''
            }
        }
        
        unstable {
            echo "Pipeline completed with warnings!"
        }
    }
}