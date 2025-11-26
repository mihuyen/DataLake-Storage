# Data Lake Storage - MinIO + DuckDB on Kubernetes

Một hệ thống Data Lake hiện đại sử dụng MinIO cho lưu trữ đối tượng S3-compatible và DuckDB để truy vấn dữ liệu CSV. Triển khai trên Kubernetes với 3 replicas để đảm bảo tính khả dụng cao.

## 🏗️ Kiến Trúc Hệ Thống

```
┌─────────────────────────────────────────────────────┐
│         Kubernetes Data Lake Architecture           │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  │   MinIO-0    │  │   MinIO-1    │  │   MinIO-2    │
│  │  (Replica)   │  │  (Replica)   │  │  (Replica)   │
│  ├──────────────┤  ├──────────────┤  ├──────────────┤
│  │  Port 9000   │  │  Port 9000   │  │  Port 9000   │
│  │  Port 9001   │  │  Port 9001   │  │  Port 9001   │
│  └──────────────┘  └──────────────┘  └──────────────┘
│         │                 │                 │
│         └─────────────────┼─────────────────┘
│                           │
│                   ┌───────────────┐
│                   │  LoadBalancer │
│                   │  Service      │
│                   └───────────────┘
│
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  │  PV (10Gi)   │  │  PV (10Gi)   │  │  PV (10Gi)   │
│  │  /data/0     │  │  /data/1     │  │  /data/2     │
│  └──────────────┘  └──────────────┘  └──────────────┘
│
│  Application Clients (DuckDB)
│  ├─ Python Scripts
│  ├─ Jupyter Notebooks  
│  └─ REST APIs
└─────────────────────────────────────────────────────┘
```

## 📋 Yêu Cầu Hệ Thống

### Bắt buộc:
- **Kubernetes Cluster** (v1.20+)
  - Docker Desktop với K8s
  - Minikube
  - Hoặc any managed K8s service (AWS EKS, Azure AKS, GCP GKE)
- **kubectl** (v1.20+)
- **Python** (3.8+)

### Tùy chọn:
- Docker (để build custom images)
- Helm (để quản lý packages)

## 🚀 Cài Đặt Nhanh

### 1. Chuẩn Bị Môi Trường

```bash
# Clone hoặc download project
cd DataLake-Storage

# Cài đặt dependencies Python
pip install -r requirements.txt

# Copy file cấu hình mặc định
cp .env.example .env

# Tạo thư mục logs
mkdir -p logs
```

### 2. Triển Khai MinIO trên Kubernetes

**Trên Linux/Mac:**
```bash
bash scripts/deploy.sh
```

**Trên Windows:**
```powershell
.\scripts\deploy.ps1
```

Để xóa deployment:
```powershell
.\scripts\deploy.ps1 -Cleanup
```

### 3. Truy Cập MinIO Console

Mở terminal mới và chạy:
```bash
kubectl port-forward -n data-lake svc/minio-service 9000:9000 9001:9001
```

Sau đó truy cập:
- **API**: http://localhost:9000
- **Console**: http://localhost:9001

**Thông tin đăng nhập:**
- Username: `minioadmin`
- Password: `minioadmin123`

### 4. Upload Sample Data

```bash
# Đảm bảo MinIO port-forward đang chạy
python scripts/upload_sample_data.py
```

## 📁 Cấu Trúc Project

```
DataLake-Storage/
├── k8s/                          # Kubernetes manifests
│   ├── namespace.yaml            # Data Lake namespace
│   ├── minio-config.yaml         # ConfigMap & Secrets
│   ├── minio-pv.yaml             # Persistent Volumes
│   ├── minio-service.yaml        # Services
│   ├── minio-statefulset.yaml    # StatefulSet (3 replicas)
│   └── kustomization.yaml        # Kustomize config
│
├── src/                          # Python source code
│   ├── data_lake_client.py       # Main Data Lake client
│   └── config.py                 # Configuration management
│
├── scripts/                      # Deployment & utility scripts
│   ├── deploy.sh                 # Bash deployment script
│   ├── deploy.ps1                # PowerShell deployment script
│   └── upload_sample_data.py     # Sample data upload utility
│
├── data/                         # Sample data files
│   ├── employees.csv             # Sample employee data
│   ├── products.csv              # Sample product data
│   └── orders.csv                # Sample order data
│
├── notebooks/                    # Jupyter notebooks
│   └── data_lake_exploration.py # Example exploration
│
├── docker/                       # Docker configurations
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
└── README.md                     # This file
```

