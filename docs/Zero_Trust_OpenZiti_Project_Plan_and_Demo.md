# Kế hoạch và kịch bản demo Zero Trust bằng OpenZiti

## Mục tiêu

Chứng minh truy cập theo identity và policy ở cấp service: Alice được phép truy cập web nội bộ, Bob có identity hợp lệ nhưng bị từ chối, và quyền của Alice có thể thu hồi/khôi phục. Demo không bao phủ toàn bộ kiến trúc Zero Trust doanh nghiệp.

## Mô hình triển khai duy nhất

```text
Windows client (Ziti Desktop Edge: Alice hoặc Bob)
       | TCP 1280/3022
       v
Linux VM (Docker Compose: Controller, Edge Router, ZAC)
       | Docker private network
       v
Nginx zt-demo-web:80 (không publish ra host)
```

- **Linux VM:** Ubuntu 22.04/24.04 hoặc Kali; Docker Engine và Compose plugin.
- **Windows client:** kết nối được tới địa chỉ quảng bá của Linux VM trên TCP 1280 và 3022.
- **Service:** `portal-zt`, địa chỉ client `http://portal.ziti.internal/`.
- **Identity:** `alice-lab` có role `demo-allowed` và Dial Policy; `bob-lab` có role `demo-denied`, không có Dial Policy. Router tunneler có Bind Policy.
- **Backend:** Nginx `zt-demo-web:80` chỉ trong Docker network; không có cổng web publish ra host.

## Triển khai

### 1. Chuẩn bị môi trường

- Linux VM: tối thiểu 2 vCPU, 4 GB RAM, 20 GB trống; cài Docker Engine, Compose plugin và `curl`.
- Windows client: cài Ziti Desktop Edge. Chọn mạng bridged hoặc NAT có chuyển tiếp cổng để Windows tới được TCP 1280 và 3022 của VM. Chỉ dùng trong mạng lab.
- Trên Linux kiểm tra `docker --version`, `docker compose version`, `docker info`, `ip -4 addr`. Trên Windows kiểm tra `Test-NetConnection <VM_IP> -Port 1280` và `-Port 3022` sau khi dựng server.

### 2. Dựng server

```bash
git clone https://github.com/ThanhThuw5206/ZeroTrust.git
cd ZeroTrust
bash lab/openziti/demo.sh
# Sửa ZITI_ADVERTISED_ADDRESS trong lab/openziti/lab.env thành IP/DNS Linux VM
bash lab/openziti/demo.sh
```

Lần chạy đầu tạo `lab.env` rồi dừng. Chỉ sửa địa chỉ quảng bá thành IP/DNS thực của VM mà Windows truy cập được; giữ tên service/router mặc định nếu bản Compose chưa thay đổi. Lần sau script gọi lần lượt `01-bootstrap.sh`, `02-configure-demo.sh`, `03-verify-server.sh`; bước bootstrap hỏi mật khẩu quản trị lab tối thiểu 16 ký tự và lưu trong `.env` đã được gitignore. Ghi phiên bản và image digest sau khi kéo image vì Compose upstream dùng tag `latest`.

Nếu chạy thủ công từng bước thay cho `demo.sh`:

```bash
bash lab/openziti/scripts/01-bootstrap.sh
bash lab/openziti/scripts/02-configure-demo.sh
bash lab/openziti/scripts/03-verify-server.sh
```

Kiểm tra `docker compose --project-directory lab/openziti --env-file lab/openziti/.env -f lab/openziti/compose.yml ps`, `docker port zt-demo-web` (phải rỗng) và ZAC tại `https://<VM_IP>:1280/zac/`. Địa chỉ ZAC dùng CA lab nên trình duyệt có thể cảnh báo chứng chỉ.

### 3. Enroll và kiểm thử client

Chép riêng `.runtime/enrollments/alice-lab.jwt` và `bob-lab.jwt` từ VM sang Windows. Đây là token dùng một lần; không commit, không gửi công khai và xóa bản sao sau khi enroll vào Ziti Desktop Edge. Không thêm hosts entry cho `portal.ziti.internal`.

