# Hướng dẫn triển khai demo OpenZiti từng bước

## 0. Mục tiêu và sơ đồ

Demo chứng minh Alice truy cập được `http://portal.ziti.internal/`, Bob có identity nhưng không được Dial nên bị chặn, và thu hồi `portal-dial` làm request mới của Alice thất bại. Nginx `zt-demo-web:80` chỉ chạy trong Docker network; Controller/ZAC và Edge Router chạy trên cùng Linux VM. Máy Windows dùng Ziti Desktop Edge. Đây là lab ZTNA, chưa kiểm chứng MFA, posture, DLP hay HA.

| Thành phần | Vị trí | Cổng cần thấy từ Windows |
|---|---|---|
| Controller + ZAC | Linux VM | TCP 1280 |
| Edge Router | Linux VM | TCP 3022 |
| Nginx backend | Docker network của VM | Không publish TCP 80 |

## 1. Chuẩn bị Linux VM

1. Dùng Ubuntu 22.04/24.04 hoặc Kali, tối thiểu 2 vCPU, 4 GB RAM, 20 GB trống. Cài Docker Engine và Docker Compose plugin theo hướng dẫn chính thức của Docker; cài `curl` và Git. VM dùng bridged hoặc NAT có chuyển tiếp TCP 1280/3022 tới VM. Không mở lab ra Internet.
2. Đăng nhập VM bằng tài khoản chạy được Docker và kiểm tra:

```bash
docker --version
docker compose version
docker info
curl --version
git --version
ip -4 addr
ss -lntp | grep -E ':(1280|3022)\b' || true
```

`docker info` phải thành công. Trước khi dựng lab, 1280 và 3022 không được bị dịch vụ khác chiếm. Chọn IP/DNS của VM mà Windows thực sự tới được; không dùng `localhost` hoặc `127.0.0.1`.

## 2. Lấy mã nguồn và đặt địa chỉ quảng bá

```bash
git clone https://github.com/ThanhThuw5206/ZeroTrust.git
cd ZeroTrust
bash lab/openziti/demo.sh
```

Lần chạy đầu tạo `lab/openziti/lab.env` rồi thoát với mã 2; đây là hành vi dự kiến. Mở tệp:

```bash
nano lab/openziti/lab.env
```

Đổi `ZITI_ADVERTISED_ADDRESS` thành IP hoặc DNS VM nhìn thấy từ Windows. Ví dụ `192.168.198.131` trong tệp mẫu chỉ là ví dụ, không dùng nếu IP thật khác. Giữ `ZITI_CTRL_PORT=1280`, `ZITI_ROUTER_PORT=3022`, `ZITI_COMPOSE_SERVICE=quickstart`, `ZITI_ROUTER_NAME=quickstart-router` nếu bản Compose trong repo chưa thay đổi. Lưu tệp và kiểm tra giá trị bằng `cat lab/openziti/lab.env`.

## 3. Dựng OpenZiti và web nội bộ

```bash
bash lab/openziti/demo.sh
```

Script gọi lần lượt `01-bootstrap.sh`, `02-configure-demo.sh`, `03-verify-server.sh`. Bước bootstrap yêu cầu mật khẩu quản trị lab tối thiểu 16 ký tự, chỉ dùng chữ, số và `_@%+=:,.-`; nhập tại prompt, không ghi vào tài liệu. Nó tạo `lab/openziti/.env`, pull image, chạy Controller/Router/ZAC và chờ Controller sẵn sàng. Bước cấu hình tạo Nginx `zt-demo-web`, identity `alice-lab` và `bob-lab`, service `portal-zt`, các config host/intercept và policy `portal-dial`/`portal-bind`.

Nếu cần chạy riêng để xác định lỗi, dùng thứ tự sau trên lab sạch:

Lượt chạy ngày 08/12/2026 dùng `ZITI_ADVERTISED_ADDRESS=10.0.2.8.sslip.io` cho VM `10.0.2.8`. Quickstart v2.0.9 tạo chứng chỉ thiếu IP SAN khi dùng IP thuần, nên cần hostname DNS phân giải về VM trên cả hai máy. ZAC dùng CA riêng của lab nên trình duyệt có thể cảnh báo chứng chỉ.

```bash
bash lab/openziti/scripts/01-bootstrap.sh
bash lab/openziti/scripts/02-configure-demo.sh
bash lab/openziti/scripts/03-verify-server.sh
```

Sau khi bootstrap đã chạy, **không chạy lại `01-bootstrap.sh` khi cổng 1280/3022 đang được dùng bởi chính lab**. Muốn kiểm tra lại, chạy `03-verify-server.sh`; muốn hoàn tất cấu hình còn thiếu, chạy `02-configure-demo.sh` rồi verify.

## 4. Xác nhận server trước khi thử client

Trên Linux VM:

```bash
docker compose --project-directory lab/openziti --env-file lab/openziti/.env -f lab/openziti/compose.yml ps
docker ps --filter name=zt-demo-web
docker port zt-demo-web
bash lab/openziti/scripts/03-verify-server.sh
```

Container quickstart và `zt-demo-web` phải đang chạy. `docker port zt-demo-web` phải **không in gì**. Script verify thử HTTP nội bộ, kiểm tra PortBindings và in policy advisor. Mở ZAC trên Windows tại `https://<VM_IP>:1280/zac/`; CA lab tự ký có thể gây cảnh báo chứng chỉ. Ghi phiên bản Docker/OpenZiti và image digest sau khi pull vì Compose upstream dùng tag `latest`.

Trên Windows PowerShell, kiểm tra đường mạng tới VM:

```powershell
Test-NetConnection <VM_IP> -Port 1280
Test-NetConnection <VM_IP> -Port 3022
Test-NetConnection <VM_IP> -Port 80
```

Hai lệnh đầu cần `TcpTestSucceeded : True`; cổng 80 cần `False`. Kết quả cổng 80 chỉ chứng minh không có đường HTTP trực tiếp tới VM tại cổng đó; kết hợp thêm `docker port` và PortBindings để đánh giá backend.

## 5. Enroll Alice và thử quyền được cấp

1. Cài Ziti Desktop Edge trên Windows từ release chính thức.
2. Chép riêng `.runtime/enrollments/alice-lab.jwt` từ Linux VM sang Windows bằng kênh tin cậy. Không đưa JWT lên Git, email công khai hoặc ảnh chụp. Enroll tệp JWT qua giao diện Ziti Desktop Edge, rồi xóa bản sao JWT.
3. Chỉ bật identity Alice; Bob phải tắt. Không thêm hosts entry cho `portal.ziti.internal` vì sẽ bỏ qua DNS interception cần kiểm chứng.
4. Mở `http://portal.ziti.internal/` trong trình duyệt. Nếu có mã nguồn repo trên Windows, có thể chạy thêm:

```powershell
powershell -ExecutionPolicy Bypass -File .\lab\client\Test-ZitiAccess.ps1 -Mode Alice
```

Kỳ vọng trang Nginx hiện và script báo HTTP thành công. Lưu ảnh trang, trạng thái Alice trong Desktop Edge và thời điểm thử. Không đánh dấu PASS nếu server chưa verify thành công.

## 6. Enroll Bob và thử quyền bị từ chối

