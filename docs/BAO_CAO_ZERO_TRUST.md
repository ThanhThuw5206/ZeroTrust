# Kiến trúc Zero Trust cho ứng dụng nội bộ: thiết kế triển khai và nghiên cứu tình huống OpenZiti

## Tóm tắt

Kiến trúc Zero Trust kiểm soát truy cập theo tài nguyên, dựa trên danh tính, chính sách và các tín hiệu rủi ro thay vì suy ra quyền từ vị trí mạng. Bài viết tổng hợp mô hình quyết định của NIST và các nhóm năng lực của CISA, sau đó đề xuất phương án đưa một cổng nội bộ lên mô hình truy cập theo dịch vụ. Phương án bao gồm kiểm kê đường truy cập, thiết kế chính sách, triển khai thí điểm, cắt đường truy cập trực tiếp và vận hành sau chuyển đổi. Nghiên cứu tình huống sử dụng OpenZiti, một máy ảo Linux và máy khách Windows để khảo sát xác thực danh tính, giới hạn quyền kết nối và thu hồi quyền cho yêu cầu mới. Phân tích cấu hình xác định các cơ chế cần quan sát. Kết quả khi chạy hệ thống chưa được thu thập, vì vậy bài viết phân biệt các giả thuyết thực nghiệm với những gì cấu hình thể hiện.

**Từ khóa** — Zero Trust, ZTNA, OpenZiti, kiểm soát truy cập theo dịch vụ, quyền tối thiểu.

## 1. Giới thiệu

Nhân viên từ xa, thiết bị do đối tác quản lý và các ứng dụng đặt ở nhiều môi trường khiến vị trí trong mạng trở thành tín hiệu yếu để cấp quyền. Một người dùng kết nối được tới mạng vẫn có thể truy cập nhầm tài nguyên nếu quyền được cấp theo dải địa chỉ quá rộng. NIST SP 800-207 đặt quyết định ở cấp tài nguyên và phiên truy cập, với các bước xác thực, phân quyền và thực thi rõ ràng [1].

Bài viết xem xét ba vấn đề: Zero Trust cần những chức năng gì, một tổ chức đưa các chức năng đó vào vận hành như thế nào, và một lab nhỏ có thể quan sát được phần nào. Phương pháp gồm tổng hợp tài liệu kiến trúc [1]–[3], xây dựng thiết kế cho một cổng ứng dụng nội bộ, đối chiếu đặc tả OpenZiti [4]–[6] với mã lab [7], rồi đề xuất thí nghiệm có đối chứng. Thiết kế cho doanh nghiệp và cấu hình lab được trình bày riêng vì chúng có mức độ tích hợp và yêu cầu khả dụng khác nhau.

## 2. Kiến trúc và các chức năng Zero Trust

### 2.1. Quyết định và thực thi truy cập

Policy Engine (PE) đánh giá yêu cầu dựa trên chủ thể, tài nguyên, hành động và dữ liệu ngữ cảnh. Policy Administrator (PA) chuyển quyết định thành việc thiết lập, cập nhật hoặc kết thúc đường truy cập. Policy Enforcement Point (PEP) kiểm soát đường dữ liệu tại điểm thực thi. Ba thành phần là vai trò logic. Một sản phẩm có thể gộp nhiều vai trò hoặc phân tán chúng qua nhiều thành phần [1].

![Mô hình PE, PA và PEP](assets/zero_trust_architecture.png)

Hình 1. Mô hình chức năng xây dựng lại theo NIST SP 800-207 [1]. PE và PA điều phối truy cập, PEP nằm trên đường dữ liệu.

Ví dụ, một nhân viên yêu cầu mở cổng nội bộ. Hệ thống nhận danh tính và tín hiệu thiết bị, đánh giá theo chính sách của ứng dụng rồi cho phép PEP mở đường truy cập nếu đủ điều kiện. Khi nhóm quyền thay đổi hoặc thiết bị báo sự cố, hệ thống cần có cách đánh giá lại. Phản ứng cụ thể phụ thuộc vào độ mới của tín hiệu, thời hạn phiên và khả năng chấm dứt phiên của điểm thực thi [1], [3].

### 2.2. Các chức năng và lợi ích có thể đánh giá

CISA mô tả năm trụ cột gồm danh tính, thiết bị, mạng, ứng dụng và workload, dữ liệu, cùng các năng lực xuyên suốt về quan sát, tự động hóa và quản trị [2]. Bảng 1 diễn giải các chức năng theo cách vận hành một ứng dụng nội bộ. Lợi ích là hệ quả dự kiến của từng cơ chế và cần được đo trong môi trường sử dụng.

