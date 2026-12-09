# Kiến trúc Zero Trust và kiểm chứng truy cập nội bộ bằng OpenZiti

## Tóm tắt

Zero Trust cấp quyền theo danh tính, tài nguyên và điều kiện truy cập. Bài viết dùng kiến trúc của NIST và mô hình trưởng thành của CISA để đề xuất cách triển khai cho một cổng nội bộ, từ kiểm kê các đường truy cập đến thí điểm và vận hành. Nhóm thử OpenZiti trên một máy ảo Linux và một máy Windows. Trên cùng máy khách, Alice vào được Portal, còn Bob thiếu quyền Dial nên không vào được. Khi nhóm thu hồi quyền Dial, yêu cầu mới của Alice bị chặn. Khôi phục quyền cho phép Alice truy cập lại [27].

**Từ khóa.** Zero Trust, ZTNA, OpenZiti, kiểm soát truy cập theo dịch vụ, quyền tối thiểu.

## Cấu trúc báo cáo

Các chương đầu giải thích Zero Trust, mô hình của NIST và những công nghệ cần để đưa chính sách vào thực tế. Chương 5 và 6 khảo sát giải pháp, lợi ích và chi phí. Chương 7 trình bày phương án chuyển đổi một cổng nội bộ. Chương 8 và 9 mô tả cấu hình OpenZiti và kết quả kiểm chứng. Chương 10 và 11 thảo luận giới hạn và hướng nghiên cứu tiếp theo. Hai phụ lục ghi bằng chứng và thuật ngữ.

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
- [Chương 9. Kết quả kiểm chứng demo](#chương-9-kết-quả-kiểm-chứng-demo)
- [Chương 10. Thảo luận và giới hạn nghiên cứu](#chương-10-thảo-luận-và-giới-hạn-nghiên-cứu)
- [Chương 11. Kết luận và hướng phát triển](#chương-11-kết-luận-và-hướng-phát-triển)
- [Tài liệu tham khảo](#tài-liệu-tham-khảo)
- [Phụ lục A. Phạm vi kiểm chứng của phần minh họa](#phụ-lục-a-phạm-vi-kiểm-chứng-của-phần-minh-họa)
- [Phụ lục B. Danh mục thuật ngữ](#phụ-lục-b-danh-mục-thuật-ngữ)
<!-- /chapter-toc -->

## Chương 1. Tổng quan nghiên cứu

### 1.1 Bối cảnh và lý do chọn đề tài

Một hệ thống có thể chạy ứng dụng tại chỗ lẫn trên đám mây, phục vụ nhân viên từ xa và đối tác. Vị trí mạng cho biết thiết bị đang kết nối từ đâu, nhưng chưa đủ để xác định thiết bị hoặc người dùng được phép làm gì. Máy trong mạng nội bộ có thể bị chiếm quyền. Nhân viên ngoài văn phòng vẫn có thể cần truy cập hợp lệ.

Nghiên cứu đặt câu hỏi cụ thể: hệ thống dựa vào đâu để cho một người hoặc dịch vụ truy cập một tài nguyên? Trong Zero Trust, quyết định dùng danh tính, chính sách và các tín hiệu liên quan đến yêu cầu. Điều quan trọng đối với an toàn mạng là giới hạn phạm vi truy cập theo nhu cầu công việc.

OpenZiti cho phép kiểm tra câu hỏi này trên một ứng dụng nội bộ. Nhóm dùng hai danh tính hợp lệ có quyền khác nhau để theo dõi vì sao một yêu cầu được chấp nhận và yêu cầu còn lại bị từ chối. Tình huống này giúp phân biệt xác thực với phân quyền.

### 1.2 Mục tiêu nghiên cứu

Nghiên cứu giải thích cách Zero Trust ra quyết định và thực thi quyền truy cập, phân tích lợi ích cùng giới hạn của các công nghệ hỗ trợ, rồi kiểm chứng một phần bằng OpenZiti.

- Làm rõ Zero Trust, Zero Trust Architecture và Zero Trust Network Access.
- Phân tích ranh giới tin cậy, quyền tối thiểu và quyết định truy cập theo ngữ cảnh.
- Giải thích kiến trúc tham chiếu và sự phối hợp giữa quyết định, điều phối và thực thi chính sách.
- Khảo sát công nghệ và giải pháp từ các nguồn chính thức.
- Đề xuất lộ trình áp dụng và cách đánh giá rủi ro khi chuyển đổi.
- Dùng lab OpenZiti để đối chiếu cấu hình với kết quả quan sát.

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

Báo cáo xem xét các quyết định cấp quyền trong kiến trúc Zero Trust. Phạm vi gồm chủ thể, tài nguyên, chính sách và tín hiệu ngữ cảnh, cùng đường kết nối và bằng chứng mà hệ thống để lại. Cấu hình mạng và công cụ được dùng để giải thích các cơ chế đó.

Nhóm khảo sát Microsoft, Zscaler, Cloudflare, Palo Alto Networks, Cisco, Fortinet và OpenZiti dựa trên tài liệu công bố. Phạm vi khảo sát giới hạn ở cách các hệ thống kiểm soát truy cập. Nghiên cứu chưa đo hiệu năng, xếp hạng nhà cung cấp, đánh giá tuân thủ hay đo hiệu quả tại doanh nghiệp.

Lab kiểm chứng truy cập một dịch vụ theo danh tính và chính sách. MFA, kiểm tra trạng thái thiết bị, ngăn thất thoát dữ liệu (DLP), quản lý sự kiện bảo mật (SIEM), nhiều router và khả dụng cao (HA) được phân tích ở mức kiến trúc.

### 1.5 Phương pháp và đóng góp

Nhóm đọc tài liệu NIST và tài liệu kỹ thuật của các nhà cung cấp, sau đó dùng cùng một bộ tiêu chí để so sánh các giải pháp. Nhóm thiết kế một tình huống áp dụng và một lab để kiểm tra quyền kết nối. Tài liệu nhà cung cấp là nguồn mô tả tính năng. Kết quả hiệu quả thực tế chỉ được nêu cho những phép thử đã thực hiện.

Báo cáo nối các khái niệm Zero Trust với các bước triển khai và dấu hiệu có thể kiểm tra. Trong lab, người đọc có thể lần theo một yêu cầu từ danh tính, qua chính sách đến kết quả truy cập dịch vụ. Đóng góp của nghiên cứu nằm ở phần tổng hợp và kiểm chứng trên một cấu hình cụ thể.

## Chương 2. Cơ sở lý thuyết Zero Trust

### 2.1 Khái niệm và nguyên tắc

Zero Trust yêu cầu hệ thống xác minh và xét quyền cho từng yêu cầu truy cập. Vị trí mạng và quyền sở hữu thiết bị có thể cung cấp ngữ cảnh, nhưng riêng từng yếu tố chưa đủ để gán tin cậy. Kiến trúc Zero Trust (ZTA) vận dụng nguyên tắc này cho hệ thống. ZTNA áp dụng nó cho việc truy cập tài nguyên qua mạng [1].

Trước khi cho phép một hành động, hệ thống xác định chủ thể và kiểm tra quyền đối với tài nguyên cụ thể. Quyền chỉ bao gồm phần cần cho công việc và có thể thu hồi khi nhu cầu thay đổi.

### 2.2 Xác thực và phân quyền

Xác thực trả lời ai đang yêu cầu truy cập. Phân quyền trả lời người hoặc dịch vụ đó được làm gì với tài nguyên. Trong OpenZiti, phiên kết nối tới API và phiên truy cập dịch vụ có phạm vi khác nhau. Chính sách dịch vụ quyết định danh tính nào được dùng hoặc cung cấp dịch vụ [5].

Một nhân viên đã đăng nhập vẫn có thể thiếu quyền quản trị. Khi kiểm thử, hãy kiểm tra cả quyền và trạng thái dịch vụ. Một lỗi kết nối riêng lẻ chưa cho biết chính sách đã chặn yêu cầu hay dịch vụ đang gặp sự cố.

### 2.3 So sánh kiểm soát theo mạng và tài nguyên

Bảng 2. So sánh kiểm soát truy cập theo mạng và theo tài nguyên.

| Tiêu chí | Thiết kế chủ yếu theo mạng | Thiết kế theo tài nguyên |
|---|---|---|
| Đơn vị cấp quyền | Địa chỉ IP, mạng con và luật kết nối | Ứng dụng, dịch vụ hoặc hành động |
| Điều kiện | Đường mạng và luật truy cập | Chủ thể cùng điều kiện chính sách |
| Phạm vi | Phụ thuộc mức phân đoạn và ACL | Phụ thuộc cách định nghĩa tài nguyên |
| Thay đổi quyền | Sửa luật hoặc quyền kết nối | Sửa quyền của chủ thể đối với từng tài nguyên |
| Đánh giá | Kiểm tra đường mạng được phép | Kiểm tra quyền và điều kiện thực thi |

Bảng 2 so sánh hai cách tổ chức quyền. Một VPN vẫn có thể phân đoạn mạng, dùng danh sách kiểm soát truy cập (ACL) và yêu cầu MFA. Mức quyền thực tế phụ thuộc vào cấu hình và cách vận hành.

### 2.4 Bề mặt tấn công và ranh giới bảo vệ

Bề mặt tấn công gồm những thành phần và đường kết nối mà một chủ thể có thể tiếp cận. Khi thu hẹp bề mặt, hãy chỉ rõ đường vào nào đã đóng hoặc quyền nào đã bỏ. Kiểm soát được một đường vào vẫn để lại các rủi ro từ lỗ hổng ứng dụng và máy chủ.

Kiểm tra xem ai còn đến được tài nguyên qua địa chỉ khác, đường quản trị hoặc quyền hạ tầng. Kết luận về giảm bề mặt tấn công chỉ áp dụng cho những đường và những chủ thể đã xét.

### 2.5 Quan hệ với các biện pháp khác

Kiểm soát truy cập ứng dụng đi cùng bảo vệ thiết bị đầu cuối, quản lý bí mật, cập nhật phần mềm và quản lý tài khoản quản trị. CISA chia mô hình trưởng thành Zero Trust thành năm trụ cột gồm danh tính, thiết bị, mạng, ứng dụng và workload, và dữ liệu. Quan sát và phân tích, tự động hóa và điều phối, và quản trị hỗ trợ cả năm trụ cột [2, 23].

Mỗi lớp giải quyết một vấn đề riêng. Chẳng hạn, kiểm tra được quyền mở ứng dụng vẫn cần thêm phép thử để biết thiết bị có an toàn và dữ liệu có được bảo vệ hay không.

### 2.6 Ba nguyên tắc trong thiết kế bảo mật

Microsoft mô tả ba nguyên tắc gồm xác minh rõ ràng, cấp quyền tối thiểu và chuẩn bị cho khả năng đã bị xâm nhập. Khi ra quyết định, hệ thống xét thông tin về chủ thể, thiết bị, tài nguyên và rủi ro. Quyền chỉ nên kéo dài trong thời gian cần thiết [15].

Một quyết định cấp quyền cần giải thích được hệ thống đã dùng tín hiệu nào và tín hiệu đó còn đáng tin đến đâu. Ví dụ, nhãn “thiết bị nội bộ” cho biết cách thiết bị được phân loại. Nó chưa cho biết ai đang dùng máy hay máy có bị mất kiểm soát không.

Quyền tối thiểu giới hạn cả tài nguyên lẫn hành động. Người được đọc một báo cáo có thể không được sửa báo cáo hoặc quản trị ứng dụng. Chính sách kết nối đến cổng và quyền nghiệp vụ bên trong cổng cần khớp nhau để mỗi lớp thực thi đúng phần việc của mình.

Thiết kế với giả định có thể bị xâm nhập giúp nhóm biết điều gì sẽ xảy ra nếu một lớp kiểm soát thất bại. Nếu tài khoản nhân viên bị đánh cắp, hãy xác định tài nguyên nào có thể bị ảnh hưởng, dấu hiệu nào cho thấy sự cố và ai có thể thu hồi quyền. Câu trả lời cho biết hệ thống phụ thuộc vào những điểm kiểm soát nào.

### 2.7 Mức tin cậy và vòng đời truy cập

Trong báo cáo, mức tin cậy gắn với một hành động và điều kiện cụ thể. Cùng một tài khoản có thể đọc tài liệu thường, nhưng cần qua bước kiểm tra bổ sung trước khi xuất dữ liệu nhạy cảm.

Trước khi mở phiên, hệ thống xác định chủ thể và kiểm tra điều kiện truy cập. Trong phiên, hệ thống có thể đánh giá lại khi tín hiệu liên quan thay đổi. Khi phiên kết thúc, hệ thống xử lý quyền đã hết hạn và giữ lại dấu vết để điều tra. Tần suất đánh giá lại tùy sản phẩm và cấu hình, nên cần kiểm tra hành vi thực tế.

### 2.8 Những cách hiểu cần tránh

Một hệ thống Zero Trust vẫn dựa vào nguồn danh tính, khóa, chính sách và thành phần thực thi. Kiến trúc cần chỉ rõ căn cứ cấp quyền, phạm vi, thời hạn và bằng chứng để kiểm tra quyết định đó.

Hãy bắt đầu bằng danh mục tài nguyên và những hành động có rủi ro. Nếu quyền quản trị quá rộng, dữ liệu chưa được phân loại hoặc danh mục thiếu ứng dụng, yêu cầu đăng nhập thêm một lần vẫn để nguyên các vấn đề đó.

## Chương 3. Kiến trúc tham chiếu và mô hình đe dọa

### 3.1 Các thành phần quyết định và thực thi

Trong mô hình NIST, Policy Engine quyết định ai được truy cập. Policy Administrator thiết lập hoặc kết thúc đường truy cập theo quyết định đó. Policy Enforcement Point thực thi quyết định. Control plane quản lý quyết định và kết nối, còn data plane mang dữ liệu ứng dụng [1].

Hình 1 tách đường điều khiển khỏi đường dữ liệu. Kết nối đã được cấp quyền đi qua điểm thực thi. Tùy cách triển khai, các vai trò trong hình có thể nằm trên nhiều thành phần.

![Sơ đồ chức năng của kiến trúc Zero Trust](assets/zero_trust_architecture.png)

Hình 1. Mô hình chức năng quyết định và thực thi truy cập, diễn giải từ NIST SP 800-207 [1].

Bảng 3. Thành phần và trách nhiệm trong kiến trúc Zero Trust.

| Thành phần | Vai trò | Câu hỏi kiểm tra |
|---|---|---|
| Policy Engine | Đánh giá yêu cầu dựa trên chính sách và tín hiệu | Vì sao hệ thống cho phép hoặc từ chối? |
| Policy Administrator | Điều phối việc thực thi quyết định | Hệ thống thiết lập và thu hồi quyền thế nào? |
| Policy Enforcement Point | Kiểm soát đường truy cập tài nguyên | Có đường nào đi vòng điểm thực thi không? |
| Nguồn thông tin | Cung cấp dữ liệu để ra quyết định | Dữ liệu có đúng và còn đủ mới không? |
| Tài nguyên | Đối tượng được bảo vệ | Ai sở hữu tài nguyên và thao tác nào nhạy cảm? |

### 3.2 Từ nguyên tắc tới thiết kế

Theo NIST, hệ thống cần bảo vệ tài nguyên và đường truyền, cấp quyền theo phiên và đánh giá chủ thể cùng thiết bị theo chính sách động. Hệ thống xác thực và phân quyền trước khi cho truy cập, rồi dùng dữ liệu vận hành để cải thiện kiểm soát [1].

Giả sử một nhân viên muốn đọc hồ sơ trên ứng dụng nhân sự. Hệ thống xác định người yêu cầu, kiểm tra thiết bị nếu chính sách yêu cầu, rồi xét người đó có quyền đọc hồ sơ hay không. Nếu xuất hiện tín hiệu làm thay đổi mức rủi ro, thiết kế cần có cách đánh giá lại và ghi nhận quyết định mới.

Một yêu cầu có quyền vẫn có thể thất bại nếu máy chủ ứng dụng không phản hồi. Khi kiểm thử, ghi riêng trạng thái hạ tầng và quyết định của chính sách để xác định đúng nguyên nhân.

### 3.3 Tài sản và mô hình đe dọa

Tài sản cần bảo vệ gồm dữ liệu ứng dụng, thông tin xác thực, khóa và chứng thư, chính sách, nhật ký và quyền quản trị. Mô hình xem xét các trường hợp tài khoản bị chiếm, thiết bị không an toàn, người nội bộ lạm dụng quyền và kết nối đi ngoài đường thiết kế.

Bảng 4. Mô hình đe dọa và nội dung kiểm chứng.

| Đe dọa giả định | Mục tiêu thiết kế | Nội dung cần kiểm chứng |
|---|---|---|
| Tài khoản bị đánh cắp | Giảm phụ thuộc vào một thông tin xác thực | Cơ chế xác thực và cách phản ứng với rủi ro |
| Thiết bị bị xâm nhập | Giới hạn truy cập theo trạng thái thiết bị | Độ tin cậy và thời hạn của tín hiệu |
| Quyền quá rộng | Cấp quyền đúng tài nguyên và hành động | Rà quyền và các đường truy cập |
| Lạm dụng quyền quản trị | Tách trách nhiệm và ghi dấu vết | Khả năng truy nguyên thay đổi |
| Truy cập đi vòng | Kiểm soát các đường vào tài nguyên | Kiểm kê và thử các đường kết nối trực tiếp |
| Thành phần kiểm soát bị lỗi | Duy trì truy cập trong phạm vi đã định | Hành vi của phiên mới, phiên đang mở và khả năng khôi phục |

Cần ghi rõ giả định về thành phần bị chiếm quyền. Khi hệ thống danh tính hoặc điểm thực thi bị chiếm, kết quả có thể khác trường hợp chỉ mất kiểm soát một máy khách. Phép thử một đường truy cập chỉ hỗ trợ kết luận về đường đó.

### 3.4 Luồng xử lý yêu cầu

Khi nhận yêu cầu, hệ thống xác định chủ thể và tài nguyên, lấy các tín hiệu cần thiết, rồi áp chính sách. Điểm thực thi cho phép, từ chối hoặc yêu cầu xác minh thêm theo thiết kế. Hệ thống ghi lại kết quả để kiểm tra sau.

Sau khi cấp quyền, cần chỉ ra sự kiện nào khiến hệ thống xét lại, chẳng hạn hết hạn, đổi nhóm, thu hồi thông tin xác thực hoặc phát hiện rủi ro mới. Thời gian cập nhật tùy cơ chế. Nên thử riêng yêu cầu mới và phiên đang mở vì hai trường hợp có thể phản ứng khác nhau.

### 3.5 Chính sách và ngữ cảnh của yêu cầu

Báo cáo mô tả mỗi yêu cầu qua bốn trường: chủ thể, tài nguyên, hành động và ngữ cảnh. Chính sách dựa vào các trường này để cấp quyền, từ chối hoặc yêu cầu thêm điều kiện. Đây là cách phân tích dùng trong báo cáo, còn từng sản phẩm có thể triển khai theo cách riêng.

Ví dụ, chính sách có thể cho nhà thầu đọc kho tài liệu của một dự án nếu hợp đồng còn hạn và thiết bị đáp ứng điều kiện. Quyết định cần ghi rõ dự án, quyền đọc và thời hạn.

### 3.6 Nguồn tín hiệu và chất lượng thông tin

Danh tính, công cụ quản lý thiết bị, ứng dụng và nhật ký đều có thể cung cấp tín hiệu. Với mỗi nguồn, cần biết ai quản lý, cập nhật lúc nào và hệ thống xử lý ra sao khi nguồn ngừng phản hồi. Dữ liệu quá cũ có thể khiến chính sách cấp quyền dựa trên một trạng thái đã thay đổi.

Bảng 5. Nguồn tín hiệu cho quyết định truy cập.

| Nhóm thông tin | Câu hỏi phục vụ quyết định | Rủi ro cần kiểm soát |
|---|---|---|
| Danh tính | Chủ thể là ai và còn quyền không | Tài khoản cũ hoặc bị chiếm quyền |
| Thiết bị | Thiết bị có thuộc phạm vi quản lý không | Trạng thái lỗi thời hoặc giả mạo |
| Tài nguyên | Dữ liệu và hành động nhạy cảm đến đâu | Phân loại thiếu hoặc sai |
| Ngữ cảnh | Thời điểm và điều kiện có phù hợp không | Dùng chỉ báo đơn lẻ để kết luận |
| Hành vi | Hoạt động có lệch nhu cầu bình thường không | Cảnh báo sai hoặc thiếu dữ liệu |

Chỉ thu thập trường dữ liệu phục vụ một quyết định cụ thể và quy định cách xử lý khi trường đó bị thiếu. Nếu một tích hợp quan trọng bị lỗi, nhóm vận hành cần biết quyền nào bị chặn, quyền nào được giữ tạm và ai duyệt ngoại lệ.

### 3.7 Lựa chọn điểm thực thi

Có thể đặt điểm thực thi gần người dùng, trước ứng dụng hoặc trong hạ tầng workload. Vị trí đó quyết định đoạn lưu lượng nào được bảo vệ, hệ thống quan sát được giao thức nào và liệu còn đường truy cập vòng qua điểm kiểm soát hay không. Cần vẽ luồng dữ liệu trước khi kết luận về mã hóa hoặc cô lập.

Với ứng dụng cloud native, NIST SP 800-207A xét cả danh tính ứng dụng và dịch vụ, cùng các thành phần như API gateway, sidecar proxy và hạ tầng danh tính workload. Một dịch vụ gọi dịch vụ khác cũng cần được xác thực và cấp quyền [16].

### 3.8 Khả dụng của kiến trúc bảo mật

Quản lý chính sách tập trung giúp áp dụng quy tắc nhất quán, đồng thời tạo phụ thuộc vào control plane. Nếu thành phần quyết định bị gián đoạn, nhóm cần thử riêng khả năng mở phiên mới và tình trạng của những phiên đã mở.

Khi thiết kế môi trường vận hành, cần sao lưu cấu hình, chuẩn bị phương án khi thành phần quyết định gián đoạn, phân tán điểm thực thi và kiểm soát thay đổi. Kiểm thử khôi phục cho biết các biện pháp đó có hoạt động như dự kiến hay không.

## Chương 4. Các công nghệ hỗ trợ Zero Trust

### 4.1 Quản lý danh tính và vòng đời tài khoản

Danh tính nối tài khoản với chính sách truy cập. Nhóm quản lý danh tính cần tạo tài khoản, cấp quyền, cập nhật khi đổi vai trò và thu hồi khi quyền hết hạn hoặc người dùng rời tổ chức. Nếu bỏ qua các bước sau khi đăng nhập, người đã chuyển việc hoặc hết hợp đồng có thể vẫn còn quyền.

Người dùng có thể xác thực qua giao diện tương tác. Workload thường cần xác thực tự động và dùng thông tin xác thực có thời hạn. Khi chọn giải pháp, cần xem riêng cách mỗi loại lưu khóa, cấp mới và thu hồi.

### 4.2 Xác thực nhiều yếu tố và truy cập có điều kiện

Xác thực nhiều yếu tố (MFA) yêu cầu ít nhất hai loại yếu tố, chẳng hạn điều người dùng biết và một phương tiện người dùng sở hữu. Hai mật khẩu vẫn chỉ là một loại yếu tố. Với tài nguyên nhạy cảm, MFA tăng độ tin cậy của danh tính. Chính sách vẫn quyết định quyền trên tài nguyên [18].

Truy cập có điều kiện thêm yêu cầu dựa trên ngữ cảnh. Ví dụ, người dùng có thể đọc tài liệu thường trên thiết bị đã được quản lý, còn khi mở chức năng quản trị thì hệ thống yêu cầu xác minh thêm. Ví dụ này thuộc thiết kế đề xuất. Lab dùng chính sách theo danh tính.

### 4.3 Quản lý quyền theo vai trò và thuộc tính

RBAC gắn quyền với vai trò rồi gán vai trò cho người dùng. ABAC xét các thuộc tính của chủ thể, tài nguyên, hành động và môi trường [19]. Cả hai cần nguồn thông tin cập nhật và quy trình rà soát để người đổi vai trò không giữ lại quyền cũ.

Bảng 6. Các cách tổ chức quyền truy cập.

| Cách cấp quyền | Ví dụ | Vấn đề cần rà soát |
|---|---|---|
| Theo vai trò | Nhân viên dự án đọc kho tài liệu dự án | Vai trò quá rộng hoặc chồng lấn |
| Theo thuộc tính | Hợp đồng còn hạn và thiết bị đã quản lý | Chất lượng và độ mới của thuộc tính |
| Quyền tạm thời | Quản trị viên bảo trì trong thời gian được duyệt | Quyền hết hạn hoặc bị thu hồi sau khi dùng |
| Theo dịch vụ | Danh tính chỉ được kết nối một ứng dụng | Các đường truy cập khác và quyền trong ứng dụng |

Khi rà soát một quyền, hãy xác định ai cần quyền, cần dùng tài nguyên nào, được làm gì và trong bao lâu. Nếu một câu trả lời còn thiếu, cần làm rõ trước khi tự động hóa việc cấp quyền.

### 4.4 Trạng thái và bảo vệ thiết bị đầu cuối

Một danh tính hợp lệ có thể đang được dùng trên thiết bị không an toàn. Tùy rủi ro, tổ chức có thể yêu cầu thiết bị đã đăng ký quản lý, dùng phiên bản hệ điều hành phù hợp, mã hóa ổ đĩa hoặc có công cụ bảo vệ đang hoạt động. Chọn các điều kiện có thể kiểm tra bằng tín hiệu đáng tin.

Nếu thiết bị không đạt yêu cầu, có thể giới hạn quyền ở trang khắc phục hoặc yêu cầu xử lý trước khi mở dữ liệu nhạy cảm. Thử quy trình với người dùng thật để biết họ có thể tự khôi phục quyền khi thiết bị đã đạt yêu cầu hay không.

### 4.5 Phân đoạn và truy cập ứng dụng

Phân đoạn mạng giới hạn đường kết nối giữa các vùng hoặc nhóm tài nguyên. Chính sách theo ứng dụng áp dụng thêm ở từng dịch vụ. Hai lớp bổ sung cho nhau nếu vị trí trong một vùng vẫn cần đi kèm quyền phù hợp.

Khi chọn ZTNA, hãy ghi rõ ứng dụng dùng giao thức nào, máy khách có cài được phần mềm kết nối không và connector hoặc proxy sẽ nằm ở đâu. Web, SSH và tích hợp máy với máy có thể cần điểm thực thi khác nhau. Với từng đường, xác định chủ thể, chính sách và nơi thực thi.

### 4.6 PKI và bảo vệ đường truyền

PKI liên kết danh tính với khóa công khai để các thành phần dùng chứng thư có thể xác minh nhau [20]. Đội vận hành vẫn phải bảo vệ khóa riêng, quản lý thời hạn, cấp lại chứng thư và kiểm soát CA. Nếu CA hoặc khóa quản trị bị chiếm, những kết nối dựa vào chứng thư đó cũng có thể bị ảnh hưởng.

Ghi rõ mã hóa bắt đầu và kết thúc ở đâu. Khi TLS kết thúc ở proxy, đoạn tới máy chủ ứng dụng cần được xem xét riêng. Dữ liệu lưu trữ cũng cần biện pháp riêng. Với mỗi đoạn, ghi giao thức, ai giữ khóa và bên nào đọc được dữ liệu sau giải mã.

### 4.7 Quan sát và phản ứng với sự cố

Nhật ký nên ghi được ai làm gì với tài nguyên nào, vào lúc nào và hệ thống quyết định ra sao [21]. Một dòng “kết nối thất bại” khó phân biệt lỗi mạng với quyết định từ chối. Đồng bộ đồng hồ và dùng mã sự kiện giúp đối chiếu các bản ghi từ nhiều thành phần.

Khi có sự cố, nhóm có thể thu hồi quyền, vô hiệu hóa thông tin xác thực, cô lập thiết bị hoặc yêu cầu xác minh lại. Với mỗi biện pháp, quy định ai bị ảnh hưởng và cách phục hồi nếu cảnh báo sai. Nếu phản ứng được tự động hóa, một chính sách sai có thể làm gián đoạn nhiều người cùng lúc.

### 4.8 Bảo vệ dữ liệu và phân quyền nghiệp vụ

Quyền kết nối đưa người dùng tới ứng dụng. Ứng dụng vẫn phải kiểm tra họ được thao tác trên dữ liệu nào, có được xuất dữ liệu không và cần ghi lại thao tác nào. Ví dụ, quyền mở cổng nhân sự không mặc nhiên cho phép một nhân viên xem hồ sơ của tất cả đồng nghiệp.

Lab OpenZiti chủ yếu trả lời câu hỏi ai kết nối được tới ứng dụng. Muốn biết người đó được thực hiện thao tác nào và dữ liệu được bảo vệ ra sao, cần thêm chức năng cùng các phép thử ở lớp ứng dụng.

### 4.9 Chức năng và lợi ích khi áp dụng

CISA xem xét năm trụ cột, bao gồm danh tính, thiết bị, mạng, ứng dụng và workload, và dữ liệu. Quan sát, tự động hóa và quản trị hỗ trợ các trụ cột này [2]. Bảng 7 giải thích mỗi chức năng áp dụng thế nào cho ứng dụng nội bộ và gợi ý cách đo lợi ích trong môi trường sử dụng.

Bảng 7. Chức năng, cơ chế và lợi ích của Zero Trust.

| Chức năng | Cơ chế trong hệ thống | Lợi ích và cách quan sát |
|---|---|---|
| Xác minh chủ thể và thiết bị | IdP xác thực người dùng. MFA bổ sung yếu tố xác thực, MDM/EDR cung cấp trạng thái thiết bị. Workload có danh tính riêng. | Giảm phụ thuộc vào mật khẩu và vị trí mạng. Đo tỷ lệ yêu cầu từ thiết bị không đạt chuẩn bị chặn. |
| Phân quyền theo tài nguyên | Chính sách xét vai trò, tài nguyên, hành động và ngữ cảnh. Quyền đặc biệt có thời hạn. | Thu hẹp số tài nguyên một danh tính có thể dùng. Kiểm tra số dịch vụ có thể tiếp cận bằng tài khoản thí điểm. |
| Giới hạn đường kết nối | Gateway hoặc connector đưa lưu lượng đến đúng dịch vụ. Firewall và phân đoạn mạng giới hạn đường trực tiếp. | Thu hẹp bề mặt tiếp cận backend và số đường di chuyển ngang. Đếm số đường vào trực tiếp trước và sau chuyển đổi. |
| Đánh giá lại và thu hồi | Khi nhóm quyền, trạng thái thiết bị hoặc rủi ro thay đổi, hệ thống cập nhật quyết định cho phiên mới và xử lý phiên đang mở theo chính sách. | Rút ngắn thời gian còn truy cập được. Đo thời điểm yêu cầu mới bị chặn và theo dõi riêng phiên đang mở. |
| Bảo vệ ứng dụng và dữ liệu | Ứng dụng kiểm quyền API và bản ghi. TLS, phân loại dữ liệu, mã hóa lưu trữ và DLP được áp dụng theo rủi ro. | Hạn chế đọc, sửa hoặc xuất dữ liệu ngoài nhiệm vụ. Kiểm thử theo vai trò và loại thao tác dữ liệu. |
| Quan sát và quản trị | Ghi lại quyết định, thay đổi chính sách và lỗi. Tập trung nhật ký, giao người phụ trách và rà quyền. | Đối chiếu ai đã vào tài nguyên nào và theo phiên bản chính sách nào. Đo mức đầy đủ của nhật ký và thời gian điều tra. |

Chính sách chỉ bảo vệ luồng đi qua điểm thực thi. Nếu còn đường trực tiếp tới backend, cần kiểm tra đường đó riêng. Khi tài khoản bị chiếm, quyền tối thiểu giúp giới hạn tài nguyên bị ảnh hưởng và đội vận hành vẫn cần phát hiện rủi ro, kiểm soát hành động bên trong ứng dụng và thu hồi quyền. Về vận hành, cần tính đến công tích hợp, nguy cơ chặn nhầm và sự phụ thuộc vào IdP, PEP và đường truyền [1], [17].

## Chương 5. Khảo sát các giải pháp

### 5.1 Tiêu chí khảo sát

Nhóm so sánh cách các giải pháp kết nối ứng dụng riêng, dùng hệ thống danh tính và đặt thành phần kết nối. Thông tin sản phẩm lấy từ tài liệu chính thức được đối chiếu ngày 28/11/2026. Khả năng sử dụng còn tùy phiên bản, giấy phép, hệ điều hành và cách triển khai. Nhóm chưa thử các sản phẩm thương mại.

### 5.2 Microsoft

Microsoft Entra Private Access thuộc Global Secure Access và áp dụng kiểm soát theo ứng dụng khi truy cập tài nguyên riêng [7]. Với tổ chức đã dùng Entra, câu hỏi thực tế là có thể dùng lại danh tính hiện có đến đâu và ai sẽ quản lý chính sách truy cập.

### 5.3 Zscaler

Zscaler Private Access dùng service edge và app connector để kết nối người dùng với ứng dụng riêng [8]. Cần xem quyền được cấp đến từng ứng dụng hay cả một dải mạng, connector nằm ở đâu, luồng phụ thuộc vào dịch vụ nào và đội vận hành quan sát được gì.

### 5.4 Cloudflare

Cloudflare Access dùng chính sách để kiểm soát truy cập ứng dụng nội bộ và có thể kết nối đến ứng dụng qua tunnel. Với các ứng dụng web phù hợp, tài liệu hướng dẫn cách truy cập bằng trình duyệt [9]. Khi so sánh với OpenZiti, cần đối chiếu đúng loại ứng dụng, giao thức và yêu cầu đối với máy khách.

### 5.5 Palo Alto Networks

Prisma Access dùng ZTNA Connector để kết nối đến ứng dụng riêng [10]. Khi khảo sát, nhóm xem connector đặt ở đâu, đi đến backend qua đường nào và quản lý chính sách thế nào. Tài liệu hãng cho biết cách bố trí các thành phần trong kiến trúc công bố.

### 5.6 Cisco

Theo tài liệu của Cisco, Secure Access hỗ trợ truy cập tới từng ứng dụng riêng, với lựa chọn thực thi trên đám mây hoặc tại chỗ tùy thiết kế [11]. Trước khi chọn, cần kiểm tra phần mềm máy khách và nguồn danh tính có tương thích với hạ tầng hiện tại không.

### 5.7 Fortinet

Tài liệu FortiSASE 23.3.16 mô tả đường truy cập tới ứng dụng TCP riêng qua FortiGate ZTNA access proxy. Thiết kế dùng FortiClient và có thể xét trạng thái thiết bị [12]. Ví dụ này thuộc phiên bản tài liệu đã khảo sát. Nơi lưu lượng đi qua phụ thuộc vào chế độ triển khai.

### 5.8 Tổng hợp theo nhu cầu triển khai

Bảng 8. Đối chiếu các giải pháp hỗ trợ Zero Trust.

| Giải pháp | Hướng tiếp cận được khảo sát | Điểm cần đánh giá |
|---|---|---|
| Microsoft | Danh tính và truy cập ứng dụng riêng | Tích hợp Entra và phạm vi giấy phép |
| Zscaler | Service edge và app connector | Vị trí connector và đường truy cập |
| Cloudflare | Chính sách Access và tunnel | Loại ứng dụng và yêu cầu với máy khách |
| Palo Alto Networks | Prisma Access và ZTNA Connector | Kết nối tới backend và quản lý chính sách |
| Cisco | Secure Access cho ứng dụng riêng | Phần mềm máy khách và vị trí thực thi |
| Fortinet | ZTNA qua access proxy và kiểm tra thiết bị | Mô hình FortiGate và cách kết nối |
| OpenZiti | Truy cập dịch vụ qua overlay theo danh tính | Tự vận hành Controller, Router và PKI |

Nhóm chọn OpenZiti vì có thể quan sát trực tiếp danh tính, dịch vụ và chính sách trong mã lab. Phạm vi so sánh ở đây là cơ chế cấp quyền truy cập ứng dụng.

## Chương 6. Nhu cầu áp dụng và các đánh đổi

### 6.1 Các tình huống áp dụng

Nghiên cứu xét các nhu cầu khác nhau: nhân viên dùng ứng dụng nội bộ từ xa, nhà thầu cần một tài nguyên, nhóm phát triển dùng công cụ riêng và dịch vụ gọi lẫn nhau. Mỗi trường hợp cần chỉ rõ chủ thể và tài nguyên mà chủ thể đó được phép dùng.

Với nhân viên từ xa, xác định tài khoản và thiết bị nào được dùng từng ứng dụng. Với nhà thầu, ghi rõ dự án và ngày hết quyền. Với workload, cần cấp và đổi thông tin xác thực tự động, đồng thời quy định dịch vụ nào được gọi dịch vụ nào. Cách thực thi quyền tối thiểu sẽ khác nhau theo từng nhóm.

### 6.2 Khảo sát thị trường theo nhóm giải pháp

Từ các tài liệu ở Chương 5, nhóm giải pháp theo cách chúng xử lý truy cập: gắn với hệ thống danh tính, dùng dịch vụ bảo mật đám mây, kết hợp kiểm soát mạng và thiết bị, hoặc tự vận hành overlay. Một nền tảng có thể thuộc nhiều nhóm.

Bảng 9. Nhóm giải pháp và nhu cầu triển khai.

| Hướng tiếp cận | Nhu cầu thường được đặt ra | Vấn đề cần khảo sát |
|---|---|---|
| Gắn với hệ thống danh tính | Dùng lại tài khoản và chính sách của tổ chức | Tích hợp và nguồn thuộc tính người dùng |
| Nền tảng đám mây | Kiểm soát truy cập từ nhiều vị trí | Phụ thuộc vào dịch vụ và vị trí thực thi |
| Kết hợp mạng và thiết bị | Xét trạng thái thiết bị khi cấp quyền kết nối | Tương thích và thời điểm cập nhật tín hiệu |
| Tự vận hành overlay | Theo dõi danh tính và dịch vụ | Năng lực vận hành và quản lý khóa |

Khảo sát này mang tính định tính. Nếu bổ sung số liệu doanh thu hoặc tăng trưởng, cần ghi năm gốc, phạm vi địa lý, định nghĩa thị trường và cách ước tính. Các số liệu về ZTNA, SSE, SASE và Zero Trust chỉ so sánh được khi cùng phạm vi.

### 6.3 Lợi ích về kiểm soát quyền

Quyền theo tài nguyên cho phép ghi rõ một người được dùng ứng dụng nào hoặc thực hiện thao tác gì. Khi mỗi quyền có người phụ trách và ngày hết hạn, tổ chức dễ nhận ra quyền nào không còn phục vụ công việc.

Muốn biết thiết kế có hiệu quả hay không, hãy kiểm tra quyền thực tế, các đường kết nối ngoài thiết kế và quyền còn lại sau khi người dùng đổi vai trò. Nghiên cứu chưa đo được mức giảm sự cố.

### 6.4 Lợi ích về giới hạn ảnh hưởng

Khi một danh tính bị chiếm, giới hạn các đường kết nối có thể giảm số tài nguyên mà người dùng danh tính đó tiếp cận được. Phạm vi thiệt hại còn tùy thao tác được phép trong ứng dụng, đặc biệt là xuất dữ liệu và dùng chức năng quản trị.

Nhật ký ghi ai đã dùng quyền nào hỗ trợ rà soát và điều tra. Các bản ghi cần đầy đủ, dùng mốc thời gian nhất quán và được bảo vệ khỏi sửa hoặc xóa trái phép. Nếu không liên kết được các sự kiện, thêm nhiều bản ghi cũng khó làm rõ nguyên nhân.

### 6.5 Chi phí và rào cản

Chi phí triển khai gồm kiểm kê tài nguyên, rà quyền, tích hợp hệ thống danh tính và thiết bị, vận hành điểm thực thi và hỗ trợ người dùng. Giải pháp thương mại còn có chi phí giấy phép. Với hệ thống tự vận hành, đội kỹ thuật phải tự đảm nhận nhiều việc bảo trì hơn.

Ứng dụng cũ, giao thức không tương thích, tài khoản dùng chung và tài nguyên chưa có người phụ trách đều có thể làm chậm triển khai. Nếu cần ngoại lệ để duy trì công việc, hãy giới hạn phạm vi và đặt thời hạn. Ngoại lệ kéo dài dễ trở thành đường truy cập mặc định.

### 6.6 Đánh đổi bảo mật và khả dụng

Bảng 10. Đánh đổi giữa bảo mật và khả dụng.

| Đánh đổi | Rủi ro | Biện pháp thiết kế cần xem xét |
|---|---|---|
| Tập trung quyết định | Phụ thuộc control plane | Tính sẵn sàng và kiểm thử khôi phục |
| Điều kiện truy cập chặt hơn | Chặn nhầm người dùng hợp lệ | Thí điểm, ghi nhật ký và xử lý ngoại lệ |
| Dùng nhiều nguồn tín hiệu | Dữ liệu thiếu hoặc quá cũ | Chỉ định người phụ trách và thời hạn của tín hiệu |
| Giới hạn đường kết nối | Gián đoạn ứng dụng cũ | Kiểm kê giao thức và kế hoạch chuyển đổi |
| Tự động phản ứng | Cảnh báo sai có thể ảnh hưởng nhiều người | Giới hạn phạm vi và chuẩn bị cách hoàn tác |

Chọn giải pháp theo rủi ro cụ thể và khả năng vận hành. Với từng cơ chế, xác định vấn đề nó cần giải quyết, ai phụ trách và dữ liệu nào cho thấy nó hoạt động đúng.

### 6.7 Định lượng lợi ích bằng phạm vi quyền và thời gian thu hồi

Trước khi chuyển đổi, liệt kê các dịch vụ mà một danh tính thí điểm có thể kết nối, rồi đánh dấu dịch vụ cần cho công việc. Sau chuyển đổi, dùng danh tính tương đương để thử lại cùng danh sách. Ghi riêng quyền đúng nhu cầu, quyền còn thừa và quyền hợp lệ bị chặn. So sánh này giúp đánh giá liệu phạm vi truy cập có hẹp hơn mà người dùng vẫn làm được việc không. Nếu cần kiểm tra quyền đọc hoặc sửa một bản ghi, phải thử thêm tại ứng dụng.

Để đo bề mặt tiếp cận, đếm số đường vào trực tiếp từ các nguồn đã xác định. Giả sử trước khi chuyển đổi có một đường HTTPS qua gateway, một đường HTTP cũ tới máy chủ và một đường quản trị trong mạng riêng. Sau chuyển đổi, thử hai đường hợp lệ từ đúng nguồn và đối chiếu trạng thái đường HTTP cũ bằng cấu hình cùng kết quả kết nối. Nếu muốn đánh giá khả năng giới hạn lây lan trong hệ thống lớn hơn, cần thử cả các đường giữa workload và tới những tài nguyên ngoài phạm vi quyền [1, 17].

Để đo thời gian thu hồi, ghi lúc nguồn phát hiện thay đổi, lúc chính sách có hiệu lực và lúc máy khách thấy yêu cầu bị chặn. Nếu chậm ở đoạn đầu, xem lại cập nhật nhóm hoặc dữ liệu thiết bị. Nếu chậm ở đoạn sau, kiểm tra chu kỳ cập nhật chính sách, thời hạn phiên và đường điều khiển.

## Chương 7. Lộ trình áp dụng Zero Trust

### 7.1 Tiếp cận theo tài nguyên và rủi ro

Chọn một tài nguyên có người phụ trách, nhu cầu truy cập rõ và phạm vi ảnh hưởng kiểm soát được. Mô tả dữ liệu, người dùng, thao tác, đường kết nối và hậu quả nếu quyền bị lạm dụng. Dùng các thông tin đó để chọn công cụ và thiết kế phép thử.

NIST SP 1800-35 đưa ra các ví dụ triển khai ZTA bằng cách phối hợp nhiều công nghệ cho những nhu cầu cụ thể [17]. Nhóm dùng các ví dụ để xác định thành phần nào cần tích hợp và điều chỉnh theo bối cảnh của cổng nội bộ.

### 7.2 Lập danh mục tài nguyên và đường truy cập

Với mỗi tài nguyên, ghi chủ sở hữu, nhóm người dùng, giao thức, loại dữ liệu, thời gian cần quyền và các đường truy cập hiện có. Kiểm kê cả cổng quản trị, API, các đường trực tiếp và tài khoản dùng chung. Một đường phụ còn mở có thể cho phép đi vòng qua chính sách của đường chính.

### 7.3 Thiết kế chính sách ban đầu

Viết chính sách theo nhu cầu công việc. Ví dụ, đối tác chỉ được đọc tài liệu của dự án khi hợp đồng còn hạn. Quản trị viên chỉ dùng chức năng bảo trì khi yêu cầu đã được duyệt. Hai trường hợp này minh họa cách gắn quyền với chủ thể, hành động và thời hạn.

Trước khi bật chính sách, rà lại điều kiện với chủ tài nguyên và người vận hành. Với quyền khẩn cấp, quy định ai cấp, ai chịu trách nhiệm, khi nào quyền hết hạn và sự kiện nào phải được ghi lại.

### 7.4 Thí điểm và chuyển đổi

Bảng 11. Các bước thí điểm và điều kiện chuyển bước.

| Giai đoạn | Công việc | Điều kiện chuyển bước |
|---|---|---|
| Khảo sát | Lập danh mục tài nguyên và đường truy cập | Có người sở hữu và phạm vi rõ |
| Thiết kế | Mô tả chính sách, tín hiệu và điểm thực thi | Có thể kiểm tra điều kiện cấp quyền |
| Thí điểm | Một ứng dụng, nhóm người dùng giới hạn | Có đối chứng và kế hoạch khôi phục |
| Đánh giá | Đo quyền, vận hành và trải nghiệm | Xử lý lỗi và ngoại lệ quan trọng |
| Mở rộng | Thêm tài nguyên theo mức rủi ro | Có năng lực vận hành và quan sát |
| Duy trì | Rà quyền và cập nhật điều kiện | Có người phụ trách và lịch kiểm tra |

Xác nhận đường mới hoạt động và đã có phương án quay lui trước khi đóng đường đang phục vụ người dùng. Trong thời gian chạy song song, ghi rõ ai còn dùng đường cũ và đường đó có thể làm sai phép đánh giá đường mới thế nào.

### 7.5 Quản trị và phân công trách nhiệm

Chủ ứng dụng mô tả nhu cầu công việc. Nhóm danh tính quản lý tài khoản và thuộc tính, còn nhóm thiết bị chịu trách nhiệm về tín hiệu từ máy người dùng. Nhóm bảo mật và vận hành quản lý chính sách, nhật ký và xử lý sự cố. Một người có thể đảm nhiệm nhiều vai trò, nhưng từng trách nhiệm vẫn cần có người đứng tên.

Lưu cấu hình trước và sau mỗi thay đổi, cùng tên người thực hiện. Với tài nguyên nhạy cảm, tách quyền duyệt hoặc cấp quyền khỏi quyền xóa nhật ký. Bảo vệ bản sao lưu theo mức nhạy cảm của thông tin xác thực và sơ đồ hệ thống bên trong.

### 7.6 Chỉ số theo dõi sau áp dụng

Theo dõi số tài nguyên có người phụ trách, số quyền thừa đã thu hồi, thời gian xử lý quyền, tỷ lệ chặn nhầm và thời gian phát hiện đường truy cập ngoài thiết kế. Với mỗi chỉ số, ghi rõ cách tính, khoảng thời gian và nguồn dữ liệu.

Ghi riêng công tích hợp, vận hành, hỗ trợ người dùng và khôi phục sự cố. Nếu đường vào được kiểm soát tốt hơn nhưng yêu cầu hợp lệ thường xuyên thất bại, cần tìm nguyên nhân và điều chỉnh trước khi mở rộng.

### 7.7 Kiến trúc đích và chính sách cho cổng nội bộ

Phương án dành cho một cổng web phục vụ nhân viên và nhóm vận hành. Yêu cầu đi qua điểm thực thi (PEP), có thể là gateway ZTNA hoặc overlay kết hợp connector. Nhà cung cấp danh tính (IdP) gửi danh tính và nhóm quyền. Nếu thiết bị được quản lý, hệ thống dùng thêm tín hiệu từ MDM hoặc EDR. Thành phần quyết định áp chính sách cho tài nguyên, còn backend chỉ nhận kết nối từ nguồn đã duyệt. Với dữ liệu nhạy cảm, duy trì TLS tới backend và kiểm quyền thao tác ngay trong ứng dụng [1], [2], [17].

![Kiến trúc đề xuất cho cổng nội bộ doanh nghiệp](assets/zero_trust_enterprise.png)

Hình 2. Kiến trúc doanh nghiệp đề xuất. Đường dữ liệu qua PEP và connector. IdP, trạng thái thiết bị và chính sách tham gia quyết định, còn sự kiện được chuyển về hệ thống log tập trung.

Chủ ứng dụng xác định người dùng, thao tác được phép và mức nhạy cảm của dữ liệu. Nhóm IAM quản lý danh tính, nhóm và vòng đời quyền. Nhóm mạng vận hành PEP, connector và firewall. Đội ứng dụng kiểm tra quyền trên API và từng bản ghi. Khi có sự cố, nhóm an ninh đối chiếu nhật ký, điều tra và thu hồi quyền. Mỗi chính sách cần có người phụ trách, lý do tồn tại, ngày rà soát và quy trình thay đổi.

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
| 1. Kiểm kê và đo hiện trạng | Ghi tên miền, đường vào, API, webhook, tài khoản dịch vụ, đường quản trị và phụ thuộc DNS hoặc cơ sở dữ liệu. Đo tỷ lệ lỗi và độ trễ. | Sơ đồ hiện trạng, chủ sở hữu từng luồng, đường trực tiếp và số đo ban đầu. |
| 2. Dựng luồng mới | Tạo nhóm IdP và quyền quản trị riêng. Cấu hình PEP, connector, chứng chỉ và chính sách. Bật nhật ký và sao lưu cấu hình. | Một luồng hoạt động trong môi trường thử. Quyền kết nối và quyền nghiệp vụ có hồ sơ riêng. |
| 3. Thí điểm có đối chứng | Thử với người đúng nhóm, sai nhóm, thiết bị không đạt chuẩn và các tình huống mất IdP hoặc connector, thu hồi quyền. So sánh tỷ lệ lỗi, p95 và thời gian hỗ trợ. | Kết quả theo nhóm, danh sách lỗi và quyết định có chuyển đợt tiếp theo hay chưa. |
| 4. Chuyển lưu lượng | Chuyển theo nhóm, kiểm tra DNS và tích hợp, rồi đóng đường trực tiếp từ nguồn thông thường. Thử lại từ mạng người dùng và mạng vận hành. | Backend chỉ nhận nguồn đã duyệt. Phương án quay lui có người phê duyệt, giới hạn nguồn và thời hạn. |
| 5. Vận hành | Quản lý thay đổi nhóm, thu hồi quyền, gia hạn chứng chỉ và theo dõi connector. Thử khôi phục, chuyển dự phòng và rà soát ngoại lệ. | Bảng theo dõi sự kiện, quy trình ứng cứu và bằng chứng có thể kiểm tra lại. |

Với dịch vụ cần khả dụng cao, đặt PEP và connector ở các miền lỗi khác nhau, thử chuyển dự phòng và kiểm tra chính sách còn đồng bộ. Quy định cách xử lý khi tín hiệu thiết bị quá cũ hoặc IdP gián đoạn. Giao diện quản trị nhạy cảm nên từ chối khi hệ thống chưa xác minh được điều kiện. Quyền khẩn cấp dùng tài khoản riêng, được theo dõi và thu hồi sau khi dùng. Khi quay lui, giới hạn nguồn và thời gian mở lại đường cũ [17].

Trước tiên, chuyển một nhóm thí điểm sang tên miền mới rồi thử đăng nhập, tải tệp và các API mà trình duyệt dùng. Chủ ứng dụng xác nhận tích hợp máy với máy vẫn có đường riêng. Sau khi chuyển hết nhóm, đội mạng cập nhật firewall để backend chỉ nhận nguồn connector và đường quản trị đã duyệt. Thử lại đường qua PEP và đường trực tiếp cũ. Nếu nhiều yêu cầu hợp lệ bị lỗi hoặc tích hợp quan trọng bị gián đoạn, dừng đợt chuyển và dùng cấu hình quay lui đã duyệt. Khi đã khắc phục, kiểm tra lại các đường trực tiếp trước khi tiếp tục.

Sau chuyển đổi, theo dõi tỷ lệ lỗi của yêu cầu hợp lệ, độ trễ p95, tỷ lệ quyết định có đủ nhật ký và thời gian thu hồi. Giữ cùng phương pháp khi so sánh độ trễ. Với thu hồi, tính từ lúc hệ thống ghi nhận thay đổi đến lần đầu yêu cầu mới bị chặn. Ghi riêng hành vi của phiên đang mở nếu có thử.

### 7.9 Đường truy cập và các tích hợp

Cổng nội bộ có ba đường truy cập cần xét riêng. Trình duyệt nhân viên đi qua PEP để kiểm tra nhóm và trạng thái thiết bị. Quản trị viên dùng điểm thực thi áp quyền riêng có thời hạn. Tiến trình tích hợp dùng danh tính workload và chỉ đến API hoặc cổng cần thiết. Dù cùng đến một máy chủ, từng luồng có điều kiện xác thực, đường mạng và phạm vi dữ liệu riêng [1, 16, 17].

Nếu ứng dụng dùng nhiều tên miền, kiểm kê cả các địa chỉ trình duyệt gọi gián tiếp, URI chuyển hướng của IdP, API tải tệp và callback. Thử chứng chỉ TLS, cookie và chuyển hướng đăng nhập từ mạng người dùng sẽ sử dụng. Chỉ công bố tên miền sau khi xác nhận luồng đi đúng PEP và các phụ thuộc hoạt động. Backend cần xác thực nguồn kết nối hoặc thông tin xác thực của connector. Nếu dùng proxy, ứng dụng chỉ tin header nhận diện người dùng từ proxy đã duyệt.

Nhóm Portal Users có thể được mở phiên đến cổng. Ứng dụng quyết định riêng ai được đọc, sửa hoặc xuất từng hồ sơ. Ví dụ, nhân viên phòng A có thể đến cổng và đọc hồ sơ của phòng A. Hãy dùng cùng danh tính để thử đọc hồ sơ phòng B và xác nhận giới hạn dữ liệu. Nếu hai lớp quyền được cấu hình ở hai hệ thống, chỉ định người rà soát sai lệch mỗi khi người dùng đổi vai trò.

### 7.10 Vận hành chính sách, tín hiệu và sự cố

Mỗi thay đổi chính sách nên có lý do, phạm vi, phép thử đối chứng, người phê duyệt, lịch áp dụng và cách quay lui. Ghi ngày hết hạn ngay khi cấp quyền tạm. Khi sửa chính sách theo nhóm, so sánh những danh tính được chọn trước và sau thay đổi. Sau khi bật, thử một trường hợp được phép, một trường hợp bị từ chối và một tích hợp quan trọng. Ghi thời gian, danh tính, tài nguyên, kết quả, lý do và phiên bản chính sách để đối chiếu với nhật ký ứng dụng [1, 2, 17].

Khi hệ thống báo thiết bị không đạt điều kiện, nhóm thiết bị xác nhận tín hiệu còn mới và đáng tin. Nhóm IAM hoặc nhóm an ninh có thể thu hồi quyền tại PEP hoặc yêu cầu xác minh lại theo quy trình. Đội vận hành thử cả kết nối mới và phiên đang mở, rồi ghi thời điểm quyền được khôi phục. Nếu nguồn tín hiệu lỗi diện rộng, cần phân biệt thiếu dữ liệu với thiết bị thực sự không đạt. Chính sách nên quy định tín hiệu có hiệu lực bao lâu và người dùng chuyển sang kênh khắc phục nào.

Để thử khả dụng, ngắt một connector, xác nhận đường dự phòng, thử khôi phục chính sách từ bản sao lưu và đối chiếu nhật ký. Với cổng quan trọng, theo dõi lỗi kết nối và số lượt chặn nhầm ở mỗi đợt. Chỉ mở rộng khi cả kiểm soát bảo mật và các thao tác công việc chính đều đạt trong phạm vi đã thử.

### 7.11 Tình huống chuyển đổi cổng hồ sơ nội bộ

Giả sử cổng hồ sơ có ba luồng. Nhân viên dùng trình duyệt để xem và cập nhật hồ sơ của phòng ban. Nhân sự hỗ trợ dùng giao diện quản trị để xử lý sự cố. Một tiến trình đồng bộ dùng danh tính dịch vụ để gọi API định kỳ. Hiện cả ba có thể đi vào cùng một địa chỉ nội bộ. Phương án mới đưa trình duyệt qua gateway ZTNA, áp phê duyệt có thời hạn cho đường quản trị và chỉ cho tiến trình đồng bộ gọi đúng API cần dùng. Ứng dụng vẫn kiểm quyền trên dữ liệu theo phòng ban và thao tác.

Đợt đầu nên gồm người làm việc tại văn phòng và từ xa. Thử đăng nhập, mở danh sách, đọc hồ sơ của nhóm và thử một thao tác ngoài phạm vi quyền. Kiểm tra cả tác vụ đồng bộ định kỳ. Nếu qua được gateway mà vẫn đọc được hồ sơ của phòng ban khác, hãy sửa quyền trong ứng dụng. Nếu cả nhóm mất truy cập ngay sau khi đổi DNS, kiểm tra kết nối và chứng chỉ trước khi sửa chính sách quyền.

Trước đợt chuyển chính, lưu cấu hình cũ và xác định ai được phép quay lui. Chuyển nhóm đã thử sang đường mới, theo dõi từng luồng và chỉ đóng đường trực tiếp khi các phụ thuộc vẫn hoạt động. Sau đó kiểm tra bốn trường hợp: người đúng nhóm, người ngoài nhóm, kết nối trực tiếp từ mạng người dùng và kết nối quản trị qua đường riêng. Nếu một luồng quan trọng gặp lỗi, phục hồi phần cấu hình liên quan, đặt hạn cho ngoại lệ và theo dõi nhật ký đến khi xử lý xong.

Bảng 14. Chẩn đoán sự cố trong đợt chuyển đổi.

| Sự cố trong đợt chuyển | Bằng chứng phân biệt | Hành động vận hành |
|---|---|---|
| Người dùng đến sai địa chỉ | Bản ghi phân giải và đường kết nối khác cấu hình đích | Sửa phân giải hoặc điều hướng. Kiểm tra lại từ đúng nhóm trước khi mở rộng. |
| Người dùng đúng nhóm bị từ chối | Có sự kiện đến PEP nhưng thuộc tính nhóm hoặc thiết bị thiếu | Đối chiếu IdP và nguồn thiết bị. Xác định sai lệch rồi áp dụng lại chính sách. |
| Gateway cho phép nhưng ứng dụng báo lỗi | Có quyết định cho phép và lỗi tại backend hoặc API | Xem nhật ký ứng dụng, chứng chỉ và kết nối connector. Thử lại thao tác bị lỗi. |
| Đồng bộ định kỳ gián đoạn | Danh tính dịch vụ không mở được phiên hoặc API trả lỗi | Kiểm tra danh tính và địa chỉ đích. Chỉ khôi phục kết nối cần cho tác vụ. |

## Chương 8. Minh họa kiểm soát truy cập bằng OpenZiti

### 8.1 Mục đích minh họa

Lab kiểm tra một tình huống ZTNA: hai danh tính hợp lệ yêu cầu cùng một dịch vụ nhưng có quyền khác nhau. Cấu hình cấp Dial cho Alice, không cấp Dial cho Bob và giữ cổng HTTP của Nginx trong mạng Docker.

### 8.2 Kiến trúc và ranh giới

Lab gồm một máy ảo Linux chạy Docker Compose và một máy Windows chạy Ziti Desktop Edge. Quickstart trên VM chạy Controller, Ziti Administration Console (ZAC) và Edge Router có tunneler. Máy Windows dùng TCP/1280 để kết nối Controller và TCP/3022 để đến Edge Router. Router chuyển tiếp đến Nginx qua mạng Docker. Nginx dùng HTTP trên TCP/80 nội bộ và cổng này không được mở ra máy chủ. Đoạn HTTP cuối cần được xem xét riêng khi đánh giá bảo vệ đường truyền [24], [25], [26], [14], [22].

![Topology OpenZiti trên Linux VM và Windows client](assets/openziti_lab_deployment.png)

Hình 3. Topology dựng từ cấu hình lab. TCP 1280 và TCP 3022 phục vụ OpenZiti. TCP 80 của Nginx nằm trong mạng Docker [14].

Controller quản lý danh tính, chính sách và thông tin dịch vụ. Desktop Edge và Router thiết lập rồi thực thi đường kết nối, tương ứng với các vai trò ở Chương 3. Đường từ Router đến Nginx nằm trong mạng Docker bridge của VM. Bản thân VM và các container cùng mạng vẫn ở gần backend, nên cần đối chiếu cấu hình mạng với phép thử kết nối trước khi kết luận về khả năng tiếp cận trực tiếp [14, 22, 26].

### 8.3 Các đối tượng chính sách

Bảng 15. Đối tượng chính sách trong lab OpenZiti.

| Đối tượng | Cấu hình trong minh họa | Ý nghĩa bảo mật |
|---|---|---|
| alice-lab | Vai trò demo-allowed | Danh tính được cấp Dial |
| bob-lab | Vai trò demo-denied | Danh tính đối chứng thiếu Dial |
| portal-zt | Dịch vụ ứng dụng | Tài nguyên được áp quyền kết nối |
| portal-dial | Chọn demo-allowed | Quy định ai được dùng dịch vụ |
| portal-bind | Chọn demo-host | Quy định ai được cung cấp dịch vụ |
| portal-intercept | portal.ziti.internal TCP 80 | Địa chỉ và cổng mà máy khách yêu cầu |
| portal-host | zt-demo-web TCP 80 | Đích mà Router chuyển tiếp tới |

Danh tính được chọn qua bộ lọc vai trò, còn chính sách router ảnh hưởng đến đường đến dịch vụ [6]. Khi kiểm tra, xem toàn bộ quyền có hiệu lực. Một chính sách riêng lẻ có thể không phản ánh hết các quyền đã cấp.

### 8.4 Chuỗi kiểm chứng

Trước tiên, xác nhận Nginx hoạt động trong mạng Docker và không có cổng được mở ra máy chủ. Kiểm tra quyền bằng policy advisor, rồi thử lần lượt với Alice và Bob. Sau đó giữ Alice đang bật, gỡ chính sách portal-dial, thử yêu cầu mới và kiểm tra lại sau khi khôi phục. Gỡ chính sách thu hồi quyền của mọi danh tính mà chính sách đó cấp quyền.

Dùng lần truy cập thành công của Alice trên cùng hạ tầng để đối chiếu với lỗi của Bob. Khi thử thu hồi, tạo yêu cầu mới và ghi riêng tình trạng của kết nối đã mở nếu có quan sát. Phụ lục A tóm tắt bằng chứng. Runbook ghi các bước thao tác.

### 8.5 Phạm vi kiểm chứng Portal

Nhóm đã chạy lab Portal trên Kali và Windows. Chương 9 ghi kết quả kiểm tra quyền Dial, đường tới backend và yêu cầu mới sau khi đổi chính sách [27].

### 8.6 Các chức năng Zero Trust được tái hiện

Bảng 16. Đối chiếu chức năng Zero Trust với phạm vi lab.

| Chức năng Zero Trust | Lab tái hiện đến đâu | Phạm vi diễn giải |
|---|---|---|
| Xác minh danh tính | Đăng ký Alice và Bob bằng thông tin xác thực OpenZiti. | Minh họa xác thực danh tính kết nối. MFA và trạng thái thiết bị chưa được thử. |
| Quyền tối thiểu và mặc định từ chối | Alice có Dial, Router có Bind. Bob có danh tính nhưng thiếu Dial. | Kiểm tra quyền vào một dịch vụ. Quyền API và quyền dữ liệu thuộc lớp ứng dụng. |
| Giới hạn đường truy cập | Nginx nằm trong mạng Docker. Luồng đã được cấp quyền đi qua overlay. | Đối chiếu với đường trực tiếp tới TCP/80. Chưa đo khả năng hạn chế di chuyển ngang giữa nhiều vùng. |
| Thu hồi theo thay đổi chính sách | Quản trị viên gỡ rồi cấp lại portal-dial. | Kiểm tra yêu cầu mới. Chưa thử phiên đang mở hoặc thay đổi quyền tự động theo rủi ro. |
| Quan sát | Đối chiếu policy advisor, trạng thái máy khách, nhật ký và kết quả kết nối. | Chưa đánh giá tương quan sự kiện trên SIEM, điều tra tập trung hay thời gian phản ứng. |
| Bảo vệ dữ liệu và khả dụng | Backend HTTP trong mạng Docker. Một VM chứa control plane và router. | Chưa đánh giá DLP, mã hóa ở lớp lưu trữ, TLS tới Nginx, dự phòng hoặc phục hồi dịch vụ. |

### 8.7 Quy trình tái lập lab và kiểm tra sau từng bước

Cài Docker Engine, Docker Compose plugin, Git và curl trên VM Linux. Chọn địa chỉ IP hoặc tên DNS mà máy Windows truy cập được. Kiểm tra TCP/1280 và TCP/3022 chưa bị dịch vụ khác chiếm. Nếu VM nằm sau NAT, cấu hình đường tới hai cổng trong mạng lab. Chạy các lệnh sau từ thư mục gốc của kho mã [13, 14].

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

Nếu chưa có lab.env, lần chạy đầu tạo tệp này. Kiểm tra địa chỉ quảng bá rồi chạy lại để dựng quickstart, backend, danh tính và chính sách. Ghi trạng thái container, chụp màn hình ZAC và thử HTTP từ mạng Docker. Lệnh docker port phải trả về rỗng cho backend. Nếu quickstart đã chạy và đang dùng các cổng cần thiết, chỉ chạy lại script kiểm tra. Ghi phiên bản Docker, OpenZiti và image digest để có thể tái lập đúng cấu hình.

Khi PowerShell hỏi, nhập IP hoặc tên DNS của VM. Hai lệnh đầu kiểm tra đường đến Controller và Edge Router. Lệnh cuối kiểm tra TCP/80 trên VM. Đối chiếu kết quả cổng 80 với PortBindings và một lần truy cập HTTP thành công trong mạng Docker để xác định backend có thực sự bị tách khỏi đường trực tiếp hay không.

```powershell
$LabVm = Read-Host 'IP hoặc DNS của Linux VM'
Test-NetConnection $LabVm -Port 1280
Test-NetConnection $LabVm -Port 3022
Test-NetConnection $LabVm -Port 80
```

Chuyển JWT qua kênh riêng, đăng ký hai danh tính trong Ziti Desktop Edge rồi xóa bản sao token. Mỗi lần thử chỉ bật một danh tính. Bật Alice, gửi yêu cầu HTTP mới tới Portal và ghi mã phản hồi. Sau đó tắt Alice, bật Bob, xác nhận máy khách kết nối Controller và gửi lại yêu cầu. Giữ nguyên máy, URL và đường mạng. Để Desktop Edge phân giải tên Portal, không thêm bản ghi hosts. Đối chiếu kết quả Bob với lần Alice thành công và quyền trong policy advisor [14, 24, 25].

```powershell
curl.exe --max-time 15 --head http://portal.ziti.internal/
```

Bật lại Alice và xác nhận Portal mở được trước khi chạy revoke trên VM. Khi policy đã đổi, gửi yêu cầu mới từ Windows. Tiếp theo chạy restore và thử lại. Nếu vẫn lỗi sau khi khôi phục, kiểm tra Alice đang bật, quyền Dial đã trở lại và Router còn kết nối được Nginx. Ghi mã phản hồi hoặc lỗi thực tế để xác định nguyên nhân.

```bash
bash lab/openziti/scripts/04-policy-toggle.sh revoke
# Tạo một yêu cầu mới từ Alice và ghi nhận kết quả trước khi restore
bash lab/openziti/scripts/04-policy-toggle.sh restore
# Tạo một yêu cầu mới từ Alice và xác nhận truy cập được khôi phục
bash lab/openziti/scripts/05-collect-evidence.sh
```

Đối chiếu kết quả và nhật ký với danh sách phép thử ở Phụ lục A. Hình 1–3 mô tả thiết kế. Ma trận kiểm thử ghi đường dẫn đến ảnh và nhật ký của lần chạy [27].

### 8.8 Đường truy cập của Alice và Bob

Khi Alice có Dial trên portal-zt, Desktop Edge nhận cấu hình để bắt kết nối tới portal.ziti.internal trên TCP/80. Yêu cầu từ trình duyệt đi qua OpenZiti. Edge Router có Bind dùng portal-host để chuyển yêu cầu đến Nginx trong mạng Docker bridge. Phản hồi HTTP thành công xác nhận đường đi hoạt động cho yêu cầu đó. Dùng thêm policy advisor và trạng thái máy khách để xác nhận danh tính và dịch vụ đang dùng [14, 25, 26].

Bob dùng cùng máy Windows và Controller. Hãy xác nhận máy khách của Bob kết nối được Controller và kiểm tra quyền portal-zt trong policy advisor. Khi chỉ bật Bob, ghi thời điểm và loại lỗi. Nếu Desktop Edge không có cấu hình dịch vụ cho Bob, lỗi có thể xuất hiện ngay lúc phân giải tên. Nếu tên đã phân giải mà vẫn lỗi, kiểm tra cache và danh tính đang bật. Thử lại Alice trên cùng hạ tầng để xác nhận backend và overlay còn hoạt động.

Sau revoke, giữ Alice, URL và đường mạng rồi tạo một kết nối mới. Đối chiếu kết quả với thời điểm policy đổi. Nếu vẫn truy cập được, kiểm tra máy khách có dùng lại kết nối cũ không và có chính sách Dial khác không. Sau restore, đối chiếu advisor và trạng thái máy khách. Ba mốc trước khi gỡ quyền, sau khi gỡ và sau khi cấp lại giúp cô lập tác động của chính sách.

Bảng 17. Điểm quan sát và bằng chứng trong lab.

| Điểm quan sát | Dữ liệu cần ghi | Kết luận trong phạm vi dữ liệu |
|---|---|---|
| Desktop Edge | Danh tính đang bật, trạng thái Controller, thời điểm | Cho biết danh tính đang dùng và máy khách có đến được control plane không. |
| Policy advisor và chính sách | Dịch vụ, quyền Dial và Bind có hiệu lực, thay đổi quyền | Cho biết ai được dùng và ai được cung cấp dịch vụ. |
| Máy khách HTTP | URL, mã HTTP hoặc loại lỗi, lần thử mới | Cho biết kết quả phía máy khách và điểm cần kiểm tra thêm. |
| Docker và Nginx | Kết quả HTTP nội bộ, PortBindings và nhật ký đã lọc | Cho biết backend có hoạt động, cổng nào được mở ra máy chủ và yêu cầu nào đến được Nginx. |

## Chương 9. Kết quả kiểm chứng demo

### 9.1 Kết quả lab Portal

Nhóm chạy lab ngày 08/12/2026 trên một VM Kali dùng OpenZiti v2.0.9 và một máy Windows dùng Ziti Desktop Edge 2.12.0.0. Cả 10 phép thử TC01–TC10 đều đạt. Bảng 18 ghi những kết quả liên quan trực tiếp đến quyền truy cập [27].

Bảng 18. Kết quả truy cập Portal trên Kali và Windows.

| Phép thử | Kết quả quan sát | Ma trận |
|---|---|---|
| Kiểm tra quyền | Alice có Dial. Bob thiếu Dial. Router có Bind. | TC04 |
| Đối chứng Alice và Bob | Alice nhận HTTP 200. Khi chuyển sang Bob, hai yêu cầu lỗi DNS. Bật lại Alice trên cùng hạ tầng thì truy cập được. | TC05–TC06 |
| Đường trực tiếp | Nginx không mở cổng ra VM. Windows không kết nối được TCP/80, nhưng vẫn kết nối được TCP/1280 và TCP/3022. | TC03, TC08 |
| Thu hồi và khôi phục | Giữ Alice đang bật. Sau khi gỡ Dial, hai yêu cầu mới thất bại và Router ghi lỗi thiếu chính sách. Cấp lại quyền cho kết quả HTTP 200. | TC07, TC10 |

### 9.2 Kết luận và phạm vi kiểm chứng

Quyền vào Portal phụ thuộc vào danh tính và Dial Policy. Khi nhóm gỡ quyền, yêu cầu mới của Alice bị chặn dù danh tính vẫn hoạt động. Lab chưa kiểm tra việc ngắt phiên đã mở, MFA hay trạng thái thiết bị.

Nhóm đã thử Ops Console với Controller mô phỏng. Sáu phép thử JIT01–JIT06 cho kịch bản cấp quyền 60 giây vẫn chờ chạy trên hạ tầng thật [27].

## Chương 10. Thảo luận và giới hạn nghiên cứu

### 10.1 Giá trị của cách tiếp cận Zero Trust

Với Zero Trust, câu hỏi khi xét quyền là “ai được làm gì trên tài nguyên này, trong điều kiện nào?”. Cách hỏi đó buộc nhóm ghi rõ căn cứ cấp quyền và ai chịu trách nhiệm vận hành. Khi đối chiếu từng quyền với công việc, quyền thừa dễ lộ ra hơn.

Lợi ích phụ thuộc vào cấu hình và cách vận hành. Một chính sách sai hoặc thông tin xác thực quản trị bị lộ có thể làm mất hiệu quả của các kiểm soát, dù nền tảng có nhiều tính năng.

### 10.2 Trả lời các câu hỏi nghiên cứu

Với RQ1, địa chỉ mạng cho biết vị trí kết nối nhưng chưa cho biết danh tính, trạng thái và nhu cầu sử dụng. Với RQ2, tách quyết định, điều phối và thực thi giúp xác định nơi mỗi kiểm soát được áp dụng. RQ3 cho thấy cần phối hợp kiểm soát danh tính, thiết bị, đường truy cập, dữ liệu và nhật ký.

Với RQ4, quyền theo tài nguyên có thể thu hẹp phạm vi truy cập và giúp giải thích quyết định. Chi phí nằm ở tích hợp, quản lý tín hiệu và duy trì khả dụng. Với RQ5, phép thử Portal cho thấy hai danh tính trên cùng máy có thể nhận hai kết quả khác nhau do quyền với dịch vụ khác nhau [27].

### 10.3 Hạn chế của nghiên cứu

Nhóm khảo sát các nền tảng thương mại qua tài liệu công bố và chưa thử trực tiếp sáu sản phẩm. Phần thị trường là phân tích định tính. Lộ trình triển khai cổng nội bộ là đề xuất, chưa có dữ liệu dài hạn từ doanh nghiệp.

Lab dùng một VM, một máy Windows và HTTP nội bộ để kiểm tra kết nối. Chưa tích hợp MFA, kiểm tra trạng thái thiết bị, IdP, DLP hoặc SIEM. Kết quả chỉ hỗ trợ kết luận về các quyền và đường truy cập đã thử.

### 10.4 Điều kiện để áp dụng thực tế

Khi triển khai, xác định tài nguyên quan trọng, người phụ trách quyền, nguồn dữ liệu dùng để ra quyết định và cách xử lý sự cố. Kiểm tra đường mới cùng các đường cũ để tìm lối vào còn mở. Rà lại chính sách khi nhân sự, ứng dụng hoặc mức rủi ro thay đổi.

Khi đánh giá khả năng vận hành, hãy đo chất lượng tín hiệu, khả năng xử lý yêu cầu hỗ trợ và thời gian khôi phục. Các yếu tố này ảnh hưởng trực tiếp đến việc chính sách được thực thi ra sao.

### 10.5 Mở rộng kiểm thử từ lab

Trong lab, Alice và Bob dùng cùng máy và cùng dịch vụ nhưng nhận kết quả khác nhau [27]. Với cổng hồ sơ thật, cần thử thêm từng tài nguyên phụ thuộc. Một nhân viên có thể cần API đính kèm trên một tên miền khác mà không cần giao diện quản trị. Phép thử một dịch vụ như Portal chưa cho biết chính sách có cấp thừa quyền trên các đường còn lại hay không.

Phép thử TCP/80 kiểm tra một nguồn, một địa chỉ và một cổng. Môi trường doanh nghiệp có thể có thêm proxy vận hành, địa chỉ nội bộ, đường tới connector và API tích hợp. Lập bảng nguồn và đích được phép rồi kiểm tra từng vùng. Với đường riêng cần giữ, ghi chủ sở hữu và kiểm soát áp dụng. Khi báo cáo bề mặt tiếp cận giảm, chỉ rõ đường nào đã thử và đường nào vẫn phục vụ nghiệp vụ.

Lab chỉ kiểm tra yêu cầu mới của Alice sau khi đổi quyền Dial [27]. Khi áp dụng vào thực tế, cần biết điều gì xảy ra với phiên tải tệp hoặc kết nối API đang mở. Có thể giữ một kết nối cũ, đồng thời gửi loạt yêu cầu mới và ghi thời điểm thay đổi của cả hai. Khi thử kiểm tra thiết bị, giữ nguyên danh tính và chỉ đổi điều kiện thiết bị để xác định tín hiệu nào làm thay đổi quyền.

Dùng mốc thời gian và mã yêu cầu để ghép nhật ký PEP với nhật ký ứng dụng. Khi PEP chặn, việc thiếu mã tương ứng ở ứng dụng hỗ trợ kết luận nếu hệ thống thu log đầy đủ. Khi PEP cho qua mà ứng dụng báo lỗi, mã yêu cầu giúp tìm vấn đề ở ứng dụng hoặc backend. Loại token và dữ liệu nhạy cảm khỏi log dùng để chia sẻ, nhưng giữ đủ điều kiện để người khác tái lập phép thử [1, 2, 17].

## Chương 11. Kết luận và hướng phát triển

### 11.1 Kết luận của nghiên cứu

Một quyết định Zero Trust cần gắn với chủ thể, tài nguyên, hành động và điều kiện truy cập. Trên cổng nội bộ, quyền vào được ứng dụng chỉ là một lớp. Ứng dụng vẫn phải kiểm tra quyền thao tác trên dữ liệu.

Cách triển khai phù hợp là chọn một tài nguyên có nhu cầu rõ, thí điểm trên phạm vi nhỏ rồi dùng kết quả để quyết định có mở rộng không. Khi chọn công cụ, xét cả khả năng tích hợp và công vận hành để biết hạ tầng còn phải đảm nhận phần kiểm soát nào.

Trong lab Portal, Alice truy cập được, Bob thiếu quyền Dial và không truy cập được. Gỡ Dial chặn yêu cầu mới của Alice, còn cấp lại quyền giúp truy cập hoạt động trở lại. Windows cũng không kết nối được trực tiếp tới backend qua cổng TCP/80 trên VM đã thử [27].

### 11.2 Hướng nghiên cứu tiếp theo

Có thể bổ sung IdP, MFA và tín hiệu thiết bị để thử quyết định theo rủi ro. Một phép thử cụ thể là giữ thông tin xác thực hợp lệ, đổi trạng thái thiết bị và quan sát quyền có thay đổi không.

Mở rộng sang nhiều ứng dụng và danh tính workload để kiểm tra quyền giữa các dịch vụ, đồng thời thử quyền trên dữ liệu bên trong ứng dụng. Với khả dụng, kiểm tra hệ thống khôi phục thế nào khi thành phần ra quyết định hoặc thực thi gặp lỗi.

### 11.3 Thứ tự kiểm thử tiếp theo

Ưu tiên chạy Ops Console trên hạ tầng thật. Khi so sánh hiệu năng, dùng cùng máy khách và nội dung phản hồi, rồi ghi số mẫu, trung vị và p95. Khi đo thu hồi, ghi thời điểm đổi policy, lần đầu yêu cầu mới bị chặn và khoảng cách giữa các lần thử. Có thể mở rộng tiếp sang tín hiệu thiết bị, tình huống mất connector và khôi phục Controller.

## Tài liệu tham khảo

Các số trong ngoặc vuông dẫn đến tài liệu kiến trúc, tài liệu kỹ thuật hoặc mã lab trong danh mục dưới đây.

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

[27] Nhóm triển khai ZeroTrust. Ma trận kiểm thử OpenZiti trên Kali và Windows, ngày 08/12/2026, và trạng thái phần mở rộng JIT. https://github.com/ThanhThuw5206/ZeroTrust/blob/2f3d51427130e1bfefbcbe55c13f0144420aed4c/evidence/TEST_MATRIX.md

## Phụ lục A. Phạm vi kiểm chứng của phần minh họa

Bảng A.1. Bằng chứng và tình trạng kiểm chứng.

| Nhóm bằng chứng | Nội dung | Trạng thái |
|---|---|---|
| Hạ tầng | Trạng thái quickstart và ảnh trang đăng nhập ZAC | TC01–TC02 đạt |
| Backend | Ánh xạ cổng và kết quả kết nối trực tiếp TCP/80 | TC03 và TC08 đạt |
| Chính sách | Policy advisor, danh sách danh tính và nhật ký Router | TC04 đạt |
| Đối chứng | Phản hồi HTTP của Alice và lỗi DNS của Bob | TC05–TC06 đạt |
| Thay đổi quyền | Yêu cầu mới sau khi thu hồi và khôi phục | TC07 và TC10 đạt |
| Bằng chứng | Ảnh và nhật ký đã rà thông tin nhạy cảm | TC09 đạt |
| Ops Console | Các phép thử cấp quyền 60 giây và thu hồi tự động | JIT01–JIT06 chưa chạy trên hạ tầng thật |

Ma trận kiểm thử [27] ghi phiên bản, thời điểm chạy và đường dẫn tới bằng chứng. Nhóm giữ các tệp gốc cục bộ. Có thể tái lập theo hướng dẫn trong docs/DEPLOYMENT_RUNBOOK.md.

Với mỗi lần thử bổ sung, ghi thời điểm và múi giờ, phiên bản máy chủ và máy khách, sơ đồ kết nối, danh tính đang bật, chính sách, thao tác và kết quả. Gắn đường dẫn tới ảnh hoặc nhật ký, rồi loại JWT, khóa riêng, thông tin xác thực và mật khẩu trước khi chia sẻ.

## Phụ lục B. Danh mục thuật ngữ

Bảng B.1. Danh mục thuật ngữ và từ viết tắt.

| Thuật ngữ | Giải thích dùng trong báo cáo |
|---|---|
| ZTA | Zero Trust Architecture, kiến trúc Zero Trust |
| ZTNA | Zero Trust Network Access, kiểm soát truy cập tài nguyên qua mạng |
| Identity | Danh tính kỹ thuật biểu diễn một chủ thể |
| Authentication | Xác thực chủ thể |
| Authorization | Quyết định quyền thực hiện hành động |
| Dial | Quyền kết nối đến một dịch vụ OpenZiti |
| Bind | Quyền cung cấp một dịch vụ OpenZiti |
| Enrollment | Đăng ký danh tính và thiết lập thông tin xác thực |
| Overlay | Lớp kết nối logic trên hạ tầng mạng sẵn có |
| Intercept | Bắt và chuyển kết nối ứng dụng theo cấu hình dịch vụ |
| Published port | Cổng container được ánh xạ ra máy chủ |
| PE | Policy Engine, thành phần quyết định chính sách |
| PA | Policy Administrator, thành phần điều phối thực thi quyết định |
| PEP | Policy Enforcement Point, điểm thực thi truy cập |
| ZAC | Ziti Admin Console, giao diện quản trị |
| JWT | JSON Web Token, dùng trong một số luồng xác thực hoặc đăng ký danh tính |
| PKI | Hạ tầng khóa công khai và quản lý chứng thư |
| SSE | Security Service Edge, nhóm dịch vụ bảo mật tại biên |
| SASE | Secure Access Service Edge, mô hình kết hợp kết nối và bảo mật |
