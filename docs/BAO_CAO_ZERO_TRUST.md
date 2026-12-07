# Nghiên cứu kiến trúc Zero Trust trong bảo mật hệ thống thông tin

BÁO CÁO ĐỒ ÁN MÔN AN TOÀN MẠNG

Mã lớp NT140.R11.ANTT

Nhóm thực hiện: bổ sung họ tên và mã số sinh viên

Giảng viên hướng dẫn: bổ sung thông tin

Ngày cập nhật 28 tháng 11 năm 2026

## Tóm tắt

Đồ án nghiên cứu Zero Trust như một cách tổ chức kiểm soát bảo mật lấy tài nguyên, danh tính và chính sách làm trọng tâm. Nội dung phân tích vấn đề tin cậy ngầm, các nguyên tắc bảo vệ, mô hình kiến trúc, vai trò của những nhóm công nghệ liên quan và các đánh đổi khi áp dụng vào hệ thống thông tin. Báo cáo khảo sát sáu hệ sinh thái giải pháp và trình bày một lộ trình áp dụng theo phạm vi rủi ro.

Phần minh họa sử dụng OpenZiti để thiết kế truy cập một ứng dụng nội bộ theo identity và service policy. Theo cấu hình dự kiến, Alice có quyền Dial tới ứng dụng, còn Bob không có quyền này. Mục đích của phần này là minh họa mối quan hệ giữa xác thực và phân quyền, không thay thế nội dung nghiên cứu kiến trúc bằng hướng dẫn cài đặt.

Kết luận ở giai đoạn hiện tại là Zero Trust cần được đánh giá qua sự phối hợp giữa danh tính, thiết bị, ứng dụng, mạng, dữ liệu và vận hành. Một cơ chế ZTNA có thể hỗ trợ kiểm soát đường truy cập nhưng không tự hoàn tất mọi yêu cầu bảo mật của tổ chức. Các kết quả thực nghiệm OpenZiti chưa được xác nhận; báo cáo giữ rõ trạng thái này để tách phân tích kiến trúc khỏi dữ liệu chưa đo.

Từ khóa: Zero Trust, Zero Trust Architecture, ZTNA, kiểm soát truy cập, danh tính, quyền tối thiểu, OpenZiti.

## Cấu trúc báo cáo

Báo cáo gồm mười một chương. Chương 1 xác định vấn đề và phương pháp. Chương 2 và 3 trình bày nền tảng và kiến trúc. Chương 4 phân tích công nghệ hỗ trợ. Chương 5 và 6 khảo sát giải pháp, nhu cầu và các đánh đổi. Chương 7 đề xuất lộ trình áp dụng. Chương 8 dùng OpenZiti làm trường hợp minh họa. Chương 9 đến 11 trình bày tiêu chí đánh giá, thảo luận và kết luận. Phụ lục xác định phạm vi kiểm chứng; hướng dẫn vận hành được quản lý riêng ngoài báo cáo đồ án.

# Chương 1 Tổng quan đề tài

## 1.1 Bối cảnh và lý do chọn đề tài

Hệ thống thông tin có thể đồng thời bao gồm ứng dụng tại chỗ, dịch vụ cloud, thiết bị người dùng từ xa và tài khoản đối tác. Trong một môi trường như vậy, ranh giới vật lý của mạng không mô tả đầy đủ chủ thể nào nên được phép dùng tài nguyên nào. Một thiết bị nằm trong mạng nội bộ vẫn có thể bị chiếm quyền; một người ngoài văn phòng vẫn có thể có nhu cầu truy cập hợp lệ.

Vấn đề của đề tài là cách tổ chức quyết định bảo mật khi không coi vị trí mạng là điều kiện đủ để cấp quyền. Zero Trust cung cấp cơ sở để nghiên cứu vấn đề đó thông qua danh tính, chính sách, ngữ cảnh và kiểm soát phạm vi truy cập. Nội dung thuộc môn An toàn mạng, tập trung vào bảo vệ tài nguyên và giảm rủi ro sử dụng quyền vượt nhu cầu.

Lý do chọn đề tài là khả năng kết hợp phân tích kiến trúc với một minh họa có thể kiểm chứng. Người học không chỉ mô tả khái niệm mà còn phải giải thích quyết định cho phép hoặc từ chối bằng điều kiện cụ thể. Việc một người dùng có credential hợp lệ nhưng vẫn không có quyền tới ứng dụng là ví dụ rõ để phân biệt xác thực với phân quyền.

## 1.2 Mục tiêu nghiên cứu

Mục tiêu tổng quát là trình bày có hệ thống kiến trúc Zero Trust, phân tích các thành phần và công nghệ hỗ trợ, đánh giá lợi ích cùng hạn chế, sau đó minh họa một phần cơ chế bằng OpenZiti.

- Làm rõ Zero Trust, Zero Trust Architecture và Zero Trust Network Access.
- Phân tích ranh giới tin cậy, quyền tối thiểu và quyết định truy cập theo ngữ cảnh.
- Giải thích kiến trúc tham chiếu và sự phối hợp giữa quyết định, điều phối và thực thi chính sách.
- Khảo sát công nghệ và giải pháp từ các nguồn chính thức.
- Đề xuất lộ trình áp dụng có quản lý rủi ro và tiêu chí đánh giá.
- Xây dựng trường hợp minh họa để phân biệt cơ chế được thiết kế với kết quả quan sát.

## 1.3 Câu hỏi nghiên cứu

| Mã | Câu hỏi | Phần trả lời chính |
|---|---|---|
| RQ1 | Vì sao tin cậy chỉ dựa trên vị trí mạng chưa đủ | Chương 2 |
| RQ2 | Các thành phần ZTA phối hợp để quyết định và thực thi quyền như thế nào | Chương 3 |
| RQ3 | Cần phối hợp những nhóm công nghệ nào để triển khai Zero Trust | Chương 4 và 5 |
| RQ4 | Lợi ích, hạn chế và điều kiện áp dụng là gì | Chương 6 và 7 |
| RQ5 | OpenZiti minh họa được phần nào của kiểm soát truy cập theo danh tính | Chương 8 và 9 |

## 1.4 Đối tượng và phạm vi

Đối tượng nghiên cứu là kiến trúc và cơ chế bảo mật Zero Trust trong hệ thống thông tin. Báo cáo tập trung vào chủ thể, tài nguyên, chính sách, tín hiệu ngữ cảnh, đường truy cập và khả năng quan sát. Cấu hình mạng và công cụ triển khai chỉ đóng vai trò hỗ trợ phân tích cơ chế.

Phần khảo sát gồm Microsoft, Zscaler, Cloudflare, Palo Alto Networks, Cisco, Fortinet và OpenZiti. Báo cáo không xếp hạng nhà cung cấp, không thực hiện benchmark thương mại, không đưa ra chứng nhận tuân thủ và không đo hiệu quả bảo mật trên một doanh nghiệp thật.

Phần minh họa chỉ kiểm chứng truy cập một service theo identity và policy. MFA, posture, DLP, SIEM, nhiều router và HA là nội dung được phân tích về vai trò nhưng chưa được triển khai trong lab hiện có. Phân biệt này được duy trì khi đánh giá kết quả.

## 1.5 Phương pháp và đóng góp

Phương pháp gồm nghiên cứu tài liệu NIST và tài liệu chính thức của các giải pháp; tổng hợp khái niệm; so sánh theo tiêu chí thống nhất; phân tích tình huống áp dụng; thiết kế một trường hợp minh họa và các tiêu chí kiểm chứng. Mô tả của nhà cung cấp được dùng để xác định cơ chế công bố, không được coi là đánh giá độc lập về hiệu quả.

Đóng góp của đồ án là hệ thống hóa mối quan hệ giữa nguyên tắc, kiến trúc, công nghệ và cách đánh giá. Phần minh họa cung cấp một chuỗi lập luận từ identity đến policy và service. Đây là nghiên cứu tổng hợp kết hợp thực hành; không đề xuất thuật toán mật mã hoặc mô hình Zero Trust mới.