Bảng 1. Chức năng, cơ chế và lợi ích của Zero Trust.

| Chức năng | Cơ chế trong hệ thống | Lợi ích và cách quan sát |
|---|---|---|
| Xác minh chủ thể và thiết bị | IdP xác thực người dùng, MFA tăng độ tin cậy, MDM/EDR cung cấp trạng thái thiết bị. Workload có danh tính riêng. | Giảm phụ thuộc vào mật khẩu và vị trí mạng. Theo dõi tỷ lệ yêu cầu từ thiết bị không đạt chuẩn bị chặn. |
| Phân quyền theo tài nguyên | Chính sách xét vai trò, tài nguyên, hành động và ngữ cảnh. Quyền đặc biệt có thời hạn. | Thu hẹp số tài nguyên một danh tính có thể dùng. Kiểm tra số dịch vụ có thể tiếp cận bằng tài khoản thí điểm. |
| Giới hạn đường kết nối | Gateway hoặc connector đưa luồng đến đúng dịch vụ. Firewall và phân đoạn giới hạn đường trực tiếp. | Giảm bề mặt lộ của backend, hạn chế phạm vi di chuyển ngang. Đo số đường ingress truy cập trực tiếp giảm sau chuyển đổi. |
| Đánh giá lại và thu hồi | Nhận thay đổi nhóm, thiết bị hoặc rủi ro, sau đó cập nhật quyết định cho phiên mới và xử lý phiên đang mở theo chính sách. | Rút ngắn cửa sổ tiếp tục truy cập. Đo thời gian từ khi tín hiệu đến khi yêu cầu mới bị chặn và đo phiên cũ riêng. |
| Bảo vệ ứng dụng và dữ liệu | Ứng dụng kiểm quyền API và bản ghi. TLS, phân loại dữ liệu, mã hóa lưu trữ và DLP được áp dụng theo rủi ro. | Hạn chế đọc, sửa hoặc xuất dữ liệu ngoài nhiệm vụ. Kiểm thử theo vai trò và loại thao tác dữ liệu. |
| Quan sát và quản trị | Ghi sự kiện quyết định, thay đổi policy và lỗi. Tập trung log, gắn chủ sở hữu và rà soát quyền. | Truy vết được ai truy cập tài nguyên nào và theo phiên bản chính sách nào. Đo độ đầy đủ của sự kiện và thời gian điều tra. |

Giá trị thực tế phụ thuộc vào mức bao phủ điểm thực thi. Nếu backend còn một đường trực tiếp, chính sách gateway chỉ áp dụng cho luồng đi qua gateway. Nếu tài khoản hợp lệ bị chiếm, quyền tối thiểu giúp giới hạn phạm vi nhưng vẫn cần tín hiệu rủi ro, kiểm soát ứng dụng và quy trình thu hồi. Thiết kế cũng phát sinh chi phí tích hợp, nguy cơ chặn nhầm và phụ thuộc khả dụng vào IdP, PEP và đường truyền [1], [3].

## 3. Phương án triển khai cho cổng nội bộ

Một tổ chức có thể triển khai truy cập theo dịch vụ trên nền IAM sẵn có hoặc chọn một lớp truy cập chuyên biệt. Các ví dụ gồm Microsoft Entra Private Access [8], Zscaler Private Access [9], Cloudflare Access/Tunnel [10], Prisma Access ZTNA Connector [11], Cisco Secure Access [12] và FortiSASE với FortiGate ZTNA proxy [13]. Khi lựa chọn, cần thử khả năng tích hợp IdP, độ bao phủ giao thức, yêu cầu agent, mô hình kết nối tới backend và khả năng xuất log. Nhu cầu truy cập từ xa và ứng dụng phân tán làm tăng giá trị của các thiết kế này, trong khi tích hợp hệ thống cũ và vận hành nhiều điểm thực thi tạo thêm chi phí. ZTNA giải quyết đường truy cập tới dịch vụ và có thể nằm trong một bộ SASE rộng hơn. Phạm vi Zero Trust của tổ chức còn gồm các chức năng ở Bảng 1.

### 3.1. Kiến trúc đích và trách nhiệm

