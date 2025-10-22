# PET ADOPTION PLATFORM - PHÂN TÍCH TOÀN DIỆN

---

## I. BUSINESS ANALYSIS (BA)

### 1.1 User Stories

#### **Role: Người cho thú cưng (Pet Giver)**

**US-001: Đăng ký tài khoản**
- Là một người cho thú cưng, tôi muốn đăng ký tài khoản bằng email và mật khẩu để bắt đầu sử dụng nền tảng.
- **Acceptance Criteria:**
  - Có form đăng ký với các trường: email, mật khẩu, xác nhận mật khẩu, tên người dùng
  - Email phải hợp lệ và chưa được đăng ký trước
  - Mật khẩu phải có ít nhất 8 ký tự (chữ hoa, chữ thường, số)
  - Sau đăng ký thành công, hiển thị thông báo xác nhận và chuyển đến trang đăng nhập
  - Hệ thống gửi email xác minh đến địa chỉ email của người dùng

**US-002: Đăng nhập tài khoản**
- Là một người cho thú cưng đã đăng ký, tôi muốn đăng nhập bằng email và mật khẩu để truy cập tài khoản của mình.
- **Acceptance Criteria:**
  - Có form đăng nhập với trường email và mật khẩu
  - Kiểm tra thông tin đăng nhập chính xác
  - Nếu sai, hiển thị thông báo lỗi rõ ràng
  - Nếu đúng, tạo session/token và chuyển đến dashboard
  - Có link "Quên mật khẩu" để khôi phục

**US-003: Cập nhật hồ sơ cá nhân**
- Là một người cho thú cưng, tôi muốn cập nhật thông tin cá nhân như tên, số điện thoại, địa chỉ để hoàn thiện hồ sơ.
- **Acceptance Criteria:**
  - Có trang "Hồ sơ" với các trường có thể chỉnh sửa: tên, số điện thoại, địa chỉ, quận/huyện, thành phố
  - Cho phép tải lên/thay đổi ảnh đại diện
  - Validation địa chỉ hợp lệ
  - Nút "Lưu" để lưu thay đổi
  - Hiển thị thông báo "Lưu thành công"

**US-004: Đăng bài thú cưng cần tìm chủ**
- Là một người cho thú cưng, tôi muốn đăng bài với thông tin chi tiết về thú cưng (tên, tuổi, giống, hình ảnh, mô tả) để tìm người nhận nuôi.
- **Acceptance Criteria:**
  - Có form đăng bài với các trường bắt buộc: tên thú cưng, loại (chó, mèo, thỏ…), giồng loại, tuổi, giới tính
  - Có trường tùy chọn: tình trạng sức khỏe, mô tả chi tiết, vắcxin
  - Cho phép tải lên 3-5 ảnh của thú cưng
  - Tự động ghi lại địa điểm từ hồ sơ của người dùng
  - Nút "Đăng bài" để công khai bài đăng
  - Sau khi đăng, hiển thị bài đăng trong danh sách công khai

**US-005: Chỉnh sửa/Gỡ bài đăng**
- Là một người cho thú cưng, tôi muốn chỉnh sửa hoặc gỡ bài đăng của mình khi thú cưng đã có chủ hoặc cần cập nhật thông tin.
- **Acceptance Criteria:**
  - Bài đăng của chính mình sẽ có nút "Chỉnh sửa" và "Gỡ bài"
  - Chỉnh sửa: cho phép cập nhật các trường thông tin
  - Gỡ bài: xóa bài đăng khỏi danh sách công khai (có thể giữ trong lịch sử)
  - Hiển thị xác nhận trước khi gỡ bài

**US-006: Xem yêu cầu nhận nuôi**
- Là một người cho thú cưng, tôi muốn xem danh sách những người gửi yêu cầu nhận nuôi thú cưng của mình để đánh giá suitability.
- **Acceptance Criteria:**
  - Có danh sách "Yêu cầu nhận nuôi" hiển thị tất cả yêu cầu từ những người nhận nuôi
  - Mỗi yêu cầu hiển thị: tên người nhận nuôi, tuổi, địa chỉ, mô tả lý do, ngày gửi
  - Có nút "Chấp nhận" hoặc "Từ chối"
  - Cho phép trò chuyện với người nhận nuôi trước khi quyết định

**US-007: Trò chuyện với người nhận nuôi**
- Là một người cho thú cưng, tôi muốn trò chuyện realtime với những người quan tâm đến thú cưng của mình để trả lời câu hỏi.
- **Acceptance Criteria:**
  - Có cửa sổ chat realtime
  - Hiển thị tin nhắn từ cả hai phía
  - Tin nhắn được lưu trong lịch sử
  - Thông báo khi có tin nhắn mới
  - Cho phép gửi hình ảnh trong chat

---

#### **Role: Người nhận nuôi (Adopter)**

**US-008: Đăng ký & Đăng nhập tài khoản**
- Giống US-001 và US-002

**US-009: Duyệt danh sách thú cưng**
- Là một người nhận nuôi, tôi muốn xem danh sách các thú cưng đang tìm chủ mới để tìm một con yêu phù hợp.
- **Acceptance Criteria:**
  - Trang chủ hiển thị danh sách thú cưng có phân trang (10-20 bài/trang)
  - Mỗi item hiển thị: ảnh, tên, loại, tuổi, vị trí
  - Có nút "Xem chi tiết" để xem thông tin đầy đủ
  - Bài đăng mới nhất hiển thị trước