# Chương 2 Cơ sở lý thuyết Zero Trust

## 2.1 Khái niệm và nguyên tắc

Zero Trust loại bỏ tin cậy ngầm dựa riêng vào vị trí mạng hoặc quyền sở hữu thiết bị. ZTA là kiến trúc hiện thực nguyên tắc này; ZTNA tập trung vào truy cập tài nguyên qua mạng. [1]

Trong phân tích của đồ án, nguyên tắc đó trở thành yêu cầu ra quyết định theo tài nguyên: chủ thể cần được xác định và có quyền phù hợp trước khi thực hiện hành động. Quyền phải gắn với nhu cầu cụ thể, có phạm vi và có thể thu hồi khi nhu cầu thay đổi.

## 2.2 Xác thực và phân quyền

Xác thực xác lập chủ thể đang yêu cầu truy cập. Phân quyền quyết định chủ thể đó có được thực hiện hành động với tài nguyên hay không. Trong OpenZiti, API session và service session thuộc các ngữ cảnh bảo mật khác nhau; service policy tham gia quyết định quyền dùng hoặc cung cấp service. [5]

Một nhân viên đăng nhập hợp lệ vào ứng dụng vẫn có thể không được phép dùng chức năng quản trị. Khi đánh giá, cần phân biệt yêu cầu bị từ chối do thiếu quyền với thất bại do dịch vụ không hoạt động. Chỉ quan sát lỗi kết nối chưa đủ để chứng minh cơ chế phân quyền.

## 2.3 So sánh kiểm soát theo mạng và tài nguyên

| Tiêu chí | Thiết kế chủ yếu theo mạng | Thiết kế theo tài nguyên |
|---|---|---|
| Đơn vị quyền | IP, subnet và luật kết nối | Ứng dụng, service hoặc hành động |
| Điều kiện | Đường mạng và luật truy cập | Chủ thể cùng điều kiện chính sách |
| Phạm vi | Phụ thuộc mức phân đoạn và ACL | Phụ thuộc cách định nghĩa tài nguyên |
| Thay đổi quyền | Sửa luật hoặc quyền kết nối | Sửa quyền liên quan chủ thể và tài nguyên |
| Đánh giá | Kiểm tra đường mạng được phép | Kiểm tra quyền và điều kiện thực thi |

Bảng trên so sánh hai thiết kế kiểm soát truy cập, không mô tả mọi VPN. VPN vẫn có thể kết hợp ACL, MFA và phân đoạn chặt. Hiệu quả bảo mật phụ thuộc cách cấu hình và vận hành; tên công nghệ không tự bảo đảm quyền tối thiểu.

## 2.4 Bề mặt tấn công và ranh giới bảo vệ

Bề mặt tấn công gồm các đường và thành phần mà chủ thể có thể tiếp cận. Một thiết kế có thể giới hạn đường vào ứng dụng, quyền giữa dịch vụ hoặc chức năng quản trị. Phạm vi giảm được phải được mô tả cụ thể; bảo vệ một đường kết nối không loại bỏ lỗ hổng của ứng dụng và host.

Khi đánh giá một giải pháp, cần xác định chủ thể nào còn tiếp cận được tài nguyên qua đường khác. Người có quyền quản trị hạ tầng hoặc credential đặc quyền có thể nằm ngoài ranh giới bảo vệ đang xét. Không dùng khái niệm giảm bề mặt tấn công để khẳng định hệ thống không thể bị xâm nhập.

## 2.5 Quan hệ với các biện pháp khác

Kiểm soát kết nối tới ứng dụng cần đi cùng bảo vệ endpoint, quản lý bí mật, cập nhật phần mềm và kiểm soát tài khoản quản trị. CISA tổ chức đánh giá trưởng thành Zero Trust theo năm trụ cột: danh tính, thiết bị, mạng, ứng dụng và workload, dữ liệu; cùng các năng lực xuyên suốt về quan sát và phân tích, tự động hóa và điều phối, quản trị. [2, 23]

Các trụ cột giúp phân biệt phạm vi của từng lớp kiểm soát. Chứng minh quyền truy cập ứng dụng không tự chứng minh thiết bị an toàn hoặc dữ liệu được bảo vệ đầy đủ.

## 2.6 Ba nguyên tắc trong thiết kế bảo mật

Hướng dẫn của Microsoft diễn giải Zero Trust qua xác minh rõ ràng, quyền tối thiểu và thiết kế với khả năng hệ thống đã bị xâm nhập. Các quyết định sử dụng tín hiệu liên quan chủ thể, thiết bị, tài nguyên và rủi ro; quyền cần giới hạn theo nhu cầu và thời gian. [15]

Từ góc nhìn phân tích của đồ án, xác minh rõ ràng đòi hỏi một quyết định có thể giải thích: hệ thống đã dùng thông tin gì để cấp quyền và thông tin đó còn đáng tin đến mức nào. Một nhãn “thiết bị nội bộ” không trả lời được ai đang thao tác hoặc thiết bị có bị mất kiểm soát hay không.

Quyền tối thiểu cần mô tả cả hành động lẫn tài nguyên. Ví dụ, quyền đọc một báo cáo không tự bao gồm quyền sửa dữ liệu hoặc quản trị ứng dụng. Quyền đến cổng ứng dụng cũng không thay thế phân quyền nghiệp vụ bên trong ứng dụng. Hai lớp này phải nhất quán để tránh cho phép kết nối hợp lệ rồi bỏ ngỏ mọi chức năng.

Giả định khả năng bị xâm nhập giúp kiểm tra hậu quả khi một lớp thất bại. Nếu tài khoản nhân viên bị đánh cắp, phạm vi tài nguyên có thể bị ảnh hưởng là gì, tín hiệu nào phát hiện được và thao tác nào thu hồi được quyền? Đặt các câu hỏi này trước triển khai giúp tránh phụ thuộc vào một điểm kiểm soát duy nhất.

## 2.7 Trust và vòng đời quyết định truy cập

Trong phân tích của báo cáo, trust là mức chấp nhận cho một hành động cụ thể trong điều kiện cụ thể. Nó không phải thuộc tính vĩnh viễn gắn vào một người dùng. Một tài khoản hợp lệ có thể được phép đọc tài liệu thường nhưng phải qua kiểm soát bổ sung khi xuất dữ liệu nhạy cảm.

Vòng đời truy cập cần xét trước, trong và sau phiên. Trước phiên là xác định chủ thể và điều kiện. Trong phiên là quan sát trạng thái và phản ứng với thay đổi có liên quan. Sau phiên là hết hạn quyền, lưu dấu vết và hỗ trợ điều tra. Mức tái đánh giá thực tế tùy cơ chế và cấu hình; không phải mọi sản phẩm đều kiểm tra mọi tín hiệu trên từng gói tin.

## 2.8 Những cách hiểu cần tránh

Zero Trust không đồng nghĩa loại bỏ mọi sự tin cậy kỹ thuật. Hệ thống vẫn phụ thuộc vào nguồn danh tính, khóa, chính sách và thành phần thực thi. Điều cần quản lý là cơ sở, phạm vi, thời hạn và khả năng kiểm chứng của quyết định tin cậy.

Một tổ chức cũng không hoàn tất Zero Trust chỉ bằng mua thêm một công cụ hoặc buộc người dùng đăng nhập nhiều lần. Nếu danh mục tài nguyên sai, quyền quản trị quá rộng hoặc dữ liệu không được phân loại, việc tăng số lần xác thực chưa xử lý đúng vấn đề. Đánh giá cần bắt đầu từ tài nguyên cần bảo vệ và các hành động có rủi ro.

# Chương 3 Kiến trúc tham chiếu và mô hình đe dọa

## 3.1 Các thành phần quyết định và thực thi

Trong mô hình NIST, Policy Engine quyết định cấp quyền; Policy Administrator điều phối thiết lập hoặc kết thúc đường truy cập; Policy Enforcement Point thực thi. Control plane điều khiển quyết định và kết nối, còn data plane mang dữ liệu ứng dụng. [1]

