# Phân tích nghiệp vụ: Hệ thống giao dịch tự động Bybit (BBHG)

> Góc nhìn: nghiệp vụ tài chính/ngân hàng (quản trị rủi ro, hạn mức vốn, kiểm soát vận hành) — không đi sâu code, chỉ dịch logic phần mềm sang ngôn ngữ quản trị rủi ro tài chính.

## 1. Bản chất sản phẩm

Đây là một **hệ thống tự động hóa giao dịch ký quỹ (margin trading desk tự động)** cho thị trường hợp đồng vĩnh cửu (Perpetual Futures) trên sàn Bybit, vận hành bằng vốn thật (mainnet), quy mô nhỏ (vốn chủ sở hữu ~$200–400). Về bản chất nghiệp vụ, nó đóng vai trò như một **"desk giao dịch thuật toán đa chiến lược" (multi-strategy algo desk)** với:

- Một **front office** (các "chiến lược"/tier) sinh tín hiệu giao dịch.
- Một **risk/middle office** tích hợp (position sizing, hạn mức ký quỹ, circuit breaker) kiểm soát trước khi lệnh được gửi.
- Một **execution layer** đặt lệnh, quản lý SL/TP như một "settlement/clearing" tự động.
- Không có **back office con người giám sát realtime** — toàn bộ pipeline chạy không giám sát 24/7, chỉ có log + cảnh báo Telegram.

## 2. Kiến trúc tổ chức: mô hình "nhiều desk song song, tách bạch sổ"

Hệ thống chia thành nhiều **"desk" (tier/strategy) độc lập**, mỗi desk:
- Có **book riêng** (không trùng symbol với desk khác tại một thời điểm — cơ chế `tracked_symbols`).
- Có **hạn mức rủi ro riêng/lệnh** (`*_TARGET_RISK_USD`), **hạn mức số lệnh mở đồng thời riêng** (`*_SLOTS`).
- Có **vòng đời bật/tắt độc lập** qua `DISABLED_STRATEGIES` — khi một desk bị "đóng", các vị thế đang mở KHÔNG bị thanh lý cưỡng chế, chỉ dừng mở lệnh mới (nguyên tắc "run-off book", giống thông lệ ngân hàng đóng một dòng sản phẩm: để sổ hiện hữu tự đáo hạn, không ép thanh lý).

Tính đến bản cấu hình mới nhất trong `.env.example` (15/09/2026), **chỉ còn đúng 1 desk đang mở lệnh mới trên tài khoản thật**:

- **`tierobshort` (M_OrderBlockShort — Config 1)**: chiến lược Short duy nhất, dò vùng kháng cự "Order Block" trên khung M5, vào lệnh khi giá phản ứng tại vùng hoặc có mẫu hình "xuyên-rồi-quay-lại" (2 nến). Toàn bộ ~13 desk khác (M3, M4, M6, M8, M11–M15, Corys, Top5Gain, OrderBlock-Long, OB-Short2...) đều nằm trong `DISABLED_STRATEGIES` — tức đã dừng nhận lệnh mới, chỉ còn chạy "chế độ thanh lý tự nhiên" nếu có vị thế tồn đọng.

Đây phản ánh đúng thông lệ quản trị rủi ro: sau một chuỗi thử nghiệm A/B (so sánh Config 1 vs Config 2, Long vs Short), **vốn được dồn về nhánh có hiệu suất đã được kiểm chứng tốt nhất trên dữ liệu thật**, các nhánh kém hiệu quả bị loại bỏ dần.

## 3. Quy trình nghiệp vụ một "giao dịch" (deal lifecycle)

Tương tự lifecycle một giao dịch ký quỹ tại một bàn giao dịch:

### Bước 1 — Sàng lọc tài sản (Universe screening)
`get_top_movers()` quét toàn bộ cặp USDT Perpetual, loại tài sản thanh khoản thấp (`MIN_24H_TURNOVER_USDT = 1,000,000 USD/24h`), ưu tiên tài sản biến động mạnh nhất. Với `tierobshort`: chỉ xét **top 7–30 coin giảm giá mạnh nhất 24h** (rank_lo=7, rank_hi=30) — tương tự việc một desk chỉ giao dịch trong danh sách tài sản đủ điều kiện (eligible universe), loại trừ tài sản kém thanh khoản để giảm rủi ro trượt giá (slippage risk).

### Bước 2 — Phát tín hiệu (Signal generation)
Hàm `evaluate_orderblock_reaction_short()` xác định vùng cung (kháng cự) trên biểu đồ M5, sinh tín hiệu Entry + Stop-Loss (SL) dựa trên cấu trúc giá — tương đương một **mô hình định giá rủi ro kỹ thuật (technical risk model)** để xác định điểm vào và điểm cắt lỗ.

