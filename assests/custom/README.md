# Icon nâng cấp vũ khí (pixel art)

Icon cho thẻ nâng cấp vũ khí trong game sci-fi. Tất cả icon được **vẽ bằng script Python**: mỗi script tạo lại đúng từng byte của icon, nên có thể chỉnh và tạo tiếp trên máy khác.

Phong cách học theo bộ `../fantasy-pixel-icons-skills-free-v003` (chỉ học cách vẽ, không chép pixel).

## Cài đặt trên máy mới

```bash
git clone git@github.com:nguyentruyen98/game-icons.git
cd game-icons/assests/custom
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Cần Python 3.10 trở lên. Các icon hiện tại được tạo bằng **Python 3.13.1 + Pillow 12.3.0**. Nếu dùng phiên bản Pillow khác, hình vẫn gần như y hệt nhưng có thể lệch vài byte. Muốn khớp tuyệt đối thì cài đúng bản: `pip install Pillow==12.3.0`.

## Tạo lại icon

Chạy từ thư mục `assests/custom/`, hoặc từ bất kỳ đâu (script tự tìm đường dẫn của chính nó):

```bash
python3 src/smg_icon.py        # smg-rapid-fire*
python3 src/sniper_icon.py     # sniper-*
python3 src/chain_icon.py      # chain-lightning-*
python3 src/acid_icon.py       # acid-vial-*
```

Mỗi script ghi icon vào `32/`, `64/` và `128/`, đồng thời cập nhật phần của mình trong `manifest.json`. Các script không xóa mục của nhau trong manifest.

Công cụ hỗ trợ:

```bash
# Bảng xem trước có nhãn: bản phóng to + cỡ thật 32/64 px
python3 src/preview_sheet.py preview-acid.png "A  Volley=acid-vial-volley" "B  Fan=acid-vial-fan"

# Số liệu màu để so với bộ mẫu
python3 src/icon_stats.py 32/acid-vial-fan.png ../fantasy-pixel-icons-skills-free-v003/32/electrify.png
```

## Cấu trúc

```
assests/custom/
├── 32/ 64/ 128/          icon PNG (64 và 128 là bản phóng to giữ nét của 32)
├── manifest.json         danh sách icon, giống định dạng của các pack
├── preview-*.png         các bảng xem trước đã dùng để chọn
├── requirements.txt
└── src/
    ├── smg_icon.py       quy trình chung + đạn SMG (các script khác import từ đây)
    ├── sniper_icon.py    đạn sniper, dấu ngắm
    ├── chain_icon.py     tia sét chuỗi
    ├── acid_icon.py      lọ acid
    ├── preview_sheet.py  tạo bảng xem trước
    └── icon_stats.py     đo màu, độ sáng