Sơ đồ dưới đây là diễn giải chức năng của đồ án. Nó tách đường ra quyết định khỏi đường dữ liệu để làm rõ một kết nối được phép đi qua điểm thực thi như thế nào. Việc triển khai cụ thể có thể phân bố các chức năng trên nhiều thành phần khác nhau.

![Sơ đồ chức năng của kiến trúc Zero Trust](assets/zero_trust_architecture.png)

Hình 1 Mô hình chức năng quyết định và thực thi truy cập do nhóm diễn giải

| Thành phần | Chức năng cần làm rõ | Câu hỏi đánh giá |
|---|---|---|
| Policy Engine | Đánh giá yêu cầu theo chính sách và tín hiệu | Vì sao quyền được cho phép hoặc từ chối |
| Policy Administrator | Điều phối thực hiện quyết định | Quyền được thiết lập và thu hồi ra sao |
| Policy Enforcement Point | Kiểm soát đường truy cập tài nguyên | Có đường nào đi vòng điểm thực thi không |
| Nguồn thông tin | Cung cấp dữ liệu hỗ trợ quyết định | Dữ liệu có đúng và đủ mới không |
| Tài nguyên | Đối tượng được bảo vệ | Ai sở hữu và thao tác nào nhạy cảm |

## 3.2 Từ nguyên tắc tới thiết kế

Các điểm cốt lõi của NIST gồm bảo vệ tài nguyên, bảo vệ truyền thông, cấp quyền theo phiên và chính sách động, đánh giá chủ thể và tài sản, xác thực và phân quyền trước truy cập, thu thập thông tin để cải thiện kiểm soát. [1]

Với một ứng dụng nhân sự giả định, chủ thể phải được xác định trước khi yêu cầu đọc hồ sơ được xét. Thiết bị có thể phải thỏa điều kiện quản lý; quyền ứng dụng phải giới hạn đúng người và dữ liệu. Nếu các tín hiệu thay đổi theo cách ảnh hưởng rủi ro, thiết kế cần có cách đánh giá lại và ghi nhận quyết định.

Chính sách cần thể hiện điều kiện vận hành thực tế. Một yêu cầu đúng quyền vẫn có thể thất bại do backend không sẵn sàng. Ngược lại, hạ tầng hoạt động không có nghĩa chủ thể được phép sử dụng. Tách hai vấn đề giúp tránh nhầm lỗi kỹ thuật với kết quả kiểm soát bảo mật.

## 3.3 Tài sản và mô hình đe dọa

Các tài sản cần xem xét gồm dữ liệu ứng dụng, credential chủ thể, khóa và chứng thư, cấu hình chính sách, log cùng quyền quản trị hạ tầng. Đe dọa có thể xuất phát từ tài khoản bị chiếm quyền, thiết bị không an toàn, người dùng nội bộ lạm dụng quyền hoặc kết nối dịch vụ ngoài thiết kế.

| Đe dọa giả định | Mục tiêu thiết kế | Nội dung cần kiểm chứng |
|---|---|---|
| Tài khoản bị đánh cắp | Hạn chế phụ thuộc một credential | Cơ chế xác thực và phản ứng rủi ro |
| Thiết bị bị xâm nhập | Giới hạn truy cập theo điều kiện endpoint | Độ tin cậy và thời hạn tín hiệu |
| Quyền quá rộng | Cấp quyền đúng tài nguyên và hành động | Review quyền và đường truy cập |
| Lạm dụng quyền quản trị | Tách trách nhiệm và ghi dấu vết | Khả năng truy nguyên thay đổi |
| Truy cập đi vòng | Bảo vệ mọi đường vào tài nguyên | Kiểm thử trực tiếp và kiểm kê kết nối |
| Thành phần kiểm soát bị lỗi | Duy trì khả dụng có kiểm soát | Phiên mới, phiên cũ và khôi phục |

Mô hình đe dọa phải nêu giả định. Nếu máy chủ thực thi hoặc hệ thống danh tính bị chiếm quyền, kết quả có thể khác với tình huống chỉ một client bị kiểm soát. Vì vậy không thể dùng kiểm thử một đường truy cập để khẳng định chống mọi tấn công.

## 3.4 Luồng xử lý yêu cầu

Một luồng phân tích gồm nhận yêu cầu, xác định chủ thể và tài nguyên, thu thập điều kiện liên quan, đánh giá chính sách, thực thi quyết định và ghi nhận sự kiện. Nếu cần bổ sung điều kiện, hệ thống có thể yêu cầu bước xác minh hoặc trạng thái khác tùy thiết kế.

Sau khi quyền được cấp, cần xác định sự kiện nào dẫn tới xem xét lại: hết hạn, thay đổi nhóm, thu hồi credential hoặc rủi ro mới. Mỗi cơ chế có độ trễ và khả năng phản ứng riêng. Báo cáo đề xuất đo hành vi của cả yêu cầu mới lẫn phiên cũ, không mặc định hiệu lực thay đổi là tức thời.

## 3.5 Chính sách và ngữ cảnh của yêu cầu

Một mô hình phân tích dùng trong đồ án là xem yêu cầu truy cập như bộ thông tin gồm chủ thể, tài nguyên, hành động và ngữ cảnh. Chính sách so khớp bộ thông tin đó để đưa ra cho phép, từ chối hoặc yêu cầu điều kiện bổ sung. Đây là mô hình giải thích của báo cáo, không phải một công thức chuẩn hóa để mọi sản phẩm phải sử dụng.

Ví dụ, một policy có thể chỉ cho nhà thầu đọc kho tài liệu dự án khi hợp đồng còn hạn và thiết bị đáp ứng điều kiện. Phạm vi này phải được thể hiện trong quyết định, thay vì mặc định mọi tài nguyên đều dùng được sau khi vào mạng.

## 3.6 Nguồn tín hiệu và chất lượng thông tin

Các tín hiệu có thể xuất phát từ hệ thống danh tính, công cụ quản lý thiết bị, ứng dụng, log truy cập hoặc nguồn phát hiện rủi ro. Đối với thiết kế, cần làm rõ chủ sở hữu dữ liệu, thời gian cập nhật và trường hợp nguồn không sẵn sàng. Một tín hiệu cũ có thể khiến policy ra quyết định dựa trên trạng thái không còn đúng.

| Nhóm thông tin | Câu hỏi phục vụ quyết định | Rủi ro cần kiểm soát |
|---|---|---|
| Danh tính | Chủ thể là ai và còn quyền không | Tài khoản cũ hoặc bị chiếm quyền |
| Thiết bị | Thiết bị có thuộc phạm vi quản lý không | Trạng thái lỗi thời hoặc giả mạo |
| Tài nguyên | Dữ liệu và hành động nhạy cảm đến đâu | Phân loại thiếu hoặc sai |
| Ngữ cảnh | Thời điểm và điều kiện có phù hợp không | Dùng chỉ báo đơn lẻ để kết luận |
| Hành vi | Hoạt động có lệch nhu cầu bình thường không | Cảnh báo sai hoặc thiếu dữ liệu |

Không phải càng thu nhiều dữ liệu thì quyết định càng tốt. Mỗi trường thông tin cần có mục đích bảo vệ và cách xử lý khi thiếu. Nếu một tích hợp quan trọng bị lỗi, tổ chức phải biết quyền nào bị chặn, quyền nào được giữ tạm và ai chịu trách nhiệm cho ngoại lệ.

## 3.7 Lựa chọn điểm thực thi

Điểm thực thi có thể đặt gần người dùng, trước ứng dụng hoặc trong hạ tầng workload tùy bài toán. Vị trí này quyết định đoạn lưu lượng nào được bảo vệ, loại giao thức quan sát được và khả năng ngăn một đường đi khác. Đồ án đề xuất luôn vẽ đường dữ liệu cùng ranh giới kết thúc bảo vệ trước khi kết luận về mã hóa hoặc cô lập.