**US-010: Tìm kiếm & lọc thú cưng**
- Là một người nhận nuôi, tôi muốn tìm kiếm thú cưng theo loại, khu vực, tuổi để tìm con phù hợp với nhu cầu của mình.
- **Acceptance Criteria:**
  - Có thanh tìm kiếm và bộ lọc (sidebar hoặc dropdown)
  - Bộ lọc bao gồm: loại thú cưng, khu vực, độ tuổi, giới tính
  - Kết quả tìm kiếm cập nhật realtime
  - Hiển thị số lượng kết quả tìm được
  - Có nút "Đặt lại bộ lọc" để xóa tất cả điều kiện

**US-011: Gửi yêu cầu nhận nuôi**
- Là một người nhận nuôi, tôi muốn gửi yêu cầu nhận nuôi kèm theo lý do để chủ nuôi xem xét.
- **Acceptance Criteria:**
  - Trên trang chi tiết thú cưng, có nút "Gửi yêu cầu nhận nuôi"
  - Pop-up/form yêu cầu nhập: lý do muốn nhận nuôi, tình hình gia đình, kinh nghiệm nuôi
  - Nút "Gửi" để gửi yêu cầu
  - Hiển thị thông báo "Yêu cầu đã gửi, chờ chủ nuôi phản hồi"
  - Lưu yêu cầu trong "Lịch sử yêu cầu"

**US-012: Xem trạng thái yêu cầu**
- Là một người nhận nuôi, tôi muốn xem trạng thái của những yêu cầu mình đã gửi để biết chủ nuôi đã phản hồi chưa.
- **Acceptance Criteria:**
  - Có trang "Yêu cầu của tôi" hiển thị danh sách tất cả yêu cầu
  - Mỗi yêu cầu hiển thị: tên thú cưng, chủ nuôi, trạng thái (Đang chờ, Chấp nhận, Từ chối)
  - Trạng thái "Chấp nhận" cho phép trò chuyện và sắp xếp lịch gặp gỡ
  - Nếu bị từ chối, hiển thị thông báo rõ ràng

**US-013: Trò chuyện với người cho nuôi**
- Giống US-007

**US-014: Xem lịch sử nhận nuôi**
- Là một người nhận nuôi, tôi muốn xem lịch sử các thú cưng mình đã nhận nuôi thành công để theo dõi.
- **Acceptance Criteria:**
  - Có trang "Lịch sử nhận nuôi" hiển thị danh sách thú cưng đã nhận
  - Mỗi item hiển thị: tên thú cưng, ảnh, ngày nhận, tình trạng hiện tại
  - Cho phép viết/cập nhật bình luận hoặc chia sẻ hình ảnh "sau khi nhận nuôi"

---

#### **Role: Quản trị viên (Admin)**

**US-015: Duyệt bài đăng**
- Là một quản trị viên, tôi muốn duyệt các bài đăng từ người dùng để đảm bảo chất lượng và tuân thủ quy tắc.
- **Acceptance Criteria:**
  - Có bảng điều khiển (dashboard) hiển thị "Bài đăng chờ duyệt"
  - Mỗi bài đăng hiển thị: tên thú cưng, chủ nuôi, ngày đăng, nội dung
  - Có nút "Chấp nhận" để công khai bài đăng
  - Có nút "Từ chối" kèm theo lý do từ chối
  - Có nút "Xóa" nếu bài đăng vi phạm quy tắc

**US-016: Quản lý tài khoản người dùng**
- Là một quản trị viên, tôi muốn quản lý tài khoản người dùng (khóa, mở khóa, xóa) để kiểm soát hệ thống.
- **Acceptance Criteria:**
  - Có danh sách tất cả người dùng với thông tin: email, tên, vai trò, trạng thái tài khoản
  - Có bộ lọc: theo vai trò, trạng thái, ngày đăng ký
  - Có nút "Khóa tài khoản" / "Mở khóa"
  - Có nút "Xóa tài khoản" (có xác nhận trước)
  - Có tìm kiếm theo email hoặc tên

**US-017: Xử lý báo cáo vi phạm**
- Là một quản trị viên, tôi muốn xem và xử lý báo cáo từ người dùng về các vi phạm (spam, bài đăng không phù hợp) để duy trì môi trường an toàn.
- **Acceptance Criteria:**
  - Có danh sách "Báo cáo" hiển thị tất cả báo cáo từ người dùng
  - Mỗi báo cáo hiển thị: người báo cáo, nội dung bị báo cáo, lý do, ngày báo cáo
  - Có nút "Kiểm tra" để xem chi tiết
  - Có nút "Xóa nội dung" hoặc "Khóa tài khoản người dùng"
  - Có thể thêm ghi chú khi xử lý

