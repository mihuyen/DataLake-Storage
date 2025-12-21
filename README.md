# Báo Cáo Bài Tập: Xây Dựng Data Lake với MinIO và DuckDB trên Kubernetes

## 1. Tổng Quan Dự Án
Dự án này triển khai một hệ thống **Data Lake** lưu trữ dữ liệu dạng Object (Object Storage) sử dụng **MinIO**, được triển khai trên nền tảng **Kubernetes** với cấu hình **3 replicas** để đảm bảo tính sẵn sàng cao (High Availability). Hệ thống sử dụng **DuckDB** làm công cụ truy vấn dữ liệu trực tiếp từ các file CSV được lưu trữ trên MinIO.

### Các Tính Năng Chính:
*   **Lưu trữ phân tán:** MinIO chạy ở chế độ Distributed mode trên 3 Pods.
*   **Truy vấn SQL:** Sử dụng DuckDB để truy vấn trực tiếp file CSV (thay vì phải load vào database truyền thống).
*   **Tự động hóa:** Script Python tự động upload dữ liệu mẫu và chạy các câu query minh họa.

## 2. Kiến Trúc Hệ Thống

```mermaid
graph TD
    Client["Python Client / DuckDB"] -->|S3 Protocol| LB["MinIO Service (LoadBalancer)"]
    LB --> Pod0[MinIO Pod 0]
    LB --> Pod1[MinIO Pod 1]
    LB --> Pod2[MinIO Pod 2]
    
    Pod0 --> PV0[PVC: data-0]
    Pod1 --> PV1[PVC: data-1]
    Pod2 --> PV2[PVC: data-2]
```

## 3. Cấu Trúc Thư Mục
*   `k8s/`: Chứa các file manifest YAML để deploy lên Kubernetes (StatefulSet, Service, ConfigMap...).
*   `src/`: Mã nguồn Python (Client kết nối MinIO và DuckDB).
*   `data/`: Dữ liệu mẫu (CSV).
*   `scripts/`: Các script hỗ trợ deploy và upload dữ liệu.

## 4. Hướng Dẫn Cài Đặt và Chạy

### Bước 1: Chuẩn bị môi trường
Cài đặt các thư viện Python cần thiết:
```bash
pip install -r requirements.txt
```

### Bước 2: Triển khai lên Kubernetes
Sử dụng script `deploy.ps1` (trên Windows) để tạo các resources trên K8s:
```powershell
.\scripts\deploy.ps1
```
*Script này sẽ tạo Namespace, ConfigMap, Secret, Service và StatefulSet.*

### Bước 3: Kết nối (Port-forward)
Để truy cập MinIO từ máy local (như script Python chạy bên ngoài K8s), cần thực hiện port-forward:
```bash
kubectl port-forward -n data-lake svc/minio-service 9000:9000 9001:9001
```
*Giữ cửa sổ terminal này chạy trong quá trình test.*

Thông tin đăng nhập MinIO Console (http://localhost:9001):
*   **User:** `minioadmin`
*   **Password:** `minioadmin123`

### Bước 4: Chạy Demo (Upload & Query)
Chạy script Python để upload dữ liệu mẫu và thực hiện truy vấn:
```bash
python scripts/upload_sample_data.py
```

## 5. Kết Quả Demo
Script `upload_sample_data.py` sẽ thực hiện:
1.  Tạo bucket `sample-data`.
2.  Upload các file: `employees.csv`, `products.csv`, `orders.csv`.
3.  Thực hiện các câu truy vấn SQL thông qua DuckDB:
    *   Liệt kê danh sách nhân viên.
    *   Tính lương trung bình theo phòng ban.
    *   Tìm kiếm sản phẩm tồn kho thấp.
    *   Thống kê doanh số bán hàng.

## 6. Gỡ Lỗi (Troubleshooting)
Nếu gặp lỗi kết nối:
*   Đảm bảo lệnh `kubectl port-forward` đang chạy.
*   Kiểm tra trạng thái pod: `kubectl get pods -n data-lake` (Tất cả phải là `Running`).
*   Kiểm tra log: `kubectl logs -n data-lake minio-0`.

---
*Dự án được thực hiện để minh họa khả năng kết hợp giữa MinIO (Storage) và DuckDB (Compute).*