Trong môi trường cloud native, NIST SP 800-207A mở rộng thảo luận về danh tính ứng dụng và dịch vụ cùng API gateway, sidecar proxy và hạ tầng danh tính workload. [16] Từ đó có thể thấy tài khoản người dùng chỉ là một loại chủ thể; dịch vụ gọi dịch vụ cũng cần được xác thực và cấp quyền phù hợp.

## 3.8 Khả dụng của kiến trúc bảo mật

Tập trung quản lý chính sách giúp nhất quán nhưng làm nổi bật yêu cầu bảo vệ control plane. Nếu hệ thống quyết định truy cập không sẵn sàng, tổ chức phải xác định ảnh hưởng lên phiên mới và phiên hiện hữu. Hai trường hợp này có thể khác nhau nên phải kiểm thử riêng.

Thiết kế production cần xem xét sao lưu cấu hình, tính sẵn sàng của thành phần quyết định, phân tán điểm thực thi và quản lý thay đổi. Những biện pháp đó là yêu cầu thiết kế cần đánh giá, không được suy ra là đã có chỉ vì sơ đồ ghi nhiều máy chủ.

# Chương 4 Các công nghệ hỗ trợ Zero Trust

## 4.1 Quản lý danh tính và vòng đời tài khoản

Danh tính là điểm nối giữa chủ thể và chính sách. Trong đề xuất của đồ án, quản lý danh tính bao gồm tạo tài khoản, gắn quyền, thay đổi theo vai trò, hết hạn và thu hồi khi không còn nhu cầu. Chỉ xác thực đúng tài khoản mà không quản lý vòng đời có thể giữ lại quyền của người đã chuyển công việc hoặc hết hợp đồng.

Danh tính con người và danh tính máy có nhu cầu khác nhau. Người dùng có thể thực hiện bước xác thực tương tác; workload thường cần cơ chế tự động và credential có thời hạn. Khi khảo sát giải pháp, cần phân biệt hai trường hợp và cách lưu, cấp đổi, thu hồi khóa của từng loại.

## 4.2 Xác thực nhiều yếu tố và truy cập có điều kiện

Xác thực nhiều yếu tố (MFA) kết hợp ít nhất hai loại yếu tố khác nhau, như điều người dùng biết và phương tiện người dùng sở hữu. Hai mật khẩu không tạo thành hai loại yếu tố. [18] Trong thiết kế giả định, MFA tăng mức bảo đảm xác thực cho tài nguyên nhạy cảm nhưng không thay thế phân quyền.

Truy cập có điều kiện là cách biểu diễn yêu cầu bổ sung dựa trên ngữ cảnh. Ví dụ, cùng một tài khoản có thể đọc tài liệu thông thường từ thiết bị đã quản lý nhưng phải qua bước xác minh bổ sung khi truy cập chức năng quản trị. Đây là ví dụ chính sách đề xuất, không phải tính năng đã bật trong OpenZiti lab.

## 4.3 Quản lý quyền theo vai trò và thuộc tính

Trong kiểm soát theo vai trò (RBAC), quyền được gắn với vai trò và người dùng được gán vai trò phù hợp. Trong kiểm soát theo thuộc tính (ABAC), chính sách xét thuộc tính chủ thể, tài nguyên, hành động và môi trường liên quan tới yêu cầu. [19] Mỗi cách đều cần quản lý nguồn thông tin và tránh tích lũy quyền qua nhiều lần thay đổi.

| Cách tổ chức | Ví dụ trong tình huống đề xuất | Vấn đề cần review |
|---|---|---|
| Theo vai trò | Nhân viên dự án đọc kho tài liệu dự án | Vai trò quá rộng hoặc chồng lấn |
| Theo thuộc tính | Hợp đồng còn hạn và thiết bị đã quản lý | Chất lượng và độ mới của thuộc tính |
| Theo quyền tạm thời | Quản trị bảo trì trong cửa sổ được duyệt | Hết hạn và thu hồi sau thao tác |
| Theo service | Identity chỉ được kết nối một ứng dụng | Đường đi khác và quyền nghiệp vụ bên trong |

Một nguyên tắc review của báo cáo là mỗi quyền phải trả lời được ai cần nó, dùng tài nguyên nào, làm gì và trong bao lâu. Nếu không trả lời được, quyền đó cần được làm rõ trước khi đưa vào policy tự động.

## 4.4 Trạng thái thiết bị và kiểm soát endpoint

Danh tính hợp lệ chưa phản ánh trạng thái thiết bị đang giữ credential. Trong tình huống áp dụng, tổ chức có thể cần điều kiện về đăng ký quản lý, phiên bản hệ điều hành, mã hóa ổ đĩa hoặc trạng thái công cụ bảo vệ. Các điều kiện cụ thể phải được lựa chọn theo rủi ro và khả năng thu thập đáng tin.

Khi posture không đạt, phản ứng không nhất thiết chỉ có hai mức cho phép hoặc chặn toàn bộ. Có thể thiết kế quyền hạn chế tới trang khắc phục hoặc yêu cầu bước xử lý trước khi truy cập dữ liệu nhạy cảm. Cơ chế này cần được thử với người dùng thật để tránh tạo vòng lặp khiến thiết bị không thể tự khôi phục.

## 4.5 Phân đoạn và truy cập ứng dụng

Phân đoạn giúp thu hẹp phạm vi tiếp cận giữa các vùng hoặc nhóm tài nguyên. Trong phân tích Zero Trust, một ranh giới mạng hữu ích khi nó phản ánh nhu cầu và không trở thành lý do cấp quyền ngầm cho mọi chủ thể ở bên trong. Phân đoạn và chính sách theo ứng dụng có thể bổ sung cho nhau.

Khi lựa chọn ZTNA, cần xác định giao thức, khả năng dùng client, loại ứng dụng và vị trí connector hoặc proxy. Một ứng dụng web, một dịch vụ SSH và một giao tiếp máy với máy có thể cần cách thực thi khác nhau. Mục tiêu không phải ép mọi kết nối qua một cơ chế mà bảo đảm mỗi đường có chủ thể, chính sách và điểm thực thi rõ ràng.

## 4.6 PKI và bảo vệ đường truyền

Trong thiết kế dùng chứng thư, PKI giúp liên kết danh tính với khóa công khai và hỗ trợ xác minh thành phần tham gia. [20] Nhưng hệ thống vẫn cần bảo vệ khóa riêng, thời hạn chứng thư, cơ chế cấp đổi và kiểm soát CA. Nếu CA hoặc khóa quản trị bị chiếm quyền, lớp kết nối dùng chứng thư cũng có thể bị ảnh hưởng.

Phân tích mã hóa phải nêu điểm bắt đầu và kết thúc. TLS tới proxy không tự bảo vệ đoạn proxy tới backend; mã hóa đường truyền không thay thế mã hóa dữ liệu lưu trữ. Đối với mỗi đoạn, báo cáo đề xuất ghi giao thức, bên giữ khóa và chủ thể có thể nhìn thấy nội dung sau giải mã.

## 4.7 Quan sát và phản ứng với sự cố

Log có giá trị khi liên kết được chủ thể, tài nguyên, hành động, thời gian và quyết định. [21] Chỉ lưu trạng thái “kết nối thất bại” thường không đủ phân biệt lỗi mạng với từ chối theo policy. Đồng bộ thời gian và định danh sự kiện giúp nối dữ liệu từ nhiều thành phần.

Trong phương án áp dụng, phản ứng có thể bao gồm thu hồi quyền, vô hiệu hóa credential, cô lập thiết bị hoặc yêu cầu xác minh bổ sung. Mỗi phản ứng cần xác định phạm vi ảnh hưởng và cách phục hồi khi cảnh báo sai. Tự động hóa một policy thiếu chính xác có thể khuếch đại gián đoạn thay vì giảm rủi ro.

## 4.8 Bảo vệ dữ liệu và phân quyền nghiệp vụ