```

## Cách một icon được tạo ra

1. **Vẽ trường sáng ở độ phân giải gấp 8** (256×256, ảnh xám): quầng sáng nền, các mảng sáng tối kiểu vẽ tay, vệt tốc độ, tia lửa, vệt sáng phía sau vật thể, vignette vuông, rồi đến chủ thể.
2. **Phủ màu (gradient map):** mỗi mức sáng 0–1 ứng với một màu trong dải `STOPS`/`PALETTES`, nên cả icon dùng một tông màu duy nhất.
3. **Thu nhỏ về 32 px** bằng lấy trung bình vùng (`Image.BOX`).
4. **Làm nét** (`UnsharpMask`) để có hạt pixel sắc như bộ mẫu.
5. **Giảm còn 60 màu**, không chấm nhiễu. Bộ mẫu dùng 52–60 màu mỗi icon.
6. Xuất 32 px, rồi phóng to giữ nét lên 64 và 128.

Palette nằm trong `IN_RAMP` (ví dụ `-taupe`) và các icon chuỗi sét, lọ acid được làm nét *trước* khi phủ màu. Nhờ vậy mọi pixel nằm trong dải màu. Làm nét sau khi phủ màu sẽ đẩy vùng tối và sáng thành đen hoặc trắng tuyệt đối #000/#FFF. Các icon SMG và sniper bản vàng vẫn dùng cách cũ để giữ nguyên bản đã duyệt.

Mọi yếu tố ngẫu nhiên đều lấy seed theo tên icon và tên bố cục, nên chạy lại luôn ra cùng một hình.

## Quy tắc style đã chốt

Các quy tắc này rút ra từ những lần duyệt icon:

- **Không vẽ khẩu súng.** Icon chỉ thể hiện thứ súng bắn ra: đạn, tia, lọ.
- **Không vẽ kẻ địch.** Hiệu ứng như "xuyên 6 mục tiêu" được gợi ý bằng chính hiệu ứng (6 điểm lóe trên tia sét).
- **Hình vuông 32×32**, phủ kín, không có góc trong suốt.
- **Một tông màu cho mỗi icon**, dải từ gần đen đến sáng.
- **Không để chói:** phần sáng nhất nên dừng ở màu kem của tông đó thay vì trắng tinh. Độ sáng trung bình khoảng 0.55–0.7 là hợp với bộ (đo bằng `icon_stats.py`).
- **Chủ thể dễ đọc:**
  - Vật thể đặc (đạn) là bóng tối có viền sáng phía trên và một vệt phản quang mảnh.
  - Vật thể phát sáng (lọ acid, tia sét) là phần sáng nhất, có viền tối tách khỏi nền.
- **Chuyển động:** vệt sáng thuôn dần phía sau vật thể, vệt tốc độ song song hướng bay, vài tia lửa 1 px.
- **Xa gần** khi có nhiều vật thể: chênh lệch kích thước khoảng 2 lần, vật xa nhạt hơn (`tone()` trong `acid_icon.py`), vật gần vẽ đè lên vật xa, các vật không chồng lên nhau.
- **Căn giữa theo mắt nhìn:** căn theo trọng tâm phần thân tối (`centred()` trong `sniper_icon.py`), không phải điểm giữa chiều dài.
- **Dấu ngắm và chi tiết phụ** chỉ làm tối nền (khoảng 60%), không tô đen đặc, để không lấn át chủ thể.

## Icon hiện có

| Vũ khí | File (`32/…png`) | Trạng thái |
|---|---|---|
| SMG | `smg-rapid-fire-gold` (Burst), `-gold-fan`, `-gold-stream`, `-gold-dive`, `-gold-hail` | Màu vàng; bố cục Burst và Fan được chọn để làm tiếp |
| SMG | `smg-rapid-fire` (thép), `smg-rapid-fire-taupe`, `-taupe-fan` (#5E5448) | Biến thể màu đã thử |
| Sniper | `sniper-gold-shot` | **Đã chốt:** viên đạn 45° song song đường chéo, căn giữa, có dấu ngắm mờ |
| Sniper | `sniper-gold-scope`, `sniper-gold-closeup` | Phương án khác |
| Súng tích điện (chuỗi sét) | `chain-lightning-arc-*`, `chain-lightning-strike-*` | **Đã chọn bố cục A (Arc) và C (Strike)**; màu chưa chốt giữa `-mustard` / `-honey` / `-citrine` (xem `preview-set.png`). Bản không hậu tố là vàng nhạt, bị chê chói |
| Súng tích điện | `chain-lightning-nova` | Phương án khác |
| Súng acid | `acid-vial-volley`, `acid-vial-fan`, `acid-vial-tumble` | 3 lọ to nhỏ theo luật xa gần; chưa chọn bố cục |

## Thêm icon mới

1. **Chọn script mẫu.** `acid_icon.py` hợp khi chủ thể phát sáng hoặc là vật thể có cấu tạo. `sniper_icon.py` hợp khi chủ thể là một vật thể đặc. Copy thành `src/<ten>_icon.py`.
2. **Đổi `NAME`.** Đây là tiền tố tên file và cũng là seed ngẫu nhiên, nên phải là duy nhất.
3. **Tạo dải màu:** 8 mốc `(mức sáng, (R, G, B))` cùng một sắc độ. Đặt màu chủ đạo ở khoảng mức sáng trung vị của hình (thường khoảng 0.4–0.5), mốc 1.0 để màu kem chứ không phải trắng tinh.
4. **Viết `LAYOUTS`:** mỗi bố cục là một hậu tố (ví dụ `"-volley"`) kèm vị trí, kích thước, góc của chủ thể và tâm quầng sáng.
5. **Vẽ chủ thể** trong `light_field()`. Giá trị 0–1 là mức sáng. Dùng `blank()`, `ImageDraw` ở tọa độ art-pixel × `S`, rồi `field.paste(giá_trị, mask=...)`.
6. **Chạy script, tạo bảng xem trước, so số liệu với bộ mẫu**, sửa chỗ lệch lớn nhất trước rồi lặp lại.
7. **Trước khi chạy lại các script cũ**, lưu hash (`shasum 32/*.png > /tmp/before.sha`) rồi kiểm tra (`shasum -c /tmp/before.sha`). Cách này đảm bảo không vô tình đổi icon đã duyệt.

Đổi màu hay thêm bố cục cho icon có sẵn: thêm mục vào `PALETTES` / `LAYOUTS` và `EXPORTS` của script tương ứng. Tên file sẽ là `NAME + palette + layout`.

### Dùng Claude Code trên máy khác

Mở repo bằng Claude Code rồi giao việc, ví dụ:

> Đọc `assests/custom/README.md`. Vẽ icon cho súng phóng lựu theo cùng quy trình và quy tắc style, màu chủ đạo cam, làm 3 bố cục để tôi chọn.

## Kiểm tra trước khi commit

Repo này chứa skill `reference-to-game`. Theo `AGENTS.md`, trước khi đưa thay đổi lên cần chạy (từ thư mục gốc repo):

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v   # cần Pillow
node --test tests/runtime.test.mjs
python3 tests/check_repo.py
```
