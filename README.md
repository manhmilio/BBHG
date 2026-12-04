# BBHG — Bybit Hedge Grid/Scalping Bot

Bot giao dịch tự động trên Bybit USDT Perpetual (Hedge Mode), chạy nhiều chiến lược scalping song song. Xem phân tích chi tiết logic nghiệp vụ tại [`docs/analize.md`](docs/analize.md).

## 1. Yêu cầu trước khi chạy

### 1.1. Tài khoản Bybit
- Tạo API Key tại Bybit (Demo Trading hoặc Mainnet thật).
- **Quyền hạn chỉ cấp Order + Position — KHÔNG cấp quyền Wallet** (để key bị lộ cũng không rút được tiền).
- **Bật Hedge Mode thủ công** trên tài khoản futures (Bybit App/Web → Positions → Position Mode → Hedge Mode) **trước khi chạy bot** — bot sẽ cố tự bật qua API nhưng không phải lúc nào cũng thành công, nên cần bật tay trước để chắc chắn.

### 1.2. Discord Webhook (thay cho Telegram)
Bot gửi thông báo mở/đóng lệnh, báo cáo tuần/tháng, cảnh báo sự cố qua Discord Webhook:
1. Vào channel Discord muốn nhận tin → **Edit Channel → Integrations → Webhooks → New Webhook**.
2. Copy Webhook URL (dạng `https://discord.com/api/webhooks/<id>/<token>`).

### 1.3. Python
- Python 3.12 (khuyến nghị). Dùng virtualenv riêng, không cài vào Python hệ thống.

### 1.4. Đồng hồ hệ thống (Windows)
Bybit từ chối request nếu giờ máy lệch quá nhiều so với server (ErrCode 10002). Trước khi chạy, đảm bảo Windows Time Service đang chạy và đã đồng bộ:
```powershell
net start w32time
w32tm /resync /force
```
(Chạy PowerShell với quyền Administrator.)

## 2. Cài đặt lần đầu

```powershell
cd D:\CryptoBot\BBHG

# Tạo virtualenv
python -m venv venv

# Cài dependencies
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# Tạo file cấu hình thật từ mẫu
copy .env.example .env
```

Mở `.env` và điền:

| Biến | Giá trị |
|---|---|
| `BYBIT_API_KEY` | API key Bybit |
| `BYBIT_API_SECRET` | API secret Bybit |
| `BYBIT_MODE` | `demo` (Demo Trading, tiền giả) hoặc giá trị khác cho mainnet thật |
| `DISCORD_WEBHOOK_URL` | Webhook URL lấy ở bước 1.2 |

Các biến còn lại (`LEVERAGE`, `MAX_RISK_USD`, `DISABLED_STRATEGIES`, các ngưỡng risk...) đã có giá trị mặc định đang dùng — chỉ chỉnh nếu hiểu rõ tác động (xem comment lịch sử ngay trong `.env.example` và phần quản trị rủi ro trong `docs/analize.md`).

## 3. Khởi động bot

### Cách 1 — Chạy 24/7 tự khởi động lại khi crash (khuyến nghị)
```powershell
cd D:\CryptoBot\BBHG
.\run-demo.ps1
```
- Tự restart nếu tiến trình Python dừng (sau 5s).
- Chống chạy trùng: script tự phát hiện nếu đã có tiến trình bot chạy và thoát.
- Log ghi vào `logs\demo_YYYY-MM-DD.log` (UTF-8).
- Dừng hẳn: `Ctrl+C` trong cửa sổ PowerShell đang chạy script.

### Cách 2 — Chạy trực tiếp (không tự restart, để debug)
```powershell
cd D:\CryptoBot\BBHG
.\venv\Scripts\python.exe bybit_hedge_grid_bot.py
```

## 4. Kiểm tra bot đang chạy đúng

- Log khởi động phải hiện: `Ket noi Bybit che do: DEMO TRADING ...` (hoặc mainnet, tùy `BYBIT_MODE`), không còn lỗi `ErrCode 10002`.
- Dòng log liệt kê số luồng đang hoạt động / tạm tắt theo `DISABLED_STRATEGIES`.
- Khi có lệnh mở/đóng, kiểm tra tin nhắn xuất hiện ở channel Discord đã cấu hình webhook.
- Đối chiếu `grid_bot_log.csv` (sổ nhật ký giao dịch) với lịch sử lệnh trên Bybit.

## 5. Lưu ý an toàn

- Không commit file `.env` (chứa API key/secret thật) lên bất kỳ repo công khai nào.
- Nên quan sát vài giờ đầu trên Demo Trading trước khi chuyển `BYBIT_MODE` sang chạy vốn thật.
- Xem [`docs/analize.md`](docs/analize.md) để hiểu rõ chiến lược nào đang thực sự mở lệnh mới, chiến lược nào chỉ đang "run-off" (giữ lệnh cũ, không mở lệnh mới), và các sự cố vận hành đã từng xảy ra.