Quyền kết nối tới ứng dụng là điều kiện đầu vào. Bên trong ứng dụng vẫn cần phân quyền đối tượng dữ liệu, kiểm soát xuất tải và ghi nhận thao tác quan trọng. Một nhân viên được phép mở cổng nhân sự không tự có quyền xem hồ sơ của mọi nhân viên khác.

Vì vậy báo cáo phân biệt ba lớp đánh giá: ai tới được ứng dụng, ai thực hiện được hành động và dữ liệu được bảo vệ ra sao sau hành động đó. Lab OpenZiti minh họa chủ yếu lớp thứ nhất. Hai lớp còn lại cần ứng dụng và phương pháp kiểm thử riêng.

# Chương 5 Khảo sát các giải pháp

## 5.1 Tiêu chí khảo sát

Khảo sát tập trung vào mô hình truy cập ứng dụng riêng, quan hệ với hệ thống danh tính và thành phần kết nối ứng dụng. Thông tin sản phẩm được đối chiếu với nguồn chính thức ngày 28/11/2026. Khả năng dùng thực tế còn phụ thuộc phiên bản, license, hệ điều hành và mô hình triển khai; báo cáo không xác nhận bằng thử nghiệm sản phẩm thương mại.

## 5.2 Microsoft

Microsoft Entra Private Access nằm trong Global Secure Access và hỗ trợ truy cập tài nguyên riêng theo ứng dụng. Hệ sinh thái này liên hệ chặt với danh tính Entra và các kiểm soát truy cập tương ứng. [7] Với một tổ chức đã dùng Entra, điểm cần đánh giá là khả năng dùng lại danh tính và vận hành policy. Đây là nhận định lựa chọn của nhóm; không phải kết quả so sánh hiệu năng.

## 5.3 Zscaler

Zscaler Private Access cung cấp kết nối người dùng tới ứng dụng riêng thông qua kiến trúc có các thành phần service edge và app connector. [8] Khi khảo sát, cần phân biệt quyền đến ứng dụng với việc mở một dải mạng cho người dùng; đồng thời đánh giá vị trí connector, phụ thuộc dịch vụ và khả năng quan sát luồng truy cập.

## 5.4 Cloudflare

Cloudflare Access hỗ trợ bảo vệ ứng dụng nội bộ bằng policy; ứng dụng có thể được kết nối qua tunnel. Tài liệu hướng dẫn truy cập qua trình duyệt cho các trường hợp web phù hợp. [9] Khi so sánh với lab OpenZiti, cần ghi rõ loại ứng dụng và kiểu client; không suy rộng đặc tính truy cập web qua trình duyệt cho mọi giao thức.

## 5.5 Palo Alto Networks

Prisma Access có ZTNA Connector để kết nối tới ứng dụng riêng. [10] Việc đánh giá cần xét bố trí connector gần ứng dụng, đường mạng tới backend và cơ chế quản trị policy. Báo cáo chỉ sử dụng mô tả kiến trúc chính thức, không coi tên gọi thương mại là bằng chứng mức bảo vệ cao hơn các giải pháp khác.

## 5.6 Cisco

Cisco Secure Access mô tả truy cập tới ứng dụng riêng theo ứng dụng và có lựa chọn thực thi cloud hoặc local trong danh mục được công bố. [11] Đối với bài toán triển khai, nhóm cần đánh giá sự tương thích client, nguồn danh tính và yêu cầu tích hợp với hệ thống sẵn có trước khi lựa chọn.

## 5.7 Fortinet

FortiSASE Architecture Guide phiên bản 23.3.16 mô tả truy cập ứng dụng TCP riêng qua FortiGate ZTNA access proxy, FortiClient và các điều kiện liên quan endpoint. [12] Đây là ví dụ kiến trúc theo phiên bản tài liệu, không phải danh mục tính năng hiện hành năm 2026. Đường dữ liệu phụ thuộc chế độ triển khai; không mặc định mọi lưu lượng đều đi qua cloud.

## 5.8 Tổng hợp theo nhu cầu đồ án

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

# Chương 6 Nhu cầu áp dụng và các đánh đổi

## 6.1 Các tình huống áp dụng

Các tình huống được phân tích gồm nhân viên truy cập ứng dụng nội bộ từ xa, nhà thầu chỉ cần một tài nguyên, nhóm phát triển dùng công cụ riêng và dịch vụ gọi dịch vụ. Điểm chung là nhu cầu xác định chủ thể và giới hạn đúng tài nguyên. Đây là phân tích tình huống của đồ án, không phải thống kê thị phần.

Trong tình huống nhân viên từ xa, câu hỏi là thiết bị và tài khoản nào được dùng ứng dụng nào. Với nhà thầu, cần chú ý giới hạn dự án và thời hạn. Với workload, cần quản lý credential tự động và quyền giữa dịch vụ. Cùng một nguyên tắc quyền tối thiểu có thể dẫn tới các lựa chọn công nghệ khác nhau.

## 6.2 Khảo sát thị trường theo nhóm giải pháp

Qua nguồn chính thức ở chương 5, có thể tổ chức khảo sát thành các hướng: truy cập gắn hệ sinh thái danh tính, nền tảng bảo mật cloud, tích hợp mạng và endpoint, hoặc overlay có thể tự vận hành. Đây là cách phân loại để so sánh của nhóm, không phải ranh giới sản phẩm tuyệt đối; một nền tảng có thể thuộc nhiều hướng.

| Hướng tiếp cận | Nhu cầu thường được đặt ra | Vấn đề cần khảo sát |
|---|---|---|
| Gắn hệ thống danh tính | Dùng lại tài khoản và policy tổ chức | Tích hợp và nguồn thuộc tính |
| Nền tảng cloud | Kiểm soát truy cập từ nhiều vị trí | Phụ thuộc dịch vụ và vị trí thực thi |
| Gắn mạng và endpoint | Phối hợp điều kiện thiết bị với kết nối | Tương thích và độ mới tín hiệu |
| Tự vận hành overlay | Quan sát rõ identity và service | Năng lực vận hành và quản lý khóa |

Báo cáo chưa có bộ dữ liệu thị trường định lượng với phương pháp kiểm chứng, nên không công bố doanh thu, CAGR hoặc thứ hạng nhà cung cấp. Nếu bổ sung số liệu, phải ghi năm gốc, phạm vi địa lý, định nghĩa thị trường và phương pháp ước tính. Không so trực tiếp quy mô ZTNA với SSE, SASE hay toàn bộ Zero Trust khi phạm vi khác nhau.

## 6.3 Lợi ích về kiểm soát quyền

Một lợi ích của thiết kế theo tài nguyên là quyền được diễn đạt gần nhu cầu nghiệp vụ hơn. Thay vì chỉ mô tả nơi người dùng kết nối tới mạng, policy có thể thể hiện ứng dụng hoặc hành động được phép. Khi việc cấp quyền có người sở hữu và thời hạn, tổ chức cũng có cơ sở review quyền không còn cần thiết.

Đây là lợi ích phân tích từ mô hình, không phải số đo giảm sự cố. Muốn đánh giá hiệu quả thực tế phải kiểm tra việc thực thi, các đường truy cập ngoài thiết kế và trạng thái quyền sau thay đổi nhân sự. Tên gọi Zero Trust không bảo đảm những điều kiện đó tự đạt được.

## 6.4 Lợi ích về giới hạn ảnh hưởng

Thiết kế chỉ cho phép các đường truy cập cần thiết có thể giảm phạm vi tài nguyên tiếp cận khi một chủ thể bị chiếm quyền. Tuy nhiên, ảnh hưởng còn tùy quyền nghiệp vụ bên trong ứng dụng và dữ liệu có thể lấy được. Hạn chế kết nối không thay thế kiểm soát xuất dữ liệu hoặc bảo vệ chức năng quản trị.

Khả năng ghi nhận ai dùng quyền nào cũng hỗ trợ review và điều tra. Để lợi ích này tồn tại, log phải đầy đủ, thời gian thống nhất và được bảo vệ khỏi sửa xóa trái phép. Dữ liệu quan sát quá nhiều nhưng thiếu liên kết vẫn có thể khó sử dụng.

