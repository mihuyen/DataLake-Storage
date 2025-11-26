#!/bin/bash

# Deploy MinIO Data Lake on Kubernetes
# This script deploys MinIO with 3 replicas for high availability

set -e

echo "🚀 Starting MinIO Data Lake Deployment"
echo "======================================"

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl not found. Please install kubectl first."
    exit 1
fi

# Check if cluster is accessible
if ! kubectl cluster-info &> /dev/null; then
    echo "❌ Cannot access Kubernetes cluster. Please check your kubeconfig."
    exit 1
fi

echo "✅ Kubernetes cluster is accessible"

# Create namespace and resources
echo "📦 Deploying MinIO resources..."

# Apply Kubernetes manifests
kubectl apply -f k8s/namespace.yaml
echo "✅ Namespace created"

kubectl apply -f k8s/minio-config.yaml
echo "✅ ConfigMap and Secret created"

kubectl apply -f k8s/minio-pv.yaml
echo "✅ Persistent Volumes created"

kubectl apply -f k8s/minio-service.yaml
echo "✅ Services created"

kubectl apply -f k8s/minio-statefulset.yaml
echo "✅ StatefulSet created"

# Wait for pods to be ready
echo "⏳ Waiting for MinIO pods to be ready..."
kubectl wait --for=condition=ready pod -l app=minio -n data-lake --timeout=300s

# Get deployment status
echo ""
echo "📊 Deployment Status:"
echo "===================="
kubectl get pods -n data-lake -l app=minio
echo ""
kubectl get svc -n data-lake
echo ""
kubectl get pvc -n data-lake

# Get MinIO endpoints
echo ""
echo "🔗 MinIO Endpoints:"
echo "=================="
echo "API Endpoint: http://localhost:9000 (after port-forward)"
echo "Console Endpoint: http://localhost:9001 (after port-forward)"
echo ""
echo "📝 To access MinIO:"
echo "   kubectl port-forward -n data-lake svc/minio-service 9000:9000 9001:9001"
echo ""
echo "🔑 Default Credentials:"
echo "   Username: minioadmin"
echo "   Password: minioadmin123"
echo ""
echo "🎉 MinIO Data Lake deployment completed successfully!"