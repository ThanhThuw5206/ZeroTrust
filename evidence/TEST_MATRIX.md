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

Đã chạy thực tế ngày **09/12/2026, khoảng 22:38–22:50 (Asia/Saigon)** trên Kali `Halyn` với OpenZiti v2.0.9 và Windows chạy Ziti Desktop Edge 2.12.0.0, mã nguồn nhánh `zero-trust-jit-demo` tại commit `2f3d514`. Cả 8 kiểm thử có sẵn với Controller mô phỏng cũng đạt trên Python 3.14.8 của Kali.

Bằng chứng giữ local tại `raw/20261209-jit-integration/`; các đường dẫn dưới đây tính từ thư mục này.

| ID | Phép thử | Kỳ vọng | Trạng thái tích hợp | Bằng chứng |
|---|---|---|---|---|
| JIT01 | Chỉ Alice bật trước khi duyệt | Portal HTTP 200, Ops không nhận HTTP | PASS | `client/jit01-before-grant.json` |
| JIT02 | Duyệt quyền từ dashboard | Controller có Dial tạm thời cho Alice, Ops HTTP 200 | PASS | `client/jit02-alice-allowed.json`, `server/active-jit-policy.json` |
| JIT03 | Chỉ Bob bật trong cửa sổ cấp quyền | Ops không nhận HTTP, Bob có kết nối edge router | PASS | `client/jit03-bob-denied.json`, `server/bob-active-controller-state.json`; bật lại Alice vẫn có Ops HTTP 200 tại `client/jit03-alice-control.json` |
| JIT04 | Chờ hết thời gian với Alice đang bật | Policy biến mất, request mới tới Ops thất bại, Portal HTTP 200 | PASS | `client/jit04-expiry-without-browser.json`, `client/jit04-after-expiry.json` |
| JIT05 | Đóng tab dashboard khi quyền còn hiệu lực | Tiến trình VM tiếp tục thu hồi theo đồng hồ máy chủ | PASS | `client/dashboard-tab-closed.json`, `client/jit04-expiry-without-browser.json`, `server/dashboard.log` |
| JIT06 | Thu hồi thủ công hoặc khởi động lại sau khi tiến trình bị dừng | Sau khi Controller xác nhận, không còn policy JIT | PASS (thu hồi thủ công) | `client/jit06-early-grant.json`, `client/jit06-early-revoke.json`, `client/jit06-early-after-revoke.json`; yêu cầu thu hồi sớm sau khoảng 1 giây |

Lượt tự hết hạn bắt đầu gỡ policy ở giây thứ 60 và Controller xác nhận hoàn tất khoảng giây thứ 62. Ở lượt cấp lại, phép thử Ops ban đầu lỗi kết nối rồi nhận HTTP 200 khoảng 27 giây sau khi Controller xác nhận cấp quyền; Portal vẫn HTTP 200 trong thời gian chờ. Không đồng nhất trạng thái đã có policy với HTTP đã truy cập được; xem `client/jit06-manual-grant.json` và `summary.json`.

Trước khi dựng JIT, phiên quản trị CLI đã hết hạn và được đăng nhập lại bằng credential lab lưu riêng. Không thay đổi logic chương trình. Metadata của Bob trong lúc thử ghi `hasEdgeRouterConnection=true`, `hasApiSession=false`; kết quả này xác nhận kết nối edge router, không khẳng định có legacy API session. Chưa thử phục hồi sau khi kill cưỡng bức tiến trình hoặc tắt VM, và chưa đánh giá kết nối sống lâu sau khi thu hồi.

Kết thúc: Alice bật, Bob tắt, không còn policy `ops-jit-demo-alice`; Portal vẫn hoạt động. Backend Ops không publish port; dashboard chỉ nghe `127.0.0.1:8787` trên Kali và truy cập qua SSH tunnel. Các container có trước lượt thử giữ nguyên ID và vẫn chạy. Bằng chứng: `server/final-jit-policy.json`, `server/ops-port-bindings.json`, `client/network-checks.json`, `server/existing-containers-check.txt`.

### Kiểm tra bản tối ưu local

Đã kiểm tra lại phiên bản tối ưu ghi trong commit `f8f3baa` ngày 09/12/2026 với watcher Alice chạy liên tục bằng `-Watch -Record`. Watcher tự refresh khi nhận `grantId` mới. Phép thử HTTP được gắn đúng lượt cấp quyền và dashboard chờ Alice nhận Ops HTTP 200 của lượt đó. Bằng chứng giữ local tại `raw/20261209-jit-optimization/`.

| Lượt đo | Dashboard nhận HTTP 200 của grant hiện tại sau phản hồi cấp quyền | Thời gian còn lại |
|---|---:|---:|
| 1 | 4,044 giây | 56 giây |
| 2 | 1,395 giây | 59 giây |
| 3 | 1,133 giây | 59 giây |

Các kết quả trên là ba lượt đã quan sát, không chứng minh loại bỏ mọi độ trễ đồng bộ phía router. Đồng hồ vẫn tính 60 giây từ lúc Controller xác nhận policy. Trong lượt chờ hết hạn, server bắt đầu thu hồi đúng mốc 60 giây; HTTP thành công không gia hạn quyền.

Đã xác nhận Bob bị chặn trong khi grant Alice còn hiệu lực, bật lại Alice có Portal/Ops HTTP 200, thu hồi thủ công và tự hết hạn đều chặn request Ops mới trong khi Portal vẫn hoạt động. Một phiên watcher refresh đúng ba lần cho ba grant; phiên khởi động lại sau khi đổi Bob/Alice refresh một lần cho grant đang còn hiệu lực. Chi tiết: `client/runtime-summary.json`, `client/automatic-expiry.json` và các log watcher.

Kiểm thử cuối đạt **6 test watcher trên Windows + 13 test backend**, gồm IPC không phản hồi bị timeout và watcher tiếp tục phép thử, probe cũ không được gán thành grant mới, deadline không bị kéo dài. Khi triển khai, phát hiện dashboard nền kế thừa SIGINT ignored làm handler SIGTERM cũ không dừng được; handler đã được sửa và kiểm thử thật xác nhận SIGTERM dừng dashboard nền, gỡ grant đang hoạt động rồi khởi động lại inactive. Bằng chứng: `server/sigterm-shutdown.json`, `server/after-sigterm-policy.json`, log/unit test trong bộ kết quả.

Kết thúc lượt tối ưu: Alice bật, Bob tắt, không có policy JIT; bảy container có trước lượt tối ưu giữ nguyên ID và tiếp tục chạy. Không chạy lại phép thử đóng tab của JIT05 trong lượt tối ưu này; worker thu hồi không phụ thuộc HTTP đã được kiểm tra trong bộ test backend.

### Rà soát trước khi hợp nhất

Ngày 10/12/2026, kiểm tra trên Windows đạt 15 test backend và 6 test watcher với Controller và Ziti IPC mô phỏng. Hai phép thử hồi quy kiểm tra mốc HTTP 200 của lượt đang cấp, kể cả khi kết quả đến trễ, lỗi mới, cấp lại hoặc đã đến hạn. Kiểm tra cú pháp JavaScript đạt. Các số đo ở trên thuộc `f8f3baa`. Máy rà soát không kết nối được VM lab để đo lại sau thay đổi hiển thị.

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