## 6.5 Chi phí và rào cản

Các chi phí gồm lập danh mục tài nguyên, làm sạch quyền, tích hợp nguồn danh tính và thiết bị, vận hành điểm thực thi, hỗ trợ người dùng và quản lý thay đổi. Giải pháp thương mại có thêm điều kiện license; giải pháp tự vận hành chuyển nhiều trách nhiệm kỹ thuật về tổ chức.

Rào cản có thể đến từ ứng dụng cũ, giao thức không tương thích, tài khoản dùng chung và thiếu chủ sở hữu dữ liệu. Nếu không xử lý những yếu tố này, triển khai có thể tạo nhiều ngoại lệ kéo dài. Ngoại lệ cần có phạm vi và thời hạn; nếu trở thành đường mặc định thì chính sách đề xuất không còn phản ánh trạng thái thật.

## 6.6 Đánh đổi bảo mật và khả dụng

| Đánh đổi | Rủi ro | Biện pháp thiết kế cần xem xét |
|---|---|---|
| Tập trung quyết định | Phụ thuộc control plane | Tính sẵn sàng và kiểm thử khôi phục |
| Điều kiện chặt hơn | Chặn nhầm người dùng hợp lệ | Thí điểm, log và xử lý ngoại lệ |
| Tích hợp nhiều tín hiệu | Dữ liệu thiếu hoặc lỗi thời | Trách nhiệm nguồn và thời hạn thông tin |
| Giới hạn đường kết nối | Gián đoạn ứng dụng cũ | Kiểm kê giao thức và kế hoạch chuyển đổi |
| Tự động phản ứng | Khuếch đại cảnh báo sai | Giới hạn phạm vi và khả năng hoàn tác |

Tiêu chí lựa chọn nên bắt đầu từ rủi ro và nhu cầu thay vì số lượng tính năng. Một tổ chức cần đánh giá được cơ chế nào giải quyết đúng vấn đề, ai vận hành và dữ liệu nào chứng minh hệ thống làm việc như thiết kế.

# Chương 7 Lộ trình áp dụng Zero Trust

## 7.1 Tiếp cận theo tài nguyên và rủi ro

Nhóm đề xuất khởi đầu từ một tài nguyên có người sở hữu rõ, nhu cầu truy cập xác định được và mức ảnh hưởng có thể kiểm soát. Trước khi chọn công cụ, cần mô tả dữ liệu, người dùng, hành động, các đường kết nối và hậu quả nếu quyền bị lạm dụng. Cách làm này tạo tiêu chí để đánh giá giải pháp thay vì chọn sản phẩm rồi tìm bài toán phù hợp.

NIST SP 1800-35 cung cấp các ví dụ hiện thực ZTA bằng cách tích hợp nhiều công nghệ và đối chiếu các trường hợp sử dụng. [17] Báo cáo sử dụng nguồn này như bằng chứng rằng triển khai cần sự phối hợp nhiều thành phần, không xem một cấu hình mẫu là kiến trúc dùng nguyên trạng cho mọi tổ chức.

## 7.2 Lập danh mục và mô tả dòng truy cập

Danh mục tối thiểu nên có tài nguyên, chủ sở hữu nghiệp vụ, nhóm người dùng, giao thức, dữ liệu, thời gian cần quyền và đường truy cập hiện tại. Cần tìm cả đường phụ như cổng quản trị, API, kết nối trực tiếp hoặc tài khoản dùng chung. Nếu chỉ bảo vệ đường truy cập chính mà giữ một đường khác ít kiểm soát, mục tiêu quyền tối thiểu có thể không đạt.

## 7.3 Thiết kế chính sách ban đầu

Mỗi policy nên gắn nhu cầu nghiệp vụ với chủ thể và hành động. Thí dụ, đối tác dự án chỉ đọc tài liệu trong thời hạn hợp đồng; quản trị viên được dùng chức năng bảo trì khi có nhu cầu được duyệt. Các ví dụ này là mô hình đề xuất để minh họa cách viết điều kiện, chưa phải chính sách của một tổ chức cụ thể.

Trước khi thực thi, review policy với người sở hữu tài nguyên và người vận hành. Quyền khẩn cấp cần có cách cấp, thời hạn, người chịu trách nhiệm và log; tránh tạo một tài khoản ngoại lệ tồn tại vô thời hạn mà không ai quản lý.

## 7.4 Thí điểm và chuyển đổi

| Giai đoạn | Công việc | Điều kiện chuyển bước |
|---|---|---|
| Khảo sát | Lập danh mục tài nguyên và đường truy cập | Có người sở hữu và phạm vi rõ |
| Thiết kế | Mô tả policy, tín hiệu và điểm thực thi | Review được điều kiện cấp quyền |
| Thí điểm | Một ứng dụng, nhóm người dùng giới hạn | Có đối chứng và kế hoạch khôi phục |
| Đánh giá | Đo quyền, vận hành và trải nghiệm | Xử lý lỗi và ngoại lệ quan trọng |
| Mở rộng | Thêm tài nguyên theo mức rủi ro | Có năng lực vận hành và quan sát |
| Duy trì | Review quyền và cập nhật điều kiện | Có trách nhiệm và lịch kiểm tra |

Không nên bỏ đường truy cập đang phục vụ nghiệp vụ trước khi xác nhận đường mới và phương án khôi phục. Khi hai đường cùng tồn tại trong chuyển đổi, phải ghi rõ nguy cơ còn lại; người dùng vẫn đi qua đường cũ có thể làm sai kết luận đánh giá đường mới.

## 7.5 Quản trị và phân công trách nhiệm

Người sở hữu ứng dụng xác định nhu cầu nghiệp vụ; bộ phận quản lý danh tính bảo đảm tài khoản và thuộc tính; nhóm thiết bị chịu trách nhiệm tín hiệu endpoint; nhóm bảo mật và vận hành quản lý policy, log và xử lý sự cố. Các vai trò này có thể thuộc cùng một nhóm nhỏ nhưng trách nhiệm vẫn cần được chỉ rõ.

Thay đổi policy phải có khả năng đối chiếu trước sau và xác định người thực hiện. Với tài nguyên nhạy cảm, cần tránh để cùng một tài khoản tự cấp mọi quyền rồi xóa dấu vết. Bản sao lưu cấu hình phải được bảo vệ tương ứng với mức nhạy cảm của credential và topology mà nó chứa.

## 7.6 Tiêu chí theo dõi sau áp dụng

Các chỉ số đề xuất gồm số tài nguyên có owner, số quyền không còn nhu cầu được thu hồi, thời gian xử lý quyền, tỷ lệ truy cập hợp lệ bị chặn nhầm và thời gian phát hiện đường truy cập ngoài thiết kế. Mỗi chỉ số phải có định nghĩa, kỳ đo và nguồn dữ liệu; báo cáo không gán giá trị khi chưa đo.

Chi phí cũng cần ghi theo hoạt động: vận hành, tích hợp, hỗ trợ người dùng và khôi phục sự cố. Một giải pháp giảm được đường truy cập trái quyền nhưng gây lỗi nghiệp vụ thường xuyên vẫn cần điều chỉnh. Đánh giá tổng thể phải cân nhắc bảo vệ, khả dụng và khả năng vận hành.

# Chương 8 Minh họa kiểm soát truy cập bằng OpenZiti

## 8.1 Mục đích minh họa

Phần minh họa chuyển một luận điểm của đồ án thành tình huống có thể kiểm chứng: danh tính hợp lệ không tự tạo quyền sử dụng mọi ứng dụng. Thiết kế dự kiến cấp Dial cho Alice, không cấp Dial cho Bob và không publish HTTP của backend ra host. Đây là minh họa ZTNA, không phải toàn bộ chương trình Zero Trust.

## 8.2 Kiến trúc và ranh giới