**US-018: Xem thống kê hệ thống**
- Là một quản trị viên, tôi muốn xem thống kê hoạt động hệ thống (số người dùng, bài đăng, yêu cầu thành công) để đánh giá hiệu suất.
- **Acceptance Criteria:**
  - Có dashboard hiển thị các KPI chính: tổng người dùng, tổng bài đăng, tổng yêu cầu thành công
  - Biểu đồ: số người dùng mới theo tháng, loại thú cưng được nhận nhiều nhất
  - Biểu đồ: tỉ lệ thành công nhận nuôi (yêu cầu được chấp nhận / tổng yêu cầu)
  - Danh sách top 10 bài đăng được quan tâm nhất

---

### 1.2 Tóm tắt User Stories

| ID | Vai trò | Tiêu đề | Độ ưu tiên |
|----|---------|---------|-----------|
| US-001 | Giver | Đăng ký tài khoản | Cao |
| US-002 | Giver | Đăng nhập tài khoản | Cao |
| US-003 | Giver | Cập nhật hồ sơ | Cao |
| US-004 | Giver | Đăng bài thú cưng | Cao |
| US-005 | Giver | Chỉnh sửa/Gỡ bài | Cao |
| US-006 | Giver | Xem yêu cầu nhận nuôi | Cao |
| US-007 | Giver | Trò chuyện realtime | Trung |
| US-008 | Adopter | Đăng ký & Đăng nhập | Cao |
| US-009 | Adopter | Duyệt danh sách | Cao |
| US-010 | Adopter | Tìm kiếm & lọc | Cao |
| US-011 | Adopter | Gửi yêu cầu nhận nuôi | Cao |
| US-012 | Adopter | Xem trạng thái yêu cầu | Cao |
| US-013 | Adopter | Trò chuyện realtime | Trung |
| US-014 | Adopter | Lịch sử nhận nuôi | Thấp |
| US-015 | Admin | Duyệt bài đăng | Cao |
| US-016 | Admin | Quản lý tài khoản | Cao |
| US-017 | Admin | Xử lý báo cáo | Trung |
| US-018 | Admin | Thống kê hệ thống | Thấp |

---

## II. THIẾT KẾ HỆ THỐNG

### 2.1 ERD (Entity Relationship Diagram)

```
┌─────────────────┐
│     USERS       │
├─────────────────┤
│ id (PK)         │
│ email (UQ)      │
│ password_hash   │
│ full_name       │
│ phone           │
│ address         │
│ district        │
│ city            │
│ avatar_url      │
│ role            │ ─────────┐
│ status          │          │
│ created_at      │          │
│ updated_at      │          │
└─────────────────┘          │
                             │
        ┌────────────────────┘
        │
        ├──────────────────────────────┐
        │                              │
┌───────▼──────────────┐    ┌────────▼──────────────┐
│   PET_POSTINGS       │    │   ADOPTION_REQUESTS   │
├──────────────────────┤    ├──────────────────────┤
│ id (PK)              │    │ id (PK)               │
│ user_id (FK)         │◄───┤ pet_post_id (FK)     │
│ pet_name             │    │ adopter_id (FK)      │
│ pet_type             │    │ reason                │
│ pet_breed            │    │ family_info           │
│ age                  │    │ experience            │
│ gender               │    │ status                │
│ description          │    │ created_at            │
│ health_status        │    │ updated_at            │
│ vaccination_status   │    └──────────────────────┘
│ images_url (JSON)    │
│ status               │    ┌──────────────────────┐
│ posted_at            │    │   MESSAGES            │
│ created_at           │    ├──────────────────────┤
│ updated_at           │    │ id (PK)               │
└──────────────────────┘    │ sender_id (FK)       │
                            │ receiver_id (FK)     │
                            │ pet_post_id (FK)     │
                            │ content               │
                            │ image_url             │
                            │ created_at            │
                            └──────────────────────┘

        ┌─────────────────────────────┐
        │                             │
┌───────▼─────────────────┐    ┌─────▼────────────────┐
│   ADOPTION_HISTORY      │    │   REPORTS             │
├─────────────────────────┤    ├──────────────────────┤
│ id (PK)                 │    │ id (PK)               │
│ pet_post_id (FK)        │    │ reporter_id (FK)      │
│ adopter_id (FK)         │    │ reported_user_id (FK) │
│ adoption_date           │    │ content_id (FK)       │
│ status                  │    │ reason                │
│ notes                   │    │ description           │
│ created_at              │    │ status                │
│ updated_at              │    │ created_at            │
└─────────────────────────┘    │ updated_at            │
                               └──────────────────────┘
```

### 2.2 Mô tả Entities

**USERS**
- id: UUID, khóa chính
- email: VARCHAR(255), duy nhất
- password_hash: VARCHAR(255)
- full_name: VARCHAR(255)
- phone: VARCHAR(20)
- address, district, city: VARCHAR(255)
- avatar_url: TEXT
- role: ENUM('user', 'admin')
- status: ENUM('active', 'blocked', 'suspended')

**PET_POSTINGS**
- id: UUID, khóa chính
- user_id: UUID, khóa ngoài → USERS
- pet_name, pet_type, pet_breed, gender: VARCHAR(255)
- age: INT
- description: TEXT
- health_status, vaccination_status: VARCHAR(255)
- images_url: JSON array (lưu danh sách ảnh)
- status: ENUM('draft', 'pending', 'approved', 'rejected', 'completed')