Tình huống đề xuất là một cổng web dành cho nhân viên và nhóm vận hành. Luồng truy cập đến một PEP có thể là gateway ZTNA hoặc cụm thành phần overlay kết hợp connector. IdP cung cấp danh tính và nhóm quyền. MDM/EDR cung cấp tín hiệu thiết bị nếu nhóm người dùng có quản lý endpoint. Dịch vụ quyết định dùng các tín hiệu này để áp chính sách tài nguyên. Backend chỉ nhận luồng từ điểm kết nối được phê duyệt. Với cổng chứa dữ liệu nhạy cảm, thiết kế duy trì TLS tới backend và kiểm quyền hành động ngay tại ứng dụng [1]–[3].

![Kiến trúc đề xuất cho cổng nội bộ doanh nghiệp](assets/zero_trust_enterprise.png)

Hình 2. Kiến trúc doanh nghiệp đề xuất. Đường dữ liệu qua PEP và connector. IdP, trạng thái thiết bị và chính sách tham gia quyết định, còn sự kiện được chuyển về hệ thống log tập trung.

Chủ ứng dụng xác định ai được dùng cổng, các thao tác được phép và mức nhạy cảm của dữ liệu. Nhóm IAM quản lý danh tính, nhóm và vòng đời quyền. Nhóm mạng vận hành PEP, connector và firewall. Nhóm ứng dụng kiểm quyền tới API và bản ghi. Nhóm vận hành an ninh đối chiếu sự kiện, điều tra lỗi và thực hiện thu hồi khi có sự cố. Mỗi chính sách cần chủ sở hữu, lý do, ngày rà soát và quy trình thay đổi.

Bảng 2. Chính sách mẫu cho cổng nội bộ và giao diện quản trị.

| Chủ thể và tài nguyên | Điều kiện đề xuất | Quyết định |
|---|---|---|
| Nhân viên thuộc nhóm Portal Users, cổng nội bộ | Phiên IdP hợp lệ, MFA theo chính sách, thiết bị đạt chuẩn | Cấp quyền kết nối đến cổng. Ứng dụng quyết định quyền xem hoặc cập nhật từng bản ghi. |
| Nhân viên ngoài nhóm Portal Users, cổng nội bộ | Đã xác thực | Từ chối kết nối đến cổng. |
| Nhân sự vận hành, giao diện quản trị | Nhóm quản trị riêng, MFA, yêu cầu được duyệt và còn hạn | Cấp quyền đến giao diện quản trị trong thời hạn. Ghi sự kiện để truy vết. |
| Thiết bị mất trạng thái tuân thủ hoặc tài khoản bị vô hiệu hóa | Sự kiện mới từ IdP hoặc công cụ endpoint | Chặn yêu cầu mới. Kiểm tra và kết thúc phiên đang mở theo khả năng của điểm thực thi. |

### 3.2. Các giai đoạn chuyển đổi

Bảng 3. Trình tự chuyển đổi và đầu ra vận hành.

| Giai đoạn | Công việc triển khai | Đầu ra vận hành |
|---|---|---|
| 1. Kiểm kê và đo hiện trạng | Xác định tên miền, ingress, API, webhook, tài khoản dịch vụ, đường quản trị, phụ thuộc DNS và cơ sở dữ liệu. Đo tỷ lệ lỗi và độ trễ trên luồng đang dùng. | Sơ đồ hiện trạng, chủ sở hữu từng luồng, danh sách đường trực tiếp và đường cơ sở để so sánh. |
| 2. Dựng luồng mới | Tạo nhóm IdP và quyền quản trị riêng, cấu hình PEP/connector với kết nối riêng đến backend, đặt chứng chỉ, chính sách theo tài nguyên, thu thập log và sao lưu cấu hình. | Một luồng đã thử trong môi trường thử nghiệm. Quyền mạng và quyền nghiệp vụ có hồ sơ riêng. |
| 3. Thí điểm có đối chứng | Cho nhóm nhỏ dùng tên miền hoặc luồng thí điểm. Thử người đúng nhóm, sai nhóm, thiết bị không đạt chuẩn, mất IdP/connector và thu hồi quyền. So tỷ lệ lỗi, p95 và thời gian hỗ trợ với đường cơ sở. | Bảng kết quả theo nhóm, lỗi tích hợp cần xử lý và quyết định có thể chuyển đợt tiếp theo hay chưa. |
| 4. Chuyển lưu lượng | Chuyển theo nhóm, kiểm tra DNS và tích hợp, sau đó gỡ quyền ingress trực tiếp đối với nguồn thông thường. Kiểm lại luồng từ mạng người dùng và mạng vận hành được phép. | Backend chỉ nhận các nguồn đã định. Kịch bản quay lui có người phê duyệt, giới hạn nguồn và thời hạn. |
| 5. Vận hành | Quản lý thay đổi nhóm, thu hồi quyền, gia hạn chứng chỉ, theo dõi connector. Thử khôi phục cấu hình và chuyển dự phòng. Rà soát quyền và ngoại lệ theo lịch. | Dashboard sự kiện, quy trình ứng cứu và bằng chứng kiểm soát có thể kiểm tra lại. |