Theo mã cấu hình, thiết kế dự kiến dùng Windows chạy Ziti Desktop Edge và một Linux VM chạy Docker. Controller cùng ZAC dùng TCP 1280, edge router dùng TCP 3022. Nginx zt-demo-web dùng HTTP port 80 trong mạng Docker, không cấu hình publish ra host. [14, 22] Việc không publish cổng không thay thế kiểm tra route, chế độ bridge và kết nối trực tiếp. Router tunneler được dự kiến cung cấp service; chưa có bằng chứng runtime xác nhận.

```text
Người dùng Windows với Alice hoặc Bob
              |
       Identity và policy
              |
    OpenZiti Controller và Edge Router
              |
    Nginx trong Docker network
       Không publish HTTP ra host
```

Controller quản lý identity và policy; tunneler cùng edge router tham gia thiết lập và thực thi đường truy cập. Chi tiết đánh giá quyền còn phụ thuộc phiên bản và cơ chế session. [3, 5, 6] Việc cùng chạy trên một VM là lựa chọn tiết kiệm tài nguyên cho minh họa, không thể hiện kiến trúc HA. Đoạn HTTP cuối trong Docker phải được xem là một ranh giới bảo vệ riêng.

## 8.3 Các đối tượng chính sách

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

## 8.4 Chuỗi kiểm chứng

Khi thực hiện, trước hết cần xác nhận backend hoạt động trong Docker và không có published port. Tiếp theo kiểm tra advisor, chỉ bật Alice để xác nhận đối chứng dương, rồi tắt Alice và thử Bob. Cuối cùng thu hồi và khôi phục policy portal-dial để kiểm tra yêu cầu mới. Thao tác xóa policy tác động mọi identity được policy đó cấp quyền, không chỉ riêng Alice.

Lỗi Bob chỉ có giá trị khi hạ tầng hoạt động và Alice đã truy cập được trên cùng điều kiện. Thu hồi cần phân biệt yêu cầu mới với kết nối đã tồn tại. Phạm vi bằng chứng được tóm tắt ở phụ lục A; hướng dẫn thao tác nằm trong runbook riêng của repository.

## 8.5 Trạng thái và giá trị minh họa

Repository hiện có script triển khai và kiểm thử hỗ trợ, nhưng TC01 đến TC10 vẫn NOT RUN. Không có bằng chứng để kết luận Alice đã truy cập thành công, Bob đã bị chặn hoặc thu hồi đã có hiệu lực. Kết quả kỳ vọng chỉ xác định cách đánh giá, không thay thế quan sát thực tế.

Nếu hoàn thành kiểm chứng, phần minh họa có thể hỗ trợ lập luận rằng identity và quyền service là hai điều kiện khác nhau, đồng thời giảm một đường vào backend bằng cách không publish cổng. Nó vẫn không chứng minh MFA, posture, DLP, bảo mật ứng dụng hoặc khả năng vận hành production.

# Chương 9 Phương pháp đánh giá đồ án

## 9.1 Đánh giá tính đúng đắn của nội dung nghiên cứu

Báo cáo được đánh giá theo việc phân biệt được nguyên tắc, kiến trúc, sản phẩm và kết quả thử nghiệm. Khái niệm cần nhất quán: xác thực không thay thế phân quyền; ZTNA không đồng nghĩa toàn bộ ZTA; truy cập ứng dụng không đồng nghĩa quyền với mọi dữ liệu của ứng dụng. Mỗi kết luận phải có phạm vi tương ứng với nguồn hoặc dữ liệu hỗ trợ.

Khảo sát sản phẩm sử dụng cùng tiêu chí về identity, tài nguyên và vị trí kết nối. Không lấy một tính năng quảng bá làm bằng chứng hiệu quả vượt trội. Nguồn chính thức dùng để xác định thiết kế công bố, còn đánh giá hiệu quả cần có phương pháp độc lập phù hợp.

## 9.2 Khung tiêu chí đánh giá

| Nhóm | Câu hỏi đánh giá | Bằng chứng phù hợp |
|---|---|---|
| Nguyên tắc | Quyền có gắn nhu cầu và tài nguyên không | Mô tả policy và tình huống |
| Kiến trúc | Quyết định và thực thi nằm ở đâu | Sơ đồ chức năng và đường dữ liệu |
| Danh tính | Có quản lý xác thực và vòng đời không | Quy trình identity và thu hồi |
| Công nghệ | Các lớp bảo vệ phối hợp ra sao | Phân tích phạm vi từng cơ chế |
| Triển khai | Hệ thống có hoạt động đúng thiết kế không | Kết quả kiểm thử có điều kiện rõ |
| Vận hành | Có quan sát, khôi phục và xử lý ngoại lệ không | Log và quy trình xử lý |
| Giới hạn | Có nêu điều chưa được kiểm chứng không | Phạm vi, giả định và thảo luận |

## 9.3 Đánh giá phần minh họa

Đối với OpenZiti, nhóm đề xuất ba nhóm bằng chứng: cấu hình backend và policy, kết quả client theo từng identity, và thay đổi trước sau thu hồi quyền. Cần đối chứng dương để bảo đảm hạ tầng còn hoạt động khi quan sát trường hợp bị từ chối. Các điều kiện về phiên bản, thời gian, identity active và topology phải được ghi cùng kết quả.

Hiện trạng là chưa có TC nào được đánh dấu PASS trong ma trận. Vì vậy báo cáo chỉ xác nhận có thiết kế và phương pháp kiểm chứng. Nội dung thực nghiệm sẽ được cập nhật khi có output, ảnh và log đã kiểm tra bí mật. Phụ lục A tóm tắt phạm vi bằng chứng cần bổ sung.

## 9.4 Chỉ số tùy chọn và giới hạn đo

Độ trễ, tỷ lệ request thành công và thời gian thu hồi quyền có thể được đo nếu có baseline tương thích. Mỗi phép đo cần xác định phương thức HTTP, máy đo, số mẫu, nội dung và cách xử lý lỗi. Không so hai công cụ hoặc hai điều kiện khác nhau rồi quy toàn bộ chênh lệch cho Zero Trust.

Một lab nhỏ không tạo kết luận về hiệu năng doanh nghiệp, chống chịu lỗi hoặc tổng chi phí sở hữu. Những nội dung đó cần tải, topology, thời gian và tình huống hỏng phù hợp. Khi chưa có dữ liệu, báo cáo mô tả phương pháp thay vì điền số liệu giả định.

# Chương 10 Thảo luận và giới hạn nghiên cứu

## 10.1 Giá trị của cách tiếp cận Zero Trust

Giá trị chính được phân tích trong đồ án là chuyển câu hỏi từ “chủ thể đã ở trong mạng chưa” sang “chủ thể có được thực hiện hành động này với tài nguyên này trong điều kiện này không”. Cách đặt vấn đề giúp làm rõ quyền, cơ sở quyết định và trách nhiệm vận hành. Nó cũng tạo điều kiện để phát hiện quyền quá rộng khi mô tả nhu cầu cụ thể.

Đây là kết luận phân tích kiến trúc, không phải khẳng định mọi triển khai mang tên Zero Trust đều bảo vệ tốt hơn một hệ thống hiện có. Một cấu hình policy sai hoặc credential quản trị bị lộ có thể làm mất hiệu quả của thiết kế dù nền tảng hỗ trợ nhiều tính năng.

## 10.2 Trả lời các câu hỏi nghiên cứu

RQ1 được làm rõ qua việc vị trí mạng không mô tả đầy đủ danh tính, trạng thái và nhu cầu sử dụng. RQ2 được giải thích bằng tách vai trò quyết định, điều phối và thực thi cùng luồng thông tin hỗ trợ. RQ3 cho thấy cần phối hợp quản lý identity, thiết bị, truy cập ứng dụng, bảo vệ dữ liệu và quan sát.

