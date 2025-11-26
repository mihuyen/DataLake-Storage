# Deploy MinIO Data Lake on Kubernetes (PowerShell version)
# This script deploys MinIO with 3 replicas for high availability

param(
    [switch]$Help,
    [switch]$Cleanup
)

if ($Help) {
    Write-Host "MinIO Data Lake Deployment Script" -ForegroundColor Green
    Write-Host "=================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Usage:"
    Write-Host "  .\deploy.ps1          - Deploy MinIO Data Lake"
    Write-Host "  .\deploy.ps1 -Cleanup - Remove MinIO Data Lake"
    Write-Host "  .\deploy.ps1 -Help    - Show this help"
    exit 0
}

if ($Cleanup) {
    Write-Host "🧹 Cleaning up MinIO Data Lake..." -ForegroundColor Yellow
    
    kubectl delete -f k8s/minio-statefulset.yaml --ignore-not-found=true
    kubectl delete -f k8s/minio-service.yaml --ignore-not-found=true
    kubectl delete -f k8s/minio-pv.yaml --ignore-not-found=true
    kubectl delete -f k8s/minio-config.yaml --ignore-not-found=true
    kubectl delete -f k8s/namespace.yaml --ignore-not-found=true
    
    Write-Host "✅ Cleanup completed!" -ForegroundColor Green
    exit 0
}

Write-Host "🚀 Starting MinIO Data Lake Deployment" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green

# Check if kubectl is installed
try {
    kubectl version --client --short | Out-Null
    Write-Host "✅ kubectl is available" -ForegroundColor Green
} catch {
    Write-Host "❌ kubectl not found. Please install kubectl first." -ForegroundColor Red
    exit 1
}

# Check if cluster is accessible
try {
    kubectl cluster-info | Out-Null
    Write-Host "✅ Kubernetes cluster is accessible" -ForegroundColor Green
} catch {
    Write-Host "❌ Cannot access Kubernetes cluster. Please check your kubeconfig." -ForegroundColor Red
    exit 1
}

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$rootDir = Split-Path -Parent $scriptDir
Set-Location $rootDir

Write-Host "📦 Deploying MinIO resources..." -ForegroundColor Blue

try {
    # Apply Kubernetes manifests
    kubectl apply -f k8s/namespace.yaml
    Write-Host "✅ Namespace created" -ForegroundColor Green

    kubectl apply -f k8s/minio-config.yaml
    Write-Host "✅ ConfigMap and Secret created" -ForegroundColor Green

    kubectl apply -f k8s/minio-pv.yaml
    Write-Host "✅ Persistent Volumes created" -ForegroundColor Green

    kubectl apply -f k8s/minio-service.yaml
    Write-Host "✅ Services created" -ForegroundColor Green

    kubectl apply -f k8s/minio-statefulset.yaml
    Write-Host "✅ StatefulSet created" -ForegroundColor Green

    # Wait for pods to be ready
    Write-Host "⏳ Waiting for MinIO pods to be ready..." -ForegroundColor Yellow
    kubectl wait --for=condition=ready pod -l app=minio -n data-lake --timeout=300s

    # Get deployment status
    Write-Host ""
    Write-Host "📊 Deployment Status:" -ForegroundColor Cyan
    Write-Host "====================" -ForegroundColor Cyan
    kubectl get pods -n data-lake -l app=minio
    Write-Host ""
    kubectl get svc -n data-lake
    Write-Host ""
    kubectl get pvc -n data-lake

    # Get MinIO endpoints
    Write-Host ""
    Write-Host "🔗 MinIO Endpoints:" -ForegroundColor Magenta
    Write-Host "==================" -ForegroundColor Magenta
    Write-Host "API Endpoint: http://localhost:9000 (after port-forward)" -ForegroundColor Yellow
    Write-Host "Console Endpoint: http://localhost:9001 (after port-forward)" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "📝 To access MinIO:" -ForegroundColor Cyan
    Write-Host "   kubectl port-forward -n data-lake svc/minio-service 9000:9000 9001:9001" -ForegroundColor White
    Write-Host ""
    Write-Host "🔑 Default Credentials:" -ForegroundColor Cyan
    Write-Host "   Username: minioadmin" -ForegroundColor White
    Write-Host "   Password: minioadmin123" -ForegroundColor White
    Write-Host ""
    Write-Host "🎉 MinIO Data Lake deployment completed successfully!" -ForegroundColor Green

} catch {
    Write-Host "❌ Deployment failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}