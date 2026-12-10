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

---

## REVISION 2 — TEST EVIDENCE ACCURACY

- Chỉ sửa độ tin cậy xác minh test evidence trong ai_bridge/one_key.py và điểm gọi trực tiếp nếu cần. Phân biệt summary thực tế với từ khóa mô tả; số test passed > 0, không failed/errors, không mâu thuẫn; không dùng lời tự khai extra_evidence thay cho test report.
- Bắt buộc response hợp lệ, Task ID và implementation commit thực tồn tại, đối chiếu đúng test report/revision và commit được review. Thiếu hoặc sai thì BLOCKED; không mặc định APPROVED.
- Regression test dùng chính báo cáo TASK-BRIDGE-004A_TEST.md: mô tả FAILED nhưng tổng hợp 23 passed/0 failed không bị chặn nhầm. Thêm test PASS/0 failed đơn độc, zero tests, lỗi thật, summary mâu thuẫn, thiếu/sai Task ID/commit/response/test report, chống trùng.
- Chạy full suite local và security scan, ghi lệnh, exit code, số test, commit triển khai. Tạo báo cáo revision mới, không ghi đè cũ; cập nhật SHARED_REPORT.md và CURRENT_STATUS.json theo giao thức; commit, push collaboration, xác minh remote.
- Không sửa app chính, không dashboard, không Flow/API trả phí, không merge main, không force push, không bật chạy nền 30 phút. Chi phí bổ sung 0 VNĐ. Sau khi bàn giao ưu tiên hoàn thiện app chính.

END OF TASK-BRIDGE-004A REVISION 2.
