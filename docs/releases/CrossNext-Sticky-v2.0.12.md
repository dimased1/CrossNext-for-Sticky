# CrossNext for Seeed reTerminal Sticky v2.0.12 (Beta)

Bản thử nghiệm (**Beta Pre-release**) bổ sung **nút Tải tất cả** ở đáy App Store, hoàn thiện **bộ 50 icon đơn sắc riêng không trùng** cho toàn bộ ứng dụng/trò chơi trên Shelf & App Store, và hiển thị trực tiếp **nhiệt độ/độ ẩm SHT40 trong Quick Settings**.

## Trước khi cập nhật / Before you update

1. **Sao lưu thẻ nhớ**, đặc biệt là thư mục ẩn `/.crosspoint/` (tiến độ đọc, cài đặt, dữ liệu app).
   **Back up your microSD**, especially the hidden `/.crosspoint/` folder (progress, settings, app saves).
2. **Nếu nâng cấp từ bản cũ hơn v2.0.5** (hoặc muốn cài thêm ngôn ngữ chữ tượng hình/Ả Rập/Do Thái/Thái), tải `CrossNext-Sticky-Resources.zip` đính kèm, giải nén và chép `apps/`, `fonts/`, `languages/` vào gốc thẻ nhớ (giữ nguyên các file `*.cplang` đã tải từ App Store).
   **If upgrading from older than v2.0.5** (or if you need non-Latin UI fallback fonts/keyboards), extract `CrossNext-Sticky-Resources.zip` and copy `apps/`, `fonts/`, and `languages/` to the microSD root (keep existing `*.cplang` packs).
3. **Sau khi cập nhật**, vào Home và chọn **Cập nhật ngay** (cần Wi-Fi) để đồng bộ các module khớp với firmware mới; hoặc vào **App Store** và nhấn **Tải tất cả** ở cuối màn hình để tải hàng loạt các app/game còn thiếu chỉ trong một lần bấm.
   **After updating**, accept the app update on Home (needs Wi-Fi) to sync existing modules for the new ABI, or open **App Store** and tap **Download all** at the bottom to batch-install missing games, apps, or resources in one go.

> **Lưu ý cập nhật OTA / OTA note:** sau khi bấm Cập nhật, màn hình có thể **đứng ở 0% khoảng 1 phút** (máy đang xoá vùng nhớ flash cũ) và nút bấm tạm không phản hồi. Đừng tắt hay reset máy — tiến trình sẽ chạy tiếp, toàn bộ mất khoảng 2–3 phút.
> After tapping Update, the screen may **sit at 0% for about a minute** while the old slot is erased, and buttons won't respond. Don't power off or reset — progress resumes on its own; the whole update takes about 2–3 minutes.

---

## Tiếng Việt

### Có gì mới ở v2.0.12 (Beta):
- **Nút "Tải tất cả" ở đáy App Store**:
  - Hiển thị nút `Tải tất cả (N)` cố định bên dưới danh sách trên các tab **Tất cả**, **Trò chơi**, **Ứng dụng** và **Tài nguyên** (hỗ trợ cả chạm cảm ứng lẫn điều hướng phím cứng lên/xuống).
  - Popup xác nhận hiển thị tổng số mục và dung lượng ước tính (`MB`/`KB`), tự kiểm tra dung lượng trống trên thẻ nhớ trước khi tải tuần tự qua Wi-Fi và cho phép huỷ giữa chừng bất kỳ lúc nào.
- **Icon riêng biệt & đồng bộ cho toàn bộ App Store và Shelf**:
  - Bổ sung **50 icon 32×32 đơn sắc** riêng cho 8 game (`Dice`, `Castle Duel`, `Sticky Lotus`, `Blackjack`, `Tower of Hanoi`, `Memory`, `Codebreaker`, `Higher or Lower`), 16 app (`Words`, `Pocket BGG`, `Toybox Tools`, `Handwriting Pad`, `Pregnancy Journal`, `InkSalah Prayer`, `Book of Answers`, `Rx Nudge`, `Geometry Tutor`, `SD Debugger`, `EDC Tools`, `Sticky Lab`, `Sticky Tiempo`, `Bus ETA`, `MicroNotes`, `Stream Deck`), 23 game PocketPlay động trong `/games/` và 3 gói tài nguyên.
  - Đảm bảo **không còn trùng icon** giữa bất kỳ app/game nào (kiểm tra tự động bằng `static_assert` khi biên dịch) và hiển thị đầy đủ icon bên cạnh từng mục ngay trong **App Store**.
- **Hiển thị SHT40 trong Quick Settings**:
  - Góc dưới trái của bảng **Quick Settings** hiển thị trực tiếp nhiệt độ & độ ẩm (`°C · %`) đọc từ cảm biến SHT40 trên bo mạch.
- **Kế thừa đầy đủ từ v2.0.11**: toàn bộ 22 app & game MIT mới port từ Sticky Playground và PocketPlay.

---

## English

### What's New in v2.0.12 (Beta):
- **Bottom "Download all" button in App Store**:
  - Pinned `Download all (N)` button at the bottom of the **All**, **Games**, **Apps**, and **Resources** tabs (accessible via both touch and physical navigation buttons).
  - Confirmation prompt shows item count and estimated total download size, verifies microSD free space before starting the Wi-Fi batch queue, and supports mid-queue cancellation via Back or screen tap.
- **Unique Icons Everywhere (Shelf & App Store)**:
  - Crafted **50 bespoke 32×32 1-bit icons** for all missing/duplicated Shelf games & apps, all 23 dynamic PocketPlay `/games/*.elf` titles, and the 3 resource packs.
  - Compile-time uniqueness enforcement guarantees **zero duplicate icons** across all games/apps, and every item now displays its icon directly inside the **App Store** list.
- **SHT40 Climate Readout in Quick Settings**:
  - Live onboard SHT40 temperature & humidity (`°C · %`) displayed in the bottom-left Quick Settings footer.
- **Includes everything from v2.0.11**: all 22 MIT apps and games ported from reTerminal Sticky Playground and PocketPlay.