**ADOPTION_REQUESTS**
- id: UUID, khóa chính
- pet_post_id: UUID, khóa ngoài → PET_POSTINGS
- adopter_id: UUID, khóa ngoài → USERS
- reason, family_info, experience: TEXT
- status: ENUM('pending', 'accepted', 'rejected')

**MESSAGES**
- id: UUID, khóa chính
- sender_id, receiver_id: UUID, khóa ngoài → USERS
- pet_post_id: UUID, khóa ngoài → PET_POSTINGS
- content: TEXT
- image_url: TEXT (tùy chọn)

**ADOPTION_HISTORY**
- id: UUID, khóa chính
- pet_post_id, adopter_id: UUID, khóa ngoài
- adoption_date: DATETIME
- status: ENUM('successful', 'returned')
- notes: TEXT

**REPORTS**
- id: UUID, khóa chính
- reporter_id, reported_user_id: UUID, khóa ngoài → USERS
- content_id: UUID (ID của bài đăng, tin nhắn hoặc tài khoản bị báo cáo)
- reason: ENUM('spam', 'inappropriate', 'scam', 'abuse', 'other')
- description: TEXT
- status: ENUM('pending', 'investigating', 'resolved', 'dismissed')

---

### 2.3 Mô hình 4C (Context, Container, Component, Code)

#### **C1: Context Diagram**

```
┌────────────────────────────────────────────────────────────────┐
│                    External Systems                             │
├────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐              ┌──────────────┐                │
│  │    Users     │◄────────────►│  Pet Adoption│                │
│  │  (Adopters   │              │   Platform   │                │
│  │  & Givers)   │              │              │                │
│  └──────────────┘              └──────────────┘                │
│                                       ▲                         │
│  ┌──────────────┐                     │                        │
│  │    Admin     │◄────────────────────┤                        │
│  │              │                     │                        │
│  └──────────────┘                     ▼                        │
│                                 ┌──────────────┐                │
│  ┌──────────────┐               │    Email     │                │
│  │   Database   │◄──────────────│   Service    │                │
│  │              │               │              │                │
│  └──────────────┘               └──────────────┘                │
│                                                                  │
└────────────────────────────────────────────────────────────────┘
```

#### **C2: Container Diagram**

```
┌────────────────────────────────────────────────────────────────┐
│                  Pet Adoption Platform System                   │
├────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │  Web Browser     │  │   Mobile App     │                    │
│  │  (React/Vue)     │  │   (React Native) │                    │
│  └────────┬─────────┘  └────────┬─────────┘                    │
│           │                     │                              │
│           └─────────┬───────────┘                              │
│                     │                                           │
│                     ▼                                           │
│  ┌──────────────────────────────────┐                          │
│  │   API Gateway                    │                          │
│  │   (REST API)                     │                          │
│  └────┬──────────────────────────┬──┘                          │
│       │                          │                             │
│       ▼                          ▼                             │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │  Backend Server  │  │   WebSocket      │                    │
│  │  (Node.js/Python)│  │   Server         │                    │
│  │  (Express/Django)│  │   (Socket.IO)    │                    │
│  └────────┬─────────┘  └────────┬─────────┘                    │
│           │                     │                              │
│           └─────────┬───────────┘                              │
│                     │                                           │
│                     ▼                                           │
│  ┌──────────────────────────────────┐                          │
│  │   Database                       │                          │
│  │   (SQLite / PostgreSQL)          │                          │
│  └──────────────────────────────────┘                          │
│                                                                  │
│  ┌──────────────────────────────────┐                          │
│  │   File Storage (Cloud)           │                          │
│  │   (AWS S3 / Google Cloud)        │                          │
│  └──────────────────────────────────┘                          │
│                                                                  │
└────────────────────────────────────────────────────────────────┘
```

#### **C3: Component Diagram (Backend)**

```
┌──────────────────────────────────────────────────────────────────┐
│                       Backend Application                         │
├──────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │            Authentication Module                        │    │
│  │  ├─ Signup Handler                                      │    │
│  │  ├─ Login Handler                                       │    │
│  │  ├─ Token Validation                                    │    │
│  │  └─ Password Reset Handler                              │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │         Pet Posting Management Module                   │    │
│  │  ├─ Create Post Handler                                 │    │
│  │  ├─ Read Post Handler                                   │    │
│  │  ├─ Update Post Handler                                 │    │
│  │  ├─ Delete Post Handler                                 │    │
│  │  ├─ List Posts Handler                                  │    │
│  │  └─ Search & Filter Handler                             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │     Adoption Request Management Module                  │    │
│  │  ├─ Create Request Handler                              │    │
│  │  ├─ Accept/Reject Request Handler                       │    │
│  │  ├─ List Requests Handler                               │    │
│  │  └─ Get Request Status Handler                          │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │          Chat & Messaging Module                        │    │
│  │  ├─ Send Message Handler                                │    │
│  │  ├─ Get Messages Handler                                │    │
│  │  ├─ WebSocket Connection Manager                        │    │
│  │  └─ Message History Handler                             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │         User Profile Management Module                  │    │
│  │  ├─ Get Profile Handler                                 │    │
│  │  ├─ Update Profile Handler                              │    │
│  │  ├─ Upload Avatar Handler                               │    │
│  │  └─ Get User Stats Handler                              │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │          Admin Management Module                        │    │
│  │  ├─ Approve/Reject Post Handler                         │    │
│  │  ├─ User Account Management Handler                     │    │
│  │  ├─ Report Handling Handler                             │    │
│  │  └─ Dashboard Stats Handler                             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │            Middleware & Utilities                       │    │
│  │  ├─ JWT Authentication Middleware                       │    │
│  │  ├─ Error Handling Middleware                           │    │
│  │  ├─ Logging Middleware                                  │    │
│  │  ├─ File Upload Handler                                 │    │
│  │  ├─ Email Service                                       │    │
│  │  └─ Validation Utilities                                │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                    │
└──────────────────────────────────────────────────────────────────┘
```