Đối với dịch vụ cần khả dụng cao, triển khai PEP và connector ở các miền lỗi khác nhau, kiểm tra chuyển dự phòng và bảo đảm đồng bộ chính sách. Quy định trước cách xử lý khi tín hiệu thiết bị quá cũ hoặc IdP mất kết nối. Giao diện quản trị nhạy cảm cần mặc định từ chối trong trạng thái chưa xác minh được. Quyền khẩn cấp dùng tài khoản riêng, được giám sát và thu hồi sau sử dụng. Phương án quay lui giới hạn theo nguồn và thời hạn để tránh khôi phục đường vào rộng hơn nhu cầu [3].

Trong một đợt chuyển đổi, nhóm vận hành có thể đưa nhóm thí điểm tới tên miền mới, kiểm tra đăng nhập, tải tệp và các API mà trình duyệt gọi. Chủ ứng dụng xác nhận các tích hợp máy với máy đã có đường riêng. Sau khi chuyển các nhóm còn lại, nhóm mạng cập nhật firewall để backend chỉ chấp nhận nguồn connector và đường quản trị đã duyệt. Cần thử lại cả đường qua PEP và đường trực tiếp cũ. Nếu yêu cầu hợp lệ bị lỗi diện rộng hoặc một tích hợp quan trọng gián đoạn, dừng đợt chuyển và áp dụng cấu hình quay lui đã duyệt. Khi sự cố qua đi, kiểm tra lại các đường trực tiếp trước khi tiếp tục.

Các chỉ số sau chuyển đổi nên theo dõi cùng chỉ số an toàn gồm tỷ lệ lỗi ở yêu cầu hợp lệ, độ trễ p95 với cùng phương pháp đo, tỷ lệ quyết định có log đầy đủ và thời gian thu hồi. Khi ghi thời gian thu hồi, đo từ khi policy hoặc tín hiệu được hệ thống ghi nhận đến thời điểm yêu cầu mới đầu tiên bị từ chối. Nếu quan sát phiên đang mở, cần ghi kết quả và thời điểm riêng.

## 4. Thiết kế nghiên cứu tình huống OpenZiti

### 4.1. Topology và ranh giới bảo vệ

Lab dùng một Linux VM chạy Docker Compose và một Windows client chạy Ziti Desktop Edge. Quickstart trên VM chạy Controller, Ziti Administration Console (ZAC) và Edge Router có tunneler. Windows kết nối Controller qua TCP 1280 để xác thực và nhận thông tin dịch vụ, kết nối Router qua TCP 3022 cho đường overlay. Router tunneler chuyển tiếp đến Nginx qua mạng Docker. Nginx dùng HTTP TCP 80 nội bộ. Compose không publish cổng backend ra host, vì vậy đoạn HTTP cuối vẫn là một ranh giới cần bảo vệ riêng [4]–[7], [14].

![Topology OpenZiti trên Linux VM và Windows client](assets/openziti_lab_deployment.png)

Hình 3. Topology dựng từ cấu hình lab. TCP 1280 và TCP 3022 phục vụ OpenZiti. TCP 80 của Nginx nằm trong mạng Docker [7].

Bảng 4. Danh tính, dịch vụ và chính sách trong lab.

| Đối tượng | Giá trị và vai trò |
|---|---|
| alice-lab và bob-lab | Hai identity trên cùng Windows. Alice mang role demo-allowed. Bob mang role demo-denied, không được chọn bởi portal-dial. |
| portal-zt và portal-intercept | Service cho kết nối tới portal.ziti.internal trên TCP 80 do Desktop Edge xử lý. |
| portal-host | host.v1 chuyển tiếp đến zt-demo-web trên TCP 80. |
| portal-dial | Cấp quyền Dial service portal-zt cho identity mang role demo-allowed. |
| portal-bind | Cấp quyền Bind service portal-zt cho router tunneler mang role demo-host. |