Đối với RQ4, lợi ích dự kiến là giới hạn phạm vi quyền và cải thiện khả năng giải thích quyết định; đánh đổi gồm tích hợp, quản lý tín hiệu, tính sẵn sàng và chi phí vận hành. Đối với RQ5, OpenZiti tạo tình huống minh họa identity và quyền service; hiệu quả thực tế của lab vẫn chờ bằng chứng chạy thử.

## 10.3 Hạn chế của nghiên cứu

Phần giải pháp dựa trên tài liệu công bố, chưa thử nghiệm trực tiếp sáu nền tảng thương mại. Phần thị trường là khảo sát định tính, chưa có số liệu định lượng được kiểm chứng. Lộ trình áp dụng là đề xuất tổng hợp theo bài toán, chưa triển khai tại doanh nghiệp để đo kết quả dài hạn.

Minh họa dùng một VM và một Windows client nên phạm vi hẹp. Chưa tích hợp MFA, posture, IdP, DLP hoặc SIEM. Backend HTTP mặc định chỉ dùng để kiểm tra kết nối. Không có cơ sở để kết luận bảo vệ đầy đủ dữ liệu nghiệp vụ hoặc chống mọi hình thức di chuyển ngang.

## 10.4 Điều kiện để áp dụng thực tế

Một tổ chức cần biết tài nguyên nào quan trọng, ai sở hữu quyền, dữ liệu nào hỗ trợ quyết định và cách vận hành khi hệ thống gặp lỗi. Kết nối mới phải được đánh giá cùng các đường cũ để tránh giữ một lối đi không kiểm soát. Chính sách phải được review theo thay đổi nhân sự, ứng dụng và mức rủi ro.

Do đó khả năng áp dụng không chỉ phụ thuộc tính năng nền tảng. Nó còn phụ thuộc chất lượng thông tin, phân công trách nhiệm, hỗ trợ người dùng và năng lực khôi phục sự cố. Đây là các yếu tố nên đo trong một nghiên cứu triển khai tiếp theo.

# Chương 11 Kết luận và hướng phát triển

## 11.1 Kết luận của đồ án

Đồ án đã xây dựng nội dung nghiên cứu Zero Trust từ vấn đề tin cậy ngầm đến nguyên tắc, kiến trúc, công nghệ và điều kiện áp dụng. Phân tích cho thấy kiểm soát truy cập cần gắn chủ thể, tài nguyên, hành động và ngữ cảnh; quyền kết nối là một lớp trong hệ thống bảo vệ rộng hơn.

Báo cáo khảo sát sáu hệ sinh thái giải pháp, trình bày lợi ích và đánh đổi, đồng thời đề xuất lộ trình bắt đầu từ tài nguyên có phạm vi rõ để thí điểm và đánh giá. Không có một cấu hình hoặc sản phẩm đơn lẻ tự thay thế toàn bộ chương trình Zero Trust.

OpenZiti được dùng làm minh họa cho truy cập service dựa trên identity và policy. Phần mã và tiêu chí kiểm chứng đã có trong repository, còn kết quả runtime chưa được xác nhận. Kết luận thực nghiệm chỉ được bổ sung sau khi hoàn tất các bài thử và lưu bằng chứng tương ứng.

## 11.2 Hướng nghiên cứu tiếp theo

Hướng thứ nhất là mở rộng nghiên cứu quyết định theo rủi ro với IdP, MFA và trạng thái thiết bị. Mỗi cơ chế cần được gắn với một tình huống và tiêu chí riêng, chẳng hạn credential hợp lệ nhưng endpoint không đáp ứng điều kiện thì quyền thay đổi như thế nào.

Hướng thứ hai là nghiên cứu workload identity, nhiều ứng dụng và quyền dữ liệu bên trong ứng dụng. Điều này giúp phân biệt bảo vệ kết nối với bảo vệ hành động nghiệp vụ. Hướng thứ ba là đánh giá vận hành, tính sẵn sàng và khôi phục khi thành phần quyết định hoặc thực thi bị lỗi.

## 11.3 Nội dung cần bổ sung trước bản nộp cuối cùng

Nhóm cần điền thông tin thành viên và giảng viên, xác nhận định dạng theo yêu cầu môn học, hoàn thành thực nghiệm và bổ sung ảnh cùng kết quả thật. Nếu môn học yêu cầu số liệu thị trường hoặc benchmark, cần thu thập nguồn và phương pháp riêng trước khi cập nhật. Slide và video là sản phẩm bàn giao riêng, chưa được báo cáo này xác nhận hoàn tất.

# Phụ lục A Phạm vi kiểm chứng của phần minh họa

| Nhóm bằng chứng | Nội dung | Trạng thái |
|---|---|---|
| Hạ tầng | Controller, router và giao diện quản trị hoạt động | Chưa thực hiện |
| Backend | Không publish cổng HTTP ra host | Chưa thực hiện |
| Chính sách | Alice Dial, Bob không Dial và host Bind | Chưa thực hiện |
| Đối chứng | Alice truy cập được và Bob bị từ chối | Chưa thực hiện |
| Thay đổi quyền | Thu hồi và khôi phục tác động request mới | Chưa thực hiện |
| Bằng chứng | Log và ảnh đã kiểm tra bí mật | Chưa thực hiện |

Phụ lục này định nghĩa bằng chứng cần có cho một chương minh họa của đồ án. Hướng dẫn cài đặt và vận hành được quản lý riêng trong docs/DEPLOYMENT_RUNBOOK.md; danh sách TC01 đến TC10 nằm trong evidence/TEST_MATRIX.md. Không dùng hướng dẫn thao tác để thay cho kết quả thực nghiệm.

Khi cập nhật kết quả, cần ghi thời điểm, timezone, phiên bản server và client, topology, identity active, policy, thao tác, kết quả quan sát và đường dẫn ảnh hoặc log. Không đưa JWT, private key, credential identity hay mật khẩu vào bản nộp. Thông tin nhóm và giảng viên cũng phải được xác nhận trước khi hoàn thiện bìa.

# Tài liệu tham khảo

Nguồn trực tuyến được đối chiếu ngày 28/11/2026. Các ký hiệu trong ngoặc vuông dẫn đến danh mục dưới đây. Mô tả thao tác lab dựa trên mã và tài liệu trong repository tại thời điểm lập báo cáo.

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

[14] Tài liệu và mã nguồn dự án ZeroTrust, commit 48b1c686bc86d85aa014983c17480fe2a3554f17. README.md, docs/DEPLOYMENT_RUNBOOK.md, evidence/TEST_MATRIX.md và lab/. https://github.com/ThanhThuw5206/ZeroTrust/tree/48b1c686bc86d85aa014983c17480fe2a3554f17

[15] Microsoft Learn. Zero Trust as a security foundation. https://learn.microsoft.com/en-us/security/zero-trust/zero-trust-overview

[16] NIST SP 800-207A. A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Cloud Environments. 2023. https://csrc.nist.gov/pubs/sp/800/207/a/final

[17] NIST SP 1800-35. Implementing a Zero Trust Architecture. 2025. https://csrc.nist.gov/pubs/sp/1800/35/final

[18] NIST SP 800-63B-4. Digital Identity Guidelines Authentication and Authenticator Management. 2025. https://csrc.nist.gov/pubs/sp/800/63/b/4/final

[19] NIST SP 800-162. Guide to Attribute Based Access Control Definition and Considerations. 2014, cập nhật 2019. https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-162.pdf

[20] OpenZiti. Public key infrastructure PKI. https://netfoundry.io/docs/openziti/learn/core-concepts/pki/

[21] NIST SP 800-53 Rev. 5. Security and Privacy Controls for Information Systems and Organizations. 2020, cập nhật 2020. https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf

[22] Docker. Port publishing and mapping. https://docs.docker.com/engine/network/port-publishing/

[23] Microsoft Learn. Align Microsoft services with the CISA Zero Trust Maturity Model. Nguồn đối chiếu bổ sung khi rà soát. https://learn.microsoft.com/en-us/security/zero-trust/cisa-zero-trust-maturity-model-intro

# Phụ lục B Danh mục thuật ngữ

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
