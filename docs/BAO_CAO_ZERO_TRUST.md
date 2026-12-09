# Kiến trúc Zero Trust cho ứng dụng nội bộ: thiết kế triển khai và nghiên cứu tình huống OpenZiti

## Tóm tắt

Kiến trúc Zero Trust kiểm soát truy cập theo tài nguyên, dựa trên danh tính, chính sách và các tín hiệu rủi ro thay vì suy ra quyền từ vị trí mạng. Bài viết tổng hợp mô hình quyết định của NIST và các nhóm năng lực của CISA, sau đó đề xuất phương án đưa một cổng nội bộ lên mô hình truy cập theo dịch vụ. Phương án bao gồm kiểm kê đường truy cập, thiết kế chính sách, triển khai thí điểm, cắt đường truy cập trực tiếp và vận hành sau chuyển đổi. Nghiên cứu tình huống sử dụng OpenZiti, một máy ảo Linux và máy khách Windows để khảo sát xác thực danh tính, giới hạn quyền kết nối và thu hồi quyền cho yêu cầu mới. Phân tích cấu hình xác định các cơ chế cần quan sát. Kết quả khi chạy hệ thống chưa được thu thập, vì vậy bài viết phân biệt các giả thuyết thực nghiệm với những gì cấu hình thể hiện.

**Từ khóa.** Zero Trust, ZTNA, OpenZiti, kiểm soát truy cập theo dịch vụ, quyền tối thiểu.

## Cấu trúc báo cáo

Chương 1 xác định câu hỏi và phương pháp nghiên cứu. Chương 2–4 trình bày nguyên tắc, kiến trúc và cơ chế thực thi. Chương 5–6 khảo sát giải pháp, lợi ích và đánh đổi. Chương 7 phát triển phương án triển khai cổng nội bộ. Chương 8 trình bày mô hình OpenZiti và phạm vi chức năng tái hiện. Chương 9–11 trình bày phương pháp thực nghiệm, giới hạn và kết luận. Phụ lục cung cấp ma trận bằng chứng và thuật ngữ.

## Mục lục