Chỉ bật Alice, mở URL demo hoặc chạy từ PowerShell tại thư mục repo:

```powershell
powershell -ExecutionPolicy Bypass -File .\lab\client\Test-ZitiAccess.ps1 -Mode Alice
```

Ghi lại HTTP thành công và trạng thái identity. Tắt Alice hoàn toàn, chỉ bật Bob rồi chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\lab\client\Test-ZitiAccess.ps1 -Mode Bob
```

Bob phải không thiết lập được service session; lỗi DNS, timeout hoặc service unavailable đều có thể xảy ra, không nhất thiết là HTTP 403. Chỉ kết luận Bob bị chặn bởi policy khi Alice đã thành công trên cùng hạ tầng và policy advisor cho thấy khác biệt quyền.

### 4. Thu hồi và khôi phục quyền

Bật lại Alice, xác nhận truy cập được, sau đó trên VM chạy:

```bash
bash lab/openziti/scripts/04-policy-toggle.sh revoke
# Đóng kết nối/cache cũ rồi thử request mới từ Alice; ghi kết quả bị từ chối.
bash lab/openziti/scripts/04-policy-toggle.sh restore
# Thử request mới từ Alice; ghi kết quả truy cập lại.
```

Script xóa/khôi phục `portal-dial`, nên tác động tới mọi identity được policy này cấp quyền. Không suy diễn hiệu lực với phiên đang mở từ kết quả của request mới.

### 5. Lưu bằng chứng và dừng lab

```bash
bash lab/openziti/scripts/05-collect-evidence.sh
```

Lưu ảnh ZAC, Alice/Bob, policy advisor, revoke/restore; kết quả `Test-NetConnection <VM_IP> -Port 80`; thời điểm, topology, phiên bản và image digest. Điền kết quả thực tế vào [ma trận nghiệm thu](../evidence/TEST_MATRIX.md). Xem lệnh dừng giữ dữ liệu trong [DEPLOYMENT_RUNBOOK.md](DEPLOYMENT_RUNBOOK.md); không dùng `down -v` nếu muốn giữ trạng thái lab.

## Kịch bản trình bày

1. Cho xem Controller/Router hoạt động và ZAC truy cập được.
2. Chạy `docker port zt-demo-web` để chứng minh web không publish cổng ra host. Từ Windows kiểm tra TCP/80 của VM không kết nối được.
3. Dùng policy advisor cho thấy Alice có Dial, Bob không có Dial, router có Bind.
4. Trong Ziti Desktop Edge, chỉ bật Alice; mở `http://portal.ziti.internal/` và ghi nhận HTTP thành công.
5. Tắt Alice hoàn toàn, chỉ bật Bob; mở cùng URL và ghi nhận không thiết lập được service session. Kết quả không nhất thiết là HTTP 403.
6. Bật lại Alice; chạy `bash lab/openziti/scripts/04-policy-toggle.sh revoke`, tạo request mới để kiểm tra bị từ chối; chạy `restore` rồi kiểm tra truy cập lại.
7. Chạy `bash lab/openziti/scripts/05-collect-evidence.sh` và bổ sung ảnh client, ZAC, kiểm tra port vào bộ bằng chứng.

Các bài kiểm tra và trạng thái thực tế nằm ở [TEST_MATRIX.md](../evidence/TEST_MATRIX.md). Chỉ đổi `NOT RUN` thành `PASS` sau khi chạy và lưu bằng chứng. Không đưa JWT, identity JSON, mật khẩu hoặc khóa riêng vào repo/báo cáo.

## Nội dung nghiên cứu đi kèm

Báo cáo cần giải thích NIST SP 800-207, PE/PA/PEP, xác thực và phân quyền, least privilege, deny by default, so sánh VPN với ZTNA, các giải pháp thương mại, ưu/nhược điểm và giới hạn của demo. Xem [BAO_CAO_ZERO_TRUST.md](BAO_CAO_ZERO_TRUST.md) và [RESEARCH_SCOPE.md](RESEARCH_SCOPE.md).