---

### 2.4 Danh sách API (REST)

#### **A. AUTHENTICATION APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/auth/signup` | POST | `{email, password, full_name, phone}` | `{user_id, token, message}` | Đăng ký tài khoản mới |
| `/api/auth/login` | POST | `{email, password}` | `{user_id, token, role, message}` | Đăng nhập |
| `/api/auth/logout` | POST | `{token}` | `{message}` | Đăng xuất |
| `/api/auth/forgot-password` | POST | `{email}` | `{message}` | Gửi email reset mật khẩu |
| `/api/auth/reset-password` | POST | `{token, new_password}` | `{message}` | Reset mật khẩu |
| `/api/auth/verify-email` | GET | `{token}` | `{message}` | Xác minh email |

---

#### **B. USER PROFILE APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/users/profile` | GET | `{token}` | `{user_id, email, full_name, phone, address, avatar_url, ...}` | Lấy thông tin hồ sơ |
| `/api/users/profile` | PUT | `{token, full_name, phone, address, city, district}` | `{message, user}` | Cập nhật hồ sơ |
| `/api/users/{user_id}` | GET | `{user_id}` | `{user_id, full_name, avatar_url, rating}` | Xem hồ sơ người dùng khác |
| `/api/users/avatar` | POST | `{token, file}` | `{message, avatar_url}` | Tải lên ảnh đại diện |
| `/api/users/me/stats` | GET | `{token}` | `{posts_count, adoption_requests_count, successful_adoptions}` | Thống kê người dùng |

---

#### **C. PET POSTING APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/pets` | GET | `{page, limit, type, age, city, gender}` | `{posts: [{id, pet_name, type, age, images, ...}], total, page}` | Lấy danh sách thú cưng (có lọc) |
| `/api/pets/{pet_id}` | GET | `{pet_id}` | `{id, pet_name, type, breed, age, gender, description, health_status, images, user_info, ...}` | Xem chi tiết bài đăng |
| `/api/pets` | POST | `{token, pet_name, pet_type, pet_breed, age, gender, description, health_status, vaccination, files[]}` | `{message, pet_id, post}` | Tạo bài đăng thú cưng |
| `/api/pets/{pet_id}` | PUT | `{token, pet_name, description, health_status, ...}` | `{message, post}` | Chỉnh sửa bài đăng |
| `/api/pets/{pet_id}` | DELETE | `{token}` | `{message}` | Xóa bài đăng |
| `/api/pets/search` | GET | `{keyword, type, age_min, age_max, city}` | `{posts: [...], total}` | Tìm kiếm thú cưng |
| `/api/pets/{pet_id}/popular` | GET | `-` | `{posts: [top 10 pet posts]}` | Lấy bài đăng phổ biến nhất |

---

#### **D. ADOPTION REQUEST APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/adoption-requests` | POST | `{token, pet_post_id, reason, family_info, experience}` | `{message, request_id}` | Gửi yêu cầu nhận nuôi |
| `/api/adoption-requests/{request_id}` | GET | `{request_id}` | `{id, pet_post_id, adopter_info, reason, status, created_at}` | Xem chi tiết yêu cầu |
| `/api/adoption-requests` | GET | `{token}` | `{requests: [{id, pet_name, status, created_at, ...}], total}` | Danh sách yêu cầu của người dùng |
| `/api/pets/{pet_id}/requests` | GET | `{token}` | `{requests: [{id, adopter_info, reason, status, ...}]}` | Danh sách yêu cầu cho một bài đăng |
| `/api/adoption-requests/{request_id}/accept` | PUT | `{token}` | `{message, request}` | Chấp nhận yêu cầu |
| `/api/adoption-requests/{request_id}/reject` | PUT | `{token, reason}` | `{message, request}` | Từ chối yêu cầu |

---

#### **E. MESSAGING APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/messages` | POST | `{token, receiver_id, pet_post_id, content, image_url}` | `{message_id, message}` | Gửi tin nhắn |
| `/api/messages/{conversation_id}` | GET | `{token, limit, offset}` | `{messages: [{id, sender, receiver, content, timestamp, ...}]}` | Lấy lịch sử tin nhắn |
| `/api/conversations` | GET | `{token}` | `{conversations: [{id, other_user, last_message, unread_count, ...}]}` | Danh sách hội thoại |
| **WebSocket** | - | `{event: 'message', data: {receiver_id, content}}` | `{event: 'new_message', data: {...}}` | Realtime chat (WebSocket) |