### Bước 3 — Định lượng rủi ro & khối lượng lệnh (Position sizing / risk budgeting)
Đây là lớp quan trọng nhất về nghiệp vụ rủi ro:

- **Hạn mức rủi ro mỗi giao dịch (Risk per Trade / "1R")**: cố định bằng tiền, hiện tại `OB_SHORT_TARGET_RISK_USD = 5 USD/lệnh`.
- **Công thức sizing**: `Khối lượng = Hạn mức rủi ro ($) ÷ |Giá vào − Giá SL|` — đây chính là nguyên lý **risk-based position sizing** chuẩn trong quản trị rủi ro trading desk: không định cỡ lệnh theo % vốn hay theo "cảm tính", mà theo đúng số tiền tối đa chấp nhận mất nếu kịch bản xấu nhất (chạm SL) xảy ra.
- **Bracket TP:SL cố định 1:1** (`OB_SHORT_FIXED_RR_SL_MULT = 2.5`): sau khi vào lệnh, SL được nới ra 2.5 lần khoảng cách gốc, TP đặt đối xứng — tương tự việc thiết lập **giới hạn lãi/lỗ đối xứng (symmetric P&L bracket)** cho một vị thế, đóng toàn bộ 100% tại một trong hai mức, không chia nhiều nấc.
- **Giới hạn số lệnh mở đồng thời (desk exposure cap)**: `OB_SHORT_SLOTS = 15` — giới hạn tổng số vị thế đồng thời, tương đương **hạn mức exposure gộp (aggregate exposure limit)** của một desk.

### Bước 4 — Kiểm tra ký quỹ & đòn bẩy (Margin & leverage control — tương tự kiểm tra hạn mức tín dụng trước giao dịch)
Trước khi gửi lệnh, hệ thống thực hiện **pre-trade margin check**:
- Đòn bẩy danh nghĩa `LEVERAGE = 5x`, nhưng **tự động hạ xuống mức sàn tối đa mà từng tài sản cho phép** nếu thị trường giới hạn thấp hơn (không bao giờ xin vượt mức sàn — nguyên tắc tránh "over-leveraging" ngoài ý muốn).
- **Đệm ký quỹ tối thiểu (`MIN_FREE_MARGIN_BUFFER_PCT = 15%`)**: sau khi trừ margin cho lệnh mới, số dư khả dụng còn lại phải ≥ 15% — tương tự khái niệm **capital buffer/liquidity buffer** trong ngân hàng: không bao giờ dùng hết hạn mức ký quỹ, luôn giữ đệm an toàn chống biến động.
- Có phiên bản nâng cao `ensure_hedge_mode_and_dynamic_leverage()`: tính đòn bẩy động sao cho **giá thanh lý (liquidation price) luôn cách xa điểm Stop-Loss một khoảng đệm bằng 0.5R**, đảm bảo SL luôn được kích hoạt trước khi lệnh bị sàn thanh lý cưỡng chế — đây là kiểm soát rủi ro vận hành rất quan trọng (tránh để sàn "forced-liquidate" thay vì để hệ thống tự cắt lỗ theo kế hoạch).

### Bước 5 — Kiểm tra thanh khoản trước khi khớp (Pre-trade liquidity check)
`orderbook_liquidity_within_bound()`: kiểm tra sổ lệnh phải có **thanh khoản dư ≥ 130% khối lượng cần khớp** (`MIN_LIQUIDITY_FILL_RATIO = 1.3`) trước khi đặt lệnh — tương đương kiểm tra **độ sâu thị trường (market depth check)** trước khi thực hiện một giao dịch lớn, tránh khớp từng phần gây hiểu sai trạng thái vị thế.

### Bước 6 — Thực thi & Clearing (Entry → SL/TP thật trên sàn)
Lệnh Entry là Limit "IOC gần như Market" (marketable limit), ngay sau đó đặt **SL/TP là lệnh Limit/Conditional reduce-only THẬT trên sàn** (không phải theo dõi nội bộ rồi tự đóng) — tương đương việc **chốt hợp đồng phòng vệ rủi ro (hedge) tại sàn giao dịch/CCP ngay khi khớp deal**, không phụ thuộc vào uptime của hệ thống nội bộ. Đây là thiết kế đúng chuẩn: nếu bot sập, vị thế vẫn được bảo vệ vì lệnh bảo vệ đã nằm trên sổ lệnh sàn.