<!-- chapter-toc -->
- [Chương 1. Tổng quan nghiên cứu](#chương-1-tổng-quan-nghiên-cứu)
- [Chương 2. Cơ sở lý thuyết Zero Trust](#chương-2-cơ-sở-lý-thuyết-zero-trust)
- [Chương 3. Kiến trúc tham chiếu và mô hình đe dọa](#chương-3-kiến-trúc-tham-chiếu-và-mô-hình-đe-dọa)
- [Chương 4. Các công nghệ hỗ trợ Zero Trust](#chương-4-các-công-nghệ-hỗ-trợ-zero-trust)
- [Chương 5. Khảo sát các giải pháp](#chương-5-khảo-sát-các-giải-pháp)
- [Chương 6. Nhu cầu áp dụng và các đánh đổi](#chương-6-nhu-cầu-áp-dụng-và-các-đánh-đổi)
- [Chương 7. Lộ trình áp dụng Zero Trust](#chương-7-lộ-trình-áp-dụng-zero-trust)
- [Chương 8. Minh họa kiểm soát truy cập bằng OpenZiti](#chương-8-minh-họa-kiểm-soát-truy-cập-bằng-openziti)
- [Chương 9. Phương pháp thực nghiệm và diễn giải kết quả](#chương-9-phương-pháp-thực-nghiệm-và-diễn-giải-kết-quả)
- [Chương 10. Thảo luận và giới hạn nghiên cứu](#chương-10-thảo-luận-và-giới-hạn-nghiên-cứu)
- [Chương 11. Kết luận và hướng phát triển](#chương-11-kết-luận-và-hướng-phát-triển)
- [Tài liệu tham khảo](#tài-liệu-tham-khảo)
- [Phụ lục A. Phạm vi kiểm chứng của phần minh họa](#phụ-lục-a-phạm-vi-kiểm-chứng-của-phần-minh-họa)
- [Phụ lục B. Danh mục thuật ngữ](#phụ-lục-b-danh-mục-thuật-ngữ)
<!-- /chapter-toc -->

## Chương 1. Tổng quan nghiên cứu

### 1.1 Bối cảnh và lý do chọn đề tài

Hệ thống thông tin có thể đồng thời bao gồm ứng dụng tại chỗ, dịch vụ cloud, thiết bị người dùng từ xa và tài khoản đối tác. Trong một môi trường như vậy, ranh giới vật lý của mạng không mô tả đầy đủ chủ thể nào nên được phép dùng tài nguyên nào. Một thiết bị nằm trong mạng nội bộ vẫn có thể bị chiếm quyền; một người ngoài văn phòng vẫn có thể có nhu cầu truy cập hợp lệ.

Vấn đề của đề tài là cách tổ chức quyết định bảo mật khi không coi vị trí mạng là điều kiện đủ để cấp quyền. Zero Trust cung cấp cơ sở để nghiên cứu vấn đề đó thông qua danh tính, chính sách, ngữ cảnh và kiểm soát phạm vi truy cập. Nội dung thuộc môn An toàn mạng, tập trung vào bảo vệ tài nguyên và giảm rủi ro sử dụng quyền vượt nhu cầu.

Lý do chọn đề tài là khả năng kết hợp phân tích kiến trúc với một minh họa có thể kiểm chứng. Người học không chỉ mô tả khái niệm mà còn phải giải thích quyết định cho phép hoặc từ chối bằng điều kiện cụ thể. Việc một người dùng có credential hợp lệ nhưng vẫn không có quyền tới ứng dụng là ví dụ rõ để phân biệt xác thực với phân quyền.

### 1.2 Mục tiêu nghiên cứu

Mục tiêu tổng quát là trình bày có hệ thống kiến trúc Zero Trust, phân tích các thành phần và công nghệ hỗ trợ, đánh giá lợi ích cùng hạn chế, sau đó minh họa một phần cơ chế bằng OpenZiti.

- Làm rõ Zero Trust, Zero Trust Architecture và Zero Trust Network Access.
- Phân tích ranh giới tin cậy, quyền tối thiểu và quyết định truy cập theo ngữ cảnh.
- Giải thích kiến trúc tham chiếu và sự phối hợp giữa quyết định, điều phối và thực thi chính sách.
- Khảo sát công nghệ và giải pháp từ các nguồn chính thức.
- Đề xuất lộ trình áp dụng có quản lý rủi ro và tiêu chí đánh giá.
- Xây dựng trường hợp minh họa để phân biệt cơ chế được thiết kế với kết quả quan sát.

### 1.3 Câu hỏi nghiên cứu

Bảng 1. Câu hỏi nghiên cứu và vị trí phân tích.

| Mã | Câu hỏi | Phần trả lời chính |
|---|---|---|
| RQ1 | Vì sao tin cậy chỉ dựa trên vị trí mạng chưa đủ | Chương 2 |
| RQ2 | Các thành phần ZTA phối hợp để quyết định và thực thi quyền như thế nào | Chương 3 |
| RQ3 | Cần phối hợp những nhóm công nghệ nào để triển khai Zero Trust | Chương 4 và 5 |
| RQ4 | Lợi ích, hạn chế và điều kiện áp dụng là gì | Chương 6 và 7 |
| RQ5 | OpenZiti minh họa được phần nào của kiểm soát truy cập theo danh tính | Chương 8 và 9 |

### 1.4 Đối tượng và phạm vi

Đối tượng nghiên cứu là kiến trúc và cơ chế bảo mật Zero Trust trong hệ thống thông tin. Báo cáo tập trung vào chủ thể, tài nguyên, chính sách, tín hiệu ngữ cảnh, đường truy cập và khả năng quan sát. Cấu hình mạng và công cụ triển khai chỉ đóng vai trò hỗ trợ phân tích cơ chế.

Phần khảo sát gồm Microsoft, Zscaler, Cloudflare, Palo Alto Networks, Cisco, Fortinet và OpenZiti. Báo cáo không xếp hạng nhà cung cấp, không thực hiện benchmark thương mại, không đưa ra chứng nhận tuân thủ và không đo hiệu quả bảo mật trên một doanh nghiệp thật.

Phần minh họa chỉ kiểm chứng truy cập một service theo identity và policy. MFA, posture, DLP, SIEM, nhiều router và HA là nội dung được phân tích về vai trò nhưng chưa được triển khai trong lab hiện có. Phân biệt này được duy trì khi đánh giá kết quả.

### 1.5 Phương pháp và đóng góp

Phương pháp gồm nghiên cứu tài liệu NIST và tài liệu chính thức của các giải pháp; tổng hợp khái niệm; so sánh theo tiêu chí thống nhất; phân tích tình huống áp dụng; thiết kế một trường hợp minh họa và các phương pháp kiểm chứng. Mô tả của nhà cung cấp được dùng để xác định cơ chế công bố, không được coi là đánh giá độc lập về hiệu quả.

Đóng góp của nghiên cứu là hệ thống hóa mối quan hệ giữa nguyên tắc, kiến trúc, công nghệ và cách đánh giá. Phần minh họa cung cấp một chuỗi lập luận từ identity đến policy và service. Đây là nghiên cứu tổng hợp kết hợp thực hành; không đề xuất thuật toán mật mã hoặc mô hình Zero Trust mới.

## Chương 2. Cơ sở lý thuyết Zero Trust

### 2.1 Khái niệm và nguyên tắc

Zero Trust loại bỏ tin cậy ngầm dựa riêng vào vị trí mạng hoặc quyền sở hữu thiết bị. ZTA là kiến trúc hiện thực nguyên tắc này; ZTNA tập trung vào truy cập tài nguyên qua mạng. [1]

Trong phân tích của nghiên cứu, nguyên tắc đó trở thành yêu cầu ra quyết định theo tài nguyên: chủ thể cần được xác định và có quyền phù hợp trước khi thực hiện hành động. Quyền phải gắn với nhu cầu cụ thể, có phạm vi và có thể thu hồi khi nhu cầu thay đổi.

### 2.2 Xác thực và phân quyền

Xác thực xác lập chủ thể đang yêu cầu truy cập. Phân quyền quyết định chủ thể đó có được thực hiện hành động với tài nguyên hay không. Trong OpenZiti, API session và service session thuộc các ngữ cảnh bảo mật khác nhau; service policy tham gia quyết định quyền dùng hoặc cung cấp service. [5]

Một nhân viên đăng nhập hợp lệ vào ứng dụng vẫn có thể không được phép dùng chức năng quản trị. Khi đánh giá, cần phân biệt yêu cầu bị từ chối do thiếu quyền với thất bại do dịch vụ không hoạt động. Chỉ quan sát lỗi kết nối chưa đủ để chứng minh cơ chế phân quyền.

### 2.3 So sánh kiểm soát theo mạng và tài nguyên

Bảng 2. So sánh kiểm soát truy cập theo mạng và theo tài nguyên.

| Tiêu chí | Thiết kế chủ yếu theo mạng | Thiết kế theo tài nguyên |
|---|---|---|
| Đơn vị quyền | IP, subnet và luật kết nối | Ứng dụng, service hoặc hành động |
| Điều kiện | Đường mạng và luật truy cập | Chủ thể cùng điều kiện chính sách |
| Phạm vi | Phụ thuộc mức phân đoạn và ACL | Phụ thuộc cách định nghĩa tài nguyên |
| Thay đổi quyền | Sửa luật hoặc quyền kết nối | Sửa quyền liên quan chủ thể và tài nguyên |
| Đánh giá | Kiểm tra đường mạng được phép | Kiểm tra quyền và điều kiện thực thi |

Bảng 2 so sánh hai thiết kế kiểm soát truy cập, không mô tả mọi VPN. VPN vẫn có thể kết hợp ACL, MFA và phân đoạn chặt. Hiệu quả bảo mật phụ thuộc cách cấu hình và vận hành; tên công nghệ không tự bảo đảm quyền tối thiểu.

### 2.4 Bề mặt tấn công và ranh giới bảo vệ

Bề mặt tấn công gồm các đường và thành phần mà chủ thể có thể tiếp cận. Một thiết kế có thể giới hạn đường vào ứng dụng, quyền giữa dịch vụ hoặc chức năng quản trị. Phạm vi giảm được phải được mô tả cụ thể; bảo vệ một đường kết nối không loại bỏ lỗ hổng của ứng dụng và host.

Khi đánh giá một giải pháp, cần xác định chủ thể nào còn tiếp cận được tài nguyên qua đường khác. Người có quyền quản trị hạ tầng hoặc credential đặc quyền có thể nằm ngoài ranh giới bảo vệ đang xét. Không dùng khái niệm giảm bề mặt tấn công để khẳng định hệ thống không thể bị xâm nhập.

### 2.5 Quan hệ với các biện pháp khác

Kiểm soát kết nối tới ứng dụng cần đi cùng bảo vệ endpoint, quản lý bí mật, cập nhật phần mềm và kiểm soát tài khoản quản trị. CISA tổ chức đánh giá trưởng thành Zero Trust theo năm trụ cột: danh tính, thiết bị, mạng, ứng dụng và workload, dữ liệu; cùng các năng lực xuyên suốt về quan sát và phân tích, tự động hóa và điều phối, quản trị. [2, 23]

Các trụ cột giúp phân biệt phạm vi của từng lớp kiểm soát. Chứng minh quyền truy cập ứng dụng không tự chứng minh thiết bị an toàn hoặc dữ liệu được bảo vệ đầy đủ.

### 2.6 Ba nguyên tắc trong thiết kế bảo mật

Hướng dẫn của Microsoft diễn giải Zero Trust qua xác minh rõ ràng, quyền tối thiểu và thiết kế với khả năng hệ thống đã bị xâm nhập. Các quyết định sử dụng tín hiệu liên quan chủ thể, thiết bị, tài nguyên và rủi ro; quyền cần giới hạn theo nhu cầu và thời gian. [15]

Từ góc nhìn phân tích của nghiên cứu, xác minh rõ ràng đòi hỏi một quyết định có thể giải thích: hệ thống đã dùng thông tin gì để cấp quyền và thông tin đó còn đáng tin đến mức nào. Một nhãn “thiết bị nội bộ” không trả lời được ai đang thao tác hoặc thiết bị có bị mất kiểm soát hay không.

Quyền tối thiểu cần mô tả cả hành động lẫn tài nguyên. Ví dụ, quyền đọc một báo cáo không tự bao gồm quyền sửa dữ liệu hoặc quản trị ứng dụng. Quyền đến cổng ứng dụng cũng không thay thế phân quyền nghiệp vụ bên trong ứng dụng. Hai lớp này phải nhất quán để tránh cho phép kết nối hợp lệ rồi bỏ ngỏ mọi chức năng.

Giả định khả năng bị xâm nhập giúp kiểm tra hậu quả khi một lớp thất bại. Nếu tài khoản nhân viên bị đánh cắp, phạm vi tài nguyên có thể bị ảnh hưởng là gì, tín hiệu nào phát hiện được và thao tác nào thu hồi được quyền? Đặt các câu hỏi này trước triển khai giúp tránh phụ thuộc vào một điểm kiểm soát duy nhất.

### 2.7 Trust và vòng đời quyết định truy cập

Trong phân tích của báo cáo, trust là mức chấp nhận cho một hành động cụ thể trong điều kiện cụ thể. Nó không phải thuộc tính vĩnh viễn gắn vào một người dùng. Một tài khoản hợp lệ có thể được phép đọc tài liệu thường nhưng phải qua kiểm soát bổ sung khi xuất dữ liệu nhạy cảm.

Vòng đời truy cập cần xét trước, trong và sau phiên. Trước phiên là xác định chủ thể và điều kiện. Trong phiên là quan sát trạng thái và phản ứng với thay đổi có liên quan. Sau phiên là hết hạn quyền, lưu dấu vết và hỗ trợ điều tra. Mức tái đánh giá thực tế tùy cơ chế và cấu hình; không phải mọi sản phẩm đều kiểm tra mọi tín hiệu trên từng gói tin.

### 2.8 Những cách hiểu cần tránh

Zero Trust không đồng nghĩa loại bỏ mọi sự tin cậy kỹ thuật. Hệ thống vẫn phụ thuộc vào nguồn danh tính, khóa, chính sách và thành phần thực thi. Điều cần quản lý là cơ sở, phạm vi, thời hạn và khả năng kiểm chứng của quyết định tin cậy.

Một tổ chức cũng không hoàn tất Zero Trust chỉ bằng mua thêm một công cụ hoặc buộc người dùng đăng nhập nhiều lần. Nếu danh mục tài nguyên sai, quyền quản trị quá rộng hoặc dữ liệu không được phân loại, việc tăng số lần xác thực chưa xử lý đúng vấn đề. Đánh giá cần bắt đầu từ tài nguyên cần bảo vệ và các hành động có rủi ro.

## Chương 3. Kiến trúc tham chiếu và mô hình đe dọa

### 3.1 Các thành phần quyết định và thực thi

Trong mô hình NIST, Policy Engine quyết định cấp quyền; Policy Administrator điều phối thiết lập hoặc kết thúc đường truy cập; Policy Enforcement Point thực thi. Control plane điều khiển quyết định và kết nối, còn data plane mang dữ liệu ứng dụng. [1]

Sơ đồ dưới đây là diễn giải chức năng của nghiên cứu. Nó tách đường ra quyết định khỏi đường dữ liệu để làm rõ một kết nối được phép đi qua điểm thực thi như thế nào. Việc triển khai cụ thể có thể phân bố các chức năng trên nhiều thành phần khác nhau.

![Sơ đồ chức năng của kiến trúc Zero Trust](assets/zero_trust_architecture.png)

Hình 1. Mô hình chức năng quyết định và thực thi truy cập, diễn giải từ NIST SP 800-207 [1].

Bảng 3. Thành phần và trách nhiệm trong kiến trúc Zero Trust.

| Thành phần | Chức năng cần làm rõ | Câu hỏi đánh giá |
|---|---|---|
| Policy Engine | Đánh giá yêu cầu theo chính sách và tín hiệu | Vì sao quyền được cho phép hoặc từ chối |
| Policy Administrator | Điều phối thực hiện quyết định | Quyền được thiết lập và thu hồi ra sao |
| Policy Enforcement Point | Kiểm soát đường truy cập tài nguyên | Có đường nào đi vòng điểm thực thi không |
| Nguồn thông tin | Cung cấp dữ liệu hỗ trợ quyết định | Dữ liệu có đúng và đủ mới không |
| Tài nguyên | Đối tượng được bảo vệ | Ai sở hữu và thao tác nào nhạy cảm |

### 3.2 Từ nguyên tắc tới thiết kế

Các điểm cốt lõi của NIST gồm bảo vệ tài nguyên, bảo vệ truyền thông, cấp quyền theo phiên và chính sách động, đánh giá chủ thể và tài sản, xác thực và phân quyền trước truy cập, thu thập thông tin để cải thiện kiểm soát. [1]

Với một ứng dụng nhân sự giả định, chủ thể phải được xác định trước khi yêu cầu đọc hồ sơ được xét. Thiết bị có thể phải thỏa điều kiện quản lý; quyền ứng dụng phải giới hạn đúng người và dữ liệu. Nếu các tín hiệu thay đổi theo cách ảnh hưởng rủi ro, thiết kế cần có cách đánh giá lại và ghi nhận quyết định.

Chính sách cần thể hiện điều kiện vận hành thực tế. Một yêu cầu đúng quyền vẫn có thể thất bại do backend không sẵn sàng. Ngược lại, hạ tầng hoạt động không có nghĩa chủ thể được phép sử dụng. Tách hai vấn đề giúp tránh nhầm lỗi kỹ thuật với kết quả kiểm soát bảo mật.

### 3.3 Tài sản và mô hình đe dọa

Các tài sản cần xem xét gồm dữ liệu ứng dụng, credential chủ thể, khóa và chứng thư, cấu hình chính sách, log cùng quyền quản trị hạ tầng. Đe dọa có thể xuất phát từ tài khoản bị chiếm quyền, thiết bị không an toàn, người dùng nội bộ lạm dụng quyền hoặc kết nối dịch vụ ngoài thiết kế.

Bảng 4. Mô hình đe dọa và nội dung kiểm chứng.

| Đe dọa giả định | Mục tiêu thiết kế | Nội dung cần kiểm chứng |
|---|---|---|
| Tài khoản bị đánh cắp | Hạn chế phụ thuộc một credential | Cơ chế xác thực và phản ứng rủi ro |
| Thiết bị bị xâm nhập | Giới hạn truy cập theo điều kiện endpoint | Độ tin cậy và thời hạn tín hiệu |
| Quyền quá rộng | Cấp quyền đúng tài nguyên và hành động | Review quyền và đường truy cập |
| Lạm dụng quyền quản trị | Tách trách nhiệm và ghi dấu vết | Khả năng truy nguyên thay đổi |
| Truy cập đi vòng | Bảo vệ mọi đường vào tài nguyên | Kiểm thử trực tiếp và kiểm kê kết nối |
| Thành phần kiểm soát bị lỗi | Duy trì khả dụng có kiểm soát | Phiên mới, phiên cũ và khôi phục |

Mô hình đe dọa phải nêu giả định. Nếu máy chủ thực thi hoặc hệ thống danh tính bị chiếm quyền, kết quả có thể khác với tình huống chỉ một client bị kiểm soát. Vì vậy không thể dùng kiểm thử một đường truy cập để khẳng định chống mọi tấn công.

### 3.4 Luồng xử lý yêu cầu

Một luồng phân tích gồm nhận yêu cầu, xác định chủ thể và tài nguyên, thu thập điều kiện liên quan, đánh giá chính sách, thực thi quyết định và ghi nhận sự kiện. Nếu cần bổ sung điều kiện, hệ thống có thể yêu cầu bước xác minh hoặc trạng thái khác tùy thiết kế.

Sau khi quyền được cấp, cần xác định sự kiện nào dẫn tới xem xét lại: hết hạn, thay đổi nhóm, thu hồi credential hoặc rủi ro mới. Mỗi cơ chế có độ trễ và khả năng phản ứng riêng. Báo cáo đề xuất đo hành vi của cả yêu cầu mới lẫn phiên cũ, không mặc định hiệu lực thay đổi là tức thời.

### 3.5 Chính sách và ngữ cảnh của yêu cầu

Một mô hình phân tích dùng trong nghiên cứu là xem yêu cầu truy cập như bộ thông tin gồm chủ thể, tài nguyên, hành động và ngữ cảnh. Chính sách so khớp bộ thông tin đó để đưa ra cho phép, từ chối hoặc yêu cầu điều kiện bổ sung. Đây là mô hình giải thích của báo cáo, không phải một công thức chuẩn hóa để mọi sản phẩm phải sử dụng.

Ví dụ, một policy có thể chỉ cho nhà thầu đọc kho tài liệu dự án khi hợp đồng còn hạn và thiết bị đáp ứng điều kiện. Phạm vi này phải được thể hiện trong quyết định, thay vì mặc định mọi tài nguyên đều dùng được sau khi vào mạng.

### 3.6 Nguồn tín hiệu và chất lượng thông tin

Các tín hiệu có thể xuất phát từ hệ thống danh tính, công cụ quản lý thiết bị, ứng dụng, log truy cập hoặc nguồn phát hiện rủi ro. Đối với thiết kế, cần làm rõ chủ sở hữu dữ liệu, thời gian cập nhật và trường hợp nguồn không sẵn sàng. Một tín hiệu cũ có thể khiến policy ra quyết định dựa trên trạng thái không còn đúng.

Bảng 5. Nguồn tín hiệu cho quyết định truy cập.

| Nhóm thông tin | Câu hỏi phục vụ quyết định | Rủi ro cần kiểm soát |
|---|---|---|
| Danh tính | Chủ thể là ai và còn quyền không | Tài khoản cũ hoặc bị chiếm quyền |
| Thiết bị | Thiết bị có thuộc phạm vi quản lý không | Trạng thái lỗi thời hoặc giả mạo |
| Tài nguyên | Dữ liệu và hành động nhạy cảm đến đâu | Phân loại thiếu hoặc sai |
| Ngữ cảnh | Thời điểm và điều kiện có phù hợp không | Dùng chỉ báo đơn lẻ để kết luận |
| Hành vi | Hoạt động có lệch nhu cầu bình thường không | Cảnh báo sai hoặc thiếu dữ liệu |

Không phải càng thu nhiều dữ liệu thì quyết định càng tốt. Mỗi trường thông tin cần có mục đích bảo vệ và cách xử lý khi thiếu. Nếu một tích hợp quan trọng bị lỗi, tổ chức phải biết quyền nào bị chặn, quyền nào được giữ tạm và ai chịu trách nhiệm cho ngoại lệ.

### 3.7 Lựa chọn điểm thực thi

Điểm thực thi có thể đặt gần người dùng, trước ứng dụng hoặc trong hạ tầng workload tùy bài toán. Vị trí này quyết định đoạn lưu lượng nào được bảo vệ, loại giao thức quan sát được và khả năng ngăn một đường đi khác. Nghiên cứu đề xuất luôn vẽ đường dữ liệu cùng ranh giới kết thúc bảo vệ trước khi kết luận về mã hóa hoặc cô lập.

Trong môi trường cloud native, NIST SP 800-207A mở rộng thảo luận về danh tính ứng dụng và dịch vụ cùng API gateway, sidecar proxy và hạ tầng danh tính workload. [16] Từ đó có thể thấy tài khoản người dùng chỉ là một loại chủ thể; dịch vụ gọi dịch vụ cũng cần được xác thực và cấp quyền phù hợp.

### 3.8 Khả dụng của kiến trúc bảo mật

Tập trung quản lý chính sách giúp nhất quán nhưng làm nổi bật yêu cầu bảo vệ control plane. Nếu hệ thống quyết định truy cập không sẵn sàng, tổ chức phải xác định ảnh hưởng lên phiên mới và phiên hiện hữu. Hai trường hợp này có thể khác nhau nên phải kiểm thử riêng.

Thiết kế production cần xem xét sao lưu cấu hình, tính sẵn sàng của thành phần quyết định, phân tán điểm thực thi và quản lý thay đổi. Những biện pháp đó là yêu cầu thiết kế cần đánh giá, không được suy ra là đã có chỉ vì sơ đồ ghi nhiều máy chủ.

## Chương 4. Các công nghệ hỗ trợ Zero Trust

### 4.1 Quản lý danh tính và vòng đời tài khoản

Danh tính là điểm nối giữa chủ thể và chính sách. Trong đề xuất của nghiên cứu, quản lý danh tính bao gồm tạo tài khoản, gắn quyền, thay đổi theo vai trò, hết hạn và thu hồi khi không còn nhu cầu. Chỉ xác thực đúng tài khoản mà không quản lý vòng đời có thể giữ lại quyền của người đã chuyển công việc hoặc hết hợp đồng.

Danh tính con người và danh tính máy có nhu cầu khác nhau. Người dùng có thể thực hiện bước xác thực tương tác; workload thường cần cơ chế tự động và credential có thời hạn. Khi khảo sát giải pháp, cần phân biệt hai trường hợp và cách lưu, cấp đổi, thu hồi khóa của từng loại.

### 4.2 Xác thực nhiều yếu tố và truy cập có điều kiện

Xác thực nhiều yếu tố (MFA) kết hợp ít nhất hai loại yếu tố khác nhau, như điều người dùng biết và phương tiện người dùng sở hữu. Hai mật khẩu không tạo thành hai loại yếu tố. [18] Trong thiết kế giả định, MFA tăng mức bảo đảm xác thực cho tài nguyên nhạy cảm nhưng không thay thế phân quyền.

Truy cập có điều kiện là cách biểu diễn yêu cầu bổ sung dựa trên ngữ cảnh. Ví dụ, cùng một tài khoản có thể đọc tài liệu thông thường từ thiết bị đã quản lý nhưng phải qua bước xác minh bổ sung khi truy cập chức năng quản trị. Đây là ví dụ chính sách đề xuất, không phải tính năng đã bật trong OpenZiti lab.

### 4.3 Quản lý quyền theo vai trò và thuộc tính

Trong kiểm soát theo vai trò (RBAC), quyền được gắn với vai trò và người dùng được gán vai trò phù hợp. Trong kiểm soát theo thuộc tính (ABAC), chính sách xét thuộc tính chủ thể, tài nguyên, hành động và môi trường liên quan tới yêu cầu. [19] Mỗi cách đều cần quản lý nguồn thông tin và tránh tích lũy quyền qua nhiều lần thay đổi.

Bảng 6. Các cách tổ chức quyền truy cập.

| Cách tổ chức | Ví dụ trong tình huống đề xuất | Vấn đề cần review |
|---|---|---|
| Theo vai trò | Nhân viên dự án đọc kho tài liệu dự án | Vai trò quá rộng hoặc chồng lấn |
| Theo thuộc tính | Hợp đồng còn hạn và thiết bị đã quản lý | Chất lượng và độ mới của thuộc tính |
| Theo quyền tạm thời | Quản trị bảo trì trong cửa sổ được duyệt | Hết hạn và thu hồi sau thao tác |
| Theo service | Identity chỉ được kết nối một ứng dụng | Đường đi khác và quyền nghiệp vụ bên trong |

Một nguyên tắc review của báo cáo là mỗi quyền phải trả lời được ai cần nó, dùng tài nguyên nào, làm gì và trong bao lâu. Nếu không trả lời được, quyền đó cần được làm rõ trước khi đưa vào policy tự động.

### 4.4 Trạng thái thiết bị và kiểm soát endpoint

Danh tính hợp lệ chưa phản ánh trạng thái thiết bị đang giữ credential. Trong tình huống áp dụng, tổ chức có thể cần điều kiện về đăng ký quản lý, phiên bản hệ điều hành, mã hóa ổ đĩa hoặc trạng thái công cụ bảo vệ. Các điều kiện cụ thể phải được lựa chọn theo rủi ro và khả năng thu thập đáng tin.

Khi posture không đạt, phản ứng không nhất thiết chỉ có hai mức cho phép hoặc chặn toàn bộ. Có thể thiết kế quyền hạn chế tới trang khắc phục hoặc yêu cầu bước xử lý trước khi truy cập dữ liệu nhạy cảm. Cơ chế này cần được thử với người dùng thật để tránh tạo vòng lặp khiến thiết bị không thể tự khôi phục.

### 4.5 Phân đoạn và truy cập ứng dụng

Phân đoạn giúp thu hẹp phạm vi tiếp cận giữa các vùng hoặc nhóm tài nguyên. Trong phân tích Zero Trust, một ranh giới mạng hữu ích khi nó phản ánh nhu cầu và không trở thành lý do cấp quyền ngầm cho mọi chủ thể ở bên trong. Phân đoạn và chính sách theo ứng dụng có thể bổ sung cho nhau.

Khi lựa chọn ZTNA, cần xác định giao thức, khả năng dùng client, loại ứng dụng và vị trí connector hoặc proxy. Một ứng dụng web, một dịch vụ SSH và một giao tiếp máy với máy có thể cần cách thực thi khác nhau. Mục tiêu không phải ép mọi kết nối qua một cơ chế mà bảo đảm mỗi đường có chủ thể, chính sách và điểm thực thi rõ ràng.

### 4.6 PKI và bảo vệ đường truyền

Trong thiết kế dùng chứng thư, PKI giúp liên kết danh tính với khóa công khai và hỗ trợ xác minh thành phần tham gia. [20] Nhưng hệ thống vẫn cần bảo vệ khóa riêng, thời hạn chứng thư, cơ chế cấp đổi và kiểm soát CA. Nếu CA hoặc khóa quản trị bị chiếm quyền, lớp kết nối dùng chứng thư cũng có thể bị ảnh hưởng.

Phân tích mã hóa phải nêu điểm bắt đầu và kết thúc. TLS tới proxy không tự bảo vệ đoạn proxy tới backend; mã hóa đường truyền không thay thế mã hóa dữ liệu lưu trữ. Đối với mỗi đoạn, báo cáo đề xuất ghi giao thức, bên giữ khóa và chủ thể có thể nhìn thấy nội dung sau giải mã.

### 4.7 Quan sát và phản ứng với sự cố

Log có giá trị khi liên kết được chủ thể, tài nguyên, hành động, thời gian và quyết định. [21] Chỉ lưu trạng thái “kết nối thất bại” thường không đủ phân biệt lỗi mạng với từ chối theo policy. Đồng bộ thời gian và định danh sự kiện giúp nối dữ liệu từ nhiều thành phần.

Trong phương án áp dụng, phản ứng có thể bao gồm thu hồi quyền, vô hiệu hóa credential, cô lập thiết bị hoặc yêu cầu xác minh bổ sung. Mỗi phản ứng cần xác định phạm vi ảnh hưởng và cách phục hồi khi cảnh báo sai. Tự động hóa một policy thiếu chính xác có thể khuếch đại gián đoạn thay vì giảm rủi ro.

### 4.8 Bảo vệ dữ liệu và phân quyền nghiệp vụ

Quyền kết nối tới ứng dụng là điều kiện đầu vào. Bên trong ứng dụng vẫn cần phân quyền đối tượng dữ liệu, kiểm soát xuất tải và ghi nhận thao tác quan trọng. Một nhân viên được phép mở cổng nhân sự không tự có quyền xem hồ sơ của mọi nhân viên khác.

Vì vậy báo cáo phân biệt ba lớp đánh giá: ai tới được ứng dụng, ai thực hiện được hành động và dữ liệu được bảo vệ ra sao sau hành động đó. Lab OpenZiti minh họa chủ yếu lớp thứ nhất. Hai lớp còn lại cần ứng dụng và phương pháp kiểm thử riêng.

### 4.9 Ánh xạ chức năng với cơ chế và lợi ích

CISA mô tả năm trụ cột gồm danh tính, thiết bị, mạng, ứng dụng và workload, dữ liệu, cùng các năng lực xuyên suốt về quan sát, tự động hóa và quản trị [2]. Bảng 7 diễn giải các chức năng theo cách vận hành một ứng dụng nội bộ. Lợi ích là hệ quả dự kiến của từng cơ chế và cần được đo trong môi trường sử dụng.

Bảng 7. Chức năng, cơ chế và lợi ích của Zero Trust.

| Chức năng | Cơ chế trong hệ thống | Lợi ích và cách quan sát |
|---|---|---|
| Xác minh chủ thể và thiết bị | IdP xác thực người dùng, MFA tăng độ tin cậy, MDM/EDR cung cấp trạng thái thiết bị. Workload có danh tính riêng. | Giảm phụ thuộc vào mật khẩu và vị trí mạng. Theo dõi tỷ lệ yêu cầu từ thiết bị không đạt chuẩn bị chặn. |
| Phân quyền theo tài nguyên | Chính sách xét vai trò, tài nguyên, hành động và ngữ cảnh. Quyền đặc biệt có thời hạn. | Thu hẹp số tài nguyên một danh tính có thể dùng. Kiểm tra số dịch vụ có thể tiếp cận bằng tài khoản thí điểm. |
| Giới hạn đường kết nối | Gateway hoặc connector đưa luồng đến đúng dịch vụ. Firewall và phân đoạn giới hạn đường trực tiếp. | Giảm bề mặt lộ của backend, hạn chế phạm vi di chuyển ngang. Đo số đường ingress truy cập trực tiếp giảm sau chuyển đổi. |
| Đánh giá lại và thu hồi | Nhận thay đổi nhóm, thiết bị hoặc rủi ro, sau đó cập nhật quyết định cho phiên mới và xử lý phiên đang mở theo chính sách. | Rút ngắn cửa sổ tiếp tục truy cập. Đo thời gian từ khi tín hiệu đến khi yêu cầu mới bị chặn và đo phiên cũ riêng. |
| Bảo vệ ứng dụng và dữ liệu | Ứng dụng kiểm quyền API và bản ghi. TLS, phân loại dữ liệu, mã hóa lưu trữ và DLP được áp dụng theo rủi ro. | Hạn chế đọc, sửa hoặc xuất dữ liệu ngoài nhiệm vụ. Kiểm thử theo vai trò và loại thao tác dữ liệu. |
| Quan sát và quản trị | Ghi sự kiện quyết định, thay đổi policy và lỗi. Tập trung log, gắn chủ sở hữu và rà soát quyền. | Truy vết được ai truy cập tài nguyên nào và theo phiên bản chính sách nào. Đo độ đầy đủ của sự kiện và thời gian điều tra. |

Giá trị thực tế phụ thuộc vào mức bao phủ điểm thực thi. Nếu backend còn một đường trực tiếp, chính sách gateway chỉ áp dụng cho luồng đi qua gateway. Nếu tài khoản hợp lệ bị chiếm, quyền tối thiểu giúp giới hạn phạm vi nhưng vẫn cần tín hiệu rủi ro, kiểm soát ứng dụng và quy trình thu hồi. Thiết kế cũng phát sinh chi phí tích hợp, nguy cơ chặn nhầm và phụ thuộc khả dụng vào IdP, PEP và đường truyền [1], [17].

## Chương 5. Khảo sát các giải pháp

### 5.1 Tiêu chí khảo sát

Khảo sát tập trung vào mô hình truy cập ứng dụng riêng, quan hệ với hệ thống danh tính và thành phần kết nối ứng dụng. Thông tin sản phẩm được đối chiếu với nguồn chính thức ngày 28/11/2026. Khả năng dùng thực tế còn phụ thuộc phiên bản, license, hệ điều hành và mô hình triển khai; báo cáo không xác nhận bằng thử nghiệm sản phẩm thương mại.

### 5.2 Microsoft

Microsoft Entra Private Access nằm trong Global Secure Access và hỗ trợ truy cập tài nguyên riêng theo ứng dụng. Hệ sinh thái này liên hệ chặt với danh tính Entra và các kiểm soát truy cập tương ứng. [7] Với một tổ chức đã dùng Entra, điểm cần đánh giá là khả năng dùng lại danh tính và vận hành policy. Đây là nhận định lựa chọn của nhóm; không phải kết quả so sánh hiệu năng.

### 5.3 Zscaler

Zscaler Private Access cung cấp kết nối người dùng tới ứng dụng riêng thông qua kiến trúc có các thành phần service edge và app connector. [8] Khi khảo sát, cần phân biệt quyền đến ứng dụng với việc mở một dải mạng cho người dùng; đồng thời đánh giá vị trí connector, phụ thuộc dịch vụ và khả năng quan sát luồng truy cập.

### 5.4 Cloudflare

Cloudflare Access hỗ trợ bảo vệ ứng dụng nội bộ bằng policy; ứng dụng có thể được kết nối qua tunnel. Tài liệu hướng dẫn truy cập qua trình duyệt cho các trường hợp web phù hợp. [9] Khi so sánh với lab OpenZiti, cần ghi rõ loại ứng dụng và kiểu client; không suy rộng đặc tính truy cập web qua trình duyệt cho mọi giao thức.

### 5.5 Palo Alto Networks

Prisma Access có ZTNA Connector để kết nối tới ứng dụng riêng. [10] Việc đánh giá cần xét bố trí connector gần ứng dụng, đường mạng tới backend và cơ chế quản trị policy. Báo cáo chỉ sử dụng mô tả kiến trúc chính thức, không coi tên gọi thương mại là bằng chứng mức bảo vệ cao hơn các giải pháp khác.

### 5.6 Cisco

Cisco Secure Access mô tả truy cập tới ứng dụng riêng theo ứng dụng và có lựa chọn thực thi cloud hoặc local trong danh mục được công bố. [11] Đối với bài toán triển khai, nhóm cần đánh giá sự tương thích client, nguồn danh tính và yêu cầu tích hợp với hệ thống sẵn có trước khi lựa chọn.

### 5.7 Fortinet

FortiSASE Architecture Guide phiên bản 23.3.16 mô tả truy cập ứng dụng TCP riêng qua FortiGate ZTNA access proxy, FortiClient và các điều kiện liên quan endpoint. [12] Đây là ví dụ kiến trúc theo phiên bản tài liệu, không phải danh mục tính năng hiện hành năm 2026. Đường dữ liệu phụ thuộc chế độ triển khai; không mặc định mọi lưu lượng đều đi qua cloud.

### 5.8 Tổng hợp theo nhu cầu triển khai

Bảng 8. Đối chiếu các giải pháp hỗ trợ Zero Trust.

| Giải pháp | Hướng tiếp cận được khảo sát | Điểm cần đánh giá |
|---|---|---|
| Microsoft | Danh tính và truy cập ứng dụng riêng | Tích hợp Entra và phạm vi license |
| Zscaler | Service edge và app connector | Vị trí connector và đường truy cập |
| Cloudflare | Access policy và tunnel | Loại ứng dụng và kiểu client |
| Palo Alto Networks | Prisma Access và ZTNA Connector | Kết nối backend và quản trị policy |
| Cisco | Secure Access cho ứng dụng riêng | Client và vị trí thực thi |
| Fortinet | ZTNA gắn access proxy và endpoint | Mô hình FortiGate và chế độ truy cập |
| OpenZiti | Identity và service qua overlay | Tự vận hành controller, router và PKI |

Nhóm chọn OpenZiti để quan sát rõ các đối tượng identity, service và policy trong một lab có mã triển khai. Lựa chọn này phù hợp mục tiêu học thuật về cơ chế truy cập; không hàm ý OpenZiti thay thế mọi năng lực của các nền tảng thương mại.

## Chương 6. Nhu cầu áp dụng và các đánh đổi

### 6.1 Các tình huống áp dụng

Các tình huống được phân tích gồm nhân viên truy cập ứng dụng nội bộ từ xa, nhà thầu chỉ cần một tài nguyên, nhóm phát triển dùng công cụ riêng và dịch vụ gọi dịch vụ. Điểm chung là nhu cầu xác định chủ thể và giới hạn đúng tài nguyên. Đây là phân tích tình huống của nghiên cứu, không phải thống kê thị phần.

Trong tình huống nhân viên từ xa, câu hỏi là thiết bị và tài khoản nào được dùng ứng dụng nào. Với nhà thầu, cần chú ý giới hạn dự án và thời hạn. Với workload, cần quản lý credential tự động và quyền giữa dịch vụ. Cùng một nguyên tắc quyền tối thiểu có thể dẫn tới các lựa chọn công nghệ khác nhau.

### 6.2 Khảo sát thị trường theo nhóm giải pháp

Qua nguồn chính thức ở chương 5, có thể tổ chức khảo sát thành các hướng: truy cập gắn hệ sinh thái danh tính, nền tảng bảo mật cloud, tích hợp mạng và endpoint, hoặc overlay có thể tự vận hành. Đây là cách phân loại để so sánh của nhóm, không phải ranh giới sản phẩm tuyệt đối; một nền tảng có thể thuộc nhiều hướng.

Bảng 9. Nhóm giải pháp và nhu cầu triển khai.

| Hướng tiếp cận | Nhu cầu thường được đặt ra | Vấn đề cần khảo sát |
|---|---|---|
| Gắn hệ thống danh tính | Dùng lại tài khoản và policy tổ chức | Tích hợp và nguồn thuộc tính |
| Nền tảng cloud | Kiểm soát truy cập từ nhiều vị trí | Phụ thuộc dịch vụ và vị trí thực thi |
| Gắn mạng và endpoint | Phối hợp điều kiện thiết bị với kết nối | Tương thích và độ mới tín hiệu |
| Tự vận hành overlay | Quan sát rõ identity và service | Năng lực vận hành và quản lý khóa |

Báo cáo chưa có bộ dữ liệu thị trường định lượng với phương pháp kiểm chứng, nên không công bố doanh thu, CAGR hoặc thứ hạng nhà cung cấp. Nếu bổ sung số liệu, phải ghi năm gốc, phạm vi địa lý, định nghĩa thị trường và phương pháp ước tính. Không so trực tiếp quy mô ZTNA với SSE, SASE hay toàn bộ Zero Trust khi phạm vi khác nhau.

### 6.3 Lợi ích về kiểm soát quyền

Một lợi ích của thiết kế theo tài nguyên là quyền được diễn đạt gần nhu cầu nghiệp vụ hơn. Thay vì chỉ mô tả nơi người dùng kết nối tới mạng, policy có thể thể hiện ứng dụng hoặc hành động được phép. Khi việc cấp quyền có người sở hữu và thời hạn, tổ chức cũng có cơ sở review quyền không còn cần thiết.

Đây là lợi ích phân tích từ mô hình, không phải số đo giảm sự cố. Muốn đánh giá hiệu quả thực tế phải kiểm tra việc thực thi, các đường truy cập ngoài thiết kế và trạng thái quyền sau thay đổi nhân sự. Tên gọi Zero Trust không bảo đảm những điều kiện đó tự đạt được.

### 6.4 Lợi ích về giới hạn ảnh hưởng

Thiết kế chỉ cho phép các đường truy cập cần thiết có thể giảm phạm vi tài nguyên tiếp cận khi một chủ thể bị chiếm quyền. Tuy nhiên, ảnh hưởng còn tùy quyền nghiệp vụ bên trong ứng dụng và dữ liệu có thể lấy được. Hạn chế kết nối không thay thế kiểm soát xuất dữ liệu hoặc bảo vệ chức năng quản trị.

Khả năng ghi nhận ai dùng quyền nào cũng hỗ trợ review và điều tra. Để lợi ích này tồn tại, log phải đầy đủ, thời gian thống nhất và được bảo vệ khỏi sửa xóa trái phép. Dữ liệu quan sát quá nhiều nhưng thiếu liên kết vẫn có thể khó sử dụng.

### 6.5 Chi phí và rào cản

Các chi phí gồm lập danh mục tài nguyên, làm sạch quyền, tích hợp nguồn danh tính và thiết bị, vận hành điểm thực thi, hỗ trợ người dùng và quản lý thay đổi. Giải pháp thương mại có thêm điều kiện license; giải pháp tự vận hành chuyển nhiều trách nhiệm kỹ thuật về tổ chức.

Rào cản có thể đến từ ứng dụng cũ, giao thức không tương thích, tài khoản dùng chung và thiếu chủ sở hữu dữ liệu. Nếu không xử lý những yếu tố này, triển khai có thể tạo nhiều ngoại lệ kéo dài. Ngoại lệ cần có phạm vi và thời hạn; nếu trở thành đường mặc định thì chính sách đề xuất không còn phản ánh trạng thái thật.

### 6.6 Đánh đổi bảo mật và khả dụng

Bảng 10. Đánh đổi giữa bảo mật và khả dụng.

| Đánh đổi | Rủi ro | Biện pháp thiết kế cần xem xét |
|---|---|---|
| Tập trung quyết định | Phụ thuộc control plane | Tính sẵn sàng và kiểm thử khôi phục |
| Điều kiện chặt hơn | Chặn nhầm người dùng hợp lệ | Thí điểm, log và xử lý ngoại lệ |
| Tích hợp nhiều tín hiệu | Dữ liệu thiếu hoặc lỗi thời | Trách nhiệm nguồn và thời hạn thông tin |
| Giới hạn đường kết nối | Gián đoạn ứng dụng cũ | Kiểm kê giao thức và kế hoạch chuyển đổi |
| Tự động phản ứng | Khuếch đại cảnh báo sai | Giới hạn phạm vi và khả năng hoàn tác |

Tiêu chí lựa chọn nên bắt đầu từ rủi ro và nhu cầu thay vì số lượng tính năng. Một tổ chức cần đánh giá được cơ chế nào giải quyết đúng vấn đề, ai vận hành và dữ liệu nào chứng minh hệ thống làm việc như thiết kế.

### 6.7 Định lượng lợi ích bằng phạm vi quyền và thời gian thu hồi

Lợi ích về quyền tối thiểu có thể đánh giá bằng số tài nguyên thực sự tiếp cận được từ một danh tính thí điểm. Trước chuyển đổi, nhóm lập danh sách các dịch vụ mà danh tính đó kết nối được qua đường truy cập hiện có và đánh dấu dịch vụ cần cho nhiệm vụ. Sau chuyển đổi, nhóm lặp lại cùng các kiểm tra với danh tính tương đương. Kết quả cần tách ba trường hợp gồm quyền đúng nhu cầu, quyền thừa còn tồn tại và quyền hợp lệ bị chặn. Cách đọc này giúp nhận ra việc giảm số kết nối có đi kèm mất khả năng làm việc hay không. Khi chỉ kiểm tra đường mạng, kết luận giới hạn ở khả năng tạo kết nối. Quyền thao tác trên một bản ghi cần phép thử ở lớp ứng dụng.

Bề mặt tiếp cận có thể theo dõi bằng số điểm vào trực tiếp còn tồn tại cho từng nguồn đã thỏa thuận. Ví dụ, nhóm kiểm kê một đường HTTPS qua gateway, một đường HTTP cũ tới host và một đường quản trị trong mạng riêng. Sau chuyển đổi, hai luồng hợp lệ cần được xác nhận từ đúng nguồn, còn đường HTTP cũ cần đối chiếu bằng cấu hình và kết quả kết nối. Giảm được một điểm vào trực tiếp là bằng chứng về thay đổi kiến trúc. Để đánh giá khả năng giới hạn lây lan trong một hệ thống lớn hơn, còn cần thử các đường giữa workload và các tài nguyên ngoài phạm vi quyền của danh tính [1, 17].

Lợi ích khi thu hồi quyền xuất hiện khi thời gian từ lúc sự kiện phát sinh đến khi điểm thực thi chặn yêu cầu giảm. Có thể tách ba mốc gồm lúc hệ thống nguồn phát hiện thay đổi, lúc chính sách có hiệu lực và lúc client quan sát được kết quả. Chênh lệch lớn ở đoạn đầu dẫn đến việc xem lại quy trình cập nhật nhóm hoặc dữ liệu thiết bị. Chênh lệch ở đoạn sau dẫn đến việc xem tần suất làm mới policy, vòng đời session và độ trễ đường điều khiển. Với các mốc này, đội vận hành có thể xác định nơi cần cải thiện dựa trên dữ liệu quan sát.

## Chương 7. Lộ trình áp dụng Zero Trust

### 7.1 Tiếp cận theo tài nguyên và rủi ro

Nhóm đề xuất khởi đầu từ một tài nguyên có người sở hữu rõ, nhu cầu truy cập xác định được và mức ảnh hưởng có thể kiểm soát. Trước khi chọn công cụ, cần mô tả dữ liệu, người dùng, hành động, các đường kết nối và hậu quả nếu quyền bị lạm dụng. Cách làm này tạo tiêu chí để đánh giá giải pháp thay vì chọn sản phẩm rồi tìm bài toán phù hợp.

NIST SP 1800-35 cung cấp các ví dụ hiện thực ZTA bằng cách tích hợp nhiều công nghệ và đối chiếu các trường hợp sử dụng. [17] Báo cáo sử dụng nguồn này như bằng chứng rằng triển khai cần sự phối hợp nhiều thành phần, không xem một cấu hình mẫu là kiến trúc dùng nguyên trạng cho mọi tổ chức.

### 7.2 Lập danh mục và mô tả dòng truy cập

Danh mục tối thiểu nên có tài nguyên, chủ sở hữu nghiệp vụ, nhóm người dùng, giao thức, dữ liệu, thời gian cần quyền và đường truy cập hiện tại. Cần tìm cả đường phụ như cổng quản trị, API, kết nối trực tiếp hoặc tài khoản dùng chung. Nếu chỉ bảo vệ đường truy cập chính mà giữ một đường khác ít kiểm soát, mục tiêu quyền tối thiểu có thể không đạt.

### 7.3 Thiết kế chính sách ban đầu

Mỗi policy nên gắn nhu cầu nghiệp vụ với chủ thể và hành động. Thí dụ, đối tác dự án chỉ đọc tài liệu trong thời hạn hợp đồng; quản trị viên được dùng chức năng bảo trì khi có nhu cầu được duyệt. Các ví dụ này là mô hình đề xuất để minh họa cách viết điều kiện, chưa phải chính sách của một tổ chức cụ thể.

Trước khi thực thi, review policy với người sở hữu tài nguyên và người vận hành. Quyền khẩn cấp cần có cách cấp, thời hạn, người chịu trách nhiệm và log; tránh tạo một tài khoản ngoại lệ tồn tại vô thời hạn mà không ai quản lý.

### 7.4 Thí điểm và chuyển đổi

Bảng 11. Các bước thí điểm và điều kiện chuyển bước.

| Giai đoạn | Công việc | Điều kiện chuyển bước |
|---|---|---|
| Khảo sát | Lập danh mục tài nguyên và đường truy cập | Có người sở hữu và phạm vi rõ |
| Thiết kế | Mô tả policy, tín hiệu và điểm thực thi | Review được điều kiện cấp quyền |
| Thí điểm | Một ứng dụng, nhóm người dùng giới hạn | Có đối chứng và kế hoạch khôi phục |
| Đánh giá | Đo quyền, vận hành và trải nghiệm | Xử lý lỗi và ngoại lệ quan trọng |
| Mở rộng | Thêm tài nguyên theo mức rủi ro | Có năng lực vận hành và quan sát |
| Duy trì | Review quyền và cập nhật điều kiện | Có trách nhiệm và lịch kiểm tra |

Không nên bỏ đường truy cập đang phục vụ nghiệp vụ trước khi xác nhận đường mới và phương án khôi phục. Khi hai đường cùng tồn tại trong chuyển đổi, phải ghi rõ nguy cơ còn lại; người dùng vẫn đi qua đường cũ có thể làm sai kết luận đánh giá đường mới.

### 7.5 Quản trị và phân công trách nhiệm

Người sở hữu ứng dụng xác định nhu cầu nghiệp vụ; bộ phận quản lý danh tính bảo đảm tài khoản và thuộc tính; nhóm thiết bị chịu trách nhiệm tín hiệu endpoint; nhóm bảo mật và vận hành quản lý policy, log và xử lý sự cố. Các vai trò này có thể thuộc cùng một nhóm nhỏ nhưng trách nhiệm vẫn cần được chỉ rõ.

Thay đổi policy phải có khả năng đối chiếu trước sau và xác định người thực hiện. Với tài nguyên nhạy cảm, cần tránh để cùng một tài khoản tự cấp mọi quyền rồi xóa dấu vết. Bản sao lưu cấu hình phải được bảo vệ tương ứng với mức nhạy cảm của credential và topology mà nó chứa.

### 7.6 Chỉ số theo dõi sau áp dụng

Các chỉ số đề xuất gồm số tài nguyên có owner, số quyền không còn nhu cầu được thu hồi, thời gian xử lý quyền, tỷ lệ truy cập hợp lệ bị chặn nhầm và thời gian phát hiện đường truy cập ngoài thiết kế. Mỗi chỉ số phải có định nghĩa, kỳ đo và nguồn dữ liệu; báo cáo không gán giá trị khi chưa đo.

Chi phí cũng cần ghi theo hoạt động: vận hành, tích hợp, hỗ trợ người dùng và khôi phục sự cố. Một giải pháp giảm được đường truy cập trái quyền nhưng gây lỗi nghiệp vụ thường xuyên vẫn cần điều chỉnh. Đánh giá tổng thể phải cân nhắc bảo vệ, khả dụng và khả năng vận hành.

### 7.7 Kiến trúc đích và chính sách cho cổng nội bộ

Tình huống đề xuất là một cổng web dành cho nhân viên và nhóm vận hành. Luồng truy cập đến một PEP có thể là gateway ZTNA hoặc cụm thành phần overlay kết hợp connector. IdP cung cấp danh tính và nhóm quyền. MDM/EDR cung cấp tín hiệu thiết bị nếu nhóm người dùng có quản lý endpoint. Dịch vụ quyết định dùng các tín hiệu này để áp chính sách tài nguyên. Backend chỉ nhận luồng từ điểm kết nối được phê duyệt. Với cổng chứa dữ liệu nhạy cảm, thiết kế duy trì TLS tới backend và kiểm quyền hành động ngay tại ứng dụng [1], [2], [17].

![Kiến trúc đề xuất cho cổng nội bộ doanh nghiệp](assets/zero_trust_enterprise.png)

Hình 2. Kiến trúc doanh nghiệp đề xuất. Đường dữ liệu qua PEP và connector. IdP, trạng thái thiết bị và chính sách tham gia quyết định, còn sự kiện được chuyển về hệ thống log tập trung.

Chủ ứng dụng xác định ai được dùng cổng, các thao tác được phép và mức nhạy cảm của dữ liệu. Nhóm IAM quản lý danh tính, nhóm và vòng đời quyền. Nhóm mạng vận hành PEP, connector và firewall. Nhóm ứng dụng kiểm quyền tới API và bản ghi. Nhóm vận hành an ninh đối chiếu sự kiện, điều tra lỗi và thực hiện thu hồi khi có sự cố. Mỗi chính sách cần chủ sở hữu, lý do, ngày rà soát và quy trình thay đổi.

Bảng 12. Chính sách mẫu cho cổng nội bộ và giao diện quản trị.

| Chủ thể và tài nguyên | Điều kiện đề xuất | Quyết định |
|---|---|---|
| Nhân viên thuộc nhóm Portal Users, cổng nội bộ | Phiên IdP hợp lệ, MFA theo chính sách, thiết bị đạt chuẩn | Cấp quyền kết nối đến cổng. Ứng dụng quyết định quyền xem hoặc cập nhật từng bản ghi. |
| Nhân viên ngoài nhóm Portal Users, cổng nội bộ | Đã xác thực | Từ chối kết nối đến cổng. |
| Nhân sự vận hành, giao diện quản trị | Nhóm quản trị riêng, MFA, yêu cầu được duyệt và còn hạn | Cấp quyền đến giao diện quản trị trong thời hạn. Ghi sự kiện để truy vết. |
| Thiết bị mất trạng thái tuân thủ hoặc tài khoản bị vô hiệu hóa | Sự kiện mới từ IdP hoặc công cụ endpoint | Chặn yêu cầu mới. Kiểm tra và kết thúc phiên đang mở theo khả năng của điểm thực thi. |

### 7.8 Kế hoạch chuyển đổi và vận hành theo giai đoạn

Bảng 13. Trình tự chuyển đổi và đầu ra vận hành.

| Giai đoạn | Công việc triển khai | Đầu ra vận hành |
|---|---|---|
| 1. Kiểm kê và đo hiện trạng | Xác định tên miền, ingress, API, webhook, tài khoản dịch vụ, đường quản trị, phụ thuộc DNS và cơ sở dữ liệu. Đo tỷ lệ lỗi và độ trễ trên luồng đang dùng. | Sơ đồ hiện trạng, chủ sở hữu từng luồng, danh sách đường trực tiếp và đường cơ sở để so sánh. |
| 2. Dựng luồng mới | Tạo nhóm IdP và quyền quản trị riêng, cấu hình PEP/connector với kết nối riêng đến backend, đặt chứng chỉ, chính sách theo tài nguyên, thu thập log và sao lưu cấu hình. | Một luồng đã thử trong môi trường thử nghiệm. Quyền mạng và quyền nghiệp vụ có hồ sơ riêng. |
| 3. Thí điểm có đối chứng | Cho nhóm nhỏ dùng tên miền hoặc luồng thí điểm. Thử người đúng nhóm, sai nhóm, thiết bị không đạt chuẩn, mất IdP/connector và thu hồi quyền. So tỷ lệ lỗi, p95 và thời gian hỗ trợ với đường cơ sở. | Bảng kết quả theo nhóm, lỗi tích hợp cần xử lý và quyết định có thể chuyển đợt tiếp theo hay chưa. |
| 4. Chuyển lưu lượng | Chuyển theo nhóm, kiểm tra DNS và tích hợp, sau đó gỡ quyền ingress trực tiếp đối với nguồn thông thường. Kiểm lại luồng từ mạng người dùng và mạng vận hành được phép. | Backend chỉ nhận các nguồn đã định. Kịch bản quay lui có người phê duyệt, giới hạn nguồn và thời hạn. |
| 5. Vận hành | Quản lý thay đổi nhóm, thu hồi quyền, gia hạn chứng chỉ, theo dõi connector. Thử khôi phục cấu hình và chuyển dự phòng. Rà soát quyền và ngoại lệ theo lịch. | Dashboard sự kiện, quy trình ứng cứu và bằng chứng kiểm soát có thể kiểm tra lại. |

Đối với dịch vụ cần khả dụng cao, triển khai PEP và connector ở các miền lỗi khác nhau, kiểm tra chuyển dự phòng và bảo đảm đồng bộ chính sách. Quy định trước cách xử lý khi tín hiệu thiết bị quá cũ hoặc IdP mất kết nối. Giao diện quản trị nhạy cảm cần mặc định từ chối trong trạng thái chưa xác minh được. Quyền khẩn cấp dùng tài khoản riêng, được giám sát và thu hồi sau sử dụng. Phương án quay lui giới hạn theo nguồn và thời hạn để tránh khôi phục đường vào rộng hơn nhu cầu [17].

Trong một đợt chuyển đổi, nhóm vận hành có thể đưa nhóm thí điểm tới tên miền mới, kiểm tra đăng nhập, tải tệp và các API mà trình duyệt gọi. Chủ ứng dụng xác nhận các tích hợp máy với máy đã có đường riêng. Sau khi chuyển các nhóm còn lại, nhóm mạng cập nhật firewall để backend chỉ chấp nhận nguồn connector và đường quản trị đã duyệt. Cần thử lại cả đường qua PEP và đường trực tiếp cũ. Nếu yêu cầu hợp lệ bị lỗi diện rộng hoặc một tích hợp quan trọng gián đoạn, dừng đợt chuyển và áp dụng cấu hình quay lui đã duyệt. Khi sự cố qua đi, kiểm tra lại các đường trực tiếp trước khi tiếp tục.

Các chỉ số sau chuyển đổi nên theo dõi cùng chỉ số an toàn gồm tỷ lệ lỗi ở yêu cầu hợp lệ, độ trễ p95 với cùng phương pháp đo, tỷ lệ quyết định có log đầy đủ và thời gian thu hồi. Khi ghi thời gian thu hồi, đo từ khi policy hoặc tín hiệu được hệ thống ghi nhận đến thời điểm yêu cầu mới đầu tiên bị từ chối. Nếu quan sát phiên đang mở, cần ghi kết quả và thời điểm riêng.

### 7.9 Thiết kế các đường truy cập và tích hợp phụ thuộc

Xem xét riêng ba luồng của cổng nội bộ. Luồng thứ nhất dành cho trình duyệt nhân viên đi qua PEP, đối chiếu nhóm truy cập và trạng thái thiết bị. Luồng thứ hai dành cho quản trị viên đi qua điểm thực thi có quyền riêng và thời hạn. Luồng thứ ba dành cho tích hợp máy với máy sử dụng danh tính workload và chỉ đến API hoặc cổng cần thiết. Dùng chung máy chủ đích không đồng nghĩa ba luồng có chung điều kiện xác thực, đường mạng hoặc phạm vi dữ liệu [1, 16, 17].

Đối với ứng dụng có nhiều hostname, cần kiểm kê cả hostname trình duyệt gọi gián tiếp, URI chuyển hướng của IdP, API tải tệp và các callback. Khi thử tên miền mới, kiểm tra chứng chỉ TLS, cookie, chuyển hướng đăng nhập và khả năng truy cập từ mạng người dùng dự kiến. Chỉ công bố tên miền đích sau khi luồng thí điểm dùng đúng PEP và đã kiểm thử đầy đủ các phụ thuộc. Backend cần xác thực nguồn kết nối hoặc thông tin xác thực của connector theo thiết kế. Nếu ứng dụng chạy sau proxy, chỉ tin header định danh chủ thể khi đến từ thành phần được phê duyệt.

Chính sách kết nối của PEP và chính sách nghiệp vụ trong ứng dụng cần được quản lý như hai lớp. Nhóm Portal Users có thể mở phiên đến cổng, còn ứng dụng xác định ai có quyền đọc một hồ sơ, sửa thông tin hoặc xuất danh sách. Chẳng hạn người dùng thuộc phòng A có quyền kết nối portal và xem hồ sơ do phòng A sở hữu. Thử truy cập hồ sơ phòng B từ cùng danh tính ở lớp ứng dụng để kiểm tra ranh giới dữ liệu. Nếu quyền giữa hai lớp được quản lý ở các hệ thống khác nhau, cần chỉ định người rà soát sai lệch và xử lý khi tài khoản thay đổi vai trò.

### 7.10 Vận hành chính sách, tín hiệu và sự cố

Thay đổi policy nên đi từ bản đề xuất có lý do và phạm vi, qua kiểm tra đối chứng và phê duyệt, tới lịch áp dụng và kế hoạch quay lui. Với chính sách ngắn hạn, lưu mốc hết hạn ngay lúc cấp. Với chính sách nhóm, so sánh tập danh tính được chọn trước và sau thay đổi. Sau khi áp dụng, kiểm tra một trường hợp hợp lệ, một trường hợp bị từ chối và một luồng tích hợp quan trọng. Sự kiện quyết định nên ghi dấu thời gian, danh tính, tài nguyên, kết quả, lý do và phiên bản policy để có thể đối chiếu với log ứng dụng [1, 2, 17].

Khi báo cáo thiết bị không còn tuân thủ, nhóm endpoint xác nhận độ mới và chất lượng của tín hiệu. Nhóm IAM hoặc nhóm an ninh áp dụng biện pháp đã định, ví dụ thu hồi quyền vượt qua PEP hoặc yêu cầu xác minh lại. Nhóm vận hành kiểm chứng cả lần kết nối mới và phiên hiện hữu, sau đó ghi thời điểm khôi phục nếu nguyên nhân được xử lý. Khi một nguồn tín hiệu gặp lỗi diện rộng, cần phân biệt tình trạng thiếu dữ liệu với kết quả thiết bị thực sự không tuân thủ. Chính sách xử lý nên xác định khoảng thời gian tín hiệu được chấp nhận và kênh khắc phục theo mức nhạy cảm của từng tài nguyên.

Kiểm thử khả dụng nên bao gồm ngắt một connector trong cụm, kiểm tra đường dự phòng, thử khôi phục policy từ bản sao lưu và đối chiếu log sau phục hồi. Trên cổng quan trọng, theo dõi số kết nối lỗi và số lần chặn nhầm trong mỗi đợt chuyển đổi. Quyết định mở rộng dựa trên cả hành vi bảo mật lẫn khả năng hoàn thành nghiệp vụ, vì một kiểm soát hiệu quả trên luồng mẫu có thể cần điều chỉnh khi quy mô hoặc phụ thuộc thay đổi.

### 7.11 Tình huống chuyển đổi cổng hồ sơ nội bộ

Giả sử cổng hồ sơ hiện phục vụ ba nhóm. Nhân viên chỉ sử dụng trình duyệt để xem và cập nhật hồ sơ theo phòng ban. Nhân sự hỗ trợ dùng giao diện quản trị để xử lý sự cố. Một tiến trình đồng bộ gọi API định kỳ bằng danh tính dịch vụ. Với cấu hình cũ, cả ba luồng có thể cùng đi vào một địa chỉ nội bộ. Thiết kế đích đưa luồng trình duyệt qua gateway ZTNA, dành đường quản trị riêng có phê duyệt và thời hạn, đồng thời giới hạn tiến trình đồng bộ đến API cần thiết. Quyền dữ liệu được kiểm tra tại ứng dụng theo phòng ban và thao tác.

Trong đợt đầu, chọn nhóm thí điểm có người dùng ở các điều kiện mạng thường gặp, bao gồm người làm việc tại văn phòng và từ xa. Chạy thử đăng nhập, mở danh sách hồ sơ, xem hồ sơ thuộc nhóm và thử một thao tác ngoài phạm vi quyền. Đồng thời, xác nhận luồng API định kỳ vẫn chạy bằng danh tính dịch vụ. Nếu kết nối gateway thành công nhưng người dùng thấy hồ sơ của phòng ban khác, cần xử lý ở lớp phân quyền nghiệp vụ. Nếu tất cả nhóm báo không truy cập được sau đổi DNS, xem lại kết nối và chứng chỉ trước khi sửa chính sách cấp quyền.

Ở đợt chuyển chính, trước hết lưu phiên bản cấu hình cũ và xác định ai có thể quay lui. Sau đó chuyển nhóm đã kiểm tra sang đường mới, quan sát lỗi theo từng luồng và chỉ đóng đường trực tiếp sau khi xác nhận phụ thuộc còn hoạt động. Một phép kiểm tra sau chuyển đổi gồm mở cổng từ danh tính hợp lệ, thử từ danh tính ngoài nhóm, thử kết nối trực tiếp từ mạng người dùng và xác nhận kết nối quản trị vẫn đi đúng đường đã duyệt. Khi xảy ra lỗi nghiêm trọng, phục hồi phần thay đổi cần thiết cho luồng bị ảnh hưởng, ghi thời hạn ngoại lệ và theo dõi log trong thời gian đó.

Bảng 14. Chẩn đoán sự cố trong đợt chuyển đổi.

| Sự cố trong đợt chuyển | Bằng chứng phân biệt | Hành động vận hành |
|---|---|---|
| Người dùng đến sai địa chỉ | Bản ghi phân giải và đường kết nối khác cấu hình đích | Sửa phân giải hoặc điều hướng. Kiểm tra lại từ đúng nhóm trước khi mở rộng. |
| Người dùng đúng nhóm bị từ chối | Có sự kiện đến PEP nhưng thuộc tính nhóm hoặc thiết bị thiếu | Đối chiếu IdP và nguồn thiết bị. Xác định sai lệch rồi áp dụng lại chính sách. |
| Gateway cho phép nhưng ứng dụng báo lỗi | Có quyết định cho phép, song lỗi tại backend hoặc API | Rà log ứng dụng, chứng chỉ và kết nối connector. Thử lại luồng nghiệp vụ. |
| Đồng bộ định kỳ gián đoạn | Identity dịch vụ không tạo được phiên, hoặc API trả lỗi riêng | Xác minh đúng danh tính và endpoint. Khôi phục phạm vi kết nối cần cho tác vụ. |

## Chương 8. Minh họa kiểm soát truy cập bằng OpenZiti

### 8.1 Mục đích minh họa

Phần minh họa chuyển một luận điểm của nghiên cứu thành tình huống có thể kiểm chứng: danh tính hợp lệ không tự tạo quyền sử dụng mọi ứng dụng. Thiết kế dự kiến cấp Dial cho Alice, không cấp Dial cho Bob và không publish HTTP của backend ra host. Đây là minh họa ZTNA, không phải toàn bộ chương trình Zero Trust.

### 8.2 Kiến trúc và ranh giới

Lab dùng một Linux VM chạy Docker Compose và một Windows client chạy Ziti Desktop Edge. Quickstart trên VM chạy Controller, Ziti Administration Console (ZAC) và Edge Router có tunneler. Windows kết nối Controller qua TCP 1280 để xác thực và nhận thông tin dịch vụ, kết nối Router qua TCP 3022 cho đường overlay. Router tunneler chuyển tiếp đến Nginx qua mạng Docker. Nginx dùng HTTP TCP 80 nội bộ. Compose không publish cổng backend ra host, vì vậy đoạn HTTP cuối vẫn là một ranh giới cần bảo vệ riêng [24], [25], [26], [14], [22].

![Topology OpenZiti trên Linux VM và Windows client](assets/openziti_lab_deployment.png)

Hình 3. Topology dựng từ cấu hình lab. TCP 1280 và TCP 3022 phục vụ OpenZiti. TCP 80 của Nginx nằm trong mạng Docker [14].

Controller và Edge Router tương ứng với các trách nhiệm logic trong Chương 3. Controller tham gia quản lý danh tính, policy và thông tin service. Desktop Edge và Router thiết lập và thực thi đường kết nối. Mô hình Docker bridge giữ đường từ Router tới backend trong VM. Các container cùng bridge và chính VM nằm trong ranh giới mạng gần backend, vì vậy việc không publish cổng cần được đọc cùng cấu hình mạng và phép thử kết nối thực tế [14, 22, 26].

### 8.3 Các đối tượng chính sách

Bảng 15. Đối tượng chính sách trong lab OpenZiti.

| Đối tượng | Cấu hình trong minh họa | Ý nghĩa bảo mật |
|---|---|---|
| alice-lab | Role demo-allowed | Chủ thể được cấp Dial |
| bob-lab | Role demo-denied | Chủ thể đối chứng không có Dial |
| portal-zt | Service ứng dụng | Đơn vị cấp quyền kết nối |
| portal-dial | Chọn demo-allowed | Giới hạn người dùng service |
| portal-bind | Chọn demo-host | Giới hạn thành phần cung cấp |
| portal-intercept | portal.ziti.internal TCP 80 | Điểm ứng dụng client yêu cầu |
| portal-host | zt-demo-web TCP 80 | Điểm chuyển tiếp tới backend |

Role selector và chính sách router cũng ảnh hưởng việc sử dụng service. [6] Khi đánh giá, phải đọc toàn bộ quyền thực nhận, tránh kết luận chỉ từ một policy được kỳ vọng là quyết định.

### 8.4 Chuỗi kiểm chứng

Khi thực hiện, trước hết cần xác nhận backend hoạt động trong Docker và không có published port. Tiếp theo kiểm tra advisor, chỉ bật Alice để xác nhận đối chứng dương, rồi tắt Alice và thử Bob. Cuối cùng thu hồi và khôi phục policy portal-dial để kiểm tra yêu cầu mới. Thao tác xóa policy tác động mọi identity được policy đó cấp quyền, không chỉ riêng Alice.

Lỗi Bob chỉ có giá trị khi hạ tầng hoạt động và Alice đã truy cập được trên cùng điều kiện. Thu hồi cần phân biệt yêu cầu mới với kết nối đã tồn tại. Phạm vi bằng chứng được tóm tắt ở phụ lục A; hướng dẫn thao tác nằm trong runbook riêng của repository.

### 8.5 Trạng thái và giá trị minh họa

Repository hiện có script triển khai và kiểm thử hỗ trợ, nhưng TC01 đến TC10 vẫn NOT RUN. Không có bằng chứng để kết luận Alice đã truy cập thành công, Bob đã bị chặn hoặc thu hồi đã có hiệu lực. Kết quả kỳ vọng chỉ xác định cách đánh giá, không thay thế quan sát thực tế.

Nếu hoàn thành kiểm chứng, phần minh họa có thể hỗ trợ lập luận rằng identity và quyền service là hai điều kiện khác nhau, đồng thời giảm một đường vào backend bằng cách không publish cổng. Nó vẫn không chứng minh MFA, posture, DLP, bảo mật ứng dụng hoặc khả năng vận hành production.

### 8.6 Các chức năng Zero Trust được tái hiện

Bảng 16. Đối chiếu chức năng Zero Trust với phạm vi lab.

| Chức năng Zero Trust | Lab tái hiện đến đâu | Phạm vi diễn giải |
|---|---|---|
| Xác minh danh tính | Enroll Alice và Bob, dùng thông tin xác thực OpenZiti. | Minh họa danh tính kết nối. MFA và posture nằm ngoài thí nghiệm. |
| Quyền tối thiểu và mặc định từ chối | Dial riêng cho Alice. Bind riêng cho router. Bob thiếu quyền Dial dù có identity. | Quyền được giới hạn ở một service. Quyền API hay quyền dữ liệu nằm ngoài thí nghiệm. |
| Giới hạn đường truy cập | Nginx chỉ được cấu hình trong mạng Docker, lưu lượng được phép đi qua overlay. | So sánh với đường trực tiếp tới TCP/80. Phân đoạn mạng nhiều vùng và khả năng chống di chuyển ngang diện rộng chưa được đo. |
| Thu hồi theo thay đổi chính sách | Quản trị viên gỡ và cấp lại portal-dial. | Kiểm tra yêu cầu mới. Không có tự động hóa theo rủi ro hoặc phép đo phiên đang mở. |
| Quan sát | Policy advisor, trạng thái client, log và kết quả kết nối. | Bằng chứng lab. Tương quan SIEM, điều tra tập trung và thời gian phản ứng chưa được đánh giá. |
| Bảo vệ dữ liệu và khả dụng | Backend HTTP trong mạng Docker. Một VM chứa control plane và router. | Chưa đánh giá DLP, mã hóa ở lớp lưu trữ, TLS tới Nginx, dự phòng hoặc phục hồi dịch vụ. |

### 8.7 Quy trình tái lập lab và kiểm tra sau từng bước

Trên VM Linux, chuẩn bị Docker Engine, Docker Compose plugin, Git và curl. Chọn IP hoặc DNS của VM mà máy Windows có thể truy cập. Trước khi khởi động, kiểm tra cổng 1280 và 3022 chưa bị dịch vụ khác chiếm. Nếu VM nằm sau NAT, cấu hình đường tới hai cổng trong mạng lab. Trên VM, từ thư mục repo, thực hiện các bước sau [13, 14].

```bash
docker info
docker compose version
ip -4 addr
bash lab/openziti/demo.sh
# Điền IP hoặc DNS của VM vào ZITI_ADVERTISED_ADDRESS trong lab/openziti/lab.env
bash lab/openziti/demo.sh
bash lab/openziti/scripts/03-verify-server.sh
docker port zt-demo-web
```

Lần gọi đầu tạo tệp lab.env nếu chưa có. Lần sau script khởi động quickstart, tạo backend, identity và chính sách. Ghi trạng thái Container và ảnh ZAC, sau đó kiểm tra HTTP từ mạng Docker thành công. Với backend, lệnh docker port phải không in cổng được publish. Nếu bootstrap đã chạy và cổng đang được quickstart sử dụng, chạy script verify thay vì khởi động bootstrap lần nữa. Ghi phiên bản Docker, OpenZiti và image digest để người khác biết chính xác cấu hình đã dùng.

Trên Windows, thay giá trị trong Read-Host bằng địa chỉ thực khi được hỏi. Hai phép thử đầu kiểm tra đường đến Controller và Edge Router. Phép thử thứ ba kiểm tra khả năng kết nối trực tiếp tới cổng HTTP của VM. Kết hợp kết quả TCP/80 với PortBindings và HTTP nội bộ. Chỉ một phép thử TCP thất bại không xác định được nguyên nhân.

```powershell
$LabVm = Read-Host 'IP hoặc DNS của Linux VM'
Test-NetConnection $LabVm -Port 1280
Test-NetConnection $LabVm -Port 3022
Test-NetConnection $LabVm -Port 80
```

Enroll hai JWT trong Ziti Desktop Edge qua kênh riêng rồi xóa bản sao token. Bật một identity ở mỗi lần thử. Khi Alice đang bật, tạo yêu cầu HTTP mới tới portal và ghi mã phản hồi. Tắt Alice, bật Bob, xác nhận client kết nối Controller rồi tạo yêu cầu tương tự. Không thêm bản ghi hosts cho portal vì quá trình phân giải do client overlay tham gia thực hiện. Giữ nguyên máy, URL và điều kiện mạng. Phép thử Bob chỉ có giá trị khi đường Alice đã hoạt động và advisor xác nhận quyền Dial khác nhau [14, 24, 25].

```powershell
curl.exe --max-time 15 --head http://portal.ziti.internal/
```

Để khảo sát thu hồi, bật lại Alice, xác nhận truy cập rồi chạy lệnh revoke trên VM. Tạo yêu cầu mới từ Windows sau khi quan sát policy thay đổi. Sau đó restore và thử lại. Nếu lần thử sau đó vẫn lỗi, xác nhận Alice active, policy đã trở về trạng thái cấp quyền và Router vẫn tiếp cận backend. Lưu mã phản hồi hoặc lỗi thực tế, tránh diễn giải mọi lỗi kết nối thành deny.

```bash
bash lab/openziti/scripts/04-policy-toggle.sh revoke
# Tạo một yêu cầu mới từ Alice và ghi nhận kết quả trước khi restore
bash lab/openziti/scripts/04-policy-toggle.sh restore
# Tạo một yêu cầu mới từ Alice và xác nhận truy cập được khôi phục
bash lab/openziti/scripts/05-collect-evidence.sh
```

Khi kết thúc, đối chiếu trạng thái client và log với từng phép thử trong Phụ lục A. Lưu riêng các ảnh thực nghiệm với thời điểm và điều kiện đi kèm. Các Hình 1–3 là sơ đồ thiết kế. Ảnh chụp chạy thật cần được thêm sau khi nhóm có bằng chứng và đã rà soát nội dung nhạy cảm.

### 8.8 Luồng Alice, Bob và các điểm quan sát

Đối với Alice, trạng thái mong đợi bắt đầu từ Desktop Edge đã enroll và kết nối Controller. Nếu chính sách chọn Alice cho service portal-zt, Desktop Edge có cấu hình intercept cho tên portal.ziti.internal trên TCP 80. Khi trình duyệt gửi yêu cầu đến tên này, Desktop Edge đưa yêu cầu vào đường OpenZiti. Edge Router được cấp Bind, áp dụng cấu hình portal-host và chuyển tới Nginx trong Docker bridge. Một mã HTTP thành công xác nhận chuỗi hoạt động cho yêu cầu đó. Advisor và trạng thái client bổ sung bằng chứng rằng chuỗi sử dụng đúng identity, service và đường đã thiết kế [14, 25, 26].

Bob dùng cùng Windows client và Controller. Trạng thái enroll thành công hoặc kết nối Controller cung cấp bằng chứng về xác thực, còn quyền portal-zt phải đối chiếu bằng policy advisor và cấu hình thực tế. Khi chỉ bật Bob, ghi rõ trang không mở được theo cách nào và ở thời điểm nào. Nếu Desktop Edge không hiển thị service đã cấp cho Alice, công cụ HTTP có thể báo lỗi rất sớm ở bước phân giải tên. Khi kết nối thất bại nhưng tên đã được phân giải, kiểm tra ảnh hưởng của cache và trạng thái các identity đang bật. Lặp lại Alice trên cùng hạ tầng để xác nhận backend và đường overlay vẫn hoạt động.

Sau revoke, câu hỏi thực nghiệm là Alice có thể thiết lập kết nối mới tới service hay không. Giữ identity Alice, cùng URL và đường mạng, tạo yêu cầu mới rồi đối chiếu với thời điểm xác nhận thay đổi policy. Nếu Alice còn truy cập được, kiểm tra yêu cầu có dùng lại kết nối cũ hoặc có policy khác cấp Dial không. Sau restore, xác nhận advisor và trạng thái client trước khi ghi kết quả. Chuỗi trước thay đổi, sau thu hồi và sau khôi phục có giá trị vì chỉ policy là biến dự kiến thay đổi.

Bảng 17. Điểm quan sát và bằng chứng trong lab.

| Điểm quan sát | Dữ liệu cần ghi | Kết luận trong phạm vi dữ liệu |
|---|---|---|
| Desktop Edge | Identity đang bật, trạng thái Controller, thời điểm | Xác định danh tính và khả năng kết nối control plane. |
| Advisor và policy | Service, quyền Dial thực nhận, quyền Bind, trạng thái thay đổi | Xác định ai được cấp đường dịch vụ và thành phần nào cung cấp service. |
| Máy khách HTTP | URL, mã HTTP hoặc loại lỗi, lần thử mới | Xác định hành vi nhìn từ client và điểm cần đối chiếu thêm. |
| Docker và Nginx | Kiểm tra HTTP nội bộ, PortBindings và log đã lọc | Xác định backend còn hoạt động, cấu hình publish và yêu cầu quan sát được. |

## Chương 9. Phương pháp thực nghiệm và diễn giải kết quả

### 9.1 Giả thuyết và cách kiểm soát biến

H1 dự đoán sự khác nhau giữa danh tính hợp lệ có Dial và danh tính hợp lệ thiếu Dial. H2 dự đoán Nginx nhận HTTP trong mạng Docker trong khi Windows không kết nối trực tiếp tới cổng HTTP của VM. H3 dự đoán khả năng truy cập của Alice thay đổi khi quyền Dial bị thu hồi và được khôi phục. H1 và H3 có đối chứng dương để phân biệt tác động chính sách với lỗi hạ tầng. H2 kết hợp quan sát cấu hình host port với phép thử kết nối.

Giữ nguyên máy Windows, VM, URL, nội dung trang, phiên bản client và đường mạng trong chuỗi Alice/Bob/Alice. Ghi lại identity đang bật trước mỗi phép thử và kiểm tra Bob đã xác thực được với Controller. Giữ nguyên identity Alice và topology trong chuỗi trước thu hồi, sau thu hồi và sau khôi phục. Một lỗi DNS riêng lẻ không đủ xác định vì sao kết nối thất bại. Cần đối chiếu trạng thái client, khả năng truy cập Controller, policy advisor và kết quả Alice trên cùng hạ tầng.

### 9.2 Trình tự và bằng chứng cho từng phép thử

Trên Linux VM, nhóm chọn địa chỉ IP/DNS để Windows truy cập được hai cổng của OpenZiti. Chạy demo.sh lần đầu để tạo lab.env, điền địa chỉ quảng bá rồi chạy lại. Script dựng quickstart, tạo backend, service, policy và các JWT. Sau khi hạ tầng sẵn sàng, kiểm tra HTTP nội bộ và PortBindings, ghi phiên bản cùng image digest. Trên Windows, cài Desktop Edge, enroll từng identity và chỉ bật một identity ở mỗi lần thử. Hướng dẫn đầy đủ nằm trong DEPLOYMENT_RUNBOOK.md [14].

Bảng 18. Thiết kế phép thử và dữ liệu cần quan sát.

| Phép thử | Cách cô lập biến | Dấu hiệu kỳ vọng và bằng chứng |
|---|---|---|
| Đường trực tiếp | Xác nhận Nginx hoạt động trong Docker. So docker port và phép thử TCP/80 từ Windows với TCP 1280/3022 đang hoạt động. | Backend không có cổng publish, Windows không kết nối được VM qua TCP/80. Lưu kết quả cả bên VM lẫn Windows. |
| Alice và Bob | Giữ nguyên máy, URL, backend và đường mạng. Chỉ bật Alice rồi chỉ bật Bob. Xác nhận Alice truy cập được trên cùng hệ thống trước khi diễn giải kết quả Bob. | Alice nhận phản hồi HTTP thành công. Bob vẫn có identity hợp lệ nhưng không thiết lập được service session. Lưu trạng thái identity, policy advisor và phản hồi client. |
| Thu hồi và khôi phục | Giữ Alice, xóa portal-dial, tạo kết nối mới. Khôi phục policy và thử lại. | Chuỗi kỳ vọng là thành công, bị từ chối, rồi thành công. Lưu thời điểm, trạng thái policy và từng lần thử. |
| Quan sát | Ghép dấu thời gian của máy khách với ảnh ZAC, policy advisor và log đã rà soát. | Có bằng chứng cho danh tính, quyền và kết quả. Log lab chỉ hỗ trợ điều tra phạm vi thử nghiệm. |

Lỗi DNS, timeout hoặc service unavailable ở Bob chỉ có ý nghĩa khi đã kiểm tra đối chứng dương của Alice và xác nhận Bob đang kết nối Controller. Thử trên cùng một Windows giúp giữ đường mạng cố định. Nó vẫn giới hạn khả năng suy rộng sang nhiều thiết bị. Việc xóa portal-dial thu hồi quyền của mọi identity do policy đó chọn. Phép thử ở đây đo yêu cầu mới, còn kết thúc phiên đang mở là một quan sát riêng.

### 9.3 Phương pháp đo độ trễ và thời gian thu hồi

Có thể đo độ trễ bằng cùng một máy Windows, lệnh HTTP, trang Nginx và cấu hình mạng, với mỗi yêu cầu tạo kết nối mới nếu mục tiêu là đo chi phí thiết lập. Tách thời gian kết nối khỏi tổng thời gian phản hồi khi công cụ cung cấp cả hai. Ghi số lần thử, cách xử lý yêu cầu thất bại, trung vị và p95. So sánh hiệu năng với một đường cơ sở chỉ khi hai phép đo có điều kiện tương thích và đường cơ sở được dựng trong môi trường được kiểm soát riêng.

Để đo thời gian thu hồi, ghi thời điểm thay đổi policy được xác nhận và thời điểm đầu tiên một yêu cầu mới của Alice bị chặn. Nếu thử theo chu kỳ, báo cả khoảng cách giữa các lần thử vì nó giới hạn độ phân giải của phép đo. Đối với một kết nối đang mở, giữ một phiên thử riêng và ghi thời điểm circuit đóng hoặc phiên còn hoạt động. Hai kết quả trả lời hai câu hỏi khác nhau. Ghi lỗi, lần lặp và giới hạn công cụ cùng dữ liệu quan sát.

### 9.4 Tình trạng dữ liệu và giới hạn kết luận

Ma trận TC01–TC10 vẫn ghi NOT RUN [14]. Bằng chứng hiện có là cấu hình và mã hỗ trợ chạy lại. Các dấu hiệu trong Bảng 18 là dự đoán dùng để thiết kế phép thử. Có thể dùng ma trận ở Phụ lục A để đối chiếu bằng chứng khi lab được chạy. Cần giữ riêng trường hợp bị chặn bởi policy, trường hợp hạ tầng không sẵn sàng và trường hợp chưa thử.

### 9.5 Ghi dữ liệu và xử lý kết quả không nhất quán

Mỗi lần thử ghi cùng một tập trường gồm mã phép thử, phiên bản và image digest, thời gian có múi giờ, VM và client dùng trong thử nghiệm, identity đang bật, trạng thái policy, lệnh hoặc thao tác, mã phản hồi hoặc lỗi và liên kết đến bằng chứng. Khi đối chiếu log giữa Windows và VM, hai đồng hồ cần có mốc thời gian nhất quán hoặc phải ghi độ lệch ước lượng. Ghi kết quả theo lần thử trước khi tổng hợp để phân biệt lần thất bại do quá trình khởi động, do đường mạng hoặc do thay đổi policy.

Một lần thử Bob bị từ chối và Alice thành công có thể hỗ trợ giả thuyết H1. Nếu cả hai thất bại, dữ liệu chỉ cho biết kết nối chưa hoạt động trong điều kiện đó. Khi lặp lại, giữ các điều kiện chính và ghi rõ những gì đã sửa. Nếu sau revoke kết quả xen kẽ giữa thành công và thất bại, ghi toàn bộ chuỗi yêu cầu, kiểm tra yêu cầu cũ và mới, kiểm tra hiện diện của chính sách khác rồi mới diễn giải. Nếu TCP/80 của VM mở do một dịch vụ ngoài lab, đối chiếu phản hồi hoặc cấu hình để xác định chủ thể đang phục vụ tại cổng đó.

Khi đã có dữ liệu, trình bày mỗi giả thuyết cùng các phép thử điều kiện tiên quyết, kết quả quan sát được và cách diễn giải. Giữ các lần thử thất bại trong nhật ký để người đọc hiểu những điều kiện nào làm thay đổi kết quả. Phụ lục A tóm tắt phạm vi bằng chứng, còn log chia sẻ cần lược bỏ thông tin xác thực và chỉ trích phần liên quan.

## Chương 10. Thảo luận và giới hạn nghiên cứu

### 10.1 Giá trị của cách tiếp cận Zero Trust

Giá trị chính được phân tích trong bài viết là chuyển câu hỏi từ “chủ thể đã ở trong mạng chưa” sang “chủ thể có được thực hiện hành động này với tài nguyên này trong điều kiện này không”. Cách đặt vấn đề giúp làm rõ quyền, cơ sở quyết định và trách nhiệm vận hành. Nó cũng tạo điều kiện để phát hiện quyền quá rộng khi mô tả nhu cầu cụ thể.

Đây là kết luận phân tích kiến trúc, không phải khẳng định mọi triển khai mang tên Zero Trust đều bảo vệ tốt hơn một hệ thống hiện có. Một cấu hình policy sai hoặc credential quản trị bị lộ có thể làm mất hiệu quả của thiết kế dù nền tảng hỗ trợ nhiều tính năng.

### 10.2 Trả lời các câu hỏi nghiên cứu

RQ1 được làm rõ qua việc vị trí mạng không mô tả đầy đủ danh tính, trạng thái và nhu cầu sử dụng. RQ2 được giải thích bằng tách vai trò quyết định, điều phối và thực thi cùng luồng thông tin hỗ trợ. RQ3 cho thấy cần phối hợp quản lý identity, thiết bị, truy cập ứng dụng, bảo vệ dữ liệu và quan sát.

Đối với RQ4, lợi ích dự kiến là giới hạn phạm vi quyền và cải thiện khả năng giải thích quyết định; đánh đổi gồm tích hợp, quản lý tín hiệu, tính sẵn sàng và chi phí vận hành. Đối với RQ5, OpenZiti tạo tình huống minh họa identity và quyền service; hiệu quả thực tế của lab vẫn chờ bằng chứng chạy thử.

### 10.3 Hạn chế của nghiên cứu

Phần giải pháp dựa trên tài liệu công bố, chưa thử nghiệm trực tiếp sáu nền tảng thương mại. Phần thị trường là khảo sát định tính, chưa có số liệu định lượng được kiểm chứng. Lộ trình áp dụng là đề xuất tổng hợp theo bài toán, chưa triển khai tại doanh nghiệp để đo kết quả dài hạn.

Minh họa dùng một VM và một Windows client nên phạm vi hẹp. Chưa tích hợp MFA, posture, IdP, DLP hoặc SIEM. Backend HTTP mặc định chỉ dùng để kiểm tra kết nối. Không có cơ sở để kết luận bảo vệ đầy đủ dữ liệu nghiệp vụ hoặc chống mọi hình thức di chuyển ngang.

### 10.4 Điều kiện để áp dụng thực tế

Một tổ chức cần biết tài nguyên nào quan trọng, ai sở hữu quyền, dữ liệu nào hỗ trợ quyết định và cách vận hành khi hệ thống gặp lỗi. Kết nối mới phải được đánh giá cùng các đường cũ để tránh giữ một lối đi không kiểm soát. Chính sách phải được review theo thay đổi nhân sự, ứng dụng và mức rủi ro.

Do đó khả năng áp dụng không chỉ phụ thuộc tính năng nền tảng. Nó còn phụ thuộc chất lượng thông tin, phân công trách nhiệm, hỗ trợ người dùng và năng lực khôi phục sự cố. Đây là các yếu tố nên đo trong một nghiên cứu triển khai tiếp theo.

### 10.5 Chuyển kết quả của lab thành câu hỏi triển khai

Nếu kết quả Alice/Bob đúng như dự kiến, thiết kế lab cho thấy hai danh tính hợp lệ trên cùng một máy có thể nhận hai kết quả khác nhau khi yêu cầu cùng một dịch vụ. Để áp dụng kết luận này vào cổng hồ sơ, cần chuyển từ một service đại diện sang danh mục tài nguyên thực tế. Một danh tính được mở cổng hồ sơ có thể cần thêm API đính kèm trên một hostname khác, nhưng không cần giao diện quản trị. Khi đặt cả cổng và giao diện quản trị dưới cùng một chính sách kết nối, việc quan sát Alice thành công ở lab không giúp phát hiện quyền thừa đó. Kiểm thử trên nhiều service sẽ cho biết phạm vi cấp quyền có phân biệt được các luồng hay không.

Phép thử TCP/80 trên Windows cũng đặt ra câu hỏi về phạm vi quan sát. Nó kiểm tra một nguồn, một địa chỉ và một cổng. Trong doanh nghiệp, hệ thống có thể có thêm địa chỉ nội bộ, một proxy dành cho vận hành, đường đi từ mạng của connector hoặc đường tích hợp API. Nhóm có thể lập ma trận nguồn và đích được phép rồi thực hiện đối chứng ở mỗi vùng liên quan. Nếu một luồng tích hợp hợp lệ buộc phải tiếp cận backend theo đường riêng, ghi chủ sở hữu và kiểm soát của luồng đó. Kết quả về giảm bề mặt tiếp cận cần nêu rõ những đường đã kiểm tra và các đường còn được giữ cho nghiệp vụ.

Một thay đổi policy có thể ảnh hưởng người dùng đồng thời ở nhiều phiên. Lab mới dự kiến kiểm tra yêu cầu mới của Alice sau khi quyền Dial thay đổi. Trong doanh nghiệp, quyết định ứng cứu còn phụ thuộc vào phiên tải tệp, kết nối API dài và thời điểm điểm thực thi nhận trạng thái đã cập nhật. Thử nghiệm tiếp theo có thể giữ một kết nối đang mở, chạy riêng loạt yêu cầu tạo kết nối mới, rồi ghi trạng thái của hai luồng trên cùng dòng thời gian. Khi thêm tín hiệu thiết bị, vẫn dùng thiết kế đối chứng này và chỉ thay điều kiện posture. Nhờ vậy có thể phân biệt chặn vì đổi nhóm quyền với chặn vì dữ liệu thiết bị.

Để mở rộng phần quan sát, bản ghi của điểm thực thi cần ghép được với log ứng dụng bằng dấu thời gian và một mã yêu cầu phù hợp. Khi PEP từ chối, việc không thấy mã yêu cầu trong log ứng dụng là một dấu hiệu hỗ trợ nếu hệ thống log đang thu đủ dữ liệu. Khi PEP cho phép nhưng ứng dụng trả lỗi, mã yêu cầu giúp xác định lỗi tại lớp nghiệp vụ hoặc phụ thuộc backend. Thiết kế thu thập cần loại bỏ token và giá trị nhạy cảm, đồng thời giữ đủ ngữ cảnh để một người khác có thể lặp lại phép thử. Trong một chương trình Zero Trust, so sánh các mốc này qua nhiều đợt giúp phát hiện nơi thực thi khác với chính sách đã duyệt [1, 2, 17].

## Chương 11. Kết luận và hướng phát triển

### 11.1 Kết luận của nghiên cứu

Bài viết tổng hợp nội dung nghiên cứu Zero Trust từ vấn đề tin cậy ngầm đến nguyên tắc, kiến trúc, công nghệ và điều kiện áp dụng. Phân tích cho thấy kiểm soát truy cập cần gắn chủ thể, tài nguyên, hành động và ngữ cảnh; quyền kết nối là một lớp trong hệ thống bảo vệ rộng hơn.

Báo cáo khảo sát sáu hệ sinh thái giải pháp, trình bày lợi ích và đánh đổi, đồng thời đề xuất lộ trình bắt đầu từ tài nguyên có phạm vi rõ để thí điểm và đánh giá. Không có một cấu hình hoặc sản phẩm đơn lẻ tự thay thế toàn bộ chương trình Zero Trust.

OpenZiti được dùng làm minh họa cho truy cập service dựa trên identity và policy. Phần mã và phương pháp kiểm chứng đã có trong repository, còn kết quả runtime chưa được xác nhận. Kết luận thực nghiệm chỉ được bổ sung sau khi hoàn tất các bài thử và lưu bằng chứng tương ứng.

### 11.2 Hướng nghiên cứu tiếp theo

Hướng thứ nhất là mở rộng nghiên cứu quyết định theo rủi ro với IdP, MFA và trạng thái thiết bị. Mỗi cơ chế cần được gắn với một tình huống và tiêu chí riêng, chẳng hạn credential hợp lệ nhưng endpoint không đáp ứng điều kiện thì quyền thay đổi như thế nào.

Hướng thứ hai là nghiên cứu workload identity, nhiều ứng dụng và quyền dữ liệu bên trong ứng dụng. Điều này giúp phân biệt bảo vệ kết nối với bảo vệ hành động nghiệp vụ. Hướng thứ ba là đánh giá vận hành, tính sẵn sàng và khôi phục khi thành phần quyết định hoặc thực thi bị lỗi.

### 11.3 Thứ tự mở rộng nghiên cứu

Bước đầu là chạy lại chuỗi đối chứng và thu hồi trên môi trường đã ghi phiên bản. Sau đó thêm service thứ hai để kiểm tra quyền chéo, rồi mới bổ sung IdP và tín hiệu posture để cô lập ảnh hưởng của từng điều kiện. Một nghiên cứu triển khai dài hơn cần thêm kịch bản mất connector, khôi phục Controller và dữ liệu vận hành theo thời gian để đánh giá hiệu quả ngoài cấu hình một VM.

## Tài liệu tham khảo

Danh mục kết hợp tài liệu kiến trúc, tài liệu kỹ thuật và mã lab. Các ký hiệu trong ngoặc vuông dẫn đến danh mục dưới đây. Mô tả thao tác lab dựa trên mã và tài liệu trong repository tại thời điểm lập báo cáo.

[1] Rose, S., Borchert, O., Mitchell, S., và Connelly, S. NIST SP 800-207 Zero Trust Architecture. NIST, 2020. https://csrc.nist.gov/pubs/sp/800/207/final

[2] CISA. Zero Trust Maturity Model Version 2.0. 2023. https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf

[3] OpenZiti. Ziti identities. https://netfoundry.io/docs/openziti/learn/core-concepts/identities/overview/

[4] OpenZiti. Ziti services. https://netfoundry.io/docs/openziti/learn/core-concepts/services/overview/

[5] OpenZiti. OpenZiti security. https://netfoundry.io/docs/openziti/learn/core-concepts/security/overview/

[6] OpenZiti. Policies. https://netfoundry.io/docs/openziti/learn/core-concepts/security/authorization/policies/overview/

[7] Microsoft Learn. Learn about Microsoft Entra Private Access. https://learn.microsoft.com/en-us/entra/global-secure-access/concept-private-access

[8] Zscaler. Zscaler Private Access Data Sheet. 2025. https://www.zscaler.com/resources/data-sheets/zscaler-private-access.pdf

[9] Cloudflare. Secure private apps. https://developers.cloudflare.com/cloudflare-one/setup/secure-private-apps/

[10] Palo Alto Networks. Onboarding Workflow for Prisma Access ZTNA Connector. https://docs.paloaltonetworks.com/prisma-access/activation-and-onboarding/onboard-prisma-access/onboarding-workflow-for-ztna-connector

[11] Cisco. Cisco Secure Access Data Sheet. https://www.cisco.com/c/en/us/products/collateral/security/secure-access/secure-access-ds.html

[12] Fortinet. FortiSASE Architecture Guide Version 23.3.16. 2023. https://fortinetweb.s3.amazonaws.com/docs.fortinet.com/v2/attachments/963dbfc4-36da-11ee-8e6d-fa163e15d75b/FortiSASE-23.3.16-Architecture_Guide.pdf

[13] Docker. Docker Engine installation overview. https://docs.docker.com/engine/install/

[14] Tài liệu và mã nguồn dự án ZeroTrust, commit 8923eb2. README.md, docs/DEPLOYMENT_RUNBOOK.md, evidence/TEST_MATRIX.md và lab/. https://github.com/ThanhThuw5206/ZeroTrust/tree/8923eb2

[15] Microsoft Learn. Zero Trust as a security foundation. https://learn.microsoft.com/en-us/security/zero-trust/zero-trust-overview

[16] NIST SP 800-207A. A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Cloud Environments. 2023. https://csrc.nist.gov/pubs/sp/800/207/a/final

[17] NIST SP 1800-35. Implementing a Zero Trust Architecture. 2025. https://csrc.nist.gov/pubs/sp/1800/35/final

[18] NIST SP 800-63B-4. Digital Identity Guidelines Authentication and Authenticator Management. 2025. https://csrc.nist.gov/pubs/sp/800/63/b/4/final

[19] NIST SP 800-162. Guide to Attribute Based Access Control Definition and Considerations. 2014, cập nhật 2019. https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-162.pdf

[20] OpenZiti. Public key infrastructure PKI. https://netfoundry.io/docs/openziti/learn/core-concepts/pki/

[21] NIST SP 800-53 Rev. 5. Security and Privacy Controls for Information Systems and Organizations. 2020, cập nhật 2020. https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf

[22] Docker. Port publishing and mapping. https://docs.docker.com/engine/network/port-publishing/

[23] Microsoft Learn. Align Microsoft services with the CISA Zero Trust Maturity Model. Nguồn đối chiếu bổ sung khi rà soát. https://learn.microsoft.com/en-us/security/zero-trust/cisa-zero-trust-maturity-model-intro

[24] OpenZiti. Enrolling an identity. https://netfoundry.io/docs/openziti/learn/core-concepts/identities/enrolling/

[25] OpenZiti. Creating service policies. https://netfoundry.io/docs/openziti/learn/core-concepts/security/authorization/policies/creating-service-policies/

[26] OpenZiti. Data Flow Explainer. https://netfoundry.io/docs/openziti/active/learn/core-concepts/data-flow-explainer/

## Phụ lục A. Phạm vi kiểm chứng của phần minh họa

Bảng A.1. Bằng chứng và tình trạng kiểm chứng.

| Nhóm bằng chứng | Nội dung | Trạng thái |
|---|---|---|
| Hạ tầng | Controller, router và giao diện quản trị hoạt động | Chưa thực hiện |
| Backend | Không publish cổng HTTP ra host | Chưa thực hiện |
| Chính sách | Alice Dial, Bob không Dial và host Bind | Chưa thực hiện |
| Đối chứng | Alice truy cập được và Bob bị từ chối | Chưa thực hiện |
| Thay đổi quyền | Thu hồi và khôi phục tác động request mới | Chưa thực hiện |
| Bằng chứng | Log và ảnh đã kiểm tra bí mật | Chưa thực hiện |

Phụ lục này định nghĩa bằng chứng cần có cho nghiên cứu tình huống. Hướng dẫn cài đặt và vận hành được quản lý riêng trong docs/DEPLOYMENT_RUNBOOK.md; danh sách TC01 đến TC10 nằm trong evidence/TEST_MATRIX.md. Không dùng hướng dẫn thao tác để thay cho kết quả thực nghiệm.

Khi cập nhật kết quả, ghi thời điểm, múi giờ, phiên bản server và client, topology, identity đang bật, policy, thao tác, kết quả quan sát và đường dẫn ảnh hoặc log. Loại bỏ JWT, khóa riêng, thông tin xác thực và mật khẩu khỏi bằng chứng chia sẻ.

## Phụ lục B. Danh mục thuật ngữ

Bảng B.1. Danh mục thuật ngữ và từ viết tắt.

| Thuật ngữ | Giải thích dùng trong báo cáo |
|---|---|
| ZTA | Zero Trust Architecture, kiến trúc Zero Trust |
| ZTNA | Zero Trust Network Access, kiểm soát truy cập tài nguyên qua mạng |
| Identity | Danh tính kỹ thuật biểu diễn một chủ thể |
| Authentication | Xác thực chủ thể |
| Authorization | Quyết định quyền thực hiện hành động |
| Dial | Quyền sử dụng một service trong OpenZiti |
| Bind | Quyền cung cấp một service trong OpenZiti |
| Enrollment | Quy trình đăng ký và thiết lập credential |
| Overlay | Lớp kết nối logic trên hạ tầng mạng sẵn có |
| Intercept | Xử lý kết nối ứng dụng theo cấu hình service |
| Published port | Ánh xạ cổng container ra host |
| PE | Policy Engine, thành phần quyết định chính sách |
| PA | Policy Administrator, thành phần điều phối thực thi quyết định |
| PEP | Policy Enforcement Point, điểm thực thi truy cập |
| ZAC | Ziti Admin Console, giao diện quản trị |
| JWT | JSON Web Token, token dùng trong các ngữ cảnh xác thực hoặc enrollment |
| PKI | Hạ tầng khóa công khai và quản lý chứng thư |
| SSE | Security Service Edge, nhóm dịch vụ bảo mật tại biên |
| SASE | Secure Access Service Edge, mô hình kết hợp kết nối và bảo mật |
