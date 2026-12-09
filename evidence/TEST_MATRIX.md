# Ma trận nghiệm thu

Không đổi `NOT RUN` thành `PASS` nếu chưa chạy và lưu bằng chứng thực tế.

Đã chạy ngày **08/12/2026, khoảng 20:31–20:40 (Asia/Saigon, UTC+7)**. Server: Kali `Halyn`, IP `10.0.2.8`, hostname quảng bá `10.0.2.8.sslip.io`; client: Windows với Ziti Desktop Edge **2.12.0.0**. Docker **28.5.2+dfsg4**, Compose **2.40.3-3**, OpenZiti **v2.0.9**. Digest controller: `sha256:279db01cf8fdc252a9fbe1d91bf3bb9fde329c59ab2ab71792055beebb356969`.

Bằng chứng trong `raw/20261208-openziti-integration/` được giữ local và gitignore. Các đường dẫn dưới đây tính từ thư mục này.

| ID | Bài kiểm thử | Kỳ vọng | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| TC01 | `docker compose ps` | Controller/router Up | PASS | `server/server-verification.txt`: Up, healthy |
| TC02 | Mở ZAC | Trang đăng nhập quản trị hiển thị | PASS | `client/zac-login.png`; chưa kiểm thử thao tác trong ZAC sau đăng nhập |
| TC03 | `docker port zt-demo-web` | Không có published port | PASS | `server/20261208T133701Z/backend-docker-port.txt` rỗng; PortBindings `{}` |
| TC04 | Policy advisor | Alice Dial Y, Bob không có Dial, host Bind Y | PASS | `server/policy-restored.txt`, `server/20261208T133701Z/identities.txt`; Bob tồn tại nhưng không nằm trong cặp identity/service được cấp quyền |
| TC05 | Chỉ Alice active | HTTP success qua overlay | PASS | `client/alice-allow.json`, `client/portal-alice.png`: HTTP 200 và nội dung Nginx |
| TC06 | Chỉ Bob active | Không truy cập được service | PASS | `client/bob-deny.json`: hai request lỗi DNS; Alice HTTP 200 trước và sau tại `alice-allow.json`, `alice-control.json` |
| TC07 | Revoke Alice | Request mới bị từ chối | PASS | `client/alice-revoke.json`: Alice vẫn bật, hai request mới không kết nối được; `server/policy-revoked.txt`; router log ghi `no policies provide access` |
| TC08 | Direct TCP/80 từ client | Không kết nối được | PASS | `client/direct-tcp.json`: TCP/80 bị từ chối với WinError 10061; 1280 và 3022 kết nối được |
| TC09 | Thu thập log | Log đã review và lọc bí mật | PASS | `server/20261208T133701Z/openziti-logs-redacted.txt`; đã rà log và quét bản bằng chứng, không thấy mật khẩu lab, JWT hoặc private key |
| TC10 | Restore policy | Alice truy cập lại | PASS | `client/alice-restore.json`: HTTP 200 sau khoảng 4,45 giây; `client/alice-final.json` xác nhận lại |

Kết thúc: Alice bật, Bob tắt, `portal-dial` đã khôi phục. Tắt cả hai identity cũng không truy cập được (`client/no-identity.json`). Bốn container có sẵn vẫn giữ ID và trạng thái chạy (`server/existing-containers-check.txt`).

Kiểm tra lại trước PR lúc **20:46–20:48 cùng ngày**: 23 kiểm tra hồi quy local, cú pháp 7 script Bash và parser Windows PowerShell đều đạt. Lượt chạy thật tiếp tục xác nhận Alice HTTP 200, Bob bị chặn, Alice đối chứng truy cập lại, thu hồi quyền chặn request mới và khôi phục cho HTTP 200 sau khoảng 8,83 giây. Kết quả client: `client/pr-alice-allow.json`, `client/pr-bob-deny.json`, `client/pr-alice-control.json`, `client/pr-alice-revoke.json`, `client/pr-alice-restore.json`; TCP/80 tiếp tục bị từ chối, 1280/3022 kết nối được (`client/pr-direct-tcp.json`). Thời gian cập nhật policy/DNS cần được tính vào thao tác demo.

Log còn các lỗi TLS `unknown certificate` khi trình duyệt chưa chấp nhận CA của lab, `EOF` từ lượt kiểm tra TCP và lỗi từ chối quyền trong bài revoke; đã giữ nguyên làm bằng chứng. Không kiểm thử packet capture, MFA hoặc device posture trong lượt này.

## Kiểm thử mở rộng JIT

Đã kiểm tra dashboard HTTP và vòng đời policy với Controller mô phỏng. Ma trận dưới đây cần xác nhận bằng Controller thật và Windows chạy Ziti Desktop Edge.

| ID | Phép thử | Kỳ vọng | Trạng thái tích hợp |
|---|---|---|---|
| JIT01 | Chỉ Alice bật trước khi duyệt | Portal HTTP 200, Ops không nhận HTTP | NOT RUN |
| JIT02 | Duyệt quyền từ dashboard | Controller có Dial tạm thời cho Alice, Ops HTTP 200 | NOT RUN |
| JIT03 | Chỉ Bob bật trong cửa sổ cấp quyền | Ops không nhận HTTP, Bob vẫn kết nối Controller | NOT RUN |
| JIT04 | Chờ hết thời gian với Alice đang bật | Policy biến mất, request mới tới Ops thất bại, Portal HTTP 200 | NOT RUN |
| JIT05 | Đóng tab dashboard khi quyền còn hiệu lực | Tiến trình VM tiếp tục thu hồi theo đồng hồ máy chủ | NOT RUN |
| JIT06 | Thu hồi thủ công hoặc khởi động lại sau khi tiến trình bị dừng | Sau khi Controller xác nhận, không còn policy JIT | NOT RUN |

## Mẫu ghi nhận

```text
Test ID:
Ngày/giờ và timezone:
Docker/OpenZiti version + image digest:
Topology:
Identity active:
Policy:
Thao tác:
Kết quả kỳ vọng:
Kết quả thực tế:
PASS / FAIL / BLOCKED:
Đường dẫn ảnh/log:
Nhận xét:
```