## 💻 Sử Dụng Data Lake

### Python API Cơ Bản

```python
from src.data_lake_client import DataLakeClient
import pandas as pd

# Khởi tạo client
client = DataLakeClient(
    minio_endpoint="localhost:9000",
    access_key="minioadmin",
    secret_key="minioadmin123",
    secure=False
)

# Tạo bucket
client.create_bucket("my-data")

# Upload CSV file
client.upload_csv("my-data", "data/file.csv", "path/to/local/file.csv")

# Upload DataFrame
df = pd.DataFrame({'id': [1, 2, 3], 'name': ['A', 'B', 'C']})
client.upload_dataframe("my-data", "data/df.csv", df)

# Truy vấn dữ liệu
result = client.query_csv(
    "my-data",
    "data/file.csv",
    "SELECT * FROM csv_file WHERE id > 1"
)
print(result)

# List objects
objects = client.list_objects("my-data", prefix="data/")
print(objects)

# Get table info
info = client.get_table_info("my-data", "data/file.csv")
print(info)

client.close()
```

### Các Tính Năng Chính

#### 1. Upload Dữ Liệu
```python
# Upload file CSV
client.upload_csv(bucket, object_name, local_path)

# Upload DataFrame
client.upload_dataframe(bucket, object_name, df)
```

#### 2. Truy Vấn DuckDB
```python
# Query đơn giản
result = client.query_csv(
    bucket,
    object_name,
    "SELECT name, salary FROM csv_file WHERE salary > 20000000"
)

# Query với group by
result = client.query_csv(
    bucket,
    "hr/employees.csv",
    """
    SELECT department, AVG(salary) as avg_salary, COUNT(*) as count
    FROM csv_file
    GROUP BY department
    """
)

# Query nhiều file
result = client.query_multiple_csv(
    bucket,
    "data/*.csv",
    "SELECT * FROM csv_files LIMIT 10"
)
```

#### 3. Quản Lý Buckets
```python
# Tạo bucket
client.create_bucket("my-bucket")

# List objects
objects = client.list_objects("my-bucket", prefix="data/")

# Get table metadata
info = client.get_table_info("my-bucket", "data/file.csv")
print(f"Rows: {info['row_count']}")
print(f"Columns: {info['columns']}")
```

#### 4. Tạo Views
```python
# Tạo view DuckDB
client.create_view("employees_view", "data-bucket", "hr/employees.csv")

# Sử dụng view trong queries
result = client.duckdb_conn.execute(
    "SELECT * FROM employees_view WHERE age > 30"
).fetchdf()
```

## 📊 Ví Dụ Sử Dụng

### Ví Dụ 1: Phân Tích Nhân Sự

```python
# Query các nhân viên IT có lương cao hơn mức trung bình
result = client.query_csv(
    "sample-data",
    "hr/employees.csv",
    """
    SELECT name, age, salary, department
    FROM csv_file
    WHERE department = 'IT' AND salary > (
        SELECT AVG(salary) FROM csv_file WHERE department = 'IT'
    )
    ORDER BY salary DESC
    """
)
print(result)
```

### Ví Dụ 2: Phân Tích Tồn Kho

```python
# Sản phẩm với tồn kho thấp
low_stock = client.query_csv(
    "sample-data",
    "inventory/products.csv",
    """
    SELECT product_name, category, stock_quantity, price
    FROM csv_file
    WHERE stock_quantity < 20
    ORDER BY stock_quantity ASC
    """
)
print(low_stock)

# Tính giá trị tồn kho
inventory_value = client.query_csv(
    "sample-data",
    "inventory/products.csv",
    """
    SELECT 
        category,
        SUM(stock_quantity * price) as inventory_value,
        COUNT(*) as product_count
    FROM csv_file
    GROUP BY category
    """
)
print(inventory_value)
```