### Bước 7 — Giám sát & đóng lệnh
`_monitor_cycle()` theo dõi, với cơ chế trailing-stop (cho một số chiến lược) khóa lợi nhuận tối thiểu khi đạt ngưỡng R nhất định. Mỗi lệnh đóng được ghi `grid_bot_log.csv` (sổ nhật ký giao dịch — tương tự trade ledger) và gửi báo cáo Telegram ngay lập tức.

## 4. Lớp kiểm soát rủi ro tổng (Risk governance layer) — `DailyRiskGuard`

Đây là "ủy ban rủi ro" tự động, áp dụng **chung cho mọi desk**, chạy thread-safe:

| Cơ chế | Vai trò nghiệp vụ | Trạng thái hiện tại |
|---|---|---|
| **Circuit breaker lỗ ngày** (`DAILY_LOSS_LIMIT_PCT`) | Dừng toàn bộ việc mở lệnh mới nếu lỗ ròng trong ngày (UTC) vượt X% vốn đầu ngày | Đã set **100% (vô hiệu hóa thực chất)** — do từng chặn nhầm cả khi không cần thiết, giữ nguyên code nhưng "tắt" qua config |
| **Giới hạn thua liên tiếp** (`MAX_CONSECUTIVE_LOSSES = 20`) | Dừng trong ngày nếu thua 20 lệnh liên tiếp | Đang hoạt động |
| **Ngưỡng dừng theo vốn tuyệt đối** (`M14_TOP3_BALANCE_STOP_USD`) | Tự động dừng mở lệnh mới nếu vốn khả dụng tụt dưới một mốc USD tuyệt đối (bảo toàn vốn gốc) | Cơ chế có trong code nhưng áp dụng cho nhánh M14_TOP3 (hiện đã disabled) |
| **Không giới hạn số lệnh/ngày, không time-exit** | Chủ động bỏ kiểm soát theo khối lượng giao dịch và thời gian giữ lệnh, chỉ dựa vào SL/TP giá | Theo yêu cầu trực tiếp người dùng |

**Nhận xét quản trị rủi ro**: việc đưa `DAILY_LOSS_LIMIT_PCT` lên 100% để "vô hiệu hóa" circuit breaker ngày là một quyết định rủi ro đáng lưu ý — tuyến phòng thủ cấp danh mục (portfolio-level stop) đã bị dỡ bỏ, rủi ro tổng danh mục hiện chỉ còn được kiểm soát ở cấp từng lệnh (SL cố định) và cấp desk (số slot tối đa), không còn **hạn mức lỗ ngày ở cấp toàn tài khoản**.

## 5. Các sự cố vận hành đã xảy ra và bài học rủi ro (Operational Risk Incidents)

Lịch sử comment trong `.env.example` cho thấy đây là một hệ thống đã trải qua **nhiều sự cố thật trên vốn thật**, được xử lý theo đúng vòng lặp quản trị rủi ro vận hành chuẩn: *Incident → Root cause → Kiểm soát bù đắp (compensating control) → Re-test → Áp dụng lại có giám sát*.

1. **Sự cố REUSDT (18/08/2026) — "Rủi ro khớp lệnh từng phần" (Partial-fill risk)**
   Lệnh IOC khối lượng lớn trên coin thanh khoản mỏng chỉ khớp một phần nhỏ, nhưng hệ thống vẫn coi là "vào lệnh thành công" → vị thế mini đóng gần như ngay lập tức → tín hiệu quét lại 2 giây sau vẫn còn hiệu lực → vào lại liên tục trên cùng coin, lặp 13 lần trong ~3.5 phút, lỗ $4.17 chủ yếu do **phí giao dịch lặp lại** (không phải lỗ thị trường thật).
   → **Kiểm soát bù đắp**: thêm kiểm tra độ sâu sổ lệnh (`orderbook_liquidity_within_bound`) *trước* khi đặt lệnh, sau đó siết thêm ngưỡng thanh khoản dư từ 90% lên 130%.