Identity được enroll bằng JWT dùng một lần để thiết lập thông tin xác thực trong client. Cả hai identity có thể được đăng ký hợp lệ. Quyền Dial được quyết định riêng và Bind được cấp cho phía cung cấp dịch vụ [4], [5]. Theo cách đối chiếu chức năng, Controller xử lý danh tính và chính sách, còn Desktop Edge và Edge Router tham gia thiết lập, thực thi đường dịch vụ. Cách đối chiếu này mô tả trách nhiệm trong lab theo mô hình NIST.

### 4.2. Trình tự triển khai và phép thử

Trên Linux VM, nhóm chọn địa chỉ IP/DNS để Windows truy cập được hai cổng của OpenZiti. Chạy demo.sh lần đầu để tạo lab.env, điền địa chỉ quảng bá rồi chạy lại. Script dựng quickstart, tạo backend, service, policy và các JWT. Sau khi hạ tầng sẵn sàng, kiểm tra HTTP nội bộ và PortBindings, ghi phiên bản cùng image digest. Trên Windows, cài Desktop Edge, enroll từng identity và chỉ bật một identity ở mỗi lần thử. Hướng dẫn đầy đủ nằm trong DEPLOYMENT_RUNBOOK.md [7].

Bảng 5. Thiết kế phép thử và dữ liệu cần quan sát.

| Phép thử | Cách cô lập biến | Dấu hiệu kỳ vọng và bằng chứng |
|---|---|---|
| Đường trực tiếp | Xác nhận Nginx hoạt động trong Docker. So docker port và phép thử TCP/80 từ Windows với TCP 1280/3022 đang hoạt động. | Backend không có cổng publish, Windows không kết nối được VM qua TCP/80. Lưu kết quả cả bên VM lẫn Windows. |
| Alice và Bob | Giữ nguyên máy, URL, backend và đường mạng. Chỉ bật Alice rồi chỉ bật Bob. Xác nhận Alice truy cập được trên cùng hệ thống trước khi diễn giải kết quả Bob. | Alice nhận phản hồi HTTP thành công. Bob vẫn có identity hợp lệ nhưng không thiết lập được service session. Lưu trạng thái identity, policy advisor và phản hồi client. |
| Thu hồi và khôi phục | Giữ Alice, xóa portal-dial, tạo kết nối mới. Khôi phục policy và thử lại. | Chuỗi kỳ vọng là thành công, bị từ chối, rồi thành công. Lưu thời điểm, trạng thái policy và từng lần thử. |
| Quan sát | Ghép dấu thời gian của máy khách với ảnh ZAC, policy advisor và log đã rà soát. | Có bằng chứng cho danh tính, quyền và kết quả. Log lab chỉ hỗ trợ điều tra phạm vi thử nghiệm. |

Lỗi DNS, timeout hoặc service unavailable ở Bob chỉ có ý nghĩa khi đã kiểm tra đối chứng dương của Alice và xác nhận Bob đang kết nối Controller. Thử trên cùng một Windows giúp giữ đường mạng cố định. Nó vẫn giới hạn khả năng suy rộng sang nhiều thiết bị. Việc xóa portal-dial thu hồi quyền của mọi identity do policy đó chọn. Phép thử ở đây đo yêu cầu mới, còn kết thúc phiên đang mở là một quan sát riêng.

## 5. Phạm vi tái hiện và thảo luận

Bảng 6. Đối chiếu chức năng Zero Trust với phạm vi của lab.

| Chức năng Zero Trust | Lab tái hiện đến đâu | Phạm vi diễn giải |
|---|---|---|
| Xác minh danh tính | Enroll Alice và Bob, dùng thông tin xác thực OpenZiti. | Minh họa danh tính kết nối. MFA và posture nằm ngoài thí nghiệm. |
| Quyền tối thiểu và mặc định từ chối | Dial riêng cho Alice. Bind riêng cho router. Bob thiếu quyền Dial dù có identity. | Quyền được giới hạn ở một service. Quyền API hay quyền dữ liệu nằm ngoài thí nghiệm. |
| Giới hạn đường truy cập | Nginx chỉ được cấu hình trong mạng Docker, lưu lượng được phép đi qua overlay. | So sánh với đường trực tiếp tới TCP/80. Phân đoạn mạng nhiều vùng và khả năng chống di chuyển ngang diện rộng chưa được đo. |
| Thu hồi theo thay đổi chính sách | Quản trị viên gỡ và cấp lại portal-dial. | Kiểm tra yêu cầu mới. Không có tự động hóa theo rủi ro hoặc phép đo phiên đang mở. |
| Quan sát | Policy advisor, trạng thái client, log và kết quả kết nối. | Bằng chứng lab. Tương quan SIEM, điều tra tập trung và thời gian phản ứng chưa được đánh giá. |
| Bảo vệ dữ liệu và khả dụng | Backend HTTP trong mạng Docker. Một VM chứa control plane và router. | Chưa đánh giá DLP, mã hóa ở lớp lưu trữ, TLS tới Nginx, dự phòng hoặc phục hồi dịch vụ. |