### Ví Dụ 3: Phân Tích Bán Hàng

```python
# Tóm tắt doanh số bán hàng
sales_summary = client.query_csv(
    "sample-data",
    "sales/orders.csv",
    """
    SELECT 
        status,
        COUNT(*) as order_count,
        SUM(total_amount) as total_revenue,
        AVG(total_amount) as avg_order_value
    FROM csv_file
    GROUP BY status
    """
)
print(sales_summary)
```

## 🔍 Kiểm Tra Trạng Thái Deployment

```bash
# Kiểm tra namespaces
kubectl get namespaces

# Kiểm tra pods trong data-lake namespace
kubectl get pods -n data-lake

# Chi tiết pod
kubectl describe pod -n data-lake -l app=minio

# Logs từ pod
kubectl logs -n data-lake minio-0

# Port forward
kubectl port-forward -n data-lake svc/minio-service 9000:9000 9001:9001

# Kiểm tra persistent volumes
kubectl get pv,pvc -n data-lake
```

## 🛠️ Troubleshooting

### MinIO Pods không start

```bash
# Kiểm tra logs
kubectl logs -n data-lake minio-0 -f

# Kiểm tra PV status
kubectl get pv

# Tạo thư mục nếu cần
mkdir -p /data/minio-{0,1,2}

# Kiểm tra storage class
kubectl get storageclass
```

### Không thể kết nối đến MinIO

```bash
# Kiểm tra port forward
kubectl port-forward -n data-lake svc/minio-service 9000:9000 9001:9001

# Kiểm tra service
kubectl get svc -n data-lake

# Test endpoint
curl http://localhost:9000/minio/health/live
```

### DuckDB query error

```bash
# Kiểm tra S3 credentials
# Trong Python:
from src.data_lake_client import DataLakeClient
client = DataLakeClient()
# Kiểm tra logs
```

## 🔐 Bảo Mật

### Thay Đổi Thông Tin Đăng Nhập Mặc Định

1. Chỉnh sửa `k8s/minio-config.yaml`:
```yaml
stringData:
  MINIO_ROOT_USER: your-new-user
  MINIO_ROOT_PASSWORD: your-strong-password
```

2. Redeploy:
```bash
kubectl apply -f k8s/minio-config.yaml
kubectl rollout restart -n data-lake statefulset/minio
```

### HTTPS/TLS

Để kích hoạt HTTPS:

1. Tạo certificate
2. Tạo Secret:
```bash
kubectl create secret tls minio-tls \
  --cert=path/to/cert.crt \
  --key=path/to/key.key \
  -n data-lake
```

3. Mount Secret vào StatefulSet

## 📈 Scaling

### Tăng số lượng replicas

```bash
# Từ 3 lên 5 replicas
kubectl scale statefulset minio -n data-lake --replicas=5
```

### Tăng dung lượng storage

```yaml
# Chỉnh sửa k8s/minio-pv.yaml
resources:
  requests:
    storage: 50Gi  # Từ 10Gi lên 50Gi
```

## 🧪 Testing

```bash
# Chạy upload sample data
python scripts/upload_sample_data.py

# Chạy queries
python src/data_lake_client.py

# Chạy tests (nếu có)
pytest tests/
```

## 📚 Tài Liệu Tham Khảo

- [MinIO Documentation](https://docs.min.io/)
- [DuckDB Documentation](https://duckdb.org/docs/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [S3 API Reference](https://docs.aws.amazon.com/s3/index.html)

## 🤝 Đóng Góp

Để đóng góp vào project, vui lòng:
1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push đến branch
5. Tạo Pull Request

## 📝 License

MIT License - Xem file LICENSE để chi tiết

## 💬 Support

Nếu bạn gặp vấn đề hoặc có câu hỏi:
- Tạo GitHub Issue
- Kiểm tra Troubleshooting section
- Xem logs: `kubectl logs -n data-lake minio-0 -f`

---

**Tham gia Data Lake Journey! 🚀**