2. **Sự cố ACEUSDT (20/08/2026) — "Rủi ro SL bị sàn từ chối" (Stop-order rejection risk)**
   Vị thế Short mở ra nhưng lệnh SL bị Bybit từ chối (lỗi 110092 — giá đã vượt qua điểm kích hoạt trước khi lệnh được đặt), sau đó lệnh đóng khẩn cấp (IOC) chỉ khớp một phần trên coin thanh khoản mỏng → **vị thế bị bỏ sót không có lệnh bảo vệ (unprotected exposure)**. Phải xử lý thủ công (đặt lại SL).
   → **Kiểm soát bù đắp**: (a) thêm kiểm tra an toàn trước khi vào lệnh trong `run_cycle()`; (b) sửa lỗi hạch toán khối lượng khớp thực tế (thay vì khối lượng dự định) trong `_finish()`; (c) **tạm dừng toàn bộ cơ chế Short** trên tài khoản thật cho đến khi kiểm chứng kỹ hơn trên Demo + backtest — một phản ứng quản trị rủi ro điển hình: khi phát hiện lỗ hổng kiểm soát ảnh hưởng đến an toàn vị thế, dừng cả dòng sản phẩm liên quan, không chỉ sửa lỗi điểm.

3. **Rủi ro circuit breaker "quá nhạy" chặn nhầm giao dịch hợp lệ (01/09/2026)**
   Circuit breaker lỗ ngày từng chặn cả 2 tài khoản live (lỗ 17.32% và 34.89%) sau một chuỗi thua gần đó — do bot không giới hạn time-exit/số lệnh nên biến động lỗ ngày lớn hơn kỳ vọng ban đầu khi thiết kế ngưỡng. Người dùng chọn vô hiệu hóa ngưỡng (nâng lên 10000%) thay vì điều chỉnh ngưỡng hợp lý hơn — đây là điểm cần lưu ý vì làm mất một tầng kiểm soát rủi ro cấp danh mục (xem mục 4).

4. **Rủi ro mô hình (Model risk) — chiến lược M12 "Hedge Long"**: bị thay thế hoàn toàn sau khi kiểm chứng (Train/Validate/Holdout) cho thấy **không có edge thống kê đáng tin cậy** qua 2 bộ dữ liệu độc lập — một ví dụ tốt về quy trình kiểm định mô hình (model validation) trước khi loại bỏ, tránh duy trì một chiến lược không có cơ sở thống kê.

5. **Rủi ro mô hình — chiến lược `tierorderblock` (Long)**: chạy live 157 lệnh, lỗ ròng -264 USD = toàn bộ -22% tài khoản, đã thử giảm nửa khối lượng + cooldown 6h/coin nhưng vẫn lỗ tiếp → **dừng hẳn chiều Long** của chiến lược Order Block, chỉ giữ chiều Short — một quyết định cắt lỗ ở cấp chiến lược (strategy-level stop-loss), tương tự việc một bàn giao dịch rút một trader/thuật toán ra khỏi sàn khi hiệu suất không đạt.

## 6. Nhận định quản trị rủi ro tổng thể

**Điểm mạnh về thiết kế kiểm soát:**
- Position sizing dựa trên rủi ro tuyệt đối bằng tiền (risk-based sizing), không theo cảm tính.
- SL/TP là lệnh thật trên sàn (self-protecting), không phụ thuộc uptime hệ thống.
- Tách bạch sổ theo desk/chiến lược, cho phép tắt một chiến lược mà không ảnh hưởng chiến lược khác (run-off, không ép thanh lý).
- Có kiểm tra margin, thanh khoản, đòn bẩy hiệu dụng trước khi vào lệnh (pre-trade control).
- Có vòng lặp phản ứng sự cố rõ ràng (incident → fix → re-validate → giám sát) với nhiều bằng chứng kiểm chứng thống kê trước khi triển khai lại.

**Điểm cần lưu ý (rủi ro còn tồn đọng):**
- **Circuit breaker cấp danh mục (lỗ ngày toàn tài khoản) đã bị vô hiệu hóa thực chất** (đặt 100%) — hiện không còn tuyến phòng thủ tự động nào chặn một ngày lỗ nặng bất thường ở cấp toàn tài khoản, rủi ro chỉ được chặn ở cấp từng lệnh/desk.
- Không có kiểm soát theo **lịch tin tức vĩ mô** (NFP/CPI/lãi suất) — rủi ro biến động đột ngột do sự kiện vĩ mô chưa được lọc.
- Toàn bộ hệ thống vận hành **không có giám sát realtime của con người**, chỉ dựa vào log + Telegram — mọi lỗi logic mới (như ACEUSDT) chỉ được phát hiện sau khi đã gây tổn thất thực tế.
- Nhiều tham số được điều chỉnh liên tục theo yêu cầu trực tiếp người dùng dựa trên backtest ngắn/mẫu nhỏ (vài chục–vài trăm lệnh) — rủi ro **overfitting tham số** trên dữ liệu lịch sử ngắn vẫn tồn tại, dù có áp dụng kiểm định Train/Validate/Holdout cho một số chiến lược (M12, M13).
