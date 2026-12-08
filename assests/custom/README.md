# Icon nâng cấp vũ khí (pixel art)

Icon cho thẻ nâng cấp vũ khí trong game sci-fi. Tất cả icon được **vẽ bằng script Python**: mỗi script tạo lại đúng từng byte của icon, nên có thể chỉnh và tạo tiếp trên máy khác.

Phong cách được học từ các pack icon free trong `assests/` (chỉ học cách vẽ, không chép pixel). Xem mục [Tham khảo bộ icon mẫu](#tham-khảo-bộ-icon-mẫu-trong-assests) trước khi vẽ icon mới.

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
# Bảng xem trước có nhãn: bản phóng to + cỡ thật 32/64 px; "pack:icon" = icon mẫu
python3 src/preview_sheet.py preview-acid.png "A  Volley=acid-vial-volley" "ref=skills:electrify"

# Số liệu màu để so với bộ mẫu
python3 src/icon_stats.py 32/acid-vial-fan.png ../fantasy-pixel-icons-skills-free-v003/32/electrify.png
```

## Tham khảo bộ icon mẫu trong `assests/`

Mọi quyết định về style đều bắt nguồn từ 6 pack icon free nằm cạnh thư mục này:

```
assests/
├── fantasy-pixel-icons-skills-free-v003/     32 icon kỹ năng: nguồn style chính
├── fantasy-pixel-icons-elements-free-v005/   32 icon nguyên tố: lửa, băng, sét, độc…
├── fantasy-pixel-icons-alchemy-free-v001/    16 icon bình thuốc, thảo dược
├── fantasy-pixel-icons-crystals-free-v003/   16 icon đá quý
├── fantasy-pixel-icons-relics-free-v002/     16 icon cổ vật, trang bị
├── fantasy-pixel-icons-creatures-free-v001/  16 icon sinh vật
└── custom/                                   icon tự vẽ (thư mục này)
```

Mỗi pack có `32/`, `64/`, `128/` và một `manifest.json`. Lưu ý: bản 128 px của pack **không phải** bản 32 px phóng to mà có thêm chi tiết riêng. Vì vậy khi so sánh, hãy so ở 32 px.

**Những gì đã đo được từ pack** và đang dùng làm chuẩn:

| Đặc điểm của pack | Áp dụng vào icon tự vẽ |
|---|---|
| Cả 6 pack dùng chung một khung bát giác 32×32 (744 pixel đặc) | Icon súng dùng khung vuông theo yêu cầu. Muốn khớp khung pack thì dùng hình tròn bán kính 15.5 tâm (16, 16), lệch 4 pixel so với khung pack |
| Thường 50–60 màu mỗi icon (vài icon elements/skills nhiều hơn, tới 167–262) | Giảm còn 60 màu |
| Mỗi icon chủ yếu một sắc độ, từ gần đen đến gần trắng | Một dải màu `STOPS`/`PALETTES` cho mỗi icon |
| Chủ thể là bóng tối nổi trên quầng sáng (electrify, searing-breakthrough, frozen), hoặc vệt sáng trên nền tối hơn (arcane-arrows) | Đạn là bóng tối viền sáng; tia sét và acid là phần sáng nhất |
| Không có viền đen bao ngoài; mép tối dần | Vignette, không vẽ viền ngoài |
| Bề mặt lấm tấm như vẽ tay, hạt pixel sắc | Mảng sáng tối, làm nét sau khi thu nhỏ |
| Bộ skills, đo trên cả 32 icon ở cỡ 32 px: độ bão hòa trung bình 0.47–0.89 (một nửa số icon ở giữa: 0.66–0.80); độ sáng trung bình 0.39–0.86 (một nửa ở giữa: 0.49–0.69, trung vị 0.61) | Mục tiêu khi đo bằng `icon_stats.py`: độ sáng trung bình khoảng 0.5–0.7 |

**Mẫu nên xem khi vẽ từng loại:**

| Icon cần vẽ | Mẫu tham khảo |
|---|---|
| Đạn, chuyển động nhanh | `skills:arcane-arrows`, `skills:searing-breakthrough`, `elements:shooting-stars`, `elements:firebolt` |
| Sét, điện | `skills:electrify`, `skills:skeletal-lightning`, `elements:shock-ball` |
| Acid, độc, bình | `alchemy:acidic-vial`, `alchemy:spirit-vial`, `elements:blight-smite`. Icon acid hiện tại đã vẽ theo các mẫu này |
| Lửa, nổ | `elements:firebolt`, `elements:meteor-collide`, `skills:fire-barrier` |
| Băng | `skills:frozen`, `elements:ice-spikes`, `elements:glacial-eruption` |
| Khiên, giáp | `relics:crimson-shield`, `relics:gilded-helm` |

**Cách so sánh:** đặt icon mới cạnh icon mẫu trên cùng một bảng, rồi so số liệu:

```bash
python3 src/preview_sheet.py preview-acid-ref.png "Acid Fan=acid-vial-fan" "ref=alchemy:acidic-vial" "ref=skills:electrify"
python3 src/icon_stats.py 32/acid-vial-fan.png ../fantasy-pixel-icons-alchemy-free-v001/32/acidic-vial.png
```

Theo `preview_sheet.py`, tên dạng `pack:icon` nghĩa là icon của pack, với `pack` là phần giữa tên thư mục (`skills`, `elements`, `alchemy`…). Tên không có dấu hai chấm là icon trong `custom/`.

**Giới hạn khi dùng mẫu:**
- Chỉ học cách vẽ: dải màu, độ sáng, cách đặt chủ thể. Không copy, cắt ghép hay tô lại pixel của pack.
- Các `manifest.json` của pack không ghi giấy phép. Pack được tải về dưới dạng free, nhưng trước khi phát hành game nên kiểm tra lại điều khoản ở trang tải.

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
5. **Giảm còn 60 màu**, không chấm nhiễu. Icon của pack thường dùng 50–60 màu.
6. Xuất 32 px, rồi phóng to giữ nét lên 64 và 128.

Palette nằm trong `IN_RAMP` (ví dụ `-taupe`) và các icon chuỗi sét, lọ acid được làm nét *trước* khi phủ màu. Nhờ vậy mọi pixel nằm trong dải màu. Làm nét sau khi phủ màu sẽ đẩy vùng tối và sáng thành đen hoặc trắng tuyệt đối #000/#FFF. Các icon SMG và sniper bản vàng vẫn dùng cách cũ để giữ nguyên bản đã duyệt.

Mọi yếu tố ngẫu nhiên đều lấy seed theo tên icon và tên bố cục, nên chạy lại luôn ra cùng một hình.

## Quy tắc style đã chốt

Các quy tắc này rút ra từ những lần duyệt icon:

- **Không vẽ khẩu súng.** Icon chỉ thể hiện thứ súng bắn ra: đạn, tia, lọ.
- **Không vẽ kẻ địch.** Hiệu ứng như "xuyên 6 mục tiêu" được gợi ý bằng chính hiệu ứng (6 điểm lóe trên tia sét).
- **Hình vuông 32×32**, phủ kín, không có góc trong suốt.
- **Một tông màu chính cho mỗi icon**, dải từ gần đen đến sáng. Dải có thể đổi sắc theo độ sáng như pack, ví dụ acid: tối thì xanh ngọc, sáng thì xanh chanh. Có thể thêm một màu phụ cho chi tiết vật liệu, ví dụ nắp thép của lọ acid, qua dải `METAL` trong `acid_icon.py`. Kim loại đọc ra nhờ dải phản quang gắt nằm sát dải tối.
- **Không để chói:** phần sáng nhất nên dừng ở màu kem của tông đó thay vì trắng tinh. Độ sáng trung bình khoảng 0.5–0.7 là hợp với bộ (đo bằng `icon_stats.py`, xem số liệu pack ở mục Tham khảo).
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
| Súng acid | `acid-vial-volley`, `acid-vial-fan`, `acid-vial-tumble` | Vẽ lại theo `alchemy:acidic-vial`: nền xanh ngọc tối, thủy tinh trong, nắp thép, khói acid; 3 lọ to nhỏ theo luật xa gần; chưa chọn bố cục |

## Thêm icon mới

1. **Xem icon mẫu cùng loại trong các pack** (mục Tham khảo ở trên) để chọn cách vẽ chủ thể và dải màu.
2. **Chọn script mẫu.** `acid_icon.py` hợp khi chủ thể phát sáng hoặc là vật thể có cấu tạo. `sniper_icon.py` hợp khi chủ thể là một vật thể đặc. Copy thành `src/<ten>_icon.py`.
3. **Đổi `NAME`.** Đây là tiền tố tên file và cũng là seed ngẫu nhiên, nên phải là duy nhất.
4. **Tạo dải màu:** 8 mốc `(mức sáng, (R, G, B))` cùng một sắc độ. Đặt màu chủ đạo ở khoảng mức sáng trung vị của hình (thường khoảng 0.4–0.5), mốc 1.0 để màu kem chứ không phải trắng tinh.
5. **Viết `LAYOUTS`:** mỗi bố cục là một hậu tố (ví dụ `"-volley"`) kèm vị trí, kích thước, góc của chủ thể và tâm quầng sáng.
6. **Vẽ chủ thể** trong `light_field()`. Giá trị 0–1 là mức sáng. Dùng `blank()`, `ImageDraw` ở tọa độ art-pixel × `S`, rồi `field.paste(giá_trị, mask=...)`.
7. **Chạy script, tạo bảng xem trước đặt cạnh icon mẫu cùng loại** (xem bảng "Mẫu nên xem"), so số liệu, sửa chỗ lệch lớn nhất trước rồi lặp lại.
8. **Trước khi chạy lại các script cũ**, lưu hash (`shasum 32/*.png > /tmp/before.sha`) rồi kiểm tra (`shasum -c /tmp/before.sha`). Cách này đảm bảo không vô tình đổi icon đã duyệt.

Đổi màu hay thêm bố cục cho icon có sẵn: thêm mục vào `PALETTES` / `LAYOUTS` và `EXPORTS` của script tương ứng. Tên file sẽ là `NAME + palette + layout`.

### Dùng Claude Code trên máy khác

Mở repo bằng Claude Code rồi giao việc, ví dụ:

> Đọc `assests/custom/README.md`, xem các icon mẫu lửa/nổ trong `assests/`. Vẽ icon cho súng phóng lựu theo cùng quy trình và quy tắc style, màu chủ đạo cam, làm 3 bố cục để tôi chọn và đặt cạnh icon mẫu trong bảng xem trước.

## Kiểm tra trước khi commit

Repo này chứa skill `reference-to-game`. Theo `AGENTS.md`, trước khi đưa thay đổi lên cần chạy (từ thư mục gốc repo):

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v   # cần Pillow
node --test tests/runtime.test.mjs
python3 tests/check_repo.py
```