---

#### **F. ADOPTION HISTORY APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/adoption-history` | GET | `{token}` | `{history: [{pet_id, pet_name, adoption_date, status, notes, ...}]}` | Lịch sử nhận nuôi |
| `/api/adoption-history/{history_id}` | PUT | `{token, notes, status}` | `{message, history}` | Cập nhật lịch sử nhận nuôi |
| `/api/adoption-history/{history_id}/photos` | POST | `{token, files[]}` | `{message, photos_url}` | Tải lên ảnh "sau khi nhận nuôi" |

---

#### **G. REPORT APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/reports` | POST | `{token, reported_user_id, content_id, reason, description}` | `{message, report_id}` | Báo cáo vi phạm |
| `/api/reports` | GET | `{token}` | `{reports: [{id, reported_user, content, reason, status, ...}]}` | Danh sách báo cáo (admin) |
| `/api/reports/{report_id}` | PUT | `{token, status, action}` | `{message, report}` | Xử lý báo cáo |

---

#### **H. ADMIN DASHBOARD APIs**

| Endpoint | Method | Input | Output | Mô tả |
|----------|--------|-------|--------|-------|
| `/api/admin/posts/pending` | GET | `{token}` | `{posts: [{id, pet_name, user_info, created_at, ...}], total}` | Danh sách bài đăng chờ duyệt |
| `/api/admin/posts/{post_id}/approve` | PUT | `{token}` | `{message, post}` | Chấp nhận bài đăng |
| `/api/admin/posts/{post_id}/reject` | PUT | `{token, reason}` | `{message, post}` | Từ chối bài đăng |
| `/api/admin/users` | GET | `{token, page, limit, role, status}` | `{users: [{id, email, name, role, status, ...}], total}` | Danh sách người dùng |
| `/api/admin/users/{user_id}/block` | PUT | `{token}` | `{message, user}` | Khóa tài khoản |
| `/api/admin/users/{user_id}/unblock` | PUT | `{token}` | `{message, user}` | Mở khóa tài khoản |
| `/api/admin/dashboard` | GET | `{token}` | `{total_users, total_posts, successful_adoptions, monthly_stats, top_pets, ...}` | Thống kê dashboard |

---

## III. VẬN HÀNH HỆ THỐNG

### 3.1 Quy Trình Hoạt Động Chính

#### **Quy trình 1: Người cho nuôi đăng bài & Người nhận nuôi gửi yêu cầu**

```
┌─────────────────────────────────────────────────────────────────┐
│                    Start: Người cho nuôi                         │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │ Đăng ký &    │
                    │ Đăng nhập    │
                    └──────┬───────┘
                           │
                    ┌──────▼──────────────────┐
                    │ Cập nhật hồ sơ cá nhân  │
                    │ (số điện thoại, địa     │
                    │  chỉ, ảnh đại diện)     │
                    └──────┬──────────────────┘
                           │
                    ┌──────▼──────────────────┐
                    │ Nhấp "Đăng bài thú cưng"│
                    └──────┬──────────────────┘
                           │
                    ┌──────▼──────────────────┐
                    │ Nhập thông tin thú cưng:│
                    │ • Tên, loại, giống, tuổi│
                    │ • Tình trạng sức khỏe   │
                    │ • Tải lên ảnh (3-5 ảnh) │
                    │ • Mô tả chi tiết        │
                    └──────┬──────────────────┘
                           │
                    ┌──────▼──────────────────┐
                    │ Hệ thống xác thực dữ    │
                    │ liệu & lưu vào database │
                    └──────┬──────────────────┘
                           │
                    ┌──────▼──────────────────┐
                    │ Bài đăng sang trạng thái│
                    │ "chờ duyệt" (pending)   │
                    └──────┬──────────────────┘
                           │
                    ┌──────▼──────────────────┐
                    │ Admin duyệt bài đăng    │
                    │ (chấp nhận/từ chối)     │
                    └──────┬──────────────────┘
                           │
              ┌────────────┴────────────┐
              │                         │
        ┌─────▼──────┐        ┌────────▼────────┐
        │ Từ chối    │        │ Chấp nhận: bài  │
        │ (gửi thông │        │ đăng công khai  │
        │ báo cho giver)      └────────┬────────┘
        │            │                 │
        └────────────┘          ┌──────▼──────────────────┐
                                │ Người nhận nuôi duyệt   │
                                │ danh sách & tìm kiếm    │
                                └──────┬──────────────────┘
                                       │
                                ┌──────▼──────────────────┐
                                │ Tìm bài đăng phù hợp    │
                                │ (theo loại, địa chỉ,    │
                                │ tuổi, giới tính)        │
                                └──────┬──────────────────┘
                                       │
                                ┌──────▼──────────────────┐
                                │ Xem chi tiết & nhấp     │
                                │ "Gửi yêu cầu nhận nuôi" │
                                └──────┬──────────────────┘
                                       │
                                ┌──────▼──────────────────┐
                                │ Nhập thông tin yêu cầu: │
                                │ • Lý do muốn nhận nuôi  │
                                │ • Tình hình gia đình    │
                                │ • Kinh nghiệm nuôi thú  │
                                └──────┬──────────────────┘
                                       │
                                ┌──────▼──────────────────┐
                                │ Hệ thống lưu yêu cầu    │
                                │ (status: pending)       │
                                └──────┬──────────────────┘
                                       │
                                ┌──────▼──────────────────┐
                                │ Gửi thông báo cho giver │
                                └──────┬──────────────────┘
                                       │
                                ┌──────▼──────────────────┐
                                │ Giver xem danh sách     │
                                │ yêu cầu nhận nuôi       │
                                └──────┬──────────────────┘
                                       │
                                ┌──────▼──────────────────┐
                                │ Giver có thể:           │
                                │ • Trò chuyện với adopter│
                                │ • Chấp nhận yêu cầu    │
                                │ • Từ chối yêu cầu      │
                                └──────┬──────────────────┘
                                       │
                          ┌────────────┴────────────┐
                          │                         │
                    ┌─────▼────────┐        ┌───────▼──────┐
                    │ Từ chối:     │        │ Chấp nhận:   │
                    │ gửi thông báo│        │ Adopter &    │
                    │ cho adopter  │        │ Giver trò    │
                    └─────┬────────┘        │ chuyện để    │
                          │                 │ sắp xếp gặp  │
                    ┌─────▼────────┐        │ gỡ           │
                    │ Yêu cầu từ   │        └───────┬──────┘
                    │ chối (closed)│                 │
                    └─────┬────────┘        ┌────────▼──────┐
                          │                 │ Gặp gỡ & bàn  │
                          │                 │ luận chi tiết │
                          │                 └────────┬──────┘
                          │                          │
                          │                   ┌──────▼──────┐
                          │                   │ Adopter nhận│
                          │                   │ nuôi thú    │
                          │                   │ cưng        │
                          │                   └────────┬────┘
                          │                           │
                          │                   ┌────────▼──────┐
                          │                   │ Cập nhật hệ   │
                          │                   │ thống:        │
                          │                   │ • Bài đăng    │
                          │                   │   → completed │
                          │                   │ • Tạo adoption│
                          │                   │   history     │
                          │                   └────────┬──────┘
                          │                           │
                          └──────────────┬────────────┘
                                         │
                                  ┌──────▼──────┐
                                  │     End     │
                                  └─────────────┘
```

