# Demo cấp quyền Ops trong 60 giây

Lab dùng một Linux VM và một Windows client. Alice có Dial tới Portal như demo gốc. Ops Console là dịch vụ riêng, có backend Nginx trong Docker bridge và không publish cổng. Dashboard điều khiển một policy có tên dành riêng là `ops-jit-demo-alice` với đúng identity `@alice-lab` và service `@ops-zt`. Bob giữ nguyên quyền demo gốc.

## 1. Dựng trên VM Linux

Chạy từ thư mục gốc repo. Cần lab OpenZiti gốc đang chạy, hai identity Alice/Bob đã được tạo và Python 3 trên VM. Nếu chưa có lab, làm theo [runbook](DEPLOYMENT_RUNBOOK.md) và xác nhận Alice mở được Portal trước.

```bash
bash lab/openziti/jit.sh setup
bash lab/openziti/jit.sh serve
```

`setup` kiểm tra Ops Console trong Docker network và tạo `ops-host`, `ops-intercept`, service `ops-zt` và Bind Policy `ops-bind`. Giữ tiến trình `serve` chạy trong terminal VM suốt demo. Tiến trình xác nhận đã gỡ policy còn sót từ lần trước trước khi phục vụ dashboard. Dùng lab riêng và giữ Ops Console không có Dial Policy khác.

## 2. Mở dashboard từ Windows

Chạy lệnh dưới đây trong PowerShell và giữ cửa sổ SSH mở. Nhập tài khoản SSH và IP hoặc DNS máy ảo ở prompt.

```powershell
$vm = Read-Host 'Tài khoản SSH và địa chỉ VM, ví dụ user@vm'
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8787:127.0.0.1:8787 $vm
```

Mở `http://127.0.0.1:8787/` trong trình duyệt. Dashboard chỉ nghe trên loopback của VM. Quyền vận hành dashboard dựa trên quyền truy cập VM hoặc SSH tunnel.

## 3. Kịch bản trình bày

1. Trên Ziti Desktop Edge, chỉ bật Alice. Mở `http://portal.ziti.internal/` và chạy lệnh kiểm tra bên dưới ở cửa sổ PowerShell khác. Portal kỳ vọng HTTP 200, Ops Console chưa tạo được kết nối.
2. Bấm **Cấp quyền 60 giây**. Dashboard chỉ bắt đầu đếm khi Controller đã xác nhận policy. Quan sát phép thử HTTP mới cho Ops Console chuyển sang HTTP 200 và mở `http://ops.ziti.internal/` để hiển thị trang thật.
3. Chờ hết giờ. Tiến trình trên VM gỡ policy dù đã đóng tab dashboard. Quan sát thông báo Controller xác nhận thu hồi và phép thử mới tới Ops Console thất bại. Portal của Alice vẫn kỳ vọng HTTP 200. Hai mốc có thể lệch do truyền policy, DNS và chu kỳ đo.
4. Để kiểm tra Bob **trong cửa sổ đang cấp quyền**, dừng phép thử Alice, cấp lại sau khi quyền trước đã thu hồi, tắt Alice rồi chỉ bật Bob. Chạy phép thử Bob trước khi hết thời gian. Sau đó tắt Bob, bật Alice và thử Portal để có đối chứng.

```powershell
powershell -ExecutionPolicy Bypass -File .\lab\client\Watch-ZitiJit.ps1 -Identity Alice -Watch -Record
# Dừng với Ctrl+C trước khi đổi identity.
powershell -ExecutionPolicy Bypass -File .\lab\client\Watch-ZitiJit.ps1 -Identity Bob -Record
```

Giữ watcher Alice chạy với `-Watch -Record` trước khi bấm cấp quyền. Mỗi lượt cấp quyền mới có `grantId` riêng; watcher kiểm tra Alice là identity duy nhất đang bật rồi yêu cầu Ziti Desktop Edge refresh dịch vụ một lần. Watcher không bật/tắt identity và không đổi quyền của Bob. Mỗi lệnh IPC có timeout 2 giây; nếu refresh thất bại hoặc không phản hồi, phép thử HTTP vẫn tiếp tục và có cảnh báo.

Khi Controller đã cấp Dial, dashboard hiển thị **Đang chờ Ops sẵn sàng**. Lần đầu nhận HTTP 200 thành công của Alice cho đúng `grantId` trước hạn, dashboard ghi nhận **Ops đã phản hồi · HTTP 200** cho lượt đó. Xem danh sách phép thử để biết kết quả mới nhất. Khi cấp lại, dashboard chờ một HTTP 200 của lượt mới. Đồng hồ tính 60 giây từ lúc Controller xác nhận policy, gồm cả thời gian chờ đồng bộ. Nếu không chạy watcher với `-Record`, dashboard thiếu dữ liệu xác nhận phản hồi từ Windows.

Dashboard tách **trạng thái policy** khỏi **kết quả phép thử HTTP từ Windows**. Tên identity trên phép thử do người thao tác khai báo, nên cần đối chiếu với Desktop Edge. Mã HTTP `0` biểu thị không nhận được phản hồi HTTP. Đối chiếu connectivity và Alice đối chứng trước khi quy lỗi về quyền.

## 4. Thu hồi và dọn lab

Bấm **Thu hồi ngay** để dừng sớm. Khi Controller không phản hồi, dashboard hiển thị đang chờ thu hồi và tiếp tục thử. Khi tiến trình bị dừng cưỡng bức hoặc VM tắt, bộ đếm của dashboard không còn chạy. Khởi động lại dashboard để dọn policy còn sót hoặc chạy lệnh sau khi dashboard đã dừng và Controller hoạt động.

```bash
bash lab/openziti/jit.sh revoke
```

Sau khi thu hồi, dừng container mở rộng bằng `docker rm -f zt-demo-ops` nếu muốn. Ghi kết quả vào [ma trận kiểm thử](../evidence/TEST_MATRIX.md#kiểm-thử-mở-rộng-jit). Thử nghiệm đánh giá yêu cầu mới, còn kết nối đang mở cần một phép thử riêng.