Tại thời điểm soạn bài, ma trận thử nghiệm của repo ghi tất cả kịch bản ở trạng thái NOT RUN [7]. Phân tích mã cho thấy cách cấu hình danh tính, quyền và đường backend, nhưng chưa xác nhận hành vi khi chạy thật. Vì vậy bài viết không báo cáo số liệu tỷ lệ chặn, độ trễ, thời gian thu hồi hoặc khả năng phục hồi. Các lợi ích nêu ở Mục 2 thuộc về phương án kiến trúc và cần được đánh giá bằng dữ liệu vận hành.

Nghiên cứu có ba giới hạn chính. Một service và hai identity chỉ phản ánh độ phân giải quyền cơ bản. Một VM không đại diện cho thiết kế nhiều vùng, khả dụng cao. Image upstream dùng tag có thể thay đổi, vì vậy phiên bản và digest phải đi kèm kết quả để người khác có thể lặp lại. Bước tiếp theo là chạy theo trình tự ở Mục 4, lưu dữ liệu quan sát, sau đó mở rộng sang thiết bị có posture khác nhau hoặc một service thứ hai để đo phạm vi quyền.

## 6. Kết luận

Zero Trust đặt quyết định truy cập tại ranh giới của từng tài nguyên và dựa trên danh tính, ngữ cảnh cùng chính sách. Với cổng nội bộ, phương án triển khai bắt đầu từ kiểm kê, đặt điểm thực thi và phân quyền, xác nhận luồng thí điểm, rồi gỡ đường trực tiếp và vận hành trên các tín hiệu đo được. Lab OpenZiti chuyển một phần phương án thành phép thử cụ thể về danh tính, quyền kết nối, đường tới backend, thu hồi và khả năng quan sát. Kết quả thực nghiệm sẽ xác định các cơ chế đó hoạt động đến đâu trong môi trường lab.

## Tài liệu tham khảo

[1] S. Rose, O. Borchert, S. Mitchell và S. Connelly, Zero Trust Architecture, NIST SP 800-207, 2020. https://doi.org/10.6028/NIST.SP.800-207

[2] CISA, Zero Trust Maturity Model, phiên bản 2.0, 2023. https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf

[3] NIST NCCoE, Implementing a Zero Trust Architecture, NIST SP 1800-35, 2025. https://doi.org/10.6028/NIST.SP.1800-35

[4] OpenZiti, Enrolling an identity. https://netfoundry.io/docs/openziti/learn/core-concepts/identities/enrolling/

[5] OpenZiti, Creating service policies. https://netfoundry.io/docs/openziti/learn/core-concepts/security/authorization/policies/creating-service-policies/

[6] OpenZiti, Data flow explainer. https://netfoundry.io/docs/openziti/1.x/learn/core-concepts/data-flow-explainer

[7] Nhóm triển khai, ZeroTrust, mã nguồn lab và ma trận thử nghiệm, commit 8923eb2. https://github.com/ThanhThuw5206/ZeroTrust/tree/8923eb2

[8] Microsoft Learn, Learn about Microsoft Entra Private Access. https://learn.microsoft.com/en-us/entra/global-secure-access/concept-private-access

[9] Zscaler, Zscaler Private Access Data Sheet. https://www.zscaler.com/resources/data-sheets/zscaler-private-access.pdf

[10] Cloudflare, Secure private apps. https://developers.cloudflare.com/cloudflare-one/setup/secure-private-apps/

[11] Palo Alto Networks, Onboarding workflow for Prisma Access ZTNA Connector. https://docs.paloaltonetworks.com/prisma-access/activation-and-onboarding/onboard-prisma-access/onboarding-workflow-for-ztna-connector

[12] Cisco, Cisco Secure Access Data Sheet. https://www.cisco.com/c/en/us/products/collateral/security/secure-access/secure-access-ds.html

[13] Fortinet, Secure private access using ZTNA. https://docs.fortinet.com/document/fortisase/latest/architecture-guide/472920

[14] Docker, Port publishing and mapping. https://docs.docker.com/engine/network/port-publishing/