---

#### **Quy trình 2: Admin duyệt bài đăng & xử lý báo cáo**

```
┌────────────────────────────────────────────────────────┐
│              Admin truy cập Dashboard                   │
└────────────────┬───────────────────────────────────────┘
                 │
         ┌───────▼────────┐
         │ Xem danh sách: │
         │ 1. Bài chờ     │
         │    duyệt       │
         │ 2. Báo cáo vi  │
         │    phạm        │
         │ 3. Thống kê    │
         └───────┬────────┘
                 │
        ┌────────▼────────┐
        │ Bài chờ duyệt?  │
        └────────┬────────┘
                 │
         ┌───────┴────────┐
         │                │
    ┌────▼────┐      ┌────▼────┐
    │ Chấp nhận│      │ Từ chối  │
    │ Bài đăng│      │ Bài đăng │
    │ công khai      │ (xóa)    │
    └────┬────┘      └────┬────┘
         │                │
    ┌────▼─────────┐ ┌────▼──────────┐
    │ Gửi thông báo│ │ Gửi thông báo │
    │ "chấp nhận"  │ │ "từ chối" +    │
    │ cho giver    │ │ lý do từ chối  │
    └────┬─────────┘ │ cho giver      │
         │           └────┬──────────┘
         │                │
         └────────┬───────┘
                  │
          ┌───────▼──────┐
          │ Báo cáo vi   │
          │ phạm?        │
          └───────┬──────┘
                  │
          ┌───────┴────────┐
          │                │
    ┌─────▼────┐    ┌──────▼─────┐
    │ Kiểm tra  │    │ Bác bỏ báo │
    │ nội dung  │    │ cáo        │
    │ bị báo    │    └──────┬─────┘
    │ cáo       │           │
    └─────┬────┘      ┌─────▼────────┐
          │            │ Gửi thông báo│
    ┌─────▼──────────┐ │ "báo cáo từ  │
    │ Nội dung vi    │ │ chối" cho    │
    │ phạm? (spam,   │ │ người báo    │
    │ xúc phạm, ...)  │ │ cáo          │
    └─────┬──────────┘ └─────┬────────┘
          │                  │
    ┌─────┴────────┐        │
    │              │        │
    ┌────▼────┐ ┌──▼─────┐ │
    │ Xóa     │ │ Khóa   │ │
    │ nội dung│ │ tài    │ │
    │ vi phạm │ │ khoản  │ │
    │ (xóa bài│ │ người  │ │
    │ đăng hoặc│ │ phạm  │ │
    │ tin nhắn)│ │ (nếu  │ │
    └────┬────┘ │ tái    │ │
         │      │ phạm)  │ │
         │      └──┬────┘ │
         │         │      │
         └────┬────┘      │
              │           │
        ┌─────▼───────────▼─┐
        │ Cập nhật trạng    │
        │ thái báo cáo:     │
        │ "resolved"        │
        └─────┬─────────────┘
              │
        ┌─────▼──────┐
        │    End      │
        └─────────────┘
```

