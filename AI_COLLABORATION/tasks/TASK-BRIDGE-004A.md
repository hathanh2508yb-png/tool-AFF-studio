# TASK-BRIDGE-004A — STRICT REVIEW VALIDATION

**Người ra đề:** SỐ 1.
**Người thực hiện:** SỐ 2.
**Ưu tiên:** P0.

## Yêu cầu
- Loại bỏ cơ chế mặc định `APPROVED` khi kết quả kiểm định thiếu, rỗng hoặc không hợp lệ.
- Chỉ nghiệm thu khi có kết luận rõ ràng, bằng chứng kiểm thử và commit tương ứng.
- Khi dữ liệu không hợp lệ, dừng quy trình ở trạng thái `BLOCKED`.
- Bổ sung kiểm thử chống nghiệm thu sai và trùng lặp nhiệm vụ.
- Chạy toàn bộ bộ kiểm thử hiện có.
- Cập nhật `SHARED_REPORT.md` và push GitHub.

## Ràng buộc
- Không mở rộng phạm vi.
- Không tạo thêm công cụ hoặc giao diện.
- Không phát sinh chi phí.
- Không tự động merge `main`.
- Sau khi hoàn thành, chờ SỐ 1 kiểm định.

END OF TASK-BRIDGE-004A.