1. Tắt Alice **hoàn toàn** trong Desktop Edge. Enroll `.runtime/enrollments/bob-lab.jwt` rồi xóa bản sao JWT.
2. Chỉ bật Bob, mở cùng `http://portal.ziti.internal/` hoặc chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\lab\client\Test-ZitiAccess.ps1 -Mode Bob
```

Kỳ vọng không tạo được service session. Biểu hiện có thể là DNS lỗi, timeout hoặc service unavailable; không đòi HTTP 403 vì request có thể không tới Nginx. Chỉ ghi Bob PASS nếu Alice đã PASS trên cùng lab và policy advisor xác nhận Alice có Dial, Bob không có Dial. Lưu ảnh Bob active và lỗi thực tế.

## 7. Thu hồi và khôi phục quyền Alice

Tắt Bob, bật lại Alice và xác nhận URL truy cập được. Trên Linux VM chạy:

```bash
bash lab/openziti/scripts/04-policy-toggle.sh revoke
```

Trên Windows, đóng tab/kết nối cũ rồi tạo request **mới** tới URL; ghi kết quả thất bại. Tiếp theo trên Linux VM:

```bash
bash lab/openziti/scripts/04-policy-toggle.sh restore
```

Tạo request mới từ Alice; kỳ vọng thành công lại. Lưu thời điểm, ảnh và output policy advisor ở cả hai trạng thái. Script xóa/khôi phục policy `portal-dial`, ảnh hưởng mọi identity được policy đó chọn. Không suy ra kết nối đã tồn tại bị ngắt nếu chưa quan sát riêng.

## 8. Thu thập bằng chứng và ghi kết quả

```bash
bash lab/openziti/scripts/05-collect-evidence.sh
```

Script tạo `evidence/raw/<UTC timestamp>/` gồm trạng thái Compose, log đã lọc cơ bản, danh sách identity/service/policy, policy advisor và PortBindings. Bổ sung ảnh ZAC, Alice, Bob, revoke/restore, kết quả `Test-NetConnection`, phiên bản và image digest. Rà soát mọi log trước khi chia sẻ: bộ lọc tự động không đảm bảo xóa hết bí mật. Không commit `evidence/raw`, JWT, identity JSON, mật khẩu hoặc private key.

Điền từng TC01–TC10 trong [TEST_MATRIX.md](../evidence/TEST_MATRIX.md) bằng kết quả **quan sát thực tế**. Nếu thiếu bằng chứng, giữ `NOT RUN` hoặc ghi `BLOCKED`; không chuyển kỳ vọng thành PASS.

## 9. Xử lý lỗi thường gặp

| Dấu hiệu | Kiểm tra | Hướng xử lý |
|---|---|---|
| `docker info` lỗi | Docker daemon và quyền user | Khởi động Docker, cấp quyền phù hợp rồi đăng nhập lại |
| Bootstrap báo cổng đang dùng | `ss -lntp` và `docker compose ... ps` | Nếu lab đã chạy, bỏ bootstrap và chạy verify; nếu dịch vụ khác chiếm cổng, giải phóng cổng hoặc đổi cấu hình nhất quán |
| Windows không tới 1280/3022 | `Test-NetConnection`, IP VM, NAT/bridged, firewall | Sửa địa chỉ quảng bá, port forwarding hoặc firewall lab |
| Không có JWT mới | `ls -l .runtime/enrollments/` và danh sách identity | Script không tạo lại token cho identity đã có; không dùng JWT cũ đã enroll/hết hạn, tạo identity mới theo quy trình OpenZiti |
| Alice lỗi | Trạng thái Controller/Router, Desktop Edge, advisor, backend verify | Xử lý đường mạng và backend trước, sau đó kiểm tra policy/DNS interception |
| Bob truy cập được | Identity nào đang active, `portal-dial`, policy advisor | Tắt Alice và mọi identity khác; rà lại role và policy |
| Backend lộ cổng | `docker port zt-demo-web`, `docker inspect` PortBindings | Dừng container cấu hình sai và dựng lại bằng script không có `-p` |

## 10. Dừng lab nhưng giữ dữ liệu

```bash
docker rm -f zt-demo-web
docker compose --project-directory lab/openziti --env-file lab/openziti/.env -f lab/openziti/compose.yml down
```

Không dùng `down -v` hoặc `docker volume prune` nếu cần giữ trạng thái lab. Sau khi dừng, JWT chưa dùng vẫn là bí mật và cần quản lý riêng.