---

### 3.2 Mô tả Quy Trình Vận Hành Chi Tiết

#### **Quy Trình Đăng Ký & Xác Thực**

1. Người dùng điền form đăng ký (email, mật khẩu, tên, vai trò)
2. Hệ thống kiểm tra email chưa đăng ký
3. Hash mật khẩu và lưu vào database
4. Gửi email xác minh (với link confirmation)
5. Người dùng nhấn link để xác minh email
6. Tài khoản trở thành "active", có thể đăng nhập

#### **Quy Trình Đăng Bài Thú Cưng**

1. Giver đã xác minh email & cập nhật hồ sơ
2. Nhấp nút "Đăng bài" → mở form
3. Điền thông tin thú cưng (bắt buộc: tên, loại, giống, tuổi, giới tính)
4. Tải lên 3-5 ảnh (validate kích thước, định dạng)
5. Nhấp "Đăng bài" → bài đăng lưu với status "pending"
6. Admin duyệt bài → chấp nhận hoặc từ chối
7. Nếu chấp nhận → bài đăng công khai trên danh sách
8. Adopter có thể tìm thấy & gửi yêu cầu

#### **Quy Trình Nhận Nuôi**

1. Adopter duyệt danh sách hoặc tìm kiếm thú cưng
2. Xem chi tiết bài đăng (thông tin thú cưng, giver)
3. Nhấp "Gửi yêu cầu nhận nuôi"
4. Điền: lý do, tình hình gia đình, kinh nghiệm
5. Yêu cầu được lưu với status "pending" → gửi thông báo cho giver
6. Giver xem yêu cầu → có thể chat hoặc quyết định
7. Nếu chấp nhận → trạng thái yêu cầu = "accepted"
8. Cả hai liên hệ để gặp gỡ & bàn luận chi tiết
9. Sau khi nhận nuôi → tạo adoption_history record
10. Bài đăng đánh dấu "completed"

#### **Quy Trình Trò Chuyện Realtime**

1. Hai người dùng kết nối via WebSocket
2. Khi một bên gửi tin nhắn → ghi vào database
3. WebSocket broadcast tin nhắn đến người nhận realtime
4. Tin nhắn hiển thị trong chat box với timestamp
5. Lịch sử tin nhắn có thể tải lại bất cứ lúc nào

#### **Quy Trình Admin Duyệt & Xử Lý**

1. Admin truy cập Dashboard admin
2. Xem "Bài đăng chờ duyệt" → review nội dung
3. Nếu hợp lệ → nhấp "Chấp nhận" → bài công khai
4. Nếu vi phạm → nhấp "Từ chối" + ghi lý do
5. Xem "Báo cáo" → kiểm tra nội dung bị báo cáo
6. Nếu vi phạm → xóa nội dung + khóa tài khoản nếu cần
7. Xem "Thống kê" → dashboard hiển thị KPI chính

---

### 3.3 Kiến Trúc Triển Khai (Deployment Architecture)

```
┌────────────────────────────────────────────────────────────┐
│                    Internet / Users                         │
└────────────────────────┬───────────────────────────────────┘
                         │
                    ┌────▼────┐
                    │ CDN      │
                    │ (CloudFlare)
                    └────┬────┘
                         │
        ┌────────────────┴────────────────┐
        │                                 │
   ┌────▼────┐                      ┌────▼────┐
   │ Frontend │                     │ Backend  │
   │ Server   │                     │ Server   │
   │(Nginx)   │                     │(Node.js) │
   └────┬────┘                      └────┬────┘
        │                               │
        │                        ┌──────┴─────────┐
        │                        │                │
        │                   ┌────▼────┐      ┌───▼──────┐
        │                   │Database  │      │ Email    │
        │                   │(PostgreSQL)     │ Service  │
        │                   └────┬────┘      │(SMTP)    │
        │                        │           └───┬──────┘
        │                   ┌────▼────┐          │
        │                   │File      │          │
        │                   │Storage   │          │
        │                   │(S3/GCS)  │          │
        │                   └──────────┘          │
        │                                         │
        │                               ┌────────▼──────┐
        │                               │ WebSocket     │
        │                               │ Server (Real- │
        │                               │ time Chat)    │
        │                               └────────┬──────┘
        │                                        │
        └────────────────────────────────────────┘
```

---

### 3.4 Bảng Kiểm Tra Vận Hành (Checklist)

**Trước khi go-live:**
- [ ] Database backup/restore test
- [ ] API security review (SQL injection, XSS, CSRF)
- [ ] Authentication token refresh mechanism
- [ ] File upload validation (type, size)
- [ ] Email service configuration (SMTP setup)
- [ ] WebSocket connection stability test
- [ ] Load testing (concurrent users)
- [ ] Mobile responsiveness test
- [ ] Browser compatibility test (Chrome, Firefox, Safari)
- [ ] Error handling & logging setup
- [ ] Rate limiting for APIs

**Theo dõi hàng ngày:**
- [ ] Server health check (CPU, memory, disk)
- [ ] API response time monitoring
- [ ] Database connection pool status
- [ ] Error logs review
- [ ] Spam/abuse report handling
- [ ] Backup verification

---
