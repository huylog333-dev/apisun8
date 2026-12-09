# -*- coding: utf-8 -*-
"""
SUNVIW - API JSON.  SUN: 13 LOGIC DỰ ĐOÁN (SEQ13v6) dựa trên CHUỖI TÀI/XỈU + XÚC XẮC + TỔNG gần nhất (KHÔNG dùng MD5) · HITCLUB: 2 bàn (TX thường + TX MD5) dùng cùng bộ 13 logic

Chạy:
    pip install flask websocket-client          # websocket-client: nguồn SUN = WebSocket Sun.Win trực tiếp (cùng thư viện auto cược LC79 đang dùng)
    python sunviw_api.py                      # mặc định http://0.0.0.0:5000
    python sunviw_api.py --port 8080
    python sunviw_api.py --flip               # BẬT bẻ final của SUN (mặc định TẮT; hoặc SUNVIW_FLIP=1, hoặc sửa FLIP_FINAL_DEFAULT)
    python sunviw_api.py --wr-flip            # BẬT FLIP TRỌNG SỐ WR của SUN: ván CŨ nhất nặng nhất -> giảm dần tới ván MỚI nhất (--no-wr-flip = tắt; hoặc SUNVIW_WR_FLIP=1|0, hoặc sửa WR_FLIP_WEIGHT_DEFAULT)
    python sunviw_api.py --no-af              # TẮT AF của SUN (--af = bật · --af-low 37 / --af-high 63 = ngưỡng bẻ logic · --af-min 13 = số ván tối thiểu · --af-mode-window 7 / --af-mode-below 45 = bẻ theo WR chế độ · --af-flip / --af-no-flip = bẻ riêng AF)
                                              #           hoặc env SUNVIW_AF / SUNVIW_AF_LOW / SUNVIW_AF_HIGH / SUNVIW_AF_MIN / SUNVIW_AF_MODE_WINDOW / SUNVIW_AF_MODE_MIN / SUNVIW_AF_MODE_BELOW / SUNVIW_AF_MODE_FLIP (bước 3 bẻ chế độ, mặc định TẮT · --af-mode-flip / --af-no-mode-flip) / SUNVIW_AF_FLIP, hoặc sửa AF_*_DEFAULT ở khối "CONFIG AF"
    python sunviw_api.py --af-flip-ct         # CHỈ bẻ final của AF khi chế độ CAO/THẤP (chế độ ALL giữ nguyên; --af-no-flip-ct = tắt; hoặc SUNVIW_AF_FLIP_CT=1|0, hoặc sửa AF_FLIP_FINAL_CT_DEFAULT)
    python sunviw_api.py --af-flip-cao        # CHỈ bẻ final của AF khi chế độ CAO (THẤP + ALL giữ nguyên; --af-no-flip-cao = tắt; hoặc SUNVIW_AF_FLIP_CAO=1|0, hoặc sửa AF_FLIP_FINAL_CAO_DEFAULT)
    python sunviw_api.py --af-flip-thap       # CHỈ bẻ final của AF khi chế độ THẤP (CAO + ALL giữ nguyên; --af-no-flip-thap = tắt; hoặc SUNVIW_AF_FLIP_THAP=1|0, hoặc sửa AF_FLIP_FINAL_THAP_DEFAULT)
                                              #   ⇒ TÁCH RIÊNG: vd theo final CAO nhưng bẻ final THẤP  =  --af-flip-thap (không bật --af-flip-cao). --af-flip-ct = bật CẢ CAO + THẤP (giữ như cũ)
    python sunviw_api.py --af-flip-all        # CHỈ bẻ final của AF khi chế độ ALL (CAO/THẤP giữ nguyên; --af-no-flip-all = tắt; hoặc SUNVIW_AF_FLIP_ALL=1|0, hoặc sửa AF_FLIP_FINAL_ALL_DEFAULT)

Endpoint:
    GET /api/predictsun          -> [SUN] JSON dự đoán (đọc từ cache, trả về ngay). /api/predict = tên cũ, giữ để tool cũ không hỏng
    GET /api/predictsun?detail=1 -> thêm chi_tiet: vote từng logic + WR từng logic
    GET /api/predicthittxthuong  -> [HITCLUB · bàn TX THƯỜNG] JSON dự đoán, cùng cấu trúc /api/predictsun (game="hitclub", ban="hittxthuong"); cũng có ?hist=N · ?detail=1
    GET /api/predicthittxmd5     -> [HITCLUB · bàn TX MD5] như trên (ban="hittxmd5")
    ...?hist=N                   -> (mọi game) thêm lich_su: N ván đúng/sai gần nhất, mới -> cũ
    GET /api/predictlcmd5        -> [LC MD5] JSON dự đoán (game="lc79", ban="lcmd5"; tên cũ Tele68 MD5 — /api/predicttele68txmd5 vẫn chạy như alias); nguồn trả CẢ DANH SÁCH ~105 phiên, tool chỉ lưu thêm phiên chưa có, dự đoán phiên mới nhất + 1 và giữ tới khi API trả kết quả phiên đó (xem khối "CONFIG LC")
    GET /api/predictlchu         -> [LC HŨ] JSON dự đoán (game="lc79", ban="lchu"); nguồn https://wtx.tele68.com/v1/tx/sessions (cùng định dạng list với LC MD5), config + data RIÊNG (khối "CONFIG LC"). Key game LC79 dùng được cả 2 bàn LC
    GET /api/predictbetvipmd5    -> [BETVIP MD5] JSON dự đoán (game="betvip", ban="betvipmd5"); cùng cấu trúc LC, config + data RIÊNG (khối "CONFIG BETVIP"). Key game BetVip (tiền tố BETVIP-) dùng được cả 2 bàn BetVip; key game khác / key cũ "mọi game" KHÔNG vào được
    GET /api/predictbetviphu     -> [BETVIP HŨ] như trên (ban="betviphu")
    GET /api/predictmax789md5    -> [MAX789 MD5] JSON dự đoán (game="max789", ban="max789md5"); nguồn trả CẢ DANH SÁCH phiên [{SessionId, FirstDice, SecondDice, ThirdDice, DiceSum, BetSide, CreatedDate}, ...] (phiên ĐẦU = MỚI NHẤT), cùng cơ chế LC / BetVip, config + data RIÊNG (khối "CONFIG MAX789"). Key game Max789 (tiền tố MAX789-) dùng được cả 2 bàn Max789; key game khác / key cũ "mọi game" KHÔNG vào được
    GET /api/predictmax789hu     -> [MAX789 HŨ] như trên (ban="max789hu")
    GET /tool/autocuoc           -> (chuyển hướng 302 sang https://toolautocuoclc79.netlify.app/ — đổi bằng AUTOBET_UI_URL) [AUTO CƯỢC LC79 · 1 TÀI KHOẢN = 1 TAB, 2 BÀN MD5 + HŨ: luật cược riêng từng bàn, mục tiêu SỐ DƯ + sàn số dư + chốt lời đuổi + tự rút DÙNG CHUNG] trang web điều khiển auto cược + auto rút (thay bot Telegram): đăng nhập LC79, bật/tắt từng luật (gấp thếp có hệ số/trần/số bậc, gỡ lỗ, Fibonacci, cược theo % số dư, đảo chiều, lọc phong độ dự đoán, chỉ 1 cửa, giảm cược, pause, chốt lãi/cắt lỗ/giới hạn từng bàn, dừng khi số dư đạt, sàn số dư, chốt lời đuổi, tự rút Momo/Ngân hàng), biểu đồ lãi/lỗ. GIAO DIỆN BỊ ẨN: chỉ có ô nhập KEY AUTO CƯỢC LC (game "autolc", tiền tố AUTOLC-, tạo ở /api/admin); nhập đúng key mới nhận được giao diện, và MỖI request /tool/autocuoc/api/* (kể cả nhận dự đoán) đều phải kèm X-User-Key + X-HWID. Mỗi key chỉ thấy tài khoản LC79 của mình; key hết hạn -> phiên auto cược tự dừng. Chạy gunicorn --workers 1 (xem khối "AUTO CƯỢC LC79")
    GET /api/html                -> panel HTML theo dõi Sun + Hit, đổi qua lại, chọn số ván lịch sử. CHỈ MỞ KHI ADMIN CHÍNH DUYỆT THIẾT BỊ (HWID): máy lạ thấy bảng "Đang chờ admin duyệt", được duyệt thì tự mở, KHÔNG cần key, vào cả Sun + Hit
    GET /api/panel/status        -> panel hỏi trạng thái duyệt của thiết bị này (gửi yêu cầu lần đầu): {"status": "approved" | "pending" | "denied" | "limit"} (xem khối "DUYỆT THIẾT BỊ VÀO PANEL")
    GET /api/admin/panel (+ POST /approve · /deny · /remove · /ban · /unban) -> admin CHÍNH xem + duyệt / từ chối / gỡ quyền / BAN (danh sách đen: chặn cả IP + thiết bị khỏi /api/html, trả 404) thiết bị vào panel (mục "Duyệt thiết bị vào panel HTML" ở trang /api/admin)
    GET|POST /api/admin/offserver -> OFF SERVER THEO TỪNG BÀN / GAME (CHỈ admin chính, tab "Off server" ở /api/admin): tắt bàn nào (Sun · Hit TX Thường · Hit TX MD5 · LC MD5 · LC Hũ) hay cả game (Sun · Hit · LC79) hay tất cả thì CHỈ tool dùng bàn đó nhận 503 {"server_off": true} và không có dự đoán — các bàn khác chạy bình thường; server + panel HTML (thiết bị đã duyệt / admin chính) vẫn cập nhật. POST {"tables":["lcmd5"],"off":true} | {"games":["lc79"],"off":true} | {"all":true,"off":false} (kiểu cũ {"off":true} = tất cả). Endpoint dự đoán LUÔN đòi key admin tạo + kiểm lại ngay trong view (xem khối "OFF SERVER"). Lưu file, còn sau restart
    GET /api/admin/cuocstatus    -> (admin CHÍNH) bảng TOÀN BỘ tài khoản đang / đã dùng auto cược; bấm 1 dòng xem hồ sơ: chiến thuật đã chọn, số dư, tổng lãi/lỗ, thắng/thua, tổng đã cược, log + ván gần nhất; POST /api/admin/cuocstatus/action {id, act: stop|remove}
    BOT TELEGRAM (ẨN HOÀN TOÀN, xem khối "BOT TELEGRAM BÁN KEY"): /<slug-bí-mật>/{catalog,buy,mykeys,keycheck,keyreset,seed,bc_claim,bc_done,bc_log,bc_msgs,bc_delclaim,bc_deldone} — slug suy ra từ SUNVIW_BOT_SECRET, mọi request ký HMAC, sai bất kỳ điều gì -> 404. Bot mua key + lấy giá / link game / cấu hình / danh sách admin ở đây.
    GET|POST /api/admin/bot (+ /game · /cfg) -> panel: giá gốc từng gói, link game, bán/ẩn game, cấu hình bot (CSKH, box feedback, nạp tối thiểu..., admin chính + ngân hàng CHỈ admin chính) — quyền botcfg
    GET|POST /api/admin/broadcast (+ /send · /cancel · /delete) -> gửi thông báo tới TOÀN BỘ khách của bot (bot nhận ở lần đồng bộ kế tiếp) · /delete = XÓA thông báo ĐÃ GỬI ở MỌI khách (bot tự deleteMessage từng khung chat) — quyền broadcast
    POST /api/admin/keys/perms   -> CHỈ admin chính: đặt quyền + Chat ID Telegram cho 1 key admin phụ (xem khối "QUYỀN ADMIN PHỤ")
    GET /health                  -> CÔNG KHAI, chỉ {"ok":true} (healthcheck). Health đầy đủ: GET /api/admin/health (admin chính, header X-Admin-Token)
    GET /api/admin               -> trang quản trị: MỘT ô nhập key, server tự nhận diện admin chính / admin phụ / key người dùng / key không tồn tại — tạo / xóa (tích chọn nhiều key) / xem key, MỌI key gắn HWID thiết bị (1 key dùng được N thiết bị), hiện lần dùng gần nhất, KHÔNG hiện ở trang chủ (xem khối "CONFIG KEY / ADMIN")
    CỔNG ADMIN (xem khối "CỔNG DUYỆT THIẾT BỊ VÀO TRANG ADMIN"): đường dẫn admin chỉ là VỎ "Đang chờ admin duyệt"; giao diện thật nằm ở <đường dẫn admin>/ui và CHỈ phát cho thiết bị admin chính đã duyệt
                                  (tab "Cổng admin"). Admin chính mở khóa máy mình bằng mật khẩu ở ô "Admin chính" của vỏ. Tắt cổng: SUNVIW_ADMIN_GATE=0.
    CHAT LC79 (tab "Chat LC79", quyền "chat"): tk + mk MÃ HÓA khi lưu · khung giờ chat · giới hạn N tin / giờ · tự nối lại khi gửi lỗi · bộ nội dung lưu sẵn (preset): POST /api/admin/chat/preset
    POST /api/admin/keys/add-time -> CỘNG GIỜ cho key (nút "+1 giờ" ở trang /api/admin; admin chính + admin phụ): {"key"|"keys":[...], "amount": N, "unit": "hour"|"day"|"week"|"month"} (hoặc "hours": N kiểu cũ) · tối đa 365 ngày mỗi lần · admin phụ chỉ key mình tạo · key hết hạn được tính lại từ bây giờ
    POST /api/key/check          -> tool xác thực + GẮN THIẾT BỊ + KÍCH HOẠT (lần đầu dùng thành công mới bắt đầu tính hạn) cho key người dùng: {"key":"...","hwid":"..."} (hoặc header X-HWID) -> {"ok":true,"het_han":<epoch>,"con_lai_giay":N}
    POST /api/history/clear      -> XÓA LỊCH SỬ DỰ ĐOÁN hiển thị: {"game":"sun"|"hittxthuong"|"hittxmd5"|"hitclub"|"all"} (nút "Xóa lịch sử" ở panel /api/html). CHỈ ẩn lich_su + số liệu đúng/sai đã hiển thị bằng 1 mốc phiên (file riêng),
                                    KHÔNG xóa dữ liệu nào khác và KHÔNG ảnh hưởng các logic / WR / AF dự đoán (xem khối "CONFIG XÓA LỊCH SỬ"; tắt hẳn bằng SUNVIW_HIST_CLEAR=0)
    POST /api/history/wipe       -> XÓA SẠCH data của game: {"game":"sun"|"hittxthuong"|"hittxmd5"|"hitclub"|"lcmd5"|"lchu"|"all","confirm":true} (nút "☠ Xóa data game" ở panel; xóa thật lịch sử xúc xắc + ván đã chấm, không hoàn tác)
    POST /api/history/regrade    -> TÍNH LẠI đúng/sai TOÀN BỘ ván đã lưu theo CONFIG HIỆN TẠI: {"game":"sun"|"hittxthuong"|"hittxmd5"|"hitclub"|"lcmd5"|"lchu"|"all"} (nút "🔄 Tính lại theo config" ở panel /api/html). Giữ nguyên lịch sử, dùng lại votes đã lưu nên không phải đợi ván mới
    GET /api/ips                 -> (CHỈ panel đã duyệt / admin chính; key khách bị 403) DANH SÁCH IP đang dùng + đã từng dùng API (tab "IP" của panel đọc từ đây; có SUNVIW_ADMIN_KEY thì cần header X-Admin-Key hoặc ?key=)

JSON /api/predict:
    {
      "ok": true,
      "phien": 12346,            # phiên được dự đoán (n)
      "du_doan": "TÀI",          # TÀI | XỈU  (mặc định = final của 13 logic SUN; nếu BẬT bẻ final thì = đảo ngược final)
      "be_final": false,         # trạng thái bẻ final đang áp dụng (false = tắt, mặc định)
      "do_tin_cay": 58.4,        # % = trung bình WR CÓ TRỌNG SỐ của các logic đang dùng trong WR_WINDOW ván gần nhất (null nếu chưa chấm ván nào)
                                 #     trọng số: ván mới nhất = WR_WEIGHT_NEWEST (cao nhất), ván cũ giảm dần nhưng có sàn WR_FLOOR (xem "CONFIG WR CÓ TRỌNG SỐ")
      "phien_truoc": 12345,      # phiên mới nhất đã có kết quả (n-1)
      "xuc_xac": [3, 5, 4],      # xúc xắc của phien_truoc (dùng để tính dự đoán)
      "tong": 12,                # tổng xúc xắc của phien_truoc
      "ket_qua_truoc": "TÀI",
      "so_van_wr": 9,            # số ván thực tế đã dùng để tính WR / độ tin cậy
      "tool_dung_sai_10_van": {"dung": 6, "sai": 4, "tong": 10, "chuoi": "✅❌✅✅❌✅❌✅✅❌"},
                                 # đúng/sai của du_doan ở 10 phiên gần nhất (theo be_final hiện tại), chuoi: mới -> cũ, ✅ = đúng · ❌ = sai (đổi icon ở ICON_DUNG / ICON_SAI)
      "stale": false,            # true nếu nguồn SUN (WebSocket Sun.Win) đang mất kết nối / im lặng / lỗi (đang trả kết quả cũ)
      "cap_nhat": "2026-10-09 12:30:01"
    }

/api/predict?detail=1 -> chi_tiet có thêm:
      "final_goc": "XỈU"                                     # final trước khi bẻ (luôn là final gốc của các logic đang dùng)
      "tool_dung_sai_15_van": {"dung": 5, "tong": 9}         # đúng/sai ở WR_WINDOW ván gần nhất (tên khóa giữ nguyên cho tương thích)
      "trong_so_wr": {...}                                   # số ván xét + bảng trọng số (cũ nhất -> mới nhất) đang áp dụng


🧠 13 LOGIC CỦA SUN (SEQ13v6 · thuần chuỗi Tài/Xỉu + xúc xắc + tổng, KHÔNG dùng MD5, KHÔNG cần numpy):
    Mỗi logic là một thuật toán tự học ONLINE trên lịch sử các phiên đã quét (không dùng MD5, không dùng số phiên). Mỗi ván tính lại từ lịch sử, KHÔNG nhìn trước kết quả.
    ⚑ KHI DATA_WIN = 0: MỖI LOGIC CÓ CỬA SỔ DỮ LIỆU RIÊNG (LOGIC_WIN · env SUNVIW_WIN_<TÊN>): chỉ đọc đúng số ván GẦN NHẤT mà nó mạnh nhất (tối đa 500), mọi ván trong cửa sổ trọng số NHƯ NHAU (không decay).
    ⚑ LƯU 5000 VÁN MỖI BÀN (HIST_KEEP = 5000 · env SUNVIW_HIST_KEEP): mỗi bàn của mỗi game lưu tối đa 5000 phiên gần nhất (cửa sổ trượt), tự tích lũy dần theo thời gian.
    ⚑ GIỚI HẠN SỐ VÁN DATA THEO TỪNG GAME (DATA_WIN · SUN: khối "CONFIG SỐ VÁN DÙNG LÀM DATA" · các bàn: khoá "DATA_WIN" trong khối config của chính bàn đó · env SUNVIW_DATA_WIN hoặc <TIỀN TỐ BÀN>DATA_WIN vd. LCMD5_DATA_WIN): vd. 500 = TOOL LUÔN DÙNG ĐÚNG 500 ván gần nhất của bàn đó làm data (MỌI logic đọc đúng 500 ván, bỏ qua cửa sổ riêng LOGIC_WIN); 0 = mỗi logic dùng cửa sổ riêng LOGIC_WIN (mặc định). Đổi xong bấm "🔄 Tính lại theo config" ở panel để chạy lại logic cho các ván đã lưu.
    ⚑ CẢ 13 LOGIC LUÔN BỎ PHIẾU (không cổng thống kê, không phiếu trắng) — co về 50% khi chuỗi ngẫu nhiên chứ không bịa cấu trúc.
      ── 7 logic giữ lại từ SEQ12v5 ──
        REGIME (250) nhịp đảo cầu: tỉ lệ đảo cầu 20 ván gần nhất chia 4 nhóm; học online P(ván sau ĐẢO | nhóm)
        KNNH   (200) láng giềng gần nhất MỜ: so 6/10/14 ván cuối với mọi đoạn cùng độ dài, 15 đoạn gần nhất bỏ phiếu
        SPARSE (500) 257 mô hình TRỄ THƯA (bitset + popcount), bắt cầu cách quãng / XOR lag
        BLKHAZ (400) hazard "bậc thang": (độ dài đợt đã xong k, số đợt liên tiếp cùng độ dài m, độ dài đợt hiện tại L) -> học "cầu 1-1 / 2-2 / 3-3 đã lặp m lần thì bẻ ở đâu". BẺ CẦU #3.
        BOCPD  (400) Bayesian Online Changepoint Detection trên chuỗi GIỐNG/KHÁC ván trước (có ngữ cảnh) — nhận ra đổi chế độ bệt <-> 1-1 nhanh. BỆT / ĐỔI CHẾ ĐỘ.
        GBS    (500) boosting stump trên ~12 đặc trưng cầu (bit cuối, độ dài đợt, chuỗi xen kẽ, cân bằng, tổng...) — phi tuyến nhưng mô hình CỘNG, lr nhỏ + lá tối thiểu nên co về 50% khi không có cấu trúc.
        AFM    (450) Markov bậc 1..4 × 4 hệ số QUÊN (0.90..1.0), trọng số theo log-loss tiên nghiệm gần đây — tự chọn tốc độ quên hợp với cầu.
      ── 6 logic MỚI ở SEQ13v6 (thay PPM6 · RUNCTX · TOTK · CAUTPL · FSHARE: PPM6 / RUNCTX / TOTK trùng phiếu quá nhiều với KNNH · AFM · BLKHAZ · GBS; CAUTPL / FSHARE quá kén cầu — chỉ trên 55% ở 2/8 kiểu cầu thử) ──
        CTW    (450) Context Tree Weighting (KT) độ sâu 8: trung bình Bayes của MỌI cây ngữ cảnh sâu <= 8 -> bắt cầu ngắn lẫn dài, tự co về bậc thấp khi ít mẫu. Yếu: coi cửa sổ là dừng, chậm theo kịp khi cầu đổi chế độ.
        MATCHR (450) khớp hậu tố DÀI NHẤT kiểu PPM*: mọi vị trí trùng ván cuối bỏ phiếu cho ván nằm sau, trọng số = (độ dài khớp)^2 × exp(-tuổi/150). Cực nhanh. Yếu: trùng phiếu với AFM · KNNH.
        FTRL   (450) hồi quy logistic ONLINE (FTRL-Proximal, phạt L1/L2) trên n-gram 1..8 + bit đơn lag 1..12 + độ dài đợt — học kiểu PHÂN BIỆT, khác kiểu ĐẾM của CTW · MATCHR · AFM. Yếu: nhạy tham số.
        ESN2   (300) Echo-State Network 24 nơ-ron (reservoir cố định, seed 7) + ridge readout — bộ nhớ động PHI TUYẾN, bắt cầu nghiêng / trôi chậm. Yếu: khó giải thích, chậm nhất nhóm mới (~15 ms/ván).
        RLS    (400) bộ lọc tuyến tính THÍCH NGHI: AR(6) cập nhật từng ván bằng Recursive Least Squares, hệ số quên 0.99 (nhớ hiệu dụng ~100 ván) — theo kịp đổi chế độ bệt <-> 1-1. Yếu: mù với cầu lag thưa.
        CMIXL  (500) Context Mixing Logistic kiểu PAQ: 9 mô hình con (bậc 1..8 · RUNCTX · tổng · match) trộn bằng hồi quy logistic ridge. HÀM CŨ CÓ SẴN (từng nằm trong SEQ13v4, bị bỏ ở SEQ12v5) — backtest cho thấy thuộc nhóm tốt nhất, nay đưa lại.
    ⚙ 13 là số LẺ: đa số tất cả logic KHÔNG bao giờ hoà; nhóm CAO/THẤP của AF vẫn có thể hoà -> phá hoà bằng phiếu SUN_TIE_LOGIC (mặc định AFM). WR không decay: WR_WEIGHT_NEWEST = WR_FLOOR = 1.0.
    ⚠ ĐỔI BỘ LOGIC -> SUN_SIG đổi thành SEQ13v6: các ván đã chấm của bộ cũ (file sun15_persist / hit15_*.json) bị bỏ khi load, WR / AF của mọi bàn bắt đầu lại từ các ván được chấm lại bằng bộ mới (rebuild từ lịch sử xúc xắc đang giữ).
    ⚠ Các hàm lg_ppm / lg_runctx / lg_totk / lg_cautpl / lg_fshare (5 logic bị bỏ ở SEQ13v6) và lg_blrev / lg_bal / lg_diemk / lg_spec / lg_hmm3 / lg_cpseg vẫn còn trong file nhưng KHÔNG nằm trong SUN_LOGICS (muốn dùng lại thì thêm vào SUN_LOGICS + LOGIC_WIN_DEFAULT).
    ⚠ Bộ mới được backtest walk-forward trên 306 phiên THẬT (khác nhau; data này gần như ngẫu nhiên nên KHÔNG phân biệt được logic nào hơn, sai số ±3%) + 9 kiểu cầu GIẢ LẬP × 6 seed (bỏ phiếu số đông: ~60.3% so với ~59.3% của bộ cũ, chênh +0.97 ± 0.33 — phần lớn đến từ cầu lag thưa). Trên RNG công bằng mọi logic ≈ 50%.
    Chưa đủ lịch sử cho một logic -> logic đó tạm theo kết quả ván trước. WR / AF / CAO-THẤP / bẻ final GIỮ NGUYÊN như bản trước.

🔀 AF = AUTO-FLIP + CAO/THẤP (port từ SUNVIW_9logics_autoflip_auto.html) — cách chốt final của SUN (mặc định BẬT · khối "CONFIG AF"):
    Bước 1 (bẻ logic):  WR có trọng số của từng logic (cùng WR_WINDOW ván / trọng số như cách cũ của SUN). WR < AF_FLIP_LOW (37%) hoặc > AF_FLIP_HIGH (63%) -> ĐẢO phiếu logic đó
                        (WR dùng = 100 − WR khi bị bẻ). Chưa đủ AF_MIN_GAMES ván -> không bẻ, vote tất cả logic.
                        ⚙ GIỚI HẠN VÙNG BẺ (AF_FLIP_BAND, mặc định BẬT): chỉ bẻ khi WR nằm TRONG vùng THẤP 32-40% hoặc vùng CAO 60-68% (gồm đầu mút); ngoài vùng (vd 29% / 41% / 59% / 69%) KHÔNG bẻ.
                        Vùng chỉnh bằng AF_FLIP_LOW_MIN/MAX · AF_FLIP_HIGH_MIN/MAX (env SUNVIW_AF_LOW_MIN... · cờ --af-low-min...) · tắt: --af-no-band hoặc SUNVIW_AF_BAND=0 (về ngưỡng 37/63 cũ)
    Bước 2 (CAO/THẤP):  ⚙ CHỈ logic ĐÃ BỊ BẺ (WR trong vùng bẻ) mới vào nhóm CAO/THẤP; logic không bẻ mặc định ALL (không thuộc nhóm nào) — AF_GROUP_FLIPPED_ONLY (--af-no-group-flipped = tắt).
                        ⚙ ĐỔI CHẾ ĐỘ DỄ HƠN (AF_SWITCH, mặc định BẬT · --af-no-switch = tắt): xoay quanh 3 chế độ ALL · THẤP · CAO. Mỗi logic bỏ 1 phiếu: nhóm CAO -> CAO · nhóm THẤP -> THẤP · logic không bẻ -> ALL (tổng 15 phiếu).
                        Tool NHỚ chế độ ván trước: chế độ KHÁC chỉ cần >= AF_SWITCH_NEED = 6/13 phiếu là đổi (bản gốc phải đa số 7/13). Đang ALL -> CAO / THẤP đủ 4 phiếu là sang · đang CAO -> ALL / THẤP đủ 4 phiếu là sang · đang THẤP -> ALL / CAO đủ 4 phiếu là sang.
                        Không chế độ khác nào đủ 4 phiếu -> giữ chế độ hiện tại · nhiều chế độ cùng đủ 4 -> lấy chế độ nhiều phiếu nhất (bằng nhau -> giữ chế độ hiện tại, tránh nhảy qua lại).
                        ⚙ ƯU TIÊN KHI 2 CHẾ ĐỘ CÒN LẠI CÙNG ĐỦ PHIẾU (AF_SWITCH_PRIO, mặc định BẬT · --af-no-switch-prio = tắt): không so số phiếu nữa mà theo chế độ VÁN TRƯỚC: ván trước ALL -> CAO · ván trước CAO -> ALL · ván trước THẤP -> CAO. Chỉ 1 chế độ đủ phiếu -> đổi sang chế độ đó như thường. Khi bật, AF_GROUP_NEED_MAJORITY (7/13) không còn tác dụng. --af-switch-need N đổi số phiếu.
                        ⚙ (Khi AF_SWITCH TẮT — cách gốc) Nhóm CAO/THẤP được chọn phải có >= ĐA SỐ toàn bộ logic (n//2+1 = 7/13); ít hơn -> dùng chế độ ALL — AF_GROUP_NEED_MAJORITY (--af-no-group-majority = tắt).
                        WR dùng > 50% -> nhóm CAO · < 50% -> nhóm THẤP. Nhóm nào ĐÔNG hơn thì chỉ vote trong nhóm đó (chế độ CAO / THẤP); bằng nhau -> vote tất cả (chế độ ALL).
    Bước 3 (bẻ chế độ): WR của CHẾ ĐỘ đang chạy trong AF_MODE_WINDOW (7) ván gần nhất của chế độ đó < AF_MODE_BELOW (45%) -> ĐẢO final (không theo đa số nữa);
                        từ 45% trở lên -> theo bình thường. Đang bẻ THẤP mà ván sau lên CAO thì xét lại WR của CAO. Chưa đủ AF_MODE_MIN ván của chế độ đó -> không bẻ.
                        ⛔ BƯỚC 3 ĐANG TẮT MẶC ĐỊNH (AF_MODE_FLIP_DEFAULT = False · env SUNVIW_AF_MODE_FLIP=1 / cờ --af-mode-flip để bật lại): final = kết quả sau bước 2, không đảo theo WR chế độ.
    Dữ liệu 2 chế độ: MỖI ván đã chấm lưu sẵn vote của nhóm CAO (hv) và của nhóm THẤP (lv) — cả khi tool đang chạy chế độ kia — nên WR 7 ván của cả 2 chế độ luôn có sẵn. (Bước 3 còn đo RIÊNG chế độ ALL: mỗi ván lưu thêm av = đa số tất cả logic sau bẻ logic.)
                      WR chế độ luôn đo trên vote GỐC (chưa bẻ chế độ) để bẻ xong WR không tăng lại rồi tắt bẻ (dao động).
    Ván do AF chốt KHÔNG bị bẻ bởi FLIP_FINAL chung (AF đã tự bẻ) — muốn bẻ riêng AF dùng AF_FLIP_FINAL (bẻ MỌI chế độ) · AF_FLIP_FINAL_CT (CHỈ bẻ khi chế độ CAO/THẤP, ALL giữ nguyên) · AF_FLIP_FINAL_ALL (CHỈ bẻ khi chế độ ALL, CAO/THẤP giữ nguyên). AF tắt (--no-af) -> quay về đúng cách cũ (WR có trọng số + nhóm THẤP/CAO + FLIP_FINAL).
    Thứ tự chốt của SUN:  AF  ->  cách cũ (khi tắt AF).   JSON thêm: "af", "che_do", "be_che_do", "du_doan_goc", "du_doan_truoc_be_che_do", "wr_che_do_hien_tai" (panel dùng để hiện đúng chế độ hiện tại); mỗi dòng lich_su có thêm "be_final" (ván đó có bị bẻ final theo cấu hình HIỆN TẠI không); ?detail=1 thêm chi_tiet.af (WR 2 chế độ, logic nào bị bẻ).

🌐 TAB IP (panel /api/html) — theo dõi ai đang gọi API:
    Mỗi request tới /api/predictsun · /api/predicthittxthuong · /api/predicthittxmd5 · /api/html được ghi lại IP của client (sau proxy Railway đọc X-Forwarded-For / X-Real-IP).
    Tab "IP" hiện: IP ĐANG DÙNG (có request trong IP_ACTIVE_SEC giây gần nhất) + IP ĐÃ TỪNG DÙNG (lưu file, còn sau khi restart) · lần đầu / gần nhất · số request · chia theo loại (sun · hit · panel) · User-Agent.
    Khối "CONFIG IP" ở gần đầu file. Nên đặt SUNVIW_ADMIN_KEY để chỉ bạn xem được danh sách IP (panel là trang công khai).

🔐 HWID (gắn key theo THIẾT BỊ, thay cho gắn theo IP mạng) — khối "CONFIG KEY / ADMIN":
    Mọi key (người dùng + admin phụ) đều gắn HWID. Mỗi key có số thiết bị tối đa (max_dev, chọn lúc tạo: 1-2-3-5-10-20-50): máy mới dùng key lần đầu tự được gắn nếu còn chỗ,
    đủ chỗ rồi thì máy khác bị chặn tới khi admin reset / gỡ thiết bị. Panel (/api/html, /api/admin) tự tạo HWID; tool tự viết gửi header X-HWID (hoặc ?hwid= / body {"hwid"}) cùng X-User-Key.
    Admin chính + admin phụ đều chọn được số thiết bị khi tạo key; admin phụ chỉ tạo được key người dùng. Trang admin hiện: số thiết bị đang gắn / tối đa · lần dùng gần nhất · từng thiết bị (có nút Gỡ)
    · tích chọn nhiều key để xóa một lượt.
    ⚑ KHÔNG BAO GIỜ chặn theo IP: đổi mạng / đổi IP không ảnh hưởng key, chỉ máy khác mới bị chặn. Mã thiết bị được giữ ổn định (lưu localStorage + cookie, dấu vân tay phần cứng không đổi theo UA / zoom / xoay màn hình),
    server học thêm mã phụ cho từng thiết bị (header X-HWID-ALT) để máy xoá dữ liệu trình duyệt vẫ được nhận lại thay vì chiếm thêm chỗ — chi tiết ở khối "CONFIG KEY / ADMIN".

🎯 HITCLUB (GAME 3 · 2 BÀN) — port từ hittxthuong.js / hittxmd5.js (khối "CONFIG HITCLUB" + phần "HITCLUB" ở giữa file):
    Bàn TX THƯỜNG (gid vgmn_100, cmd 1008 + 1003) và bàn TX MD5 (gid vgmn_101, cmd 2006): mỗi bàn một poller (mặc định 3s), tự tích lũy lịch sử xúc xắc.
    Dự đoán = bộ 13 logic SEQ13v6 + AF + WR có trọng số như SUN, nhưng mỗi bàn đọc CONFIG RIÊNG (HIT_TXTHUONG_CFG / HIT_TXMD5_CFG — hiện đang bằng mặc định của SUN) -> chỉnh bàn nào chỉ ảnh hưởng bàn đó.
    Data lưu RIÊNG: <DATA_DIR>/hit15_txthuong.json và <DATA_DIR>/hit15_txmd5.json (mỗi file = lịch sử xúc xắc + các ván đã chấm của bàn đó). Panel /api/html có thêm 2 tab "Hit Thường" · "Hit MD5".
    Tắt: HITCLUB=0 hoặc --no-hit. Đổi config không sửa file: biến môi trường HITTXTHUONG_<TÊN> / HITTXMD5_<TÊN> (vd. HITTXMD5_AF_ENABLED=0).

SUN: server tự nối WebSocket Sun.Win (khối "CONFIG NGUỒN SUN.WIN" + class SunAuth / SunFeed) rồi lấy phiên mới nền mỗi POLL_SEC giây, chỉ tính lại khi có phiên mới -> request của HTML trả về tức thì.
"""
import argparse
import atexit
import base64
import bisect
import hashlib
import hmac
import ipaddress
import json
import math
import os
import re
import secrets
import shutil
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
os.umask(0o077)                                          # [VÁ P4b] mọi file tạo MỚI (key, bot, doanh thu, chat, phiên auto cược, boot...) mặc định quyền 600


# ═══════════════════════════════════════════════════════════════════════════
#  ⬆  KHỐI CONFIG AF CỦA SUN NẰM NGAY ĐÂY (đầu file) — sửa mọi thông số AF ở khối này, không cần tìm xuống dưới
# ═══════════════════════════════════════════════════════════════════════════

def _env_bool(name, default):
    """Đọc biến môi trường dạng bật/tắt; không đặt hoặc giá trị lạ -> dùng `default`."""
    v = os.environ.get(name, "").strip().lower()
    if v in ("1", "true", "yes", "on"):
        return True
    if v in ("0", "false", "no", "off"):
        return False
    return default


def _env_num(name, default, cast):
    v = os.environ.get(name, "").strip()
    if not v:
        return default
    try:
        return cast(v)
    except ValueError:
        return default


# ═══════════════════════════════════════════════════════════════════════════
#  🔀  CONFIG AF (AUTO-FLIP + CAO/THẤP + BẺ THEO WR CHẾ ĐỘ) — CÁCH CHỐT FINAL CỦA SUN  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Port từ SUNVIW_9logics_autoflip_auto.html. WR từng logic = WR CÓ TRỌNG SỐ của SUN (WR_WINDOW / WR_DECAY / WR_FLOOR / WR_WEIGHT_NEWEST / WR_FLIP_WEIGHT).
#   Bước 1  bẻ logic     : WR < AF_FLIP_LOW -> đảo phiếu logic · WR > AF_FLIP_HIGH -> đảo phiếu logic (WR dùng = 100 − WR). Chưa đủ AF_MIN_GAMES ván -> không bẻ, vote tất cả.
#   Bước 2  CAO / THẤP   : WR dùng > 50% -> nhóm CAO · < 50% -> nhóm THẤP · nhóm đông hơn được vote (CHẾ ĐỘ CAO / THẤP) · bằng nhau -> vote tất cả (ALL) · pool hoà phiếu -> đa số tất cả logic.
#                          AF_SWITCH BẬT (mặc định): thay "nhóm đông hơn thắng + đa số 7/13" bằng ĐỔI CHẾ ĐỘ DỄ HƠN — nhớ chế độ ván trước, chế độ khác đủ AF_SWITCH_NEED (6/13) phiếu là đổi (xem khối ĐỔI CHẾ ĐỘ DỄ HƠN bên dưới).
#   Bước 3  bẻ chế độ    : WR của chế độ đang chạy trong AF_MODE_WINDOW ván gần nhất CỦA CHẾ ĐỘ ĐÓ < AF_MODE_BELOW -> đảo final · ≥ AF_MODE_BELOW -> theo bình thường.
#                          Cần đủ AF_MODE_MIN ván của chế độ đó mới xét bẻ. CAO / THẤP / ALL đều có chuỗi ván riêng (hv / lv / av lưu trong từng ván đã chấm) — WR của từng chế độ xét RIÊNG, chế độ nào < AF_MODE_BELOW thì chế độ đó bị bẻ khi được chọn.
#                          ⛔ MẶC ĐỊNH ĐANG TẮT (AF_MODE_FLIP_DEFAULT = False): bước 3 bị bỏ qua -> final = kết quả sau bước 2 (CAO / THẤP / ALL), không bị đảo theo WR chế độ.
#                          Bật lại: sửa AF_MODE_FLIP_DEFAULT = True · hoặc env SUNVIW_AF_MODE_FLIP=1 · hoặc cờ --af-mode-flip (--af-no-mode-flip = tắt).
#                          Khi TẮT: AF_MODE_WINDOW / AF_MODE_MIN / AF_MODE_BELOW không còn tác dụng; be_che_do luôn false; wr_che_do_hien_tai = null.
#   AF_ENABLED_DEFAULT    True = dùng AF · False = quay về cách cũ (wr_decision + FLIP_FINAL)
#   AF_FLIP_LOW/HIGH      ngưỡng bẻ logic (37 / 63 như file HTML)
#   AF_MIN_GAMES_DEFAULT  số ván đã chấm tối thiểu mới bẻ logic / chia nhóm (tự kẹp ≤ WR_WINDOW)
#   AF_MODE_WINDOW        số ván gần nhất của mỗi chế độ để tính WR chế độ (7)
#   AF_MODE_MIN           số ván tối thiểu của chế độ đó mới xét bẻ (7; tự kẹp ≤ AF_MODE_WINDOW)
#   AF_MODE_BELOW         WR chế độ dưới mức này (%) -> bẻ final (45)
#   AF_MODE_FLIP_DEFAULT  công tắc BƯỚC 3 (bẻ chế độ): False = TẮT (mặc định, theo yêu cầu) · True = bật như bản trước
#   AF_FLIP_FINAL_DEFAULT bẻ riêng kết quả AF (TÀI<->XỈU) ở MỌI chế độ (CAO · THẤP · ALL). Mặc định False vì AF đã tự bẻ; FLIP_FINAL chung KHÔNG áp lên ván do AF chốt.
#   AF_FLIP_FINAL_CT_DEFAULT  True = CHỈ bẻ final khi AF đang ở chế độ CAO / THẤP · final của chế độ ALL GIỮ NGUYÊN (không bẻ).
#   AF_FLIP_FINAL_ALL_DEFAULT True = CHỈ bẻ final khi AF đang ở chế độ ALL · final của chế độ CAO / THẤP GIỮ NGUYÊN (không bẻ).
#   AF_FLIP_FINAL_CAO_DEFAULT  True = CHỈ bẻ final khi AF đang ở chế độ CAO  · THẤP + ALL GIỮ NGUYÊN.   ┐ TÁCH RIÊNG CAO / THẤP: vd muốn THEO final CAO nhưng BẺ final THẤP
#   AF_FLIP_FINAL_THAP_DEFAULT True = CHỈ bẻ final khi AF đang ở chế độ THẤP · CAO + ALL GIỮ NGUYÊN.   ┘ -> CAO = False · THẤP = True (và _CT = False).
#       AF_FLIP_FINAL_CT (cũ) = công tắc GỘP: True = bẻ cả CAO lẫn THẤP (tương đương bật _CAO + _THAP). Tất cả công tắc là phép HOẶC.
#       Cả 3 công tắc (AF_FLIP_FINAL · _CT · _ALL) là phép HOẶC: ván thuộc chế độ nào có ÍT NHẤT 1 công tắc áp dụng thì bẻ ĐÚNG 1 lần (không bẻ đôi). Bật AF_FLIP_FINAL = bẻ hết, 2 công tắc kia khỏi cần.
#       Chọn 1 trong 2 (_CT hoặc _ALL) để bẻ có chọn lọc; bật cả 2 = giống bật AF_FLIP_FINAL. Bẻ này nằm SAU 'bẻ chế độ' (bước 3) nên chỉ là lớp bẻ thêm của riêng bạn.
#   Đổi mà không sửa file (ưu tiên: cờ dòng lệnh > biến môi trường > *_DEFAULT):
#       env  : SUNVIW_AF=1|0 · SUNVIW_AF_LOW · SUNVIW_AF_HIGH · SUNVIW_AF_MIN · SUNVIW_AF_MODE_WINDOW · SUNVIW_AF_MODE_MIN · SUNVIW_AF_MODE_BELOW · SUNVIW_AF_MODE_FLIP=1|0 · SUNVIW_AF_FLIP=1|0 · SUNVIW_AF_FLIP_CT=1|0 · SUNVIW_AF_FLIP_CAO=1|0 · SUNVIW_AF_FLIP_THAP=1|0 · SUNVIW_AF_FLIP_ALL=1|0
#       lệnh : --af / --no-af · --af-low X · --af-high X · --af-min N · --af-mode-window N · --af-mode-below X · --af-mode-flip / --af-no-mode-flip · --af-flip / --af-no-flip · --af-flip-ct / --af-no-flip-ct · --af-flip-cao / --af-no-flip-cao · --af-flip-thap / --af-no-flip-thap · --af-flip-all / --af-no-flip-all
AF_ENABLED_DEFAULT = True
AF_FLIP_LOW_DEFAULT = 37
AF_FLIP_HIGH_DEFAULT = 63
# ── GIỚI HẠN VÙNG BẺ LOGIC (Bước 1) — AF_FLIP_BAND ────────────────────────────────────────────────
#   BẬT (mặc định): CHỈ bẻ logic khi WR nằm TRONG vùng cho phép (gồm cả 2 đầu mút); ngoài vùng -> KHÔNG bẻ (giữ nguyên phiếu).
#       Vùng THẤP : AF_FLIP_LOW_MIN  <= WR <= AF_FLIP_LOW_MAX   (mặc định 32 - 40)  -> vd WR 29% KHÔNG bẻ · 32-40% bẻ · 41% KHÔNG bẻ
#       Vùng CAO  : AF_FLIP_HIGH_MIN <= WR <= AF_FLIP_HIGH_MAX  (mặc định 60 - 68)  -> vd WR 59% KHÔNG bẻ · 60-68% bẻ · 69% KHÔNG bẻ   (đối xứng vùng thấp qua 50%)
#       Khi BẬT: AF_FLIP_LOW / AF_FLIP_HIGH (37 / 63) bị bỏ qua — vùng mới thay thế ngưỡng cũ.
#   TẮT : quay về cách cũ (WR < AF_FLIP_LOW -> bẻ · WR > AF_FLIP_HIGH -> bẻ, không có cận dưới / cận trên).
#   Đổi mà không sửa file: env SUNVIW_AF_BAND=1|0 · SUNVIW_AF_LOW_MIN · SUNVIW_AF_LOW_MAX · SUNVIW_AF_HIGH_MIN · SUNVIW_AF_HIGH_MAX
#                          lệnh --af-band / --af-no-band · --af-low-min X · --af-low-max X · --af-high-min X · --af-high-max X
AF_FLIP_BAND_DEFAULT = True
AF_FLIP_LOW_MIN_DEFAULT = 30
AF_FLIP_LOW_MAX_DEFAULT = 45
AF_FLIP_HIGH_MIN_DEFAULT = 53
AF_FLIP_HIGH_MAX_DEFAULT = 65
# ── CHỈ LOGIC BỊ BẺ MỚI VÀO NHÓM CAO / THẤP (Bước 2) — AF_GROUP_FLIPPED_ONLY + AF_GROUP_NEED_MAJORITY ─────────────
#   AF_GROUP_FLIPPED_ONLY_DEFAULT  BẬT (mặc định): CHỈ logic ĐÃ BỊ BẺ (WR nằm TRONG vùng bẻ ở khối trên) mới được xếp vào nhóm CAO / THẤP
#       (theo WR dùng sau bẻ). Logic KHÔNG bẻ (WR ngoài vùng bẻ) KHÔNG thuộc nhóm nào — mặc định ở chế độ ALL (panel hiện nhãn ALL).
#       TẮT: như bản trước — mọi logic đều được chia CAO (WR dùng > 50%) / THẤP (< 50%).
#   AF_GROUP_NEED_MAJORITY_DEFAULT BẬT (mặc định): nhóm CAO / THẤP được chọn (nhóm đông hơn) phải có SỐ LOGIC >= ĐA SỐ của TOÀN BỘ logic
#       (n // 2 + 1 · vd 13 logic -> cần >= 7). Ít hơn đa số -> bỏ nhóm, dùng chế độ ALL (vote tất cả logic sau bẻ logic).
#       Vd ảnh panel: chỉ 4/13 logic bị bẻ (2 CAO + 2 THẤP) -> không nhóm nào đủ 7 logic -> chế độ ALL thay vì CAO.
#       TẮT: nhóm đông hơn luôn được chọn dù chỉ có 1-2 logic.
#   Đổi mà không sửa file: env SUNVIW_AF_GROUP_FLIPPED=1|0 · SUNVIW_AF_GROUP_MAJORITY=1|0
#                          lệnh --af-group-flipped / --af-no-group-flipped · --af-group-majority / --af-no-group-majority
AF_GROUP_FLIPPED_ONLY_DEFAULT = True
AF_GROUP_NEED_MAJORITY_DEFAULT = True
# ── ĐỔI CHẾ ĐỘ DỄ HƠN (Bước 2) — AF_SWITCH + AF_SWITCH_NEED ─────────────────────────────────────────────────
#   Xoay quanh 3 chế độ ALL · THẤP · CAO. Mỗi logic "bỏ phiếu" cho 1 chế độ: logic nhóm CAO -> phiếu CAO · nhóm THẤP -> phiếu THẤP · logic không thuộc nhóm nào (không bẻ) -> phiếu ALL.
#   Tổng luôn = số logic (vd 15): phiếu ALL + phiếu CAO + phiếu THẤP = 15.
#   AF_SWITCH_DEFAULT BẬT (mặc định): chế độ có NHỚ chế độ của ván trước (đang ALL / CAO / THẤP) rồi mới xét đổi:
#       · Chế độ KHÁC có >= AF_SWITCH_NEED phiếu (mặc định 6/13) -> ĐỔI sang chế độ đó (bản gốc phải 7/13 = đa số mới đổi sang CAO / THẤP).
#           vd đang ALL: CAO được 4 phiếu -> sang CAO · THẤP được 4 phiếu -> sang THẤP.   vd đang CAO: ALL hoặc THẤP được 4 phiếu -> sang ALL / THẤP.   (tương tự khi đang THẤP)
#       · Không chế độ khác nào đủ AF_SWITCH_NEED phiếu -> GIỮ chế độ hiện tại.
#       · Nhiều chế độ cùng đủ phiếu (kể cả chế độ hiện tại) -> chọn chế độ NHIỀU phiếu nhất (tránh nhảy qua nhảy lại mỗi ván); bằng nhau ở đầu bảng -> giữ chế độ hiện tại.
#       · Chế độ đang giữ là CAO / THẤP mà nhóm đó không còn logic nào -> không có ai để vote, tạm dùng ALL ván này.
#       Khi BẬT: AF_GROUP_NEED_MAJORITY (đa số 7/13) KHÔNG còn tác dụng — ngưỡng 6/13 thay cho nó.
#   TẮT : quay về cách gốc (không nhớ chế độ cũ · nhóm đông hơn thắng · nhóm CAO / THẤP phải >= đa số 7/13 nếu AF_GROUP_NEED_MAJORITY bật).
#   Ván đầu / ván cũ chưa lưu chế độ -> coi chế độ trước là ALL.
#   Đổi mà không sửa file: env SUNVIW_AF_SWITCH=1|0 · SUNVIW_AF_SWITCH_NEED     lệnh --af-switch / --af-no-switch · --af-switch-need N
#   AF_SWITCH_LEAD_DEFAULT = False (mặc định): chỉ cần chế độ khác đủ AF_SWITCH_NEED phiếu là đổi, KỂ CẢ khi chế độ đang chạy nhiều phiếu hơn (đúng ý "chỉ cần 6/13").
#       Hệ quả: khi cả 2 chế độ cùng >= AF_SWITCH_NEED phiếu thì ván sau có thể đổi ngược lại (vd ALL 9 · CAO 4: ALL -> CAO, rồi CAO -> ALL ...) — chế độ đổi nhiều hơn.
#       True = êm hơn: chế độ mới còn phải DẪN ĐẦU duy nhất (nhiều phiếu hơn cả chế độ đang chạy) mới đổi. Lưu ý: 13 logic chia cho 3 chế độ thì bên dẫn đầu luôn >= 5 phiếu,
#       nên với True mọi AF_SWITCH_NEED <= 5 cho kết quả GIỐNG HỆT nhau (6/13 không dễ hơn 7/15).   env SUNVIW_AF_SWITCH_LEAD · lệnh --af-switch-lead / --af-no-switch-lead
AF_SWITCH_DEFAULT = True
AF_SWITCH_NEED_DEFAULT = 6
AF_SWITCH_LEAD_DEFAULT = False
#   AF_SWITCH_PRIO_DEFAULT BẬT (mặc định): khi đang ở 1 chế độ mà CẢ 2 chế độ còn lại đều đủ AF_SWITCH_NEED phiếu (vd 6/13) thì chọn theo ƯU TIÊN dựa trên chế độ VÁN TRƯỚC (không so số phiếu):
#       · ván trước ALL  -> ưu tiên CAO      · ván trước CAO -> ưu tiên ALL      · ván trước THẤP -> ưu tiên CAO
#       Chỉ 1 chế độ đủ phiếu -> đổi sang chế độ đó như bình thường · không chế độ nào đủ -> giữ chế độ hiện tại.  Chỉ có tác dụng khi AF_SWITCH bật và AF_SWITCH_LEAD tắt.
#       TẮT: quay về cách cũ (cả 2 cùng đủ phiếu -> lấy chế độ nhiều phiếu hơn, bằng nhau -> giữ chế độ hiện tại).   env SUNVIW_AF_SWITCH_PRIO=1|0 · lệnh --af-switch-prio / --af-no-switch-prio
AF_SWITCH_PRIO_DEFAULT = True
AF_MIN_GAMES_DEFAULT = 7
AF_MODE_WINDOW_DEFAULT = 11
AF_MODE_MIN_DEFAULT = 7
AF_MODE_BELOW_DEFAULT = 45
AF_MODE_FLIP_DEFAULT = False          # BƯỚC 3 (bẻ final theo WR chế độ): False = TẮT · True = BẬT
AF_FLIP_FINAL_DEFAULT = False
AF_FLIP_FINAL_CT_DEFAULT = False       # True = bẻ final của chế độ CAO / THẤP  (BẬT theo yêu cầu: bẻ CAO/THẤP + bẻ ALL)
AF_FLIP_FINAL_CAO_DEFAULT = False      # True = CHỈ bẻ final của chế độ CAO   (TÁCH RIÊNG khỏi THẤP)
AF_FLIP_FINAL_THAP_DEFAULT = True     # True = CHỈ bẻ final của chế độ THẤP  (TÁCH RIÊNG khỏi CAO) — vd theo CAO nhưng bẻ THẤP: CAO=False · THAP=True
AF_FLIP_FINAL_ALL_DEFAULT = True      # True = bẻ final của chế độ ALL        (BẬT)

AF_ENABLED = _env_bool("SUNVIW_AF", AF_ENABLED_DEFAULT)
AF_FLIP_LOW = _env_num("SUNVIW_AF_LOW", AF_FLIP_LOW_DEFAULT, float)
AF_FLIP_HIGH = _env_num("SUNVIW_AF_HIGH", AF_FLIP_HIGH_DEFAULT, float)
AF_FLIP_BAND = _env_bool("SUNVIW_AF_BAND", AF_FLIP_BAND_DEFAULT)                          # giới hạn vùng bẻ logic (xem khối GIỚI HẠN VÙNG BẺ)
AF_FLIP_LOW_MIN = _env_num("SUNVIW_AF_LOW_MIN", AF_FLIP_LOW_MIN_DEFAULT, float)
AF_FLIP_LOW_MAX = _env_num("SUNVIW_AF_LOW_MAX", AF_FLIP_LOW_MAX_DEFAULT, float)
AF_FLIP_HIGH_MIN = _env_num("SUNVIW_AF_HIGH_MIN", AF_FLIP_HIGH_MIN_DEFAULT, float)
AF_FLIP_HIGH_MAX = _env_num("SUNVIW_AF_HIGH_MAX", AF_FLIP_HIGH_MAX_DEFAULT, float)
AF_GROUP_FLIPPED_ONLY = _env_bool("SUNVIW_AF_GROUP_FLIPPED", AF_GROUP_FLIPPED_ONLY_DEFAULT)      # chỉ logic bị bẻ mới vào nhóm CAO / THẤP
AF_GROUP_NEED_MAJORITY = _env_bool("SUNVIW_AF_GROUP_MAJORITY", AF_GROUP_NEED_MAJORITY_DEFAULT)   # nhóm chọn < đa số toàn bộ logic -> dùng ALL
AF_SWITCH = _env_bool("SUNVIW_AF_SWITCH", AF_SWITCH_DEFAULT)                                     # đổi chế độ ALL / CAO / THẤP dễ hơn: chỉ cần AF_SWITCH_NEED phiếu (thay vì đa số)
AF_SWITCH_LEAD = _env_bool("SUNVIW_AF_SWITCH_LEAD", AF_SWITCH_LEAD_DEFAULT)                      # True = chế độ mới còn phải dẫn đầu duy nhất mới đổi (êm hơn)
AF_SWITCH_PRIO = _env_bool("SUNVIW_AF_SWITCH_PRIO", AF_SWITCH_PRIO_DEFAULT)                      # True = 2 chế độ còn lại cùng đủ phiếu -> ưu tiên theo chế độ ván trước (ALL->CAO · CAO->ALL · THẤP->CAO)
AF_SWITCH_NEED = _env_num("SUNVIW_AF_SWITCH_NEED", AF_SWITCH_NEED_DEFAULT, int)                 # số phiếu (trên tổng số logic) để đổi sang chế độ khác (mặc định 6/13)
AF_MIN_GAMES =_env_num("SUNVIW_AF_MIN", AF_MIN_GAMES_DEFAULT, int)
AF_MODE_WINDOW = _env_num("SUNVIW_AF_MODE_WINDOW", AF_MODE_WINDOW_DEFAULT, int)
AF_MODE_MIN = _env_num("SUNVIW_AF_MODE_MIN", AF_MODE_MIN_DEFAULT, int)
AF_MODE_BELOW = _env_num("SUNVIW_AF_MODE_BELOW", AF_MODE_BELOW_DEFAULT, float)
AF_MODE_FLIP = _env_bool("SUNVIW_AF_MODE_FLIP", AF_MODE_FLIP_DEFAULT)            # bước 3: bẻ final theo WR chế độ
AF_FLIP_FINAL = _env_bool("SUNVIW_AF_FLIP", AF_FLIP_FINAL_DEFAULT)
AF_FLIP_FINAL_CT = _env_bool("SUNVIW_AF_FLIP_CT", AF_FLIP_FINAL_CT_DEFAULT)      # chỉ bẻ final khi chế độ CAO / THẤP
AF_FLIP_FINAL_CAO = _env_bool("SUNVIW_AF_FLIP_CAO", AF_FLIP_FINAL_CAO_DEFAULT)    # chỉ bẻ final khi chế độ CAO
AF_FLIP_FINAL_THAP = _env_bool("SUNVIW_AF_FLIP_THAP", AF_FLIP_FINAL_THAP_DEFAULT)  # chỉ bẻ final khi chế độ THẤP
AF_FLIP_FINAL_ALL = _env_bool("SUNVIW_AF_FLIP_ALL", AF_FLIP_FINAL_ALL_DEFAULT)   # chỉ bẻ final khi chế độ ALL


def af_apply_limits():
    """Chuẩn hoá tham số AF (gọi lúc import và sau khi đọc cờ dòng lệnh)."""
    global AF_FLIP_LOW, AF_FLIP_HIGH, AF_MIN_GAMES, AF_MODE_WINDOW, AF_MODE_MIN, AF_MODE_BELOW
    global AF_FLIP_LOW_MIN, AF_FLIP_LOW_MAX, AF_FLIP_HIGH_MIN, AF_FLIP_HIGH_MAX, AF_SWITCH_NEED
    AF_SWITCH_NEED = max(1, int(AF_SWITCH_NEED))
    AF_FLIP_LOW = min(max(0.0, float(AF_FLIP_LOW)), 50.0)
    AF_FLIP_HIGH = min(max(50.0, float(AF_FLIP_HIGH)), 100.0)
    lo_a, lo_b = sorted((min(max(0.0, float(AF_FLIP_LOW_MIN)), 50.0), min(max(0.0, float(AF_FLIP_LOW_MAX)), 50.0)))          # vùng thấp nằm trong 0-50 (tự đổi chỗ nếu gõ ngược)
    hi_a, hi_b = sorted((min(max(50.0, float(AF_FLIP_HIGH_MIN)), 100.0), min(max(50.0, float(AF_FLIP_HIGH_MAX)), 100.0)))   # vùng cao nằm trong 50-100
    AF_FLIP_LOW_MIN, AF_FLIP_LOW_MAX, AF_FLIP_HIGH_MIN, AF_FLIP_HIGH_MAX = lo_a, lo_b, hi_a, hi_b
    AF_MIN_GAMES = max(1, int(AF_MIN_GAMES))
    AF_MODE_WINDOW = max(1, int(AF_MODE_WINDOW))
    AF_MODE_MIN = max(1, min(int(AF_MODE_MIN), AF_MODE_WINDOW))
    AF_MODE_BELOW = min(max(0.0, float(AF_MODE_BELOW)), 100.0)


af_apply_limits()


# ─── CẤU HÌNH ────────────────────────────────────────────────────────────
# NGUỒN SUN = WebSocket Sun.Win trực tiếp (khối "CONFIG NGUỒN SUN.WIN" bên dưới) — không còn API ngoài. Mỗi phiên nhận được tự tích lũy vào lịch sử (HIST_PATH) để phần WR có ván để chấm.
UPSTREAM_TIMEOUT = 9      # giây — timeout HTTP chung của các bàn HITCLUB / LC / BetVip / Max789 (SUN không dùng)
# THƯ MỤC LƯU DỮ LIỆU BỀN: Railway gắn Volume thì tự đặt RAILWAY_VOLUME_MOUNT_PATH (vd. /data) -> mọi file lưu (lịch sử, graded, key, IP...)
# nằm trong Volume nên KHÔNG MẤT sau mỗi lần deploy / restart. Không có Volume (chạy máy local) -> dùng /tmp như cũ.
# Muốn tự chọn thư mục: đặt SUNVIW_DATA_DIR. Từng file vẫn ghi đè riêng được bằng SUNVIW_HIST / SUNVIW_PERSIST / SUNVIW_KEYS_PATH / SUNVIW_IPS_PATH.
ON_RAILWAY = bool(os.environ.get("RAILWAY_ENVIRONMENT") or os.environ.get("RAILWAY_PROJECT_ID") or os.environ.get("RAILWAY_SERVICE_ID"))
DATA_DIR = os.environ.get("SUNVIW_DATA_DIR") or os.environ.get("RAILWAY_VOLUME_MOUNT_PATH") or ""
if not DATA_DIR and ON_RAILWAY:                        # Railway nhưng chưa có biến Volume -> thử các điểm gắn ổ đĩa hay dùng (chỉ nhận nếu THẬT SỰ là ổ đĩa gắn riêng)
    for _cand in ("/data", "/app/data", "/mnt/data"):
        if os.path.ismount(_cand):
            DATA_DIR = _cand
            break
DATA_DIR = DATA_DIR or "/tmp"
try:
    os.makedirs(DATA_DIR, exist_ok=True)
except OSError:
    DATA_DIR = "/tmp"
# Dữ liệu có BỀN qua redeploy không? /tmp (hoặc thư mục tạm) = KHÔNG. Chạy máy local thì ổ đĩa bình thường nên coi là bền, chỉ cảnh báo khi đang ở Railway.
DATA_PERSISTENT = (DATA_DIR == os.environ.get("RAILWAY_VOLUME_MOUNT_PATH")) or not (DATA_DIR == "/tmp" or DATA_DIR.startswith("/tmp/")) or not ON_RAILWAY


def _data_path(name):
    return os.path.join(DATA_DIR, name)


BOOT_PATH = os.environ.get("SUNVIW_BOOT_PATH", _data_path("sunviw_boot.json"))


def _boot_mark():
    """Ghi mốc khởi động vào thư mục data: lần đầu (first) + số lần khởi động (count). Redeploy xong mà `first` vẫn cũ và `count` tăng = data đã được giữ lại.
    Ngược lại `first` = vừa mới => thư mục data đã bị xoá sạch (chưa gắn Volume)."""
    now = int(time.time())
    d = {"first": now, "count": 0}
    try:
        with open(BOOT_PATH, "r", encoding="utf-8") as f:
            o = json.load(f)
        if isinstance(o, dict) and o.get("first"):
            d["first"], d["count"] = int(o["first"]), int(o.get("count") or 0)
    except Exception:  # noqa: BLE001
        pass
    d["count"] += 1
    d["last"] = now
    try:
        tmp = BOOT_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(tmp, BOOT_PATH)
    except OSError:
        d["loi_ghi"] = True
    return d


BOOT_INFO = _boot_mark()


HIST_PATH = os.environ.get("SUNVIW_HIST", _data_path("sun15_hist.json"))   # lịch sử các phiên đã quét (tool tự tích lũy)
HIST_KEEP = int(os.environ.get("SUNVIW_HIST_KEEP", "5000") or 5000)   # CỬA SỔ TRƯỢT 5000 VÁN / BÀN: mỗi bàn của mỗi game lưu tối đa 5000 phiên GẦN NHẤT (RAM + file) — có phiên thứ 5001 thì phiên cũ nhất bị bỏ. Số ván DÙNG LÀM DATA do DATA_WIN quyết định (bên dưới). Đổi: env SUNVIW_HIST_KEEP (⚠ nếu Railway Variables đang có SUNVIW_HIST_KEEP=600 thì xoá / sửa, env ghi đè số này)
POLL_SEC = 3.0             # chu kỳ lấy phiên mới từ bộ đệm WebSocket Sun.Win -> chỉ tính lại khi có phiên mới
WR_MIN_GAMES = 1           # số ván đã chấm tối thiểu để dùng WR (dưới mức này -> đa số 21 logic)

# ═══════════════════════════════════════════════════════════════════════════
#  🌞  CONFIG NGUỒN SUN.WIN  —  WEBSOCKET TRỰC TIẾP + TỰ ĐĂNG NHẬP / TỰ ĐỔI TOKEN  (thay cho API ngoài "UPSTREAM" cũ)
# ═══════════════════════════════════════════════════════════════════════════
#   Tool tự nối WebSocket vào Sun.Win, nhận cmd 1008 (phiên mới) + cmd 1003 (kết quả xúc xắc) rồi gộp THẲNG vào lịch sử SUN — KHÔNG còn gọi API trung gian nào.
#   Logic port từ apitxsun.py (class SunAuth = tự đăng nhập / đổi token · class SunFeed = WebSocket + watchdog), nằm ngay trước khối "TRẠNG THÁI NỀN".
#   Cần thư viện:  pip install websocket-client   (thiếu -> nguồn SUN không chạy, /api/admin/health báo rõ).
#   ⚠ Chạy gunicorn BẮT BUỘC --workers 1 (mỗi worker sẽ mở thêm 1 kết nối WebSocket riêng).
#   Nên đặt các giá trị nhạy cảm bằng biến môi trường (Railway -> Variables) thay vì để cứng trong file:
#       SUNWIN_WS_URL · SUNWIN_INFO · SUNWIN_SIGNATURE · SUNWIN_REFRESH_TOKEN · SUNWIN_USERNAME · SUNWIN_PASSWORD
#   Tắt hẳn nguồn SUN: SUNWIN_ENABLED=0.  Phiên đăng nhập đang giữ (tự đổi token) lưu ở <DATA_DIR>/sunwin_session.json (đổi: SUNWIN_SESSION_FILE).
SUNWIN_ENABLED = _env_bool("SUNWIN_ENABLED", True)
SUN_WS_URL = os.environ.get("SUNWIN_WS_URL", 'wss://websocket.azhkthg1.net/websocket?token=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJhbW91bnQiOjAsInVzZXJuYW1lIjoiU0NfYXBpc3Vud2luMTIzIn0.hgrRbSV6vnBwJMg9ZFtbx3rRu9mX_hZMZ_m5gMNhkw0')
SUNWIN_INFO = os.environ.get("SUNWIN_INFO", '{"ipAddress":"113.185.45.88","wsToken":"eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJnZW5kZXIiOjAsImNhblZpZXdTdGF0IjpmYWxzZSwiZGlzcGxheU5hbWUiOiJwbGFtYW1hIiwiYm90IjowLCJpc01lcmNoYW50IjpmYWxzZSwidmVyaWZpZWRCYW5rQWNjb3VudCI6ZmFsc2UsInBsYXlFdmVudExvYmJ5IjpmYWxzZSwiY3VzdG9tZXJJZCI6MzMxNDgxMTYyLCJhZmZJZCI6IkdFTVdJTiIsImJhbm5lZCI6ZmFsc2UsImJyYW5kIjoiZ2VtIiwidGltZXN0YW1wIjoxNzY2NDc0NzgwMDA2LCJsb2NrR2FtZXMiOltdLCJhbW91bnQiOjAsImxvY2tDaGF0IjpmYWxzZSwicGhvbmVWZXJpZmllZCI6ZmFsc2UsImlwQWRkcmVzcyI6IjExMy4xODUuNDUuODgiLCJtdXRlIjpmYWxzZSwiYXZhdGFyIjoiaHR0cHM6Ly9pbWFnZXMuc3dpbnNob3AubmV0L2ltYWdlcy9hdmF0YXIvYXZhdGFyXzE4LnBuZyIsInBsYXRmb3JtSWQiOjUsInVzZXJJZCI6IjZhOGI0ZDM4LTFlYzEtNDUxYi1hYTA1LWYyZDkwYWFhNGM1MCIsInJlZ1RpbWUiOjE3NjY0NzQ3NTEzOTEsInBob25lIjoiIiwiZGVwb3NpdCI6ZmFsc2UsInVzZXJuYW1lIjoiR01fYXBpdm9wbmhhYW4ifQ.YFOscbeojWNlRo7490BtlzkDGYmwVpnlgOoh04oCJy4","locale":"vi","userId":"6a8b4d38-1ec1-451b-aa05-f2d90aaa4c50","username":"GM_apivopnhaan","timestamp":1766474780007,"refreshToken":"63d5c9be0c494b74b53ba150d69039fd.7592f06d63974473b4aaa1ea849b2940"}')
SUNWIN_SIGNATURE = os.environ.get("SUNWIN_SIGNATURE", '66772A1641AA8B18BD99207CE448EA00ECA6D8A4D457C1FF13AB092C22C8DECF0C0014971639A0FBA9984701A91FCCBE3056ABC1BE1541D1C198AA18AF3C45595AF6601F8B048947ADF8F48A9E3E074162F9BA3E6C0F7543D38BD54FD4C0A2C56D19716CC5353BBC73D12C3A92F78C833F4EFFDC4AB99E55C77AD2CDFA91E296')
SUN_WS_BASE_URL = SUN_WS_URL.split("?")[0]

SUN_WS_ORIGIN = "https://play.sun.win"
SUN_WS_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
SUN_RECONNECT_DELAY = 2.5   # giây
SUN_PING_INTERVAL = 15      # giây
SUN_PING_TIMEOUT = 10       # giây (phải nhỏ hơn SUN_PING_INTERVAL)
SUN_SEND_GAP = 0.6          # giây giữa các message khởi tạo

# ---- AUTO LOGIN: tự đăng nhập + tự thay token ----
SUNWIN_AUTO_LOGIN = _env_bool("SUNWIN_AUTO_LOGIN", True)
SUNWIN_USERNAME = os.environ.get("SUNWIN_USERNAME", "")     # không còn gắn cứng tk/mk trong code (sun_login_with_password chưa làm được, tool chạy bằng refreshToken)
SUNWIN_PASSWORD = os.environ.get("SUNWIN_PASSWORD", "")
# Địa chỉ API đăng nhập (IDdomainURL của web). Để TRỐNG = tự tìm giống web: cfg.azhkthg1.com/distributor -> acs?command=get-bid -> config.services.id
SUNWIN_AUTH_URL = os.environ.get("SUNWIN_AUTH_URL", "")
SUNWIN_HOST_DOMAIN = os.environ.get("SUNWIN_HOST_DOMAIN", "https://cfg.azhkthg1.com/")
SUNWIN_AUTH_ORIGIN = os.environ.get("SUNWIN_AUTH_ORIGIN", "https://web.sunwin.osaka")
SUNWIN_BUNDLE_ID = "com.gamebai.sunclub"
SUNWIN_APP_NAME = "sunprod"
SUNWIN_CONFIG_VERSION = 20   # gameConfigVersionWeb của web client v3.6.3
SUNWIN_PLATFORM_ID = _env_num("SUNWIN_PLATFORM_ID", 4, int)   # 4 = web desktop
# (Tuỳ chọn) refreshToken lấy từ trình duyệt để nạp lần đầu, khi chưa có phiên đã lưu.
SUNWIN_REFRESH_TOKEN = os.environ.get("SUNWIN_REFRESH_TOKEN", 'fadc9833668142c7971458fc56575298.cfd931db0da94f8fb4d63c2ca4e5f7f1')
SUNWIN_SESSION_FILE = os.environ.get("SUNWIN_SESSION_FILE", _data_path("sunwin_session.json"))
SUN_REFRESH_MARGIN = 300     # giây: đổi token trước khi hết hạn 5 phút
SUN_MIN_RENEW_GAP = 60       # giây: tối thiểu giữa 2 lần đổi token (chống lặp vô hạn)
SUN_STALE_AFTER = 180        # giây: không có dữ liệu ván mới trong chừng này -> reconnect
SUN_RECONNECT_AFTER_RENEW = _env_bool("RECONNECT_AFTER_RENEW", True)
# Token trên URL websocket: "auto" (tự thử wsToken mới <-> token cố định), "fresh", "static"
SUN_WS_TOKEN_MODE = os.environ.get("SUNWIN_WS_TOKEN_MODE", "auto")

# ═══════════════════════════════════════════════════════════════════════════
#  📚  CONFIG SỐ VÁN DÙNG LÀM DATA (DATA_WIN)  —  MỖI BÀN MỘT SỐ RIÊNG, GHI NGAY TRONG KHỐI CONFIG CỦA BÀN
# ═══════════════════════════════════════════════════════════════════════════
#   DATA_WIN = số ván GẦN NHẤT mà 13 logic dùng làm data. Tool LƯU tối đa HIST_KEEP = 5000 ván / bàn, còn DATA_WIN quyết định DÙNG bao nhiêu trong số đó.
#       N (>= 40)    = TOOL LUÔN DÙNG ĐÚNG N ván gần nhất: MỌI logic đọc đúng N ván (bỏ qua cửa sổ riêng LOGIC_WIN). Vd. N = 500 -> cả 13 logic cùng đọc 500 ván gần nhất.
#                      Chưa tích đủ N ván thì dùng hết số ván đang có (tự đủ dần khi có ván mới). N lớn hơn số ván đang lưu (HIST_KEEP) thì cũng chỉ dùng được HIST_KEEP ván.
#       0            = KHÔNG ép số ván (như bản gốc: mỗi logic đọc cửa sổ riêng LOGIC_WIN của nó, tối đa 500 ván)
#   Dưới 40 bị nâng lên 40 (các logic cần ~30-40 ván mới đủ bằng chứng).
#   ► Ở ĐÂU: SUN = dòng DATA_WIN ngay bên dưới. Các bàn khác = khoá "DATA_WIN" nằm ngay dưới "HIST_KEEP" trong khối config của CHÍNH bàn đó
#     (HIT_TXTHUONG_CFG · HIT_TXMD5_CFG · LC_MD5_CFG · LC_HU_CFG · BV_MD5_CFG · BV_HU_CFG · MX_MD5_CFG · MX_HU_CFG) — sửa bàn nào CHỈ ảnh hưởng bàn đó.
#   ► Giá trị trong file này: SUN = 0 (env SUNVIW_DATA_WIN) · LC MD5 = 700 · LC Hũ = 240 · BetVip MD5 = 120 · các bàn còn lại = 0. Bàn nào ≠ 0 thì NAY mọi logic đọc ĐÚNG số ván đó (trước đây logic nhỏ hơn giữ cửa sổ riêng).
#   ⚠ Đổi số xong phải bấm nút "🔄 Tính lại theo config" ở panel /api/html: tool chạy lại 13 logic cho các ván đã lưu theo số ván data mới (ván nào đã tính bằng đúng số hiện tại thì bỏ qua -> bấm lần 2 gần như tức thì).
#   Đổi mà không sửa file (env): SUNVIW_DATA_WIN (SUN) · <TIỀN TỐ BÀN>DATA_WIN cho từng bàn: HITTXTHUONG_ · HITTXMD5_ · LCMD5_ · LCHU_ · BVMD5_ · BVHU_ · MXMD5_ · MXHU_  (vd. LCMD5_DATA_WIN=300)


def _norm_data_win(v):
    """Chuẩn hoá số ván data: 0 / âm / không phải số = KHÔNG giới hạn · còn lại tối thiểu 40."""
    try:
        v = int(v)
    except (TypeError, ValueError):
        return 0
    return 0 if v <= 0 else max(40, v)


DATA_WIN_SEM = 2   # phiên bản cách tính DATA_WIN (1 = cũ: DATA_WIN chỉ là trần, logic nhỏ hơn giữ cửa sổ riêng · 2 = mới: DATA_WIN > 0 thì MỌI logic đọc đúng DATA_WIN ván). Ván lưu theo cách cũ (không có dwv) sẽ được chạy lại logic khi bấm "Tính lại theo config"

DATA_WIN = _norm_data_win(_env_num("SUNVIW_DATA_WIN", 300, int))   # ◄◄ SUN: số ván gần nhất dùng làm data (0 = không giới hạn · vd. 300) — cfg.DATA_WIN của SUN đọc biến này

# ═══════════════════════════════════════════════════════════════════════════
#  ⚙  CONFIG WR CÓ TRỌNG SỐ (KIỂU "PHẢN ỨNG NHANH + SÀN NHỚ CẦU CŨ")  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Ván MỚI NHẤT có trọng số = WR_WEIGHT_NEWEST (cao nhất). Ván càng cũ trọng số càng giảm theo hàm mũ NHƯNG không bao giờ
#   thấp hơn WR_FLOOR  ->  cầu mới đổi thì phản ứng nhanh (các ván mới chiếm phần lớn quyền), còn cầu cũ vẫn giữ
#   một phần quyền (không bị quên hẳn).
#
#       trọng số(ván tuổi a) = WR_FLOOR + (WR_WEIGHT_NEWEST - WR_FLOOR) * WR_DECAY ** a        (a = 0 là ván mới nhất -> đúng = WR_WEIGHT_NEWEST)
#
#   WR_WINDOW = số ván gần nhất được xét để tính WR
#   WR_DECAY  = tốc độ quên (0.75 = mỗi ván cũ hơn, phần "thưởng mới" giảm còn 75%). Nhỏ hơn -> phản ứng nhanh hơn.
#   WR_WEIGHT_NEWEST = trọng số của ván MỚI NHẤT (1.00 = bản gốc). Lớn hơn WR_FLOOR càng nhiều -> ván mới nhất càng nặng so với ván cũ.
#               Phải > WR_FLOOR (nếu <= thì ván mới không còn nặng hơn ván cũ). Đặt = WR_FLOOR -> mọi ván bằng nhau.
#   WR_FLOOR  = sàn trọng số của ván cũ (0.35 = ván cũ nhất vẫn nặng bằng 35% ván mới nhất khi NEWEST=1.00). Lớn hơn -> nhớ cầu cũ nhiều hơn.
#               (đặt WR_FLOOR = 1 -> mọi ván bằng nhau · đặt WR_FLOOR = 0 -> quên cầu cũ rất nhanh)
#
#   Với WINDOW=11 / DECAY=0.75 / FLOOR=0.35 / NEWEST=1.00, trọng số (cũ nhất -> mới nhất):
#       0.39 · 0.40 · 0.42 · 0.44 · 0.47 · 0.50 · 0.56 · 0.62 · 0.72 · 0.84 · 1.00
#   -> 3 ván mới nhất nắm ~40% quyền quyết định, 8 ván còn lại nắm ~60% (cũ nhất vẫn còn ~39% sức của ván mới nhất).
#   WR của 1 logic = tổng trọng số các ván logic đó đoán đúng / tổng trọng số các ván đang xét.
#
#   🔄 FLIP TRỌNG SỐ (WR_FLIP_WEIGHT_DEFAULT) — công tắc RIÊNG cho SUN:
#       False (mặc định) -> như trên: ván MỚI nhất nặng nhất, giảm dần về ván cũ nhất.
#       True             -> ĐẢO NGƯỢC bảng trọng số: ván CŨ nhất (trong WR_WINDOW) nặng nhất = WR_WEIGHT_NEWEST,
#                           giảm dần theo cùng công thức tới ván MỚI nhất (nhẹ nhất = tiến về WR_FLOOR).
#       Chỉ đảo thứ tự gán trọng số — DECAY / FLOOR / WEIGHT_NEWEST vẫn chỉnh như cũ (WEIGHT_NEWEST lúc này = trọng số CAO NHẤT).
#       Vd WINDOW=11 / DECAY=0.75 / FLOOR=0.35 / NEWEST=1.00, bật flip -> (cũ nhất -> mới nhất):
#           1.00 · 0.84 · 0.72 · 0.62 · 0.56 · 0.50 · 0.47 · 0.44 · 0.42 · 0.40 · 0.39
#       Muốn đổi mà không sửa file (ưu tiên: cờ dòng lệnh > biến môi trường > WR_FLIP_WEIGHT_DEFAULT):
#           biến môi trường :  SUNVIW_WR_FLIP=1 (bật) | SUNVIW_WR_FLIP=0 (tắt)
#           dòng lệnh       :  python sunviw_api.py --wr-flip  |  --no-wr-flip
#   Cách chia nhóm giữ nguyên: WR < 50% -> nhóm THẤP · WR ≥ 50% -> nhóm CAO, nhóm THẤP đông hơn thì theo nhóm THẤP,
#   còn lại theo nhóm CAO; nhóm được chọn hoà phiếu -> theo đa số tất cả logic.
WR_WINDOW = 13             # số ván gần nhất dùng để tính WR
WR_DECAY = 0.95           # (vô tác dụng khi WR_FLOOR = WR_WEIGHT_NEWEST)
WR_FLOOR = 1.0            # SEQ13v4: BỎ decay -> sàn = trọng số ván mới nhất = 1.0 => MỌI ván trong WR_WINDOW nặng như nhau (bản cũ: DECAY 0.95 · FLOOR 0.75 · NEWEST 1.4 — muốn bật lại: đặt 0.75 / 1.4 ở đây và ở các khối CONFIG từng bàn bên dưới)
WR_WEIGHT_NEWEST = 1.0    # trọng số ván mới nhất (= WR_FLOOR -> không decay)
# dạng Fraction để tính/so sánh chính xác (dùng trong wr_weights)
_W_DECAY = Fraction(str(WR_DECAY))
_W_FLOOR = Fraction(str(WR_FLOOR))
_W_NEWEST = Fraction(str(WR_WEIGHT_NEWEST))
WR_FLIP_WEIGHT_DEFAULT = False   # FLIP trọng số WR của SUN: True = ván CŨ nhất nặng nhất -> giảm dần tới ván MỚI nhất · False = ván mới nhất nặng nhất (mặc định)

# ═══════════════════════════════════════════════════════════════════════════
#  ⚙  CONFIG BẺ FINAL CỦA SUN  (bật / tắt)  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   FLIP_FINAL_DEFAULT = False  ->  TẮT (mặc định): du_doan = final của 21 logic, KHÔNG bẻ
#   FLIP_FINAL_DEFAULT = True   ->  BẬT : du_doan = đảo ngược final (TÀI <-> XỈU)
#
#  Muốn đổi mà không sửa file (ưu tiên: cờ dòng lệnh > biến môi trường > FLIP_FINAL_DEFAULT):
#     biến môi trường :  SUNVIW_FLIP=1  (bật)  |  SUNVIW_FLIP=0  (tắt)
#     dòng lệnh       :  python sunviw_api.py --flip      (bật)
#                        python sunviw_api.py --no-flip   (tắt)
FLIP_FINAL_DEFAULT = False


FLIP_FINAL = _env_bool("SUNVIW_FLIP", FLIP_FINAL_DEFAULT)
WR_FLIP_WEIGHT = _env_bool("SUNVIW_WR_FLIP", WR_FLIP_WEIGHT_DEFAULT)      # flip trọng số WR của SUN (xem CONFIG WR CÓ TRỌNG SỐ)

# ─── ĐÁNH GIÁ ĐÚNG/SAI ───────────────────────────────────────────────────
EVAL_WINDOW = 300           # số phiên gần nhất để đánh giá đúng/sai = WR 100 phiên (hiện thẳng trong /api/predict · tool_dung_sai_10_van) — cần PERSIST_KEEP >= EVAL_WINDOW mới đủ ván để tính
ICON_DUNG = "✅"            # icon hiện cho ván ĐOÁN ĐÚNG trong chuỗi "chuoi" của /api/predict
ICON_SAI = "❌"             # icon hiện cho ván ĐOÁN SAI

# ─── PERSISTENCE (lưu graded để Railway không mất sau restart) ───────────
PERSIST_PATH = os.environ.get("SUNVIW_PERSIST", _data_path("sun15_graded.json"))
PERSIST_KEEP = max(100, EVAL_WINDOW)   # giữ tối đa N graded entry trong file (100 ván; trước là 50 nên WR "100 phiên" thực chất chỉ đo được 50 ván). Tự nâng theo EVAL_WINDOW


SUN_REBUILD_MAX = PERSIST_KEEP   # chấm lại tối đa N ván gần nhất trong lịch sử: lần đầu (file graded trống) chấm đủ N ván; về sau chấm thêm ván MỚI hơn ván đã lưu, và chấm BÙ ván CŨ hơn nếu file chưa đủ PERSIST_KEEP ván


# ═══════════════════════════════════════════════════════════════════════════
#  🧩  CFG THEO BÀN — SUN và các bàn HITCLUB dùng CHUNG một bộ hàm AF / WR / chấm ván, mỗi nơi có config RIÊNG
# ═══════════════════════════════════════════════════════════════════════════
#   Các hàm af_decision / af_mode_wr / decide_final / rebuild_graded / build_result ... nhận tham số `cfg`.
#     · cfg = SUN (mặc định)  -> đọc THẲNG các biến global của SUN ở trên (AF_*, WR_*, FLIP_FINAL, EVAL_WINDOW ...), kể cả khi cờ dòng lệnh đổi chúng lúc chạy -> SUN giữ nguyên hành vi.
#     · cfg = TableCfg(...)    -> bộ config riêng của 1 bàn HITCLUB (khối "CONFIG HITCLUB" bên dưới). Sửa bàn này KHÔNG ảnh hưởng SUN và bàn kia.
class _SunCfg:
    """Proxy chỉ-đọc: cfg.X trả về biến global X của SUN tại thời điểm gọi."""
    _ALIAS = {"W_DECAY": "_W_DECAY", "W_FLOOR": "_W_FLOOR", "W_NEWEST": "_W_NEWEST",
              "REBUILD_MAX": "SUN_REBUILD_MAX", "TIE_LOGIC": "SUN_TIE_LOGIC"}

    def __getattr__(self, name):
        try:
            return globals()[self._ALIAS.get(name, name)]
        except KeyError:
            raise AttributeError(name) from None


SUN = _SunCfg()


class TableCfg:
    """Config đầy đủ của 1 bàn (thuộc tính trùng tên biến config của SUN). Tự chuẩn hoá giống af_apply_limits() của SUN."""

    def __init__(self, name, values):
        self.name = name
        self.__dict__.update(values)
        self.__dict__.setdefault("AF_FLIP_FINAL_CAO", False)    # công tắc bẻ final RIÊNG chế độ CAO (thiếu -> không bẻ)
        self.__dict__.setdefault("AF_FLIP_FINAL_THAP", False)   # công tắc bẻ final RIÊNG chế độ THẤP (thiếu -> không bẻ)
        self.__dict__.setdefault("AF_SWITCH", True)             # đổi chế độ ALL / CAO / THẤP dễ hơn (xem khối ĐỔI CHẾ ĐỘ DỄ HƠN)
        self.__dict__.setdefault("AF_SWITCH_NEED", 6)           # số phiếu để đổi sang chế độ khác (6/13)
        self.__dict__.setdefault("AF_SWITCH_PRIO", True)        # 2 chế độ còn lại cùng đủ phiếu -> ưu tiên theo chế độ ván trước (ALL->CAO · CAO->ALL · THẤP->CAO)
        self.__dict__.setdefault("AF_SWITCH_LEAD", False)       # True = chế độ mới còn phải dẫn đầu duy nhất mới đổi (êm hơn) · False = chỉ cần đủ AF_SWITCH_NEED phiếu
        self.__dict__.setdefault("DATA_WIN", 0)                 # số ván gần nhất dùng làm data cho 13 logic (0 = không giới hạn · xem khối CONFIG SỐ VÁN DÙNG LÀM DATA)
        self.normalize()

    def normalize(self):
        self.AF_FLIP_LOW = min(max(0.0, float(self.AF_FLIP_LOW)), 50.0)
        self.AF_FLIP_HIGH = min(max(50.0, float(self.AF_FLIP_HIGH)), 100.0)
        lo_a, lo_b = sorted((min(max(0.0, float(self.AF_FLIP_LOW_MIN)), 50.0), min(max(0.0, float(self.AF_FLIP_LOW_MAX)), 50.0)))
        hi_a, hi_b = sorted((min(max(50.0, float(self.AF_FLIP_HIGH_MIN)), 100.0), min(max(50.0, float(self.AF_FLIP_HIGH_MAX)), 100.0)))
        self.AF_FLIP_LOW_MIN, self.AF_FLIP_LOW_MAX, self.AF_FLIP_HIGH_MIN, self.AF_FLIP_HIGH_MAX = lo_a, lo_b, hi_a, hi_b
        self.WR_WINDOW = max(1, int(self.WR_WINDOW))
        self.WR_MIN_GAMES = max(1, int(self.WR_MIN_GAMES))
        self.AF_MIN_GAMES = max(1, int(self.AF_MIN_GAMES))
        self.AF_SWITCH_NEED = max(1, int(self.AF_SWITCH_NEED))
        self.AF_MODE_WINDOW = max(1, int(self.AF_MODE_WINDOW))
        self.AF_MODE_MIN = max(1, min(int(self.AF_MODE_MIN), self.AF_MODE_WINDOW))
        self.AF_MODE_BELOW = min(max(0.0, float(self.AF_MODE_BELOW)), 100.0)
        self.EVAL_WINDOW = max(1, int(self.EVAL_WINDOW))
        self.PERSIST_KEEP = max(100, self.EVAL_WINDOW, int(self.PERSIST_KEEP))
        self.REBUILD_MAX = self.PERSIST_KEEP
        self.HIST_KEEP = max(50, int(self.HIST_KEEP))
        self.DATA_WIN = _norm_data_win(self.DATA_WIN)
        self.POLL_SEC = max(1.0, float(self.POLL_SEC))
        self.W_DECAY, self.W_FLOOR, self.W_NEWEST = (Fraction(str(self.WR_DECAY)), Fraction(str(self.WR_FLOOR)), Fraction(str(self.WR_WEIGHT_NEWEST)))

    def as_dict(self):
        """Các tham số config (chỉ khoá IN HOA gốc, bỏ khoá phái sinh) — để hiển thị ở /health."""
        skip = {"W_DECAY", "W_FLOOR", "W_NEWEST", "REBUILD_MAX"}
        return {k: v for k, v in self.__dict__.items() if k.isupper() and k not in skip}


# ─── PANEL /api/html ─────────────────────────────────────────────────────
PANEL_DEFAULT_SHOW = 30    # số ván lịch sử panel hiện mặc định (đổi trực tiếp trên panel, trình duyệt nhớ lại)
HIST_MAX = 700             # trần số ván lịch sử cho ?hist=N và ô nhập trên panel

# ═══════════════════════════════════════════════════════════════════════════
#  🎯  CONFIG HITCLUB (GAME 3 · 2 BÀN)  —  MỖI BÀN MỘT BỘ CONFIG RIÊNG  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   2 bàn (port từ hittxthuong.js / hittxmd5.js):
#       TX THƯỜNG  gid=vgmn_100 · GET /api/predicthittxthuong · file data hit15_txthuong.json (lịch sử xúc xắc + các ván đã chấm của RIÊNG bàn này)
#       TX MD5     gid=vgmn_101 · GET /api/predicthittxmd5    · file data hit15_txmd5.json    (RIÊNG bàn này)
#   Nguồn = HTTP polling: quét API Hit mỗi POLL_SEC giây, tự tích lũy lịch sử (giống cách SUN tích lũy).
#       TX THƯỜNG : cmd 1008 nhả sid · cmd 1003 nhả xúc xắc -> ghép sid + xúc xắc (y như file JS)
#       TX MD5    : cmd 2006 nhả luôn sid + xúc xắc
#   Dự đoán = ĐÚNG bộ 13 logic SEQ13v6 + AF + WR có trọng số của SUN (dùng chung hàm), nhưng mỗi bàn ĐỌC CONFIG RIÊNG ở 2 khối dưới đây.
#   ► Hiện 2 khối đang BẰNG giá trị mặc định hiện tại của SUN (copy lúc ghép). Sửa khối bàn nào CHỈ ảnh hưởng bàn đó — không đụng SUN hay bàn còn lại.
#   ► Ý nghĩa từng thông số giống hệt tên ở các khối "CONFIG AF" · "CONFIG WR CÓ TRỌNG SỐ" · "CONFIG BẺ FINAL" phía trên (AF_* · WR_* · FLIP_FINAL · EVAL_WINDOW · PERSIST_KEEP).
#   Thông số riêng của bàn:
#       ENABLED       True/False  bật/tắt riêng bàn này
#       GID           mã bàn trên API Hit (vgmn_100 = thường · vgmn_101 = MD5)
#       POLL_SEC      chu kỳ quét API (giây)
#       HIST_KEEP     số phiên xúc xắc giữ lại (cửa sổ trượt, như HIST_KEEP của SUN · mặc định 5000 / bàn)
#       TIE_LOGIC     logic phá hoà (như SUNVIW_TIE_LOGIC của SUN)
#       CONSEC_CHECK  True = chỉ chấm ván khi số phiên liền nhau (phiên n+1) · False = coi 2 phiên đứng cạnh nhau trong lịch sử là liền nhau
#                     (đặt False nếu số phiên của Hit không tăng đều 1 đơn vị -> không thì tool không chấm được ván nào)
#   Đổi mà không sửa file — biến môi trường <TIỀN TỐ><TÊN>, tiền tố HITTXTHUONG_ hoặc HITTXMD5_:
#       vd. HITTXMD5_AF_ENABLED=0 · HITTXTHUONG_WR_WINDOW=17 · HITTXMD5_FLIP_FINAL=1 · HITTXTHUONG_POLL_SEC=2
#   HITCLUB=0 (hoặc cờ --no-hit) tắt cả 2 bàn · HIT_API_URL đổi địa chỉ API ({GID} được thay bằng GID của bàn) · HITTXTHUONG_PATH / HITTXMD5_PATH đổi file lưu.
HIT_ENABLED = _env_bool("HITCLUB", True)
HIT_API_URL = os.environ.get("HIT_API_URL", "https://jakpotgwab.geightdors.net/glms/v1/notify/taixiu?platform_id=g8&gid={GID}")
HIT_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
HIT_FIRST_WAIT = 8.0       # giây: request đầu tiên của 1 bàn CHỜ poller quét xong (không tự quét thêm) — phải < 12s (timeout của panel)
HIT_TXTHUONG_PATH = os.environ.get("HITTXTHUONG_PATH", _data_path("hit15_txthuong.json"))
HIT_TXMD5_PATH = os.environ.get("HITTXMD5_PATH", _data_path("hit15_txmd5.json"))


def _hit_env(prefix, d):
    """Ghi đè giá trị config của 1 bàn từ biến môi trường <prefix><TÊN> (kiểu theo giá trị mặc định; giá trị lạ -> bỏ qua)."""
    out = dict(d)
    for k, v in d.items():
        raw = os.environ.get(prefix + k, "").strip()
        if not raw:
            continue
        try:
            if isinstance(v, bool):
                low = raw.lower()
                if low in ("1", "true", "yes", "on"):
                    out[k] = True
                elif low in ("0", "false", "no", "off"):
                    out[k] = False
            elif isinstance(v, (int, float)):
                out[k] = float(raw) if "." in raw else int(raw)
            else:
                out[k] = raw
        except ValueError:
            pass
    return out


# ─ BÀN 1: TX THƯỜNG (gid vgmn_100) — config RIÊNG, chỉnh ở đây ─
HIT_TXTHUONG_CFG = TableCfg("hittxthuong", _hit_env("HITTXTHUONG_", {
    "ENABLED": True,
    "GID": "vgmn_100",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 500,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 10, "WR_DECAY": 0.65, "WR_FLOOR": 0.45, "WR_WEIGHT_NEWEST": 2.0, "WR_FLIP_WEIGHT": True, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 68,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 0, "AF_FLIP_LOW_MAX": 40, "AF_FLIP_HIGH_MIN": 55, "AF_FLIP_HIGH_MAX": 80,
    "AF_MIN_GAMES": 7,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 6, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,       # đổi chế độ ALL / CAO / THẤP chỉ cần 6/13 phiếu (thay vì đa số 7/13) — AF_SWITCH=False = về cách gốc · AF_SWITCH_LEAD=True = chế độ mới phải dẫn đầu mới đổi
    # AF: bước 3 bẻ theo WR chế độ (mặc định TẮT)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 13, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
    "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": True, "AF_FLIP_FINAL_THAP": True, "AF_FLIP_FINAL_ALL": True,   # CAO / THẤP tách riêng (đang bật cả 2 = giống _CT cũ)
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 300, "PERSIST_KEEP": 100,
}))

# ─ BÀN 2: TX MD5 (gid vgmn_101) — config RIÊNG, chỉnh ở đây ─
HIT_TXMD5_CFG = TableCfg("hittxmd5", _hit_env("HITTXMD5_", {
    "ENABLED": True,
    "GID": "vgmn_101",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 1000,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 9, "WR_DECAY": 0.75, "WR_FLOOR": 0.55, "WR_WEIGHT_NEWEST": 2.5, "WR_FLIP_WEIGHT": True, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 63,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 0, "AF_FLIP_LOW_MAX": 35, "AF_FLIP_HIGH_MIN": 55, "AF_FLIP_HIGH_MAX": 83,
    "AF_MIN_GAMES": 7,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 6, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,       # đổi chế độ ALL / CAO / THẤP chỉ cần 6/13 phiếu (thay vì đa số 7/13) — AF_SWITCH=False = về cách gốc · AF_SWITCH_LEAD=True = chế độ mới phải dẫn đầu mới đổi
    # AF: bước 3 bẻ theo WR chế độ (mặc định TẮT)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 13, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
    "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": False, "AF_FLIP_FINAL_THAP": False, "AF_FLIP_FINAL_ALL": True,   # CAO / THẤP tách riêng (đang tắt cả 2 = giống cũ)
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 300, "PERSIST_KEEP": 100,
}))


# ═══════════════════════════════════════════════════════════════════════════
#  🟣  CONFIG LC (GAME 4 · 2 BÀN: LC MD5 + LC HŨ)  —  MỖI BÀN MỘT BỘ CONFIG RIÊNG, DATA RIÊNG  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   2 bàn (key game "lc79", tiền tố LC79- — 1 key LC79 dùng được CẢ 2 bàn):
#       LC MD5 (tên cũ: Tele68 MD5) · GET /api/predictlcmd5 · file data tele68_txmd5.json (GIỮ tên file cũ để không mất lịch sử / WR đã học)
#                                     nguồn https://wtxmd52.tele68.com/v1/txmd5/sessions?cp=R&cl=R&pf=web&at=<TOKEN>
#       LC HŨ                       · GET /api/predictlchu  · file data lc_hu.json
#                                     nguồn https://wtx.tele68.com/v1/tx/sessions?cp=R&cl=R&pf=web&at=<TOKEN>
#   Endpoint cũ /api/predicttele68txmd5 vẫn chạy (alias của /api/predictlcmd5) để tool đang gọi tên cũ không hỏng.
#   Cả 2 nguồn trả CẢ DANH SÁCH {"list":[{id, resultTruyenThong, dices:[a,b,c], point}, ...]} (~105 phiên, phiên ĐẦU = MỚI NHẤT) — khác các game kia chỉ trả 1 phiên mới nhất.
#   Cách tool làm (GIỐNG HỆT nhau ở 2 bàn):
#       · Mỗi lần quét: đọc TOÀN BỘ list, chỉ LƯU THÊM các phiên CHƯA có trong data (phiên đã học giữ nguyên) -> tích lũy tối đa HIST_KEEP phiên.
#       · Dự đoán = phiên MỚI NHẤT + 1 (bộ 13 logic SEQ13v6 + AF + WR như SUN/Hit, đọc config RIÊNG của bàn ở 2 khối dưới).
#       · Dự đoán được giữ trong file data (trường "pending") cho tới khi API trả ra kết quả đúng phiên đó -> khi phiên đó xuất hiện, tool so sánh & chấm ĐÚNG / SAI (vào lich_su + WR/AF).
#       · Tài/Xỉu tính theo TỔNG xúc xắc (>= 11 = Tài), không đọc resultTruyenThong.
#   Panel /api/html có 2 tab "LC MD5" · "LC Hũ" (mỗi tab có nút Xóa lịch sử / Tính lại theo config / Xóa data riêng).
#   Ý nghĩa thông số: giống các khối "CONFIG HITCLUB" / "CONFIG AF" / "CONFIG WR CÓ TRỌNG SỐ" phía trên. Sửa khối bàn nào CHỈ ảnh hưởng bàn đó.
#   ► Khối LC HŨ đang là BẢN SAO config của LC MD5 (chưa backtest riêng cho Hũ) — chỉnh riêng khi đã có số liệu.
#   Đổi mà không sửa file (env):
#       LC_ENABLED=0 (tắt cả 2 bàn; tên cũ TELE68_ENABLED vẫn nhận) · LC_MD5_API_URL (tên cũ TELE68_API_URL) · LC_HU_API_URL — dùng khi token `at=` đổi
#       LC_REFERER (tên cũ TELE68_REFERER; thêm header Referer/Origin nếu server đòi) · LC_MD5_PATH (tên cũ TELE68_TXMD5_PATH) · LC_HU_PATH đổi file lưu
#       LCMD5_<TÊN> / LCHU_<TÊN> ghi đè từng thông số của khối config (vd. LCMD5_AF_ENABLED=0 · LCHU_WR_WINDOW=17 · LCHU_POLL_SEC=2); tiền tố cũ TELE68TXMD5_ vẫn nhận cho LC MD5.
LC_ENABLED = _env_bool("LC_ENABLED", _env_bool("TELE68_ENABLED", True))
LC_MD5_API_URL = os.environ.get("LC_MD5_API_URL") or os.environ.get("TELE68_API_URL") or "https://wtxmd52.tele68.com/v1/txmd5/sessions?cp=R&cl=R&pf=web&at=6cd221bcc034632d6cb745a302c066c6"
LC_HU_API_URL = os.environ.get("LC_HU_API_URL") or "https://wtx.tele68.com/v1/tx/sessions?cp=R&cl=R&pf=web&at=ca2f3e546e6d4c9ea5736bdfba726929"
LC_REFERER = (os.environ.get("LC_REFERER") or os.environ.get("TELE68_REFERER") or "").strip()
LC_MD5_PATH = os.environ.get("LC_MD5_PATH") or os.environ.get("TELE68_TXMD5_PATH") or _data_path("tele68_txmd5.json")
LC_HU_PATH = os.environ.get("LC_HU_PATH") or _data_path("lc_hu.json")

# ─ BÀN 1: LC MD5 (tên cũ Tele68 MD5) — config RIÊNG, chỉnh ở đây ─
LC_MD5_CFG = TableCfg("lcmd5", _hit_env("LCMD5_", _hit_env("TELE68TXMD5_", {
    "ENABLED": True,
    "GID": "lc_md5",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 3700,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 9, "WR_DECAY": 0.60, "WR_FLOOR": 0.55, "WR_WEIGHT_NEWEST": 2.7, "WR_FLIP_WEIGHT": False, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 63,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 0, "AF_FLIP_LOW_MAX": 40, "AF_FLIP_HIGH_MIN": 57, "AF_FLIP_HIGH_MAX": 75,
    "AF_MIN_GAMES": 8,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 5, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,       # đổi chế độ ALL / CAO / THẤP chỉ cần N phiếu (thay vì đa số 7/13) — AF_SWITCH=False = về cách gốc · AF_SWITCH_LEAD=True = chế độ mới phải dẫn đầu mới đổi
    # AF: bước 3 bẻ theo WR chế độ (WR chế độ < AF_MODE_BELOW % -> đảo final TÀI<->XỈU)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 9, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
        "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": False, "AF_FLIP_FINAL_THAP": False, "AF_FLIP_FINAL_ALL": True,   # bộ backtest 300 ván (ALL cao nhất + ALL nhiều ván nhất): KHÔNG bẻ final chế độ nào
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 500, "PERSIST_KEEP": 300,
})))

# ─ BÀN 2: LC HŨ — config RIÊNG, chỉnh ở đây (đang là bản sao config LC MD5) ─
LC_HU_CFG = TableCfg("lchu", _hit_env("LCHU_", {
    "ENABLED": True,
    "GID": "lc_hu",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 3500,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 15, "WR_DECAY": 0.60, "WR_FLOOR": 0.4, "WR_WEIGHT_NEWEST": 2.5, "WR_FLIP_WEIGHT": True, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 63,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 0, "AF_FLIP_LOW_MAX": 40, "AF_FLIP_HIGH_MIN": 57, "AF_FLIP_HIGH_MAX": 80,
    "AF_MIN_GAMES": 8,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 3, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,
    # AF: bước 3 bẻ theo WR chế độ (WR chế độ < AF_MODE_BELOW % -> đảo final TÀI<->XỈU)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 9, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
    "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": True, "AF_FLIP_FINAL_THAP": True, "AF_FLIP_FINAL_ALL": False,
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 500, "PERSIST_KEEP": 300,
}))

# ═══════════════════════════════════════════════════════════════════════════
#  🟠  CONFIG BETVIP (GAME 5 · 2 BÀN: BETVIP MD5 + BETVIP HŨ)  —  MỖI BÀN MỘT BỘ CONFIG RIÊNG, DATA RIÊNG  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   2 bàn (key game "betvip", tiền tố BETVIP- — 1 key BetVip dùng được CẢ 2 bàn; key game khác KHÔNG dùng được, kể cả key cũ "mọi game"):
#       BETVIP MD5 · GET /api/predictbetvipmd5 · file data bv_md5.json · nguồn https://wtxmd52.macminim6.online/v1/txmd5/sessions?cp=R&cl=R&pf=web&at=<TOKEN>
#       BETVIP HŨ  · GET /api/predictbetviphu  · file data bv_hu.json  · nguồn https://wtx.macminim6.online/v1/tx/sessions?cp=R&cl=R&pf=web&at=<TOKEN>
#   Cả 2 nguồn trả CẢ DANH SÁCH {"list":[{id, _id, resultTruyenThong, dices:[a,b,c], point}, ...]} (phiên ĐẦU = MỚI NHẤT) — CÙNG định dạng LC nên dùng chung cách đọc (_lc_parse) và cùng cơ chế bàn (LcTable):
#       · Mỗi lần quét đọc TOÀN BỘ list, chỉ LƯU THÊM phiên CHƯA có -> tích lũy tối đa HIST_KEEP phiên.
#       · Dự đoán = phiên MỚI NHẤT + 1 (bộ 13 logic SEQ13v6 + AF + WR, đọc config RIÊNG của bàn ở 2 khối dưới), giữ trong file data (trường "pending") tới khi API trả kết quả phiên đó -> chấm ĐÚNG / SAI.
#       · Tài/Xỉu tính theo TỔNG xúc xắc (>= 11 = Tài), không đọc resultTruyenThong.
#   ► 2 khối config bên dưới đang là BẢN SAO config LC MD5 / LC Hũ (chưa backtest riêng cho BetVip) — chỉnh riêng khi đã có số liệu. Sửa khối bàn nào CHỈ ảnh hưởng bàn đó.
#   BẢO MẬT: URL nguồn (có token at=) + ngưỡng AF / WR / bẻ KHÔNG bao giờ xuất hiện trong JSON trả cho tool; /api/admin/health đã lọc URL + đường dẫn file. Nên đặt URL qua env để token không nằm trong code:
#   Đổi mà không sửa file (env):
#       BETVIP_ENABLED=0 (tắt cả 2 bàn) · BV_MD5_API_URL · BV_HU_API_URL (khi token at= đổi) · BV_REFERER (thêm header Referer/Origin nếu server đòi) · BV_MD5_PATH · BV_HU_PATH (đổi file lưu)
#       BVMD5_<TÊN> / BVHU_<TÊN> ghi đè từng thông số của khối config (vd. BVMD5_AF_ENABLED=0 · BVHU_WR_WINDOW=17 · BVHU_POLL_SEC=2).
BV_ENABLED = _env_bool("BETVIP_ENABLED", True)
BV_MD5_API_URL = os.environ.get("BV_MD5_API_URL") or "https://wtxmd52.macminim6.online/v1/txmd5/sessions?cp=R&cl=R&pf=web&at=83b9691d0b782fc9beca9f825fe726bf"
BV_HU_API_URL = os.environ.get("BV_HU_API_URL") or "https://wtx.macminim6.online/v1/tx/sessions?cp=R&cl=R&pf=web&at=83b9691d0b782fc9beca9f825fe726bf"
BV_REFERER = (os.environ.get("BV_REFERER") or "").strip()
BV_MD5_PATH = os.environ.get("BV_MD5_PATH") or _data_path("bv_md5.json")
BV_HU_PATH = os.environ.get("BV_HU_PATH") or _data_path("bv_hu.json")

# ─ BÀN 1: BETVIP MD5 — config RIÊNG, chỉnh ở đây (đang là bản sao config LC MD5) ─
BV_MD5_CFG = TableCfg("betvipmd5", _hit_env("BVMD5_", {
    "ENABLED": True,
    "GID": "bv_md5",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 3500,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 20, "WR_DECAY": 0.95, "WR_FLOOR": 1.0, "WR_WEIGHT_NEWEST": 1.0, "WR_FLIP_WEIGHT": False, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 63,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 0, "AF_FLIP_LOW_MAX": 40, "AF_FLIP_HIGH_MIN": 55, "AF_FLIP_HIGH_MAX": 83,
    "AF_MIN_GAMES": 8,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 3, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,
    # AF: bước 3 bẻ theo WR chế độ (WR chế độ < AF_MODE_BELOW % -> đảo final TÀI<->XỈU)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 9, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
    "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": True, "AF_FLIP_FINAL_THAP": False, "AF_FLIP_FINAL_ALL": True,
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 500, "PERSIST_KEEP": 300,
}))

# ─ BÀN 2: BETVIP HŨ — config RIÊNG, chỉnh ở đây (đang là bản sao config LC Hũ) ─
BV_HU_CFG = TableCfg("betviphu", _hit_env("BVHU_", {
    "ENABLED": True,
    "GID": "bv_hu",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 1000,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 25, "WR_DECAY": 0.7, "WR_FLOOR": 0.3, "WR_WEIGHT_NEWEST": 3, "WR_FLIP_WEIGHT": True, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 63,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 20, "AF_FLIP_LOW_MAX": 47, "AF_FLIP_HIGH_MIN": 57, "AF_FLIP_HIGH_MAX": 75,
    "AF_MIN_GAMES": 8,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 5, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,
    # AF: bước 3 bẻ theo WR chế độ (WR chế độ < AF_MODE_BELOW % -> đảo final TÀI<->XỈU)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 9, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
    "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": False, "AF_FLIP_FINAL_THAP": False, "AF_FLIP_FINAL_ALL": True,
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 500, "PERSIST_KEEP": 300,
}))

# ═══════════════════════════════════════════════════════════════════════════
#  🟣  CONFIG MAX789 (GAME 6 · 2 BÀN: MAX789 MD5 + MAX789 HŨ)  —  MỖI BÀN MỘT BỘ CONFIG RIÊNG, DATA RIÊNG  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   2 bàn (key game "max789", tiền tố MAX789- — 1 key Max789 dùng được CẢ 2 bàn; key game khác KHÔNG dùng được, kể cả key cũ "mọi game"):
#       MAX789 MD5 · GET /api/predictmax789md5 · file data mx_md5.json · nguồn https://taixiumd5.qjwqwjhdasjb2ju78.com/api/md5luckydice/GetSoiCau?access_token=<TOKEN>
#       MAX789 HŨ  · GET /api/predictmax789hu  · file data mx_hu.json  · nguồn https://taixiu.qjwqwjhdasjb2ju78.com/api/luckydice/GetSoiCau?access_token=<TOKEN>
#   Cả 2 nguồn trả CẢ DANH SÁCH (mảng JSON) [{"SessionId", "FirstDice", "SecondDice", "ThirdDice", "DiceSum", "BetSide", "CreatedDate"}, ...] (phiên ĐẦU = MỚI NHẤT).
#   Khác LC / BetVip ở TÊN TRƯỜNG nên có hàm đọc riêng (_mx_parse); cơ chế bàn dùng lại LcTable (MxTable):
#       · Mỗi lần quét đọc TOÀN BỘ list, chỉ LƯU THÊM phiên CHƯA có -> tích lũy tối đa HIST_KEEP phiên.
#       · Dự đoán = phiên MỚI NHẤT + 1 (bộ 13 logic SEQ13v6 + AF + WR, đọc config RIÊNG của bàn ở 2 khối dưới), giữ trong file data (trường "pending") tới khi API trả kết quả phiên đó -> chấm ĐÚNG / SAI.
#       · Tài/Xỉu tính theo TỔNG 3 xúc xắc (>= 11 = Tài), KHÔNG đọc BetSide / DiceSum của nguồn.
#   ► 2 khối config bên dưới đang là BẢN SAO config LC MD5 / LC Hũ (chưa backtest riêng cho Max789) — chỉnh riêng khi đã có số liệu. Sửa khối bàn nào CHỈ ảnh hưởng bàn đó.
#   ► access_token là phiên đăng nhập của tài khoản Max789: HẾT HẠN / bị đăng xuất thì nguồn trả lỗi -> /api/admin/health báo lỗi ở bàn đó. Lấy token mới (mở lại link trên trình duyệt) rồi đặt qua env MX_ACCESS_TOKEN.
#   BẢO MẬT: URL nguồn (có token) + ngưỡng AF / WR / bẻ KHÔNG bao giờ xuất hiện trong JSON trả cho tool; /api/admin/health đã lọc URL + đường dẫn file. Nên đặt token qua env để không nằm trong code.
#   Đổi mà không sửa file (env):
#       MAX789_ENABLED=0 (tắt cả 2 bàn) · MX_ACCESS_TOKEN (token dùng chung 2 bàn, dạng đã URL-encode như trong link) · MX_MD5_API_URL · MX_HU_API_URL (ghi đè cả URL nếu cần)
#       MX_REFERER (thêm header Referer/Origin nếu server đòi) · MX_MD5_PATH · MX_HU_PATH (đổi file lưu)
#       MXMD5_<TÊN> / MXHU_<TÊN> ghi đè từng thông số của khối config (vd. MXMD5_AF_ENABLED=0 · MXHU_WR_WINDOW=17 · MXHU_POLL_SEC=2).
MX_ENABLED = _env_bool("MAX789_ENABLED", True)
MX_TOKEN = os.environ.get("MX_ACCESS_TOKEN") or "05%2F7JlwSPGzAUIrqSI%2FP8h6QS8MIGpTuB3UwDAmuWFLRKFkRJ3ZFgxO%2FUJe1k%2Bg0LVCmODRrV5AiOrXPNybJPEmPCpHA4NMLOC%2FlIZzsUcUf9tZ1%2FnUTejQqbYrQ3YwMOYg00%2FOywJ17FJEulvUm%2F7iAYbzcLhuA%2B91kG6VDiSFDCRQQZwTDlJs%2FnAMFJoXWd1TXcU%2Fmnk0p44%2BTuOZ5WS7RtNfjFvM4GOz3mouvBsL%2F5I4IecVl7aWMgUucaP106jKvhZohqt%2FWPFZ6hitB04%2FOme0DRlWqh1Q9zMPupO5BMEiUaS3o23tzDypKjJzZzBm9z77sscR%2BUlBrnogu4cOBT8HQE%2B1ye%2BjypFMrUJ7YoKiaJ2LhfO9F6qYN3V14X2RE556%2FDitmvUGMSGt0v69iedjMJYa8GvaCvYpx1COakeMGTngwvEPraQc%2BB1tL.3cf7be0b858780dd698ccb19cdc78cade3120cfde06c2ace4a5d2915e65f5241"
MX_MD5_API_URL = os.environ.get("MX_MD5_API_URL") or ("https://taixiumd5.qjwqwjhdasjb2ju78.com/api/md5luckydice/GetSoiCau?access_token=" + MX_TOKEN)
MX_HU_API_URL = os.environ.get("MX_HU_API_URL") or ("https://taixiu.qjwqwjhdasjb2ju78.com/api/luckydice/GetSoiCau?access_token=" + MX_TOKEN)
MX_REFERER = (os.environ.get("MX_REFERER") or "").strip()
MX_MD5_PATH = os.environ.get("MX_MD5_PATH") or _data_path("mx_md5.json")
MX_HU_PATH = os.environ.get("MX_HU_PATH") or _data_path("mx_hu.json")

# ─ BÀN 1: MAX789 MD5 — config RIÊNG, chỉnh ở đây (đang là bản sao config LC MD5) ─
MX_MD5_CFG = TableCfg("max789md5", _hit_env("MXMD5_", {
    "ENABLED": True,
    "GID": "mx_md5",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 4000,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 10, "WR_DECAY": 0.95, "WR_FLOOR": 1.0, "WR_WEIGHT_NEWEST": 1.0, "WR_FLIP_WEIGHT": False, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 63,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 0, "AF_FLIP_LOW_MAX": 40, "AF_FLIP_HIGH_MIN": 57, "AF_FLIP_HIGH_MAX": 100,
    "AF_MIN_GAMES": 8,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 5, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,
    # AF: bước 3 bẻ theo WR chế độ (WR chế độ < AF_MODE_BELOW % -> đảo final TÀI<->XỈU)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 9, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
    "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": True, "AF_FLIP_FINAL_THAP": True, "AF_FLIP_FINAL_ALL": True,
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 500, "PERSIST_KEEP": 300,
}))

# ─ BÀN 2: MAX789 HŨ — config RIÊNG, chỉnh ở đây (đang là bản sao config LC Hũ) ─
MX_HU_CFG = TableCfg("max789hu", _hit_env("MXHU_", {
    "ENABLED": True,
    "GID": "mx_hu",
    "POLL_SEC": 3.0,
    "HIST_KEEP": HIST_KEEP,
    "DATA_WIN": 2000,   # ◄◄ số ván gần nhất dùng làm data của RIÊNG bàn này (0 = không giới hạn · vd. 300 · tối thiểu 40) — đổi xong bấm "Tính lại theo config" ở panel
    "TIE_LOGIC": "AFM",
    "CONSEC_CHECK": True,
    # WR có trọng số
    "WR_WINDOW": 20, "WR_DECAY": 0.95, "WR_FLOOR": 1.0, "WR_WEIGHT_NEWEST": 1.0, "WR_FLIP_WEIGHT": False, "WR_MIN_GAMES": 1,
    # bẻ final (dùng khi AF tắt)
    "FLIP_FINAL": False,
    # AF: bước 1 bẻ logic
    "AF_ENABLED": True, "AF_FLIP_LOW": 37, "AF_FLIP_HIGH": 63,
    "AF_FLIP_BAND": True, "AF_FLIP_LOW_MIN": 0, "AF_FLIP_LOW_MAX": 40, "AF_FLIP_HIGH_MIN": 55, "AF_FLIP_HIGH_MAX": 75,
    "AF_MIN_GAMES": 8,
    # AF: bước 2 nhóm CAO/THẤP
    "AF_GROUP_FLIPPED_ONLY": True, "AF_GROUP_NEED_MAJORITY": True,
    "AF_SWITCH": True, "AF_SWITCH_NEED": 5, "AF_SWITCH_LEAD": False, "AF_SWITCH_PRIO": True,
    # AF: bước 3 bẻ theo WR chế độ (WR chế độ < AF_MODE_BELOW % -> đảo final TÀI<->XỈU)
    "AF_MODE_FLIP": False, "AF_MODE_WINDOW": 9, "AF_MODE_MIN": 7, "AF_MODE_BELOW": 45,
    # AF: bẻ final riêng
    "AF_FLIP_FINAL": False, "AF_FLIP_FINAL_CT": False, "AF_FLIP_FINAL_CAO": False, "AF_FLIP_FINAL_THAP": True, "AF_FLIP_FINAL_ALL": False,
    # đánh giá đúng/sai + số ván lưu
    "EVAL_WINDOW": 500, "PERSIST_KEEP": 300,
}))

# ═══════════════════════════════════════════════════════════════════════════
#  🗑  CONFIG XÓA LỊCH SỬ DỰ ĐOÁN (nút "Xóa lịch sử" ở panel /api/html)  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Nút này CHỈ làm sạch phần HIỂN THỊ: danh sách "lich_su" + số liệu đúng/sai (tool_dung_sai_*, % đúng, chuỗi ✅❌ trên panel).
#   Cách làm: lưu 1 MỐC phiên cho từng game (SUN / HIT thường / HIT MD5) — ván có phiên <= mốc bị ẩn khỏi lịch sử / thống kê hiển thị.
#   KHÔNG xóa / sửa bất cứ dữ liệu nào khác: lịch sử xúc xắc (hist) · các ván đã chấm + vote từng logic (graded) · key / IP / cấu hình.
#   -> 13 logic SUN (và các bàn Hit), WR có trọng số, AF (CAO/THẤP, WR chế độ), do_tin_cay, du_doan của phiên đang dự đoán: GIỮ NGUYÊN 100%, vì chúng vẫn đọc đủ dữ liệu cũ.
#   Mốc lưu file riêng nên còn sau khi restart / deploy (cần Volume như các file khác trên Railway).
#   HIST_CLEAR_ENABLED_DEFAULT  True = cho xóa · False = tắt hẳn tính năng (endpoint trả 403)  (env SUNVIW_HIST_CLEAR=1|0)
#   HIST_CLEAR_PATH             file lưu mốc (env SUNVIW_HISTCLEAR_PATH)
#   Endpoint: POST /api/history/clear  {"game": "sun" | "hittxthuong" | "hittxmd5" | "hitclub" | "all"}  (cần key người dùng; key chỉ xóa được lịch sử của game nó thuộc về)
HIST_CLEAR_ENABLED_DEFAULT = True
HIST_CLEAR_ENABLED = _env_bool("SUNVIW_HIST_CLEAR", HIST_CLEAR_ENABLED_DEFAULT)
HIST_CLEAR_PATH = os.environ.get("SUNVIW_HISTCLEAR_PATH", _data_path("sun15_histclear.json"))

# ═══════════════════════════════════════════════════════════════════════════
#  🌐  CONFIG IP — THEO DÕI IP TRUY CẬP (tab "IP" của panel /api/html)  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Mỗi request tới /api/predictsun · /api/predicthittxthuong · /api/predicthittxmd5 · /api/html được ghi lại IP client. /health, "/", /api/ips (chính tab IP) KHÔNG tính.
#   IP_TRACK_ENABLED_DEFAULT  True = theo dõi · False = tắt (env SUNVIW_IPS=1|0)
#   IP_ACTIVE_SEC             "đang dùng" = có request trong N giây gần nhất (env SUNVIW_IP_ACTIVE)
#   IP_KEEP                   giữ tối đa N IP (đầy thì xoá IP lâu không thấy nhất)
#   IP_PATH                   file lưu danh sách IP đã từng dùng (env SUNVIW_IPS_PATH). Railway nên trỏ vào ổ đĩa bền, không thì /tmp bị xoá mỗi lần deploy.
#   IP_TRUST_PROXY_DEFAULT    True = đọc IP thật từ X-Forwarded-For / X-Real-IP (đúng khi chạy sau Railway / Cloudflare / nginx) · False = chỉ dùng IP kết nối trực tiếp
#                             (env SUNVIW_IP_PROXY=1|0). Lưu ý: chạy KHÔNG qua proxy mà để True thì client tự đặt X-Forwarded-For giả được -> đặt False.
#   IP_HEADER                 (tuỳ chọn) ép đọc IP từ 1 header cụ thể, vd. CF-Connecting-IP (env SUNVIW_IP_HEADER)
#   IP_ADMIN_KEY              (khuyến nghị) đặt thì /api/ips và tab IP đòi key: header X-Admin-Key hoặc ?key=  (env SUNVIW_ADMIN_KEY). Để trống = ai mở panel cũng thấy danh sách IP.
IP_TRACK_ENABLED_DEFAULT = True
IP_ACTIVE_SEC = _env_num("SUNVIW_IP_ACTIVE", 60, int)
IP_KEEP = 500
IP_SAVE_SEC = 10.0         # ghi file tối đa mỗi N giây (IP mới xuất hiện thì ghi ngay)
IP_PATH = os.environ.get("SUNVIW_IPS_PATH", _data_path("sunviw_ips.json"))
IP_TRUST_PROXY_DEFAULT = True
IP_HEADER = os.environ.get("SUNVIW_IP_HEADER", "").strip()
IP_ADMIN_KEY = os.environ.get("SUNVIW_ADMIN_KEY", "")
IP_TRACK_ENABLED = _env_bool("SUNVIW_IPS", IP_TRACK_ENABLED_DEFAULT)
IP_TRUST_PROXY = _env_bool("SUNVIW_IP_PROXY", IP_TRUST_PROXY_DEFAULT)

TAI, XIU = "TÀI", "XỈU"

# ─── HELPERS ─────────────────────────────────────────────────────────────
def actual_of(total):
    return TAI if total >= 11 else XIU


def flip_pred(p):
    """Bẻ: đảo TÀI <-> XỈU (giá trị khác giữ nguyên)."""
    return XIU if p == TAI else TAI if p == XIU else p


def vote_result(preds):
    tai = sum(1 for x in preds if x == TAI)
    xiu = sum(1 for x in preds if x == XIU)
    if tai == xiu:
        return 'SKIP'
    return TAI if tai > xiu else XIU


def compute_all(hist, cap=0):
    """Vote của 13 logic SUN (SEQ13v6) cho phiên KẾ TIẾP, từ lịch sử `hist` (cũ -> mới; mỗi phần tử có actual / total / d1 d2 d3 / phien). Thứ tự = SUN_NAMES.
    cap = 0: MỖI LOGIC CHỈ ĐỌC LOGIC_WIN[tên] VÁN GẦN NHẤT (cửa sổ mạnh nhất của logic đó, mọi ván trọng số như nhau). Cả 13 logic LUÔN bỏ phiếu (không cổng, không phiếu trắng):
    chưa đủ lịch sử cho một logic (hoặc logic lỗi) -> logic đó tạm theo kết quả ván trước.
    cap = DATA_WIN của game (xem khối CONFIG SỐ VÁN DÙNG LÀM DATA):
        > 0 -> MỌI logic đọc ĐÚNG `cap` ván GẦN NHẤT (bỏ qua cửa sổ riêng LOGIC_WIN; chưa đủ `cap` ván thì đọc hết số ván đang có).
        0   -> mỗi logic đọc cửa sổ riêng LOGIC_WIN của nó (như bản gốc)."""
    if cap and len(hist) > cap:
        hist = hist[-cap:]
    S = {"y": [1 if r["actual"] == TAI else 0 for r in hist], "t": [int(r["total"]) for r in hist],
         "d": [(r["d1"], r["d2"], r["d3"]) for r in hist],
         "p": [int(r["phien"]) for r in hist]}              # số phiên
    n = len(S["y"])
    fb = S["y"][-1] if n else 0
    cache = {}
    out = []
    for nm, fn in SUN_LOGICS:
        W = 0 if cap else LOGIC_WIN.get(nm, 0)         # DATA_WIN > 0: hist đã cắt còn đúng `cap` ván ở trên -> mọi logic đọc hết, không cắt thêm theo LOGIC_WIN
        if W and n > W:
            Sw = cache.get(W)
            if Sw is None:
                Sw = cache[W] = {k: v[-W:] for k, v in S.items()}
        else:
            Sw = S
        try:
            v = fn(Sw)
        except Exception:  # noqa: BLE001 - 1 logic lỗi không được làm sập cả dự đoán
            v = None
        out.append(TAI if (fb if v is None else v) == 1 else XIU)
    return out


# ─── 13 LOGIC CỦA SUN (thuần Python, tự học online từ lịch sử — mô tả ở docstring đầu file) ───
from collections import defaultdict


def _tb1(t):
    return 0 if t <= 7 else 1 if t <= 10 else 2 if t <= 13 else 3


def _vote01(n1, n0, fb):
    return 1 if n1 > n0 else 0 if n0 > n1 else fb


def _win_counts(n, keyfn, y, W, start):
    """Đếm (n0, n1) theo khoá keyfn(j) trên các bước j ∈ [max(start, n-W), n-1] (mục tiêu y[j])."""
    cnt = defaultdict(lambda: [0, 0])
    for j in range(max(start, n - W), n):
        cnt[keyfn(j)][y[j]] += 1
    return cnt


def lg_ppm(S, K, W, alpha):
    y = S["y"]
    n = len(y)
    if n <= K:
        return None
    s = 0.0
    for k in range(1, K + 1):
        key = lambda j, k=k: tuple(y[j - k:j])
        c = _win_counts(n, key, y, W, k)
        n0, n1 = c[key(n)] if key(n) in c else (0, 0)
        m = n0 + n1
        if m > 0:
            pr = (n1 + 0.5) / (m + 1.0)
            s += (k ** alpha) * (m / (m + 3.0)) * math.log(pr / (1 - pr))
    return 1 if s > 0 else 0 if s < 0 else y[-1]


# ── logic thêm ở bản SEQ14/SEQ13v4 (REGIME; LAGAC · SGDLR · ARSUM · EWMA · PERIOD đã bị loại). Trả 1 = TÀI · 0 = XỈU · None = bỏ phiếu trắng (compute_all -> theo kết quả ván trước) ──
def lg_regime(S, K=20, W=250, m=8.0):
    """REGIME: nhịp đảo cầu của K ván gần nhất chia 4 nhóm; học online P(ván sau ĐẢO | nhóm) trong W ván (co về 50%, m=8). Rate > 50% -> đảo cầu · < 50% -> bệt."""
    y = S["y"]
    n = len(y)
    if n < K + 40:
        return None
    a = [0] + [1 if y[i] != y[i - 1] else 0 for i in range(1, n)]
    c = [0]
    for v in a:
        c.append(c[-1] + v)                                 # c[i+1] = a[0..i]
    fr = lambda j: (c[j] - c[j - K + 1]) / (K - 1)          # nhịp đảo trong y[j-K .. j-1] (K-1 bước chuyển)
    bk = lambda r: 0 if r <= .35 else 1 if r <= .5 else 2 if r <= .65 else 3
    cnt = defaultdict(lambda: [0, 0])
    for j in range(max(K, n - W), n):
        k = bk(fr(j))
        cnt[k][1] += 1
        cnt[k][0] += a[j]
    kk = bk(fr(n))
    alt, tot = cnt[kk] if kk in cnt else (0, 0)
    rate = (alt + 0.5 * m) / (tot + m)
    if rate > 0.5:
        return 1 - y[-1]
    if rate < 0.5:
        return y[-1]
    return None


def _gj_solve(A, b):
    """Giải A x = b bằng Gauss–Jordan (pivot từng phần). Trả None nếu suy biến."""
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-12:
            return None
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        for j in range(c, n + 1):
            M[c][j] /= piv
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                for j in range(c, n + 1):
                    M[r][j] -= f * M[c][j]
    return [M[i][n] for i in range(n)]


def lg_blrev(S, W=250, NL=8, iters=5):
    """BLREV: hồi quy logistic Bayes (Newton/IRLS) trên W ván gần nhất. Đặc trưng: bias (không phạt) · 8 kết quả gần nhất (±1) · 2 tổng gần nhất (chuẩn hoá) · độ dài đợt hiện tại có dấu.
    Hệ số phạt ridge α KHÔNG đặt tay mà tự chọn theo bằng chứng (MacKay: α = γ / |w|²) -> chuỗi ngẫu nhiên thì α lớn, hệ số co về 0, dự đoán ≈ theo thiên lệch chung; có cấu trúc thì α nhỏ lại.
    Nâng cấp của SGDLR (SGDLR cố định tốc độ học + L2 + 2 epoch). Luôn bỏ phiếu (logic THƯỜNG); thiếu dữ liệu -> None -> theo ván trước."""
    y, t = S["y"], S["t"]
    n = len(y)
    lo = max(NL + 3, n - W)
    if n - lo < 100:
        return None

    def feat(j):
        f = [2.0 * y[j - k] - 1.0 for k in range(1, NL + 1)]
        f += [(t[j - 1] - 10.5) / 3.0, (t[j - 2] - 10.5) / 3.0]
        r = 1
        while r < 8 and j - 1 - r >= 0 and y[j - 1 - r] == y[j - 1]:
            r += 1
        f.append((2.0 * y[j - 1] - 1.0) * r / 8.0)
        return f

    X = [[1.0] + feat(j) for j in range(lo, n)]
    Yv = y[lo:n]
    d = len(X[0])
    w = [0.0] * d
    alpha = 5.0
    for _ in range(iters):
        H = [[0.0] * d for _ in range(d)]
        g = [0.0] * d
        for x, yy in zip(X, Yv):
            z = max(-30.0, min(30.0, sum(a * b for a, b in zip(w, x))))
            p = 1.0 / (1.0 + math.exp(-z))
            sv = p * (1.0 - p)
            e = yy - p
            for a_ in range(d):
                xa = x[a_]
                g[a_] += e * xa
                sa = sv * xa
                Ha = H[a_]
                for b_ in range(a_, d):
                    Ha[b_] += sa * x[b_]
        for a_ in range(d):
            for b_ in range(a_):
                H[a_][b_] = H[b_][a_]
        for a_ in range(1, d):
            g[a_] -= alpha * w[a_]
            H[a_][a_] += alpha
        H[0][0] += 1e-6
        dw = _gj_solve(H, g)
        if dw is None:
            return None
        w = [wi + di for wi, di in zip(w, dw)]
        ww = sum(wi * wi for wi in w[1:])
        if ww > 1e-9:
            tr = sum(1.0 / H[a_][a_] for a_ in range(1, d))
            gamma = max(0.0, (d - 1) - alpha * tr)
            alpha = min(max(gamma / ww, 0.5), 2000.0)
    z = sum(a * b for a, b in zip(w, [1.0] + feat(n)))
    return 1 if z > 0 else 0 if z < 0 else None


# ── 4 logic giữ lại từ SEQ13v4 (KNNH · RUNCTX · DIEMK · BAL; TVBIAS · RLSFF đã bỏ ở SEQ13v4) ──────────────────────
# Nguyên tắc chung: cả 4 là logic THƯỜNG — LUÔN bỏ phiếu (không có cổng thống kê, không phiếu trắng). Thiếu bằng chứng -> mô hình tự co về prior rồi vẫn lấy dấu của xác suất;
# chỉ khi chưa đủ lịch sử (n < ~30-40 ván) mới trả None -> compute_all cho theo kết quả ván trước. Trên chuỗi ngẫu nhiên mọi logic ≈ 50% (không logic nào tạo lợi thế trên RNG công bằng).
def _sgn_vote(s, eps=1e-12):
    return 1 if s > eps else 0 if s < -eps else None


def lg_knnh(S, Ls=(6, 10, 14), K=15, W=200):
    """KNNH: láng giềng gần nhất MỜ trên chuỗi Tài/Xỉu. Với mỗi độ dài đoạn L ∈ (6, 10, 14): so L ván cuối với MỌI đoạn L ván trong cửa sổ bằng khoảng cách Hamming có trọng số
    (ván càng gần càng nặng; +0.5 nếu nhóm tổng ván trước khác), lấy K đoạn gần nhất, bỏ phiếu theo kết quả NGAY SAU mỗi đoạn với trọng số 1/(1+khoảng cách). Trung bình 3 độ dài -> dấu.
    Khớp MỜ (không đòi khớp chính xác) nên luôn có láng giềng để bỏ phiếu."""
    y, t = S["y"], S["t"]
    n = len(y)
    if n < 30:
        return None
    tq = _tb1(t[n - 1])
    tot, used = 0.0, 0
    for L in Ls:
        lo = max(L, n - W)
        if n - lo < 20:
            continue
        q = y[n - L:n]
        wp = [1.0 + i / float(L) for i in range(L)]                 # ván càng gần (cuối đoạn) trọng số càng cao
        cand = []
        for j in range(lo, n):
            d = 0.5 if _tb1(t[j - 1]) != tq else 0.0
            base = j - L
            for i in range(L):
                if y[base + i] != q[i]:
                    d += wp[i]
            cand.append((d, -j, y[j]))                              # hoà khoảng cách -> ưu tiên đoạn mới hơn
        cand.sort()
        sw = sv = 0.0
        for d, _nj, yy in cand[:K]:
            w = 1.0 / (1.0 + d)
            sw += w
            sv += w * (2 * yy - 1)
        if sw > 0:
            tot += sv / sw
            used += 1
    if not used:
        return None
    return _sgn_vote(tot)


def lg_runctx(S, cl=7, cp=4, m=4.0):
    """RUNCTX: mô hình hazard theo ĐỘ DÀI ĐỢT có ngữ cảnh. Mỗi bước trong lịch sử: 'đợt đang dài l ván (cắt ở 7), 2 đợt trước dài p1 / p2 (cắt ở 4)' -> đợt có KẾT THÚC ở bước này không.
    Hazard ước lượng theo 4 tầng back-off (l,p1,p2) -> (l,p1) -> (l) -> chung, mỗi tầng co về tầng dưới (m=4) nên ngữ cảnh ít mẫu tự dựa vào tầng thô hơn.
    P(đợt kết thúc ngay ván này) > 50% -> ĐẢO cầu, < 50% -> BỆT. Bắt cầu 1-1, 2-2, 1-2-1, 2-1-2… ở tầng độ dài đợt (PPM6 chỉ thấy 6 ký tự liền nhau)."""
    y = S["y"]
    n = len(y)
    if n < 30:
        return None
    runs = []
    for v in y:
        if runs and runs[-1][0] == v:
            runs[-1][1] += 1
        else:
            runs.append([v, 1])
    kl = len(runs) - 1
    c3 = defaultdict(lambda: [0, 0])
    c2 = defaultdict(lambda: [0, 0])
    c1 = defaultdict(lambda: [0, 0])
    c0 = [0, 0]
    for k, (_s, ln) in enumerate(runs):
        p1 = min(runs[k - 1][1], cp) if k >= 1 else 0
        p2 = min(runs[k - 2][1], cp) if k >= 2 else 0
        for l in range(1, ln + 1):
            if k == kl and l == ln:                                 # bước hiện tại của đợt đang chạy = câu hỏi, chưa có đáp án
                break
            e = 1 if l == ln else 0                                 # 1 = đợt kết thúc sau l ván
            lc = min(l, cl)
            c3[(lc, p1, p2)][e] += 1
            c2[(lc, p1)][e] += 1
            c1[lc][e] += 1
            c0[e] += 1
    p1q = min(runs[-2][1], cp) if len(runs) >= 2 else 0
    p2q = min(runs[-3][1], cp) if len(runs) >= 3 else 0
    lq = min(runs[-1][1], cl)
    h = (c0[1] + 1.0) / (c0[0] + c0[1] + 2.0)
    for tbl, key in ((c1, lq), (c2, (lq, p1q)), (c3, (lq, p1q, p2q))):
        a = tbl[key] if key in tbl else (0, 0)
        h = (a[1] + m * h) / (a[0] + a[1] + m)
    if h > 0.5:
        return 1 - y[-1]
    if h < 0.5:
        return y[-1]
    return None


def lg_diemk(S, W=200, m=6.0):
    """DIEMK: Markov mức TỪNG VIÊN xúc xắc. Mỗi viên (3 vị trí) có bảng 'mức viên đó ván trước (thấp 1-2 · giữa 3-4 · cao 5-6) -> phân phối mặt 1..6 ván sau', học trong W ván,
    làm mịn Dirichlet về phân phối chung của viên đó (m=6). Nhân chập 3 phân phối -> P(tổng >= 11). Đi đường KHÁC với CT2/CDT cũ (gom nhóm tổng làm mất thông tin từng viên)
    và với bản gom nhóm tổng cũ (mất thông tin từng viên)."""
    d = S["d"]
    n = len(d)
    if n < 30:
        return None
    try:
        lv = lambda v: 0 if v <= 2 else 1 if v <= 4 else 2
        lo = max(1, n - W)
        dists = []
        for k in range(3):
            cnt = [[0] * 7 for _ in range(3)]
            mg = [0] * 7
            for j in range(lo, n):
                v = int(d[j][k])
                if not 1 <= v <= 6:
                    return None
                cnt[lv(int(d[j - 1][k]))][v] += 1
                mg[v] += 1
            tm = float(sum(mg))
            mp = [(mg[v] + 1.0) / (tm + 6.0) for v in range(1, 7)]
            c = cnt[lv(int(d[n - 1][k]))]
            tc = float(sum(c))
            dists.append([(c[v] + m * mp[v - 1]) / (tc + m) for v in range(1, 7)])
    except (TypeError, ValueError, IndexError):
        return None
    pt = 0.0
    for a in range(6):
        for b in range(6):
            pab = dists[0][a] * dists[1][b]
            for c_ in range(6):
                if a + b + c_ + 3 >= 11:
                    pt += pab * dists[2][c_]
    return _sgn_vote(pt - 0.5, 1e-9)


def lg_bal(S, wins=(8, 16, 32, 64), minn=30):
    """BAL: 'cân cầu' — độ lệch Tài-Xỉu (z-score) trong cửa sổ 8 / 16 / 32 / 64 ván gần nhất. Với mỗi cửa sổ, học TRÊN LỊCH SỬ hệ số hồi quy ridge: độ lệch cửa sổ đó -> kết quả ván sau
    (hệ số âm = hồi quy về trung bình / nhà cái cân bằng, dương = đà tiếp tục). Điểm = Σ hệ số × độ lệch hiện tại -> dấu. Dấu của hệ số do dữ liệu quyết định, không đặt tay;
    RNG độc lập thì hệ số ≈ 0 và logic chỉ bỏ phiếu theo nhiễu nhỏ."""
    y = S["y"]
    n = len(y)
    if n < 40:
        return None
    c = [0]
    for v in y:
        c.append(c[-1] + v)
    score, used = 0.0, 0
    for w in wins:
        N = n - w
        if N < minn:
            continue
        sd = 0.5 * math.sqrt(w)
        f = [(c[j] - c[j - w] - w / 2.0) / sd for j in range(w, n)]
        tg = y[w:n]
        yb = sum(tg) / float(N)
        fb = sum(f) / float(N)                                      # TRUNG TÂM hoá cả độ lệch lẫn kết quả: logic chỉ đo 'lệch hơn mức thường lệ', thiên lệch cố định để các logic khác (CMIXL · SPARSE) lo
        sxy = sum((fi - fb) * (yy - yb) for fi, yy in zip(f, tg))
        sxx = sum((fi - fb) ** 2 for fi in f)
        beta = sxy / (sxx + 1.0 * N)                                # ridge: co hệ số về 0 khi tín hiệu yếu
        score += beta * ((c[n] - c[n - w] - w / 2.0) / sd - fb)
        used += 1
    if not used:
        return None
    return _sgn_vote(score, 1e-12)


# ── 6 logic MỚI ở bản SEQ13v4 (CMIXL · SPARSE · HMM3 · TOTK · SPEC · CPSEG) — thay CTW · SELKEY · LSM · DECAYMIX · CONV3 · TVBIAS · RLSFF ──────────────────────────────
# Nguyên tắc chung: (1) LUÔN bỏ phiếu (dấu của xác suất/dự báo, không cổng thống kê, không phiếu trắng) — chỉ khi chưa đủ lịch sử mới trả None -> theo ván trước;
# (2) mọi ván trong cửa sổ có TRỌNG SỐ NHƯ NHAU (không decay) — "cửa sổ" do compute_all cắt: DATA_WIN > 0 -> mọi logic đọc đúng DATA_WIN ván · DATA_WIN = 0 -> mỗi logic đọc LOGIC_WIN (số ván mà nó mạnh nhất);
# (3) không đặt tay tham số nhạy: hệ số phạt / băng thông / bậc mô hình do DỮ LIỆU chọn (evidence · leave-one-out · log-likelihood) -> chuỗi ngẫu nhiên thì co về 50% chứ không bịa cấu trúc.
_pc = int.bit_count if hasattr(int, "bit_count") else (lambda x: bin(x).count("1"))      # popcount


def _loo_ll(n0, n1, a=1.0):
    """Log-likelihood LEAVE-ONE-OUT của 1 ngữ cảnh có n0 ván Xỉu / n1 ván Tài (bộ ước lượng Beta(a,a)): mỗi ván được dự đoán bằng phần còn lại của ngữ cảnh đó."""
    n = n0 + n1
    if n == 0:
        return 0.0
    den = n - 1.0 + 2.0 * a
    s = 0.0
    if n1:
        s += n1 * math.log((n1 - 1.0 + a) / den)
    if n0:
        s += n0 * math.log((n0 - 1.0 + a) / den)
    return s


def _ridge_logit(X, Yv, w0, iters=4, alpha0=5.0, a_min=0.5, a_max=2000.0):
    """Hồi quy logistic ridge (Newton/IRLS) với PRIOR TRUNG TÂM w0 (phạt α|w−w0|², bias w[0] không phạt). α tự chọn theo bằng chứng (MacKay: α = γ/|w−w0|²).
    Khác BLREV: hệ số co về w0 (vd. 'trung bình đều các mô hình') chứ không co về 0 -> không có bằng chứng thì kết quả = trung bình các đầu vào."""
    d = len(w0)
    w = list(w0)
    alpha = alpha0
    for _ in range(iters):
        H = [[0.0] * d for _ in range(d)]
        g = [0.0] * d
        for x, yy in zip(X, Yv):
            z = 0.0
            for a_ in range(d):
                z += w[a_] * x[a_]
            z = max(-30.0, min(30.0, z))
            p = 1.0 / (1.0 + math.exp(-z))
            sv = p * (1.0 - p)
            e = yy - p
            for a_ in range(d):
                xa = x[a_]
                g[a_] += e * xa
                sa = sv * xa
                Ha = H[a_]
                for b_ in range(a_, d):
                    Ha[b_] += sa * x[b_]
        for a_ in range(d):
            for b_ in range(a_):
                H[a_][b_] = H[b_][a_]
        for a_ in range(1, d):
            g[a_] -= alpha * (w[a_] - w0[a_])
            H[a_][a_] += alpha
        H[0][0] += 1e-6
        dw = _gj_solve(H, g)
        if dw is None:
            return None
        w = [wi + di for wi, di in zip(w, dw)]
        ww = sum((w[a_] - w0[a_]) ** 2 for a_ in range(1, d))
        if ww > 1e-9:
            tr = sum(1.0 / H[a_][a_] for a_ in range(1, d))
            gamma = max(0.0, (d - 1) - alpha * tr)
            alpha = min(max(gamma / ww, a_min), a_max)
    return w


# ── 1) CMIXL — Context Mixing Logistic (kiểu PAQ): nhiều mô hình ngữ cảnh + match model, trộn bằng hồi quy logistic ─────────────────────────────────────────────────────
def lg_cmixl(S, W=500, burn=60):
    """CMIXL: 'trộn ngữ cảnh' kiểu PAQ/cmix trên chuỗi Tài/Xỉu. 9 mô hình con, mỗi mô hình học ONLINE (đếm dần theo thứ tự thời gian, ván j chỉ thấy ván < j) rồi đưa ra stretch(P(Tài)):
    bậc 1 · 2 · 3 · 4 · 6 · 8 (ngữ cảnh = k kết quả gần nhất) · RUNCTX (ván trước + độ dài đợt hiện tại + độ dài đợt trước) · TỔNG (nhóm tổng 2 ván trước) · MATCH (tìm lần xuất hiện gần nhất của 12 ván cuối,
    dự đoán theo ván nằm sau nó; độ tin cậy theo độ dài khớp học online). Bộ trộn = hồi quy logistic ridge trên chính các dự đoán ĐÃ-LÀ-OUT-OF-SAMPLE đó (ván nào cũng nặng như nhau),
    hệ số co về TRUNG BÌNH ĐỀU 1/9 (không có bằng chứng thì ≈ trung bình các mô hình) và độ phạt α tự chọn theo bằng chứng MacKay. Cửa sổ 500 ván. Luôn bỏ phiếu.
    Mạnh: bắt cùng lúc cầu ngắn (bậc thấp) · cầu dài lặp (match/bậc 8) · nhịp đợt (RUNCTX) mà không phải đoán 'bậc nào đúng' — bộ trộn tự chọn. Yếu: nhiều mô hình -> cần ≥ 100 ván (tốt nhất ≥ 300) mới có bằng chứng; nguồn thật sự ngẫu nhiên thì ≈ 50%."""
    y, t = S["y"], S["t"]
    n = len(y)
    if n < 100:
        return None
    burn = min(burn, max(20, n // 8))
    J0 = 12
    ORD = (1, 2, 3, 4, 6, 8)
    cn1 = [[0] * (1 << k) for k in ORD]
    cn0 = [[0] * (1 << k) for k in ORD]
    masks = [(1 << k) - 1 for k in ORD]
    rc = {}                                                     # RUNCTX: (ván trước, độ dài đợt cắt 8, độ dài đợt trước cắt 4) -> [n0, n1]
    tc = {}                                                     # TỔNG: nhóm tổng 2 ván trước -> [n0, n1]
    tb = [_tb1(v) for v in t]
    last = {}                                                   # 12 ván cuối (số nguyên 12 bit) -> chỉ số ván nằm NGAY SAU lần xuất hiện gần nhất
    mh = [0] * 10
    mt = [0] * 10
    h = 0
    run, prun = 0, 0
    for i in range(J0):
        h = (h << 1) | y[i]
        if i and y[i] == y[i - 1]:
            run += 1
        else:
            prun, run = run, 1
    X, Yv = [], []
    feats = None
    for j in range(J0, n + 1):
        f = [1.0]
        for oi in range(6):
            cx = h & masks[oi]
            f.append(math.log((cn1[oi][cx] + 1.0) / (cn0[oi][cx] + 1.0)))
        rk = (y[j - 1], run if run < 8 else 8, prun if prun < 4 else 4)
        r = rc.get(rk)
        f.append(math.log((r[1] + 1.0) / (r[0] + 1.0)) if r else 0.0)
        tk = tb[j - 1] * 4 + tb[j - 2]
        r = tc.get(tk)
        f.append(math.log((r[1] + 1.0) / (r[0] + 1.0)) if r else 0.0)
        p = last.get(h)
        pred, mb = -1, 0
        if p is not None:
            ln_ = 12
            while ln_ < 32 and p - 1 - ln_ >= 0 and y[p - 1 - ln_] == y[j - 1 - ln_]:
                ln_ += 1
            mb = ln_ >> 2
            pred = y[p]
            rr = (mh[mb] + 1.0) / (mt[mb] + 2.0)
            sv = math.log(rr / (1.0 - rr))
            f.append(sv if pred else -sv)
        else:
            f.append(0.0)
        if j == n:
            feats = f
            break
        yy = y[j]
        if j >= J0 + burn:
            X.append(f)
            Yv.append(yy)
        for oi in range(6):
            cx = h & masks[oi]
            if yy:
                cn1[oi][cx] += 1
            else:
                cn0[oi][cx] += 1
        r = rc.get(rk)
        if r is None:
            r = rc[rk] = [0, 0]
        r[yy] += 1
        r = tc.get(tk)
        if r is None:
            r = tc[tk] = [0, 0]
        r[yy] += 1
        if pred >= 0:
            mt[mb] += 1
            if pred == yy:
                mh[mb] += 1
        last[h] = j
        h = ((h << 1) | yy) & 0xFFF
        if yy == y[j - 1]:
            run += 1
        else:
            prun, run = run, 1
    if len(X) < 50 or feats is None:
        return None
    d = len(feats)
    w0 = [0.0] + [1.0 / (d - 1)] * (d - 1)
    w = _ridge_logit(X, Yv, w0)
    if w is None:
        return None
    return _sgn_vote(sum(a * b for a, b in zip(w, feats)), 1e-12)


# ── 2) SPARSE — mô hình trễ THƯA, trung bình Bayes (BMA) bằng bitset + popcount ───────────────────────────────────────────────────────────────────────────────────────────
def lg_sparse(S, W=500, L1=16, L3=10, a=1.0):
    """SPARSE: thay vì ngữ cảnh 'k ván liền nhau' (PPM) — xét mọi tập TRỄ THƯA: 1 trễ ∈ 1..16 (16 mô hình) · 2 trễ ∈ 1..16 (120) · 3 trễ ∈ 1..10 (120) + mô hình rỗng (tỉ lệ chung) = 257 mô hình.
    Ví dụ {2,5}: 'ván cách 2 và cách 5 ván trước -> ván này' (bắt cầu có nhịp cách quãng / chu kỳ mà PPM không thấy vì bị ván xen giữa che). Mỗi mô hình = bảng đếm Tài/Xỉu theo giá trị các trễ đó trong W=500 ván
    (đếm bằng bitset + popcount nên cả 257 mô hình chỉ vài ms). Bằng chứng mỗi mô hình = log-likelihood LEAVE-ONE-OUT (đã tự phạt độ phức tạp: mô hình nhiều ngữ cảnh mà chỉ khớp nhiễu sẽ bị trừ điểm);
    prior chia ĐỀU theo số trễ (rỗng / 1 / 2 / 3 trễ mỗi nhóm 1/4, rồi chia đều trong nhóm). Dự đoán = trung bình Bayes P(Tài) theo trọng số exp(bằng chứng). Luôn bỏ phiếu (dấu của P − 0.5).
    Mạnh: bắt chu kỳ/nhịp cách quãng, bù cho PPM6 (liền kề) và RUNCTX (độ dài đợt). Yếu: trên nguồn ngẫu nhiên vẫn có 'người thắng do may' trong 257 mô hình — LOO + prior nhóm chỉ giảm chứ không loại bỏ."""
    y = S["y"]
    n = len(y)
    lo = max(L1, n - W)
    N = n - lo
    if N < 80:
        return None
    full = (1 << N) - 1
    mk = lambda seq: int("".join(map(str, seq)), 2)
    T = mk(y[lo:n])
    B = [None] * (L1 + 1)
    for l_ in range(1, L1 + 1):
        B[l_] = mk(y[lo - l_:n - l_])
    P1 = [None] + [(B[l_] ^ full, B[l_]) for l_ in range(1, L1 + 1)]       # P1[l][v] = tập vị trí mà ván cách l ván có giá trị v
    qb = [None] + [y[n - l_] for l_ in range(1, L1 + 1)]                    # giá trị các trễ tại thời điểm cần dự đoán
    a2 = 2.0 * a
    n1_all = _pc(T)
    n0_all = N - n1_all
    cand = [(math.log(0.25) + _loo_ll(n0_all, n1_all, a), (n1_all + a) / (N + a2))]
    g1 = float(L1)
    g2 = L1 * (L1 - 1) / 2.0
    g3 = L3 * (L3 - 1) * (L3 - 2) / 6.0
    lp1, lp2, lp3 = math.log(0.25 / g1), math.log(0.25 / g2), math.log(0.25 / g3)

    for l1 in range(1, L1 + 1):
        ll, pq = 0.0, 0.5
        for v in (0, 1):
            m = P1[l1][v]
            nn = _pc(m)
            k1 = _pc(m & T)
            ll += _loo_ll(nn - k1, k1, a)
            if v == qb[l1]:
                pq = (k1 + a) / (nn + a2)
        cand.append((lp1 + ll, pq))
        for l2 in range(l1 + 1, L1 + 1):
            sets2 = []
            ll, pq = 0.0, 0.5
            for v1 in (0, 1):
                for v2 in (0, 1):
                    m = P1[l1][v1] & P1[l2][v2]
                    sets2.append(m)
                    nn = _pc(m)
                    k1 = _pc(m & T)
                    ll += _loo_ll(nn - k1, k1, a)
                    if v1 == qb[l1] and v2 == qb[l2]:
                        pq = (k1 + a) / (nn + a2)
            cand.append((lp2 + ll, pq))
            if l2 <= L3:
                for l3 in range(l2 + 1, L3 + 1):
                    ll, pq = 0.0, 0.5
                    for i4 in range(4):
                        m4 = sets2[i4]
                        for v3 in (0, 1):
                            m = m4 & P1[l3][v3]
                            nn = _pc(m)
                            k1 = _pc(m & T)
                            ll += _loo_ll(nn - k1, k1, a)
                            if (i4 >> 1) == qb[l1] and (i4 & 1) == qb[l2] and v3 == qb[l3]:
                                pq = (k1 + a) / (nn + a2)
                    cand.append((lp3 + ll, pq))
    mx = max(c[0] for c in cand)
    sw = sq = 0.0
    for lw, pq in cand:
        wgt = math.exp(lw - mx)
        sw += wgt
        sq += wgt * pq
    return _sgn_vote(sq / sw - 0.5, 1e-12)


# ── 3) HMM3 — Hidden Markov 3 trạng thái (Baum–Welch, MAP) ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _hmm_forward(ys, A, e):
    """Forward có chuẩn hoá. Trả (list alpha-chuẩn-hoá, list hệ số c, log-likelihood)."""
    a00, a01, a02, a10, a11, a12, a20, a21, a22 = A[0][0], A[0][1], A[0][2], A[1][0], A[1][1], A[1][2], A[2][0], A[2][1], A[2][2]
    e0, e1, e2 = e
    q0, q1, q2 = 1.0 - e0, 1.0 - e1, 1.0 - e2
    y0 = ys[0]
    f0 = (e0 if y0 else q0) / 3.0
    f1 = (e1 if y0 else q1) / 3.0
    f2 = (e2 if y0 else q2) / 3.0
    c = f0 + f1 + f2
    f0, f1, f2 = f0 / c, f1 / c, f2 / c
    al = [(f0, f1, f2)]
    cs = [c]
    ll = math.log(c)
    for t in range(1, len(ys)):
        yy = ys[t]
        g0 = (f0 * a00 + f1 * a10 + f2 * a20) * (e0 if yy else q0)
        g1 = (f0 * a01 + f1 * a11 + f2 * a21) * (e1 if yy else q1)
        g2 = (f0 * a02 + f1 * a12 + f2 * a22) * (e2 if yy else q2)
        c = g0 + g1 + g2
        if c < 1e-300:
            c = 1e-300
        f0, f1, f2 = g0 / c, g1 / c, g2 / c
        al.append((f0, f1, f2))
        cs.append(c)
        ll += math.log(c)
    return al, cs, ll


def _hmm_fit(ys, A, e, iters, tol=0.01):
    """Baum–Welch MAP: prior Dirichlet(1) cho từng hàng chuyển trạng thái (+1 giả-đếm) và Beta(2,2) cho xác suất phát Tài (+1/+1) -> không bao giờ suy biến về 0/1."""
    T = len(ys)
    A = [r[:] for r in A]
    e = list(e)
    prev = -1e300
    al = cs = None
    ll = prev
    for _ in range(iters):
        al, cs, ll = _hmm_forward(ys, A, e)
        if ll - prev < tol:
            break
        prev = ll
        a00, a01, a02, a10, a11, a12, a20, a21, a22 = A[0][0], A[0][1], A[0][2], A[1][0], A[1][1], A[1][2], A[2][0], A[2][1], A[2][2]
        e0, e1, e2 = e
        q0, q1, q2 = 1.0 - e0, 1.0 - e1, 1.0 - e2
        b0 = b1 = b2 = 1.0                                      # beta chuẩn hoá của bước cuối
        x00 = x01 = x02 = x10 = x11 = x12 = x20 = x21 = x22 = 0.0
        sg0 = sg1 = sg2 = 0.0
        sy0 = sy1 = sy2 = 0.0
        yy = ys[T - 1]
        f0, f1, f2 = al[T - 1]
        sg0 += f0
        sg1 += f1
        sg2 += f2
        if yy:
            sy0 += f0
            sy1 += f1
            sy2 += f2
        for t in range(T - 2, -1, -1):
            yn = ys[t + 1]
            c = cs[t + 1]
            u0 = (e0 if yn else q0) * b0 / c
            u1 = (e1 if yn else q1) * b1 / c
            u2 = (e2 if yn else q2) * b2 / c
            f0, f1, f2 = al[t]
            x00 += f0 * u0
            x01 += f0 * u1
            x02 += f0 * u2
            x10 += f1 * u0
            x11 += f1 * u1
            x12 += f1 * u2
            x20 += f2 * u0
            x21 += f2 * u1
            x22 += f2 * u2
            b0 = a00 * u0 + a01 * u1 + a02 * u2
            b1 = a10 * u0 + a11 * u1 + a12 * u2
            b2 = a20 * u0 + a21 * u1 + a22 * u2
            g0, g1, g2 = f0 * b0, f1 * b1, f2 * b2
            sg0 += g0
            sg1 += g1
            sg2 += g2
            if ys[t]:
                sy0 += g0
                sy1 += g1
                sy2 += g2
        X = ((x00 * a00, x01 * a01, x02 * a02), (x10 * a10, x11 * a11, x12 * a12), (x20 * a20, x21 * a21, x22 * a22))
        A = []
        for r in X:
            s = r[0] + r[1] + r[2] + 3.0
            A.append([(r[0] + 1.0) / s, (r[1] + 1.0) / s, (r[2] + 1.0) / s])
        e = [(sy0 + 1.0) / (sg0 + 2.0), (sy1 + 1.0) / (sg1 + 2.0), (sy2 + 1.0) / (sg2 + 2.0)]
    al, cs, ll = _hmm_forward(ys, A, e)
    return A, e, al, ll


def lg_hmm3(S, W=400, iters=10):
    """HMM3: mô hình Markov ẩn 3 trạng thái (mỗi trạng thái có xác suất ra Tài riêng + ma trận chuyển trạng thái 3x3), học bằng Baum–Welch MAP trên W=400 ván (mọi ván trọng số như nhau).
    2 điểm khởi tạo CỐ ĐỊNH (deterministic): (a) 'chế độ dính' — 3 trạng thái nghiêng Xỉu / giữa / nghiêng Tài, ở lâu trong mỗi trạng thái; (b) 'chu trình' — 3 trạng thái luân phiên theo vòng (bắt cầu 1-1 / nhịp 3);
    lấy cái có likelihood cao hơn. Dự đoán = lọc forward ra phân phối trạng thái hiện tại -> chuyển 1 bước -> P(Tài) -> dấu của P − 0.5. Luôn bỏ phiếu.
    Mạnh: bắt 'chế độ' ẩn thay đổi (lúc bệt, lúc đảo, lúc lệch Tài…) mà các mô hình ngữ cảnh cố định không có khái niệm 'đang ở chế độ nào'; prior MAP nên không suy biến. Yếu: EM có thể kẹt cực trị địa phương
    (đã giảm bằng 2 khởi tạo) và trên nguồn ngẫu nhiên 3 trạng thái chỉ fit nhiễu -> ≈ 50%."""
    y = S["y"]
    n = len(y)
    if n < 100:
        return None
    best = None
    for A0, e0 in (([[0.8, 0.1, 0.1], [0.1, 0.8, 0.1], [0.1, 0.1, 0.8]], (0.3, 0.5, 0.7)),
                   ([[0.15, 0.7, 0.15], [0.15, 0.15, 0.7], [0.7, 0.15, 0.15]], (0.2, 0.8, 0.5))):
        r = _hmm_fit(y, A0, e0, iters)
        if best is None or r[3] > best[3]:
            best = r
    A, e, al, _ll = best
    f = al[-1]
    p = 0.0
    for j in range(3):
        p += e[j] * (f[0] * A[0][j] + f[1] * A[1][j] + f[2] * A[2][j])
    return _sgn_vote(p - 0.5, 1e-12)


# ── 4) TOTK — hồi quy hạt nhân (Nadaraya–Watson) trên TỔNG xúc xắc, băng thông chọn bằng LOO + BMA ───────────────────────────────────────────────────────────────────────────
def _smooth1d(arr, ker):
    V = len(arr)
    R = len(ker) - 1
    out = [0.0] * V
    for c in range(V):
        s = 0.0
        for d_ in range(-R, R + 1):
            i = c + d_
            if 0 <= i < V:
                s += ker[abs(d_)] * arr[i]
        out[c] = s
    return out


def lg_totk(S, W=400, m=2.0):
    """TOTK: hồi quy hạt nhân trên TỔNG xúc xắc (3..18) — 'tổng gần đây ở gần mức nào thì ván sau hay ra Tài hay Xỉu', dùng thông tin mà nhị phân Tài/Xỉu (PPM/CMIXL) vứt đi (tổng 10 và 3 cùng là Xỉu).
    3 bộ đặc trưng: (a) tổng ván trước · (b) cặp (tổng ván trước, tổng ván trước nữa) · (c) tổng 3 ván gần nhất. Mỗi bộ x 4 băng thông Gauss (hẹp -> rộng ≈ tỉ lệ chung) = 12 ước lượng NW:
    P(Tài | ngữ cảnh) = (Σ K·y + m·p0)/(Σ K + m), m = 2 co về tỉ lệ chung p0. Băng thông KHÔNG đặt tay: bằng chứng mỗi ước lượng = log-likelihood LEAVE-ONE-OUT trên W=400 ván (công thức đóng, ván nào cũng nặng như nhau),
    dự đoán = trung bình Bayes theo exp(bằng chứng). Luôn bỏ phiếu. Mạnh: dùng được cả độ lớn tổng (nguồn có 'đà' theo mức tổng); LOO tự chọn băng thông. Yếu: nếu cầu chỉ phụ thuộc Tài/Xỉu thì chẳng thêm gì so với PPM6."""
    y, t = S["y"], S["t"]
    n = len(y)
    if n < 60:
        return None
    tt = [min(18, max(3, int(v))) - 3 for v in t]               # 0..15
    j0 = 3
    N = n - j0
    n1_all = sum(y[j0:n])
    p0 = (n1_all + 1.0) / (N + 2.0)
    V1, V3 = 16, 46
    # đếm ô
    g1_n, g1_1 = [0.0] * V1, [0.0] * V1
    g2_n = [[0.0] * V1 for _ in range(V1)]
    g2_1 = [[0.0] * V1 for _ in range(V1)]
    g3_n, g3_1 = [0.0] * V3, [0.0] * V3
    for j in range(j0, n):
        yy = y[j]
        a_, b_ = tt[j - 1], tt[j - 2]
        s3 = a_ + b_ + tt[j - 3]
        g1_n[a_] += 1.0
        g2_n[a_][b_] += 1.0
        g3_n[s3] += 1.0
        if yy:
            g1_1[a_] += 1.0
            g2_1[a_][b_] += 1.0
            g3_1[s3] += 1.0
    qa, qb_ = tt[n - 1], tt[n - 2]
    qs = qa + qb_ + tt[n - 3]

    def kern(h, V):
        R = min(V - 1, int(math.ceil(3.0 * h)))
        return [math.exp(-0.5 * (i / h) ** 2) for i in range(R + 1)]

    def loo_cells(cells, p0_, m_):
        """cells: list (n_c, n1_c, S_c, S1_c) -> LOO log-lik của ước lượng NW (đã bỏ chính ván đó khỏi tổng hạt nhân: S-1, S1-y)."""
        ll = 0.0
        for nc, k1, Sc, S1c in cells:
            if nc <= 0.0:
                continue
            den = Sc - 1.0 + m_
            if k1 > 0.0:
                ll += k1 * math.log((S1c - 1.0 + m_ * p0_) / den)
            k0 = nc - k1
            if k0 > 0.0:
                ll += k0 * math.log(((Sc - S1c) - 1.0 + m_ * (1.0 - p0_)) / den)
        return ll

    cand = []
    for h in (0.6, 1.2, 2.5, 6.0):
        ker = kern(h, V1)
        # (a) 1D tổng ván trước
        S_n, S_1 = _smooth1d(g1_n, ker), _smooth1d(g1_1, ker)
        ll = loo_cells([(g1_n[c], g1_1[c], S_n[c], S_1[c]) for c in range(V1)], p0, m)
        cand.append((ll, (S_1[qa] + m * p0) / (S_n[qa] + m)))
        # (b) 2D (tổng ván trước, tổng ván trước nữa) — tách biến: làm mịn theo hàng rồi theo cột
        r_n = [_smooth1d(row, ker) for row in g2_n]
        r_1 = [_smooth1d(row, ker) for row in g2_1]
        cols_n = [_smooth1d([r_n[a][b] for a in range(V1)], ker) for b in range(V1)]     # cols_n[b][a]
        cols_1 = [_smooth1d([r_1[a][b] for a in range(V1)], ker) for b in range(V1)]
        cells = []
        for a in range(V1):
            for b in range(V1):
                if g2_n[a][b] > 0.0:
                    cells.append((g2_n[a][b], g2_1[a][b], cols_n[b][a], cols_1[b][a]))
        ll = loo_cells(cells, p0, m)
        cand.append((ll, (cols_1[qb_][qa] + m * p0) / (cols_n[qb_][qa] + m)))
        # (c) 1D tổng 3 ván (đơn vị lớn hơn ≈ √3 lần)
        ker3 = kern(h * 1.7, V3)
        S_n, S_1 = _smooth1d(g3_n, ker3), _smooth1d(g3_1, ker3)
        ll = loo_cells([(g3_n[c], g3_1[c], S_n[c], S_1[c]) for c in range(V3)], p0, m)
        cand.append((ll, (S_1[qs] + m * p0) / (S_n[qs] + m)))
    mx = max(c[0] for c in cand)
    sw = sq = 0.0
    for ll, q in cand:
        wgt = math.exp(ll - mx)
        sw += wgt
        sq += wgt * q
    return _sgn_vote(sq / sw - 0.5, 1e-12)


# ── 5) SPEC — ngoại suy phổ DFT (chu kỳ ẩn) ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
_FFT_TW = {}


def _fft(a):
    """FFT radix-2 lặp tại chỗ (len(a) là luỹ thừa của 2), thuần Python."""
    n = len(a)
    tw = _FFT_TW.get(n)
    if tw is None:
        tw = _FFT_TW[n] = [complex(math.cos(-2.0 * math.pi * k / n), math.sin(-2.0 * math.pi * k / n)) for k in range(n // 2)]
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    ln_ = 2
    while ln_ <= n:
        half = ln_ >> 1
        step = n // ln_
        for i in range(0, n, ln_):
            k = 0
            for q in range(i, i + half):
                u = a[q]
                v = a[q + half] * tw[k]
                a[q] = u + v
                a[q + half] = u - v
                k += step
        ln_ <<= 1
    return a


def lg_spec(S, W=400, K=3):
    """SPEC: tìm chu kỳ ẩn bằng phổ Fourier. Lấy W=400 ván (Tài=+1/Xỉu=−1, trừ trung bình), DFT có đệm 0 (kích thước luỹ thừa 2 ≥ 2W), lấy K=3 đỉnh phổ mạnh nhất có chu kỳ 2..W/3 (≥ 3 chu kỳ trong cửa sổ, nên không nhầm xu hướng với chu kỳ),
    tinh chỉnh tần số bằng nội suy parabol quanh đỉnh rồi ước lượng biên độ + pha đúng tại tần số đó (Goertzel), cộng K sóng sin NGOẠI SUY tới ván kế tiếp -> dấu. Luôn bỏ phiếu (dấu của tổng sóng).
    Mạnh: bắt chu kỳ cố định (bệt 3 – đảo 3, nhịp 7/11/13 ván…) kể cả khi bị nhiễu chen — thứ mà mô hình ngữ cảnh (PPM/CMIXL) không tổng quát hoá được. Yếu: nguồn ngẫu nhiên thì đỉnh phổ chỉ là nhiễu
    (K đỉnh lớn nhất của nhiễu luôn tồn tại) -> ≈ 50%; chu kỳ trôi pha / đổi giữa chừng thì ngoại suy sai."""
    y = S["y"]
    n = len(y)
    if n < 60:
        return None
    mu = sum(y) / float(n)
    x = [v - mu for v in y]
    M = 1
    while M < 2 * n:
        M <<= 1
    a = [complex(v, 0.0) for v in x] + [0j] * (M - n)
    X = _fft(a)
    half = M // 2
    Pw = [X[k].real * X[k].real + X[k].imag * X[k].imag for k in range(half)]
    kmin = max(2, int(math.ceil(3.0 * M / n)))
    peaks = [k for k in range(kmin, half - 1) if Pw[k] >= Pw[k - 1] and Pw[k] > Pw[k + 1]]
    if not peaks:
        return None
    peaks.sort(key=lambda k: -Pw[k])
    xhat = 0.0
    for k in peaks[:K]:
        m1, m0, p1 = math.sqrt(Pw[k - 1]), math.sqrt(Pw[k]), math.sqrt(Pw[k + 1])
        den = m1 - 2.0 * m0 + p1
        dl = 0.5 * (m1 - p1) / den if den < -1e-12 else 0.0
        f = (k + max(-0.5, min(0.5, dl))) / M
        rot = complex(math.cos(-2.0 * math.pi * f), math.sin(-2.0 * math.pi * f))
        cur = 1.0 + 0j
        z = 0j
        for v in x:
            z += v * cur
            cur *= rot
        th = 2.0 * math.pi * f * n
        xhat += (2.0 / n) * (z * complex(math.cos(th), math.sin(th))).real
    return _sgn_vote(xhat, 1e-12)


# ── 6) CPSEG — phát hiện điểm đổi chế độ + Markov bậc 2 co phân cấp ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _bern_ll(k, m):
    """Log-likelihood cực đại của m phép thử Bernoulli có k lần '1'."""
    if m <= 0 or k <= 0 or k >= m:
        return 0.0
    return k * math.log(k / m) + (m - k) * math.log((m - k) / m)


def _binseg(c, a, b, minseg, pen, out):
    """Phân đoạn nhị phân trên chuỗi 0/1 có prefix-sum c (c[i] = tổng x[0..i-1]): tìm điểm cắt s ∈ [a+minseg, b−minseg] tối đa hoá LR Bernoulli; nhận nếu LR > pen rồi đệ quy 2 nửa."""
    stack = [(a, b)]
    while stack:
        lo, hi = stack.pop()
        if hi - lo < 2 * minseg:
            continue
        whole = _bern_ll(c[hi] - c[lo], hi - lo)
        best, bs = 0.0, -1
        for s in range(lo + minseg, hi - minseg + 1):
            g = _bern_ll(c[s] - c[lo], s - lo) + _bern_ll(c[hi] - c[s], hi - s) - whole
            if g > best:
                best, bs = g, s
        if bs >= 0 and best > pen:
            out.append(bs)
            stack.append((lo, bs))
            stack.append((bs, hi))


def lg_cpseg(S, W=300, minseg=20, m=4.0):
    """CPSEG: 'chế độ' đổi thì chỉ phần SAU điểm đổi mới có giá trị. Bước 1: phân đoạn nhị phân tìm điểm đổi chế độ trên 2 chuỗi — (i) Tài/Xỉu (tỉ lệ Tài đổi) và (ii) chỉ báo ĐẢO CẦU (nhịp đảo đổi) —
    nhận điểm cắt khi tỉ số likelihood Bernoulli > 3·ln(W) (phạt kiểu BIC cho 2 tham số thêm), đoạn tối thiểu 20 ván; lấy điểm đổi MỚI NHẤT. Bước 2: Markov bậc 2 trên đoạn hiện tại với CO PHÂN CẤP:
    đoạn hiện tại (ngữ cảnh 2 ván) -> toàn cửa sổ W=300 (ngữ cảnh 2 ván) -> toàn cửa sổ (ngữ cảnh 1 ván) -> tỉ lệ chung (mỗi tầng co về tầng trên với giả-đếm m=4), nên đoạn ngắn tự dựa vào thống kê cả cửa sổ.
    Luôn bỏ phiếu. Mạnh: phản ứng nhanh khi nguồn đổi chế độ nhưng KHÔNG vứt dữ liệu cũ một cách mù quáng (shrink); là logic duy nhất tự nhận biết 'đã đổi chế độ' bằng kiểm định. Yếu: điểm đổi cuối cửa sổ (< 20 ván) chưa phát hiện được."""
    y = S["y"]
    n = len(y)
    if n < 80:
        return None
    pen = 3.0 * math.log(n)
    cps = []
    c = [0]
    for v in y:
        c.append(c[-1] + v)
    _binseg(c, 0, n, minseg, pen, cps)
    alt = [0] + [1 if y[i] != y[i - 1] else 0 for i in range(1, n)]
    c2 = [0]
    for v in alt:
        c2.append(c2[-1] + v)
    _binseg(c2, 1, n, minseg, pen, cps)
    st = max(cps) if cps else 0
    st = max(st, 2)
    # đếm
    w2 = [[0, 0] for _ in range(4)]
    w1 = [[0, 0] for _ in range(2)]
    s2 = [[0, 0] for _ in range(4)]
    g0 = g1 = 0
    for j in range(2, n):
        yy = y[j]
        k2 = 2 * y[j - 2] + y[j - 1]
        w2[k2][yy] += 1
        w1[y[j - 1]][yy] += 1
        if j >= st:
            s2[k2][yy] += 1
        if yy:
            g1 += 1
        else:
            g0 += 1
    pg = (g1 + 1.0) / (g0 + g1 + 2.0)
    q1 = y[n - 1]
    q2 = 2 * y[n - 2] + y[n - 1]
    p1 = (w1[q1][1] + m * pg) / (w1[q1][0] + w1[q1][1] + m)
    p2 = (w2[q2][1] + m * p1) / (w2[q2][0] + w2[q2][1] + m)
    ps = (s2[q2][1] + m * p2) / (s2[q2][0] + s2[q2][1] + m)
    return _sgn_vote(ps - 0.5, 1e-12)


# ─── 6 LOGIC MỚI CỦA SEQ12v5 (thuần Python, KHÔNG cần numpy) ─────────────────────────────────────────────
# CAUTPL · FSHARE · BLKHAZ · BOCPD · GBS · AFM — mỗi logic nhận S (y / t / d / p đã cắt đúng cửa sổ của nó) và trả 1 = TÀI · 0 = XỈU · None = chưa đủ ván (compute_all -> theo ván trước).
def _n_runs(y):
    """RLE: [[giá trị, độ dài], ...]"""
    r = []
    for v in y:
        if r and r[-1][0] == v:
            r[-1][1] += 1
        else:
            r.append([v, 1])
    return r


def _n_cont_vote(p_cont, y):
    """p_cont = P(ván sau GIỐNG ván trước) -> phiếu."""
    last = y[-1]
    if p_cont > 0.5:
        return last
    if p_cont < 0.5:
        return 1 - last
    return last


# ── CAUTPL: HMM "cầu mẫu" (bệt · 1-1 · 2-2 · 3-3 · 1-2 · 2-1 · 1-2-3 · 3-2-1 · 1-2-1 ...) + trạng thái "không có cầu" ──
def _build_tpl():
    tuples = [(1,), (2,), (3,), (4,), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2),
              (1, 1, 2), (1, 2, 1), (2, 1, 1), (1, 2, 3), (3, 2, 1), (2, 2, 1), (2, 1, 2), (1, 2, 2), (3, 3, 1), (1, 1, 3)]
    seen, seqs = set(), []
    for t in tuples:
        for c0 in (0, 1):
            bits, c = [], c0
            for _ in range(2 if len(t) % 2 == 1 else 1):        # số khối lẻ -> lặp 2 lần để quay về cùng màu
                for L in t:
                    bits += [c] * L
                    c = 1 - c
            key = tuple(bits)
            if key not in seen:
                seen.add(key)
                seqs.append(key)
    seqs.append((0,))
    seqs.append((1,))                                           # bệt
    return seqs


_TPL = _build_tpl()
_TPL_BIT, _TPL_ADV, _TPL_SKIP = [], [], []
for _s in _TPL:
    _b0 = len(_TPL_BIT)
    _P = len(_s)
    for _ph in range(_P):
        _TPL_BIT.append(_s[_ph])
        _TPL_ADV.append(_b0 + (_ph + 1) % _P)
        _TPL_SKIP.append(_b0 + (_ph + 2) % _P)
_TPL_NT = len(_TPL_BIT)
_TPL_STICKY = (0.5, 0.7, 0.85, 0.3)       # P(giống ván trước) của 4 trạng thái không chu kỳ: ngẫu nhiên · bệt dính 70% · bệt dính 85% · hay đảo
_TPL_N = _TPL_NT + len(_TPL_STICKY)
# (eta nhảy mẫu, sigma trượt pha, eps nhiễu phát xạ) — 3 bộ, chọn bộ có likelihood biên cao nhất
_TPL_PARAMS = ((0.02, 0.02, 0.08), (0.05, 0.03, 0.15), (0.10, 0.04, 0.28))


def _tpl_emit(eps):
    E = [[None, None], [None, None]]                            # E[obs][prev] = danh sách P(obs | prev, state)
    for obs in (0, 1):
        for prev in (0, 1):
            row = [(1 - eps) if b == obs else eps for b in _TPL_BIT]
            row += [q if obs == prev else 1 - q for q in _TPL_STICKY]
            E[obs][prev] = row
    return E


_TPL_E = [_tpl_emit(p[2]) for p in _TPL_PARAMS]


def lg_cautpl(S, W=150):
    y = S["y"][-W:]
    n = len(y)
    if n < 12:
        return None
    N, NT = _TPL_N, _TPL_NT
    best = None
    for (eta, sig, _eps), E in zip(_TPL_PARAMS, _TPL_E):
        a_adv, a_stay = 1 - eta - 2 * sig, sig
        a = [1.0 / N] * N
        ll = 0.0
        for j in range(1, n):
            jump = eta / N                                      # tổng a = 1 -> khối nhảy mẫu chia đều
            nw = [jump] * N
            for s in range(NT):
                x = a[s]
                nw[_TPL_ADV[s]] += x * a_adv
                nw[s] += x * a_stay
                nw[_TPL_SKIP[s]] += x * a_stay
            for k in range(NT, N):
                nw[k] += a[k] * (1 - eta)
            e = E[y[j]][y[j - 1]]
            a = [nw[i] * e[i] for i in range(N)]
            sm = sum(a)
            ll += math.log(sm)
            a = [v / sm for v in a]
        jump = eta / N
        nw = [jump] * N
        for s in range(NT):
            x = a[s]
            nw[_TPL_ADV[s]] += x * a_adv
            nw[s] += x * a_stay
            nw[_TPL_SKIP[s]] += x * a_stay
        for k in range(NT, N):
            nw[k] += a[k] * (1 - eta)
        e1 = E[1][y[-1]]
        p1 = sum(nw[i] * e1[i] for i in range(N))
        if best is None or ll > best[0]:
            best = (ll, p1)
    p1 = best[1]
    return 1 if p1 > 0.5 else 0 if p1 < 0.5 else y[-1]


# ── FSHARE: Fixed-share Hedge trên ~25 "chuyên gia cầu" ──
def _fs_experts(y, j):
    last = y[j - 1]
    L = 1
    while L < j and y[j - 1 - L] == last:
        L += 1
    a = 0
    while a < j - 1 and y[j - 1 - a] != y[j - 2 - a]:
        a += 1
    e = [last, 1 - last, y[j - 2], y[j - 3], y[j - 4], y[j - 6]]
    for k in (2, 3, 4, 5, 6):
        e.append(last if L < k else 1 - last)                   # theo bệt tới k rồi bẻ
    for k in (3, 4, 5, 6, 7):
        e.append(1 - last if a < k else last)                   # theo 1-1 tới k rồi bẻ
    for k in (2, 3, 4):
        e.append(1 - last if L < k else last)                   # bẻ sớm, bệt k thì theo
    s5 = sum(y[j - 5:j])
    s9 = sum(y[j - 9:j]) if j >= 9 else s5 * 9 / 5.0
    e += [1 if s5 >= 3 else 0, 1 if s9 >= 4.5 else 0, 0 if s5 >= 3 else 1, 0 if s9 >= 4.5 else 1]
    return e


def lg_fshare(S, W=300, eta=1.0, alpha=0.05):
    y = S["y"][-W:]
    n = len(y)
    if n < 15:
        return None
    N = len(_fs_experts(y, 10))
    w = [1.0 / N] * N
    ex = math.exp(-eta)
    for j in range(10, n):
        e = _fs_experts(y, j)
        yj = y[j]
        w = [w[i] * (ex if e[i] != yj else 1.0) for i in range(N)]
        sm = sum(w)
        w = [(1 - alpha) * v / sm + alpha / N for v in w]
    e = _fs_experts(y, n)
    sc = sum(w[i] * (2 * e[i] - 1) for i in range(N))
    return 1 if sc > 0 else 0 if sc < 0 else y[-1]


# ── BLKHAZ: hazard "bậc thang" (độ dài đợt trước k · số đợt liên tiếp cùng độ dài m · độ dài hiện tại L) ──
def lg_blkhaz(S, W=400, m=6.0):
    y = S["y"][-W:]
    n = len(y)
    if n < 30:
        return None
    c3, c2, c1 = {}, {}, {}
    runs, cur = [], 1

    def state():
        if runs:
            k = runs[-1]
            mm = 1
            for i in range(len(runs) - 2, -1, -1):
                if runs[i] == k:
                    mm += 1
                else:
                    break
        else:
            k, mm = 0, 0
        return (min(k, 5), min(mm, 6), min(cur, 8))

    for j in range(1, n):
        st = state()
        cont = 1 if y[j] == y[j - 1] else 0
        c3.setdefault(st, [0, 0])[cont] += 1
        c2.setdefault((st[0], st[2]), [0, 0])[cont] += 1
        c1.setdefault(st[2], [0, 0])[cont] += 1
        if cont:
            cur += 1
        else:
            runs.append(cur)
            cur = 1
    st = state()
    b1, a1 = c1.get(st[2], (0, 0))
    p1 = (a1 + 1.0) / (a1 + b1 + 2.0)
    b2, a2 = c2.get((st[0], st[2]), (0, 0))
    p2 = (a2 + m * p1) / (a2 + b2 + m)
    b3, a3 = c3.get(st, (0, 0))
    p3 = (a3 + m * p2) / (a3 + b3 + m)
    return _n_cont_vote(p3, y)


# ── BOCPD: Bayesian Online Changepoint Detection trên chuỗi GIỐNG/KHÁC ván trước (có ngữ cảnh z ván trước) ──
def lg_bocpd(S, W=400, hz=1 / 50.0, maxh=100):
    y = S["y"][-W:]
    n = len(y)
    if n < 20:
        return None
    z = [1 if y[j] == y[j - 1] else 0 for j in range(1, n)]
    w = [1.0]
    cnt = [[0, 0, 0, 0]]                                        # cnt[r][ctx*2 + obs]
    for j in range(1, len(z)):
        ctx, obs = z[j - 1], z[j]
        i0, i1 = ctx * 2, ctx * 2 + 1
        pr = [(c[ctx * 2 + obs] + 1.0) / (c[i0] + c[i1] + 2.0) for c in cnt]
        g = [w[r] * pr[r] * (1 - hz) for r in range(len(w))]
        cp = sum(w[r] * pr[r] for r in range(len(w))) * hz
        w = [cp] + g
        cnt = [[0, 0, 0, 0]] + cnt
        for r in range(1, len(cnt)):
            cnt[r][ctx * 2 + obs] += 1
        sm = sum(w)
        if sm > 0:
            w = [v / sm for v in w]
        else:
            w = [1.0 / len(w)] * len(w)
        if len(w) > maxh:
            keep = sorted(sorted(range(len(w)), key=lambda r: -w[r])[:maxh])
            w = [w[r] for r in keep]
            cnt = [cnt[r] for r in keep]
            sm = sum(w)
            w = [v / sm for v in w]
    ctx = z[-1]
    i0, i1 = ctx * 2, ctx * 2 + 1
    p_stay = (1 - hz) * sum(w[r] * (cnt[r][i1] + 1.0) / (cnt[r][i0] + cnt[r][i1] + 2.0) for r in range(len(w))) + hz * 0.5
    return _n_cont_vote(p_stay, y)


# ── GBS: boosting cây gốc (stump) log-loss trên ~12 đặc trưng cầu — mô hình CỘNG, co mạnh về 50% khi không có cấu trúc ──
def _gbs_feats(y, t, j):
    last = y[j - 1]
    L = 1
    while L < j and y[j - 1 - L] == last:
        L += 1
    pl = 0
    if L < j:
        pl = 1
        while L + pl < j and y[j - 1 - L - pl] == y[j - 1 - L]:
            pl += 1
    a = 0
    while a < j - 1 and y[j - 1 - a] != y[j - 2 - a]:
        a += 1
    b8 = sum(y[j - 8:j]) if j >= 8 else 4
    b24 = sum(y[max(0, j - 24):j]) * 24 // max(1, min(24, j)) // 3
    sw10 = sum(1 for i in range(max(1, j - 10), j) if y[i] != y[i - 1])
    return [y[j - 1], y[j - 2], y[j - 3], y[j - 4], min(L, 12), min(pl, 8), min(a, 12), b8, b24, t[j - 1], (t[j - 1] + t[j - 2]) // 3, sw10]


def lg_gbs(S, W=500, rounds=30, lr=0.12, lam=8.0, minh=6.0):
    y = S["y"][-W:]
    t = S["t"][-W:]
    n = len(y)
    if n < 80:
        return None
    X = [_gbs_feats(y, t, j) for j in range(12, n)]
    Y = y[12:]
    xc = _gbs_feats(y, t, n)
    m = len(Y)
    nf = len(xc)
    cols = [[X[i][f] for i in range(m)] for f in range(nf)]
    vals = [sorted(set(c)) for c in cols]
    pos = [{v: k for k, v in enumerate(vs)} for vs in vals]
    idx = [[pos[f][v] for v in cols[f]] for f in range(nf)]    # chỉ số giá trị của từng mẫu theo từng đặc trưng
    F = [0.0] * m
    Fc = 0.0
    for _ in range(rounds):
        p = [1.0 / (1.0 + math.exp(-v)) for v in F]
        g = [Y[i] - p[i] for i in range(m)]
        h = [p[i] * (1 - p[i]) for i in range(m)]
        Gt, Ht = sum(g), sum(h)
        best = None
        for f in range(nf):
            k = len(vals[f])
            if k < 2:
                continue
            G = [0.0] * k
            H = [0.0] * k
            ix = idx[f]
            for i in range(m):
                v = ix[i]
                G[v] += g[i]
                H[v] += h[i]
            Gl = Hl = 0.0
            for q in range(k - 1):
                Gl += G[q]
                Hl += H[q]
                Gr, Hr = Gt - Gl, Ht - Hl
                if Hl < minh or Hr < minh:
                    continue
                gain = Gl * Gl / (Hl + lam) + Gr * Gr / (Hr + lam)
                if best is None or gain > best[0]:
                    best = (gain, f, q, Gl / (Hl + lam), Gr / (Hr + lam))
        if best is None:
            break
        _, f, q, vl, vr = best
        ix = idx[f]
        for i in range(m):
            F[i] += lr * (vl if ix[i] <= q else vr)
        # giá trị chưa từng gặp trong cửa sổ: so với ngưỡng bằng số thật
        thr_val = vals[f][q]
        Fc += lr * (vl if xc[f] <= thr_val else vr)
    return 1 if Fc > 0 else 0 if Fc < 0 else y[-1]


# ── AFM: Markov bậc 1..4 × 4 hệ số QUÊN, trọng số theo log-loss tiên nghiệm gần đây ──
def lg_afm(S, W=450, orders=(1, 2, 3, 4), lams=(0.90, 0.96, 0.99, 1.0), ld=0.97, beta=1.0):
    y = S["y"][-W:]
    n = len(y)
    if n < 40:
        return None
    exps = [(o, l) for o in orders for l in lams]
    cnt = [dict() for _ in exps]
    loss = [0.0] * len(exps)
    omax = max(orders)

    def pred(i, ctx, j):
        l = exps[i][1]
        c = cnt[i].get(ctx)
        if c is None:
            return 0.5, 0.0, 0.0
        n0, n1, t0 = c
        if l < 1.0 and t0 != j:
            f = l ** (j - t0)
            n0 *= f
            n1 *= f
        return (n1 + 0.5) / (n0 + n1 + 1.0), n0, n1

    for j in range(omax, n):
        yj = y[j]
        for i, (o, l) in enumerate(exps):
            ctx = tuple(y[j - o:j])
            p, n0, n1 = pred(i, ctx, j)
            pp = p if yj == 1 else 1 - p
            loss[i] = ld * loss[i] - math.log(max(pp, 1e-6))
            if yj == 1:
                n1 += 1
            else:
                n0 += 1
            cnt[i][ctx] = (n0, n1, j)
    lo = min(loss)
    wts = [math.exp(-beta * (v - lo)) for v in loss]
    sw = sum(wts)
    ps = 0.0
    for i, (o, l) in enumerate(exps):
        p, _, _ = pred(i, tuple(y[n - o:n]), n)
        ps += wts[i] / sw * p
    return 1 if ps > 0.5 else 0 if ps < 0.5 else y[-1]


# ─── 5 LOGIC MỚI Ở SEQ13v6 (thuần Python, KHÔNG cần numpy) — CTW · MATCHR · FTRL · ESN2 · RLS (+ CMIXL là hàm cũ có sẵn ở trên, nay đưa lại vào SUN_LOGICS) ─────────────────
# Mỗi logic nhận S (y / t / d / p đã cắt đúng cửa sổ của nó) và trả 1 = TÀI · 0 = XỈU · None = chưa đủ ván (compute_all -> theo ván trước). Cả 5 luôn bỏ phiếu khi đủ ván (không cổng thống kê).

# ── CTW: Context Tree Weighting (ước lượng KT) — trộn Bayes TẤT CẢ cây ngữ cảnh độ sâu <= D ──
def _ctw_lae(a, b):
    m = a if a > b else b
    return m + math.log1p(math.exp(-abs(a - b)))


def _ctw_path(y, i, D):
    """Khoá nút từ gốc tới độ sâu D của ván i: (độ sâu, ngữ cảnh = D ván gần nhất trước i, trước 0 coi là 0)."""
    ks = [(0, 0)]
    c = 0
    for d in range(1, D + 1):
        b = y[i - d] if i - d >= 0 else 0
        c |= b << (d - 1)
        ks.append((d, c))
    return ks


def _ctw_upd(nodes, ks, D, x, commit):
    """Cập nhật các nút trên đường ks bằng ký hiệu x; trả log xác suất có trọng số ở gốc. commit=False -> chỉ tính thử, không ghi."""
    lw_child = 0.0
    for d in range(D, -1, -1):
        key = ks[d]
        nd = nodes.get(key)
        if nd is None:
            a = b = 0
            lpe = 0.0
        else:
            a, b, lpe, _ = nd
        if x:
            lpe += math.log((b + 0.5) / (a + b + 1.0))
            b += 1
        else:
            lpe += math.log((a + 0.5) / (a + b + 1.0))
            a += 1
        if d == D:
            lpw = lpe
        else:
            sn = nodes.get((d + 1, ks[d + 1][1] ^ (1 << d)))
            lsib = sn[3] if sn is not None else 0.0
            lpw = _ctw_lae(math.log(0.5) + lpe, math.log(0.5) + lw_child + lsib)
        lw_child = lpw
        if commit:
            nodes[key] = [a, b, lpe, lpw]
    return lw_child


def lg_ctw(S, D=8):
    """CTW: Context Tree Weighting (Willems–Shtarkov–Tjalkens) với ước lượng KT, độ sâu D=8. Mỗi ván trong cửa sổ cập nhật 9 nút (ngữ cảnh 0..8 ván trước); mỗi nút giữ 'bằng chứng' của chính nó
    và của việc CHIA nhỏ ngữ cảnh -> gốc là TRUNG BÌNH BAYES của mọi cây ngữ cảnh có độ sâu <= 8 (không phải đoán 'bậc nào đúng'). Dự đoán = so xác suất có trọng số khi nối thêm Tài với nối thêm Xỉu. Luôn bỏ phiếu.
    Mạnh: bắt được cầu ngắn lẫn dài, tự co về bậc thấp khi ít mẫu, co về 50% khi chuỗi ngẫu nhiên (không bịa cấu trúc); chặt về lý thuyết (tối ưu cho nguồn cây ngữ cảnh). Yếu: coi cửa sổ là DỪNG nên chậm theo kịp khi
    cầu đổi chế độ giữa chừng (REGIME · BOCPD · RLS bù chỗ này); chỉ nhìn Tài/Xỉu, không dùng tổng."""
    y = S["y"]
    n = len(y)
    if n < 20:
        return None
    nodes = {}
    for i in range(n):
        _ctw_upd(nodes, _ctw_path(y, i, D), D, y[i], True)
    ks = _ctw_path(y, n, D)
    l1 = _ctw_upd(nodes, ks, D, 1, False)
    l0 = _ctw_upd(nodes, ks, D, 0, False)
    return 1 if l1 > l0 + 1e-12 else 0 if l0 > l1 + 1e-12 else None


# ── MATCHR: khớp hậu tố DÀI NHẤT (kiểu PPM*) có ưu tiên ván gần ──
def lg_matchr(S, Lmax=32, pw=2.0, tau=150.0):
    """MATCHR: mọi vị trí j trong cửa sổ mà ván j-1 trùng ván cuối đều là 1 'ứng viên'; độ dài khớp L = số ván liền trước chung với hậu tố hiện tại (tối đa 32). Mỗi ứng viên bỏ phiếu cho ván y[j] đứng NGAY SAU nó
    với trọng số L^2 × exp(-tuổi/150) (khớp càng dài và càng gần thì càng nặng). Tổng phiếu có dấu > 0 -> TÀI. Luôn bỏ phiếu.
    Mạnh: bậc tự thích nghi theo độ dài khớp — cầu lặp dài thì khớp dài thắng, không có thì rơi về bậc 1 (≈ Markov bậc 1); không có tham số 'bậc'; cực nhanh (<1 ms). Yếu: gần như TRÙNG phiếu AFM · KNNH (cùng họ 'tìm đoạn giống');
    khớp ngẫu nhiên ở L ngắn là nhiễu; không học được quy luật không nằm trong chuỗi liền kề (SPARSE · CMIXL bù chỗ này)."""
    y = S["y"]
    n = len(y)
    if n < 30:
        return None
    s = 0.0
    last = y[n - 1]
    for j in range(1, n):
        if y[j - 1] != last:
            continue
        L = 1
        while L < Lmax and j - 1 - L >= 0 and y[j - 1 - L] == y[n - 1 - L]:
            L += 1
        s += (L ** pw) * math.exp(-(n - j) / tau) * (1 if y[j] else -1)
    return 1 if s > 0 else 0 if s < 0 else None


# ── FTRL: hồi quy logistic ONLINE (FTRL-Proximal) trên đặc trưng n-gram + lag đơn + độ dài đợt ──
def _ftrl_feats(y, i, kmax, lagmax):
    f = [("b",)]
    c = 0
    for k in range(1, kmax + 1):
        if i - k < 0:
            break
        c = c * 2 + y[i - k]
        f.append(("g", k, c))
    for j in range(1, lagmax + 1):
        if i - j < 0:
            break
        f.append(("l", j, y[i - j]))
    if i >= 1:
        r = 1
        while i - 1 - r >= 0 and y[i - 1 - r] == y[i - 1] and r < 12:
            r += 1
        f.append(("r", r, y[i - 1]))
    return f


def lg_ftrl(S, kmax=8, lagmax=12, alpha=0.15, beta=1.0, l1=0.2, l2=1.0, epochs=1):
    """FTRL: hồi quy logistic học ONLINE bằng FTRL-Proximal (tốc độ học riêng từng đặc trưng + phạt L1/L2) trên ~22 đặc trưng thưa của mỗi ván: n-gram độ dài 1..8, bit đơn ở lag 1..12, (độ dài đợt hiện tại, ván trước).
    Duyệt 1 lượt theo thứ tự thời gian (ván j chỉ thấy ván < j) rồi dự đoán ván kế. Luôn bỏ phiếu. Mạnh: học kiểu PHÂN BIỆT (các đặc trưng cạnh tranh trọng số trong 1 mô hình logistic) khác hẳn kiểu ĐẾM của CTW · MATCHR · AFM;
    phạt L1 làm đặc trưng ồn về 0 nên co về 50% khi không có cấu trúc. Yếu: nhạy tham số (alpha / l1); hơi kém khi cầu thưa lag xa; các đặc trưng chồng lấn nên 'chia' trọng số thiếu ổn định khi ít ván."""
    y = S["y"]
    n = len(y)
    if n < 60:
        return None
    z = {}
    nn = {}

    def wt(k):
        zz = z.get(k, 0.0)
        if abs(zz) <= l1:
            return 0.0
        return -(zz - (l1 if zz > 0 else -l1)) / ((beta + math.sqrt(nn.get(k, 0.0))) / alpha + l2)

    for _ in range(epochs):
        for i in range(2, n):
            fs = _ftrl_feats(y, i, kmax, lagmax)
            ws = [wt(k) for k in fs]
            s = max(-30.0, min(30.0, sum(ws)))
            g = 1.0 / (1.0 + math.exp(-s)) - y[i]
            for k, w in zip(fs, ws):
                n0 = nn.get(k, 0.0)
                z[k] = z.get(k, 0.0) + g - (math.sqrt(n0 + g * g) - math.sqrt(n0)) / alpha * w
                nn[k] = n0 + g * g
    s = sum(wt(k) for k in _ftrl_feats(y, n, kmax, lagmax))
    return 1 if s > 0 else 0 if s < 0 else None


# ── ESN2: Echo-State Network nhỏ (reservoir ngẫu nhiên CỐ ĐỊNH) + ridge readout ──
_ESN_NETS = {}


def _esn_net(R, seed=7):
    k = (R, seed)
    net = _ESN_NETS.get(k)
    if net is not None:
        return net
    import random
    rnd = random.Random(seed)
    W = [[(rnd.uniform(-1, 1) if rnd.random() < 0.25 else 0.0) for _ in range(R)] for _ in range(R)]
    v = [1.0] * R
    nm = 1.0
    for _ in range(40):                                         # power iteration -> bán kính phổ ≈ 0.9
        u = [sum(W[i][j] * v[j] for j in range(R)) for i in range(R)]
        nm = math.sqrt(sum(a * a for a in u)) or 1.0
        v = [a / nm for a in u]
    W = [[0.9 * w / nm for w in row] for row in W]
    Win = [rnd.uniform(-1, 1) for _ in range(R)]
    net = _ESN_NETS[k] = (W, Win)
    return net


def _esn_solve(A, b):
    n = len(A)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        d = M[c][c]
        if abs(d) < 1e-12:
            continue
        for j in range(c, n + 1):
            M[c][j] /= d
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                for j in range(c, n + 1):
                    M[r][j] -= f * M[c][j]
    return [M[i][n] for i in range(n)]


def lg_esn2(S, R=24, leak=0.3, lam=10.0, wash=20):
    """ESN2: Echo-State Network — reservoir 24 nơ-ron tanh (kết nối thưa, bán kính phổ 0.9, seed cố định = kết quả lặp lại được) chạy dọc cửa sổ 300 ván làm 'bộ nhớ động' phi tuyến của chuỗi ±1; chỉ lớp ĐỌC RA
    (ridge λ=10, 25 trọng số) được học: trạng thái hiện tại -> ván kế. Dấu của đầu ra = phiếu. Luôn bỏ phiếu. Mạnh: mô hình PHI TUYẾN có bộ nhớ liên tục — khác hẳn các logic đếm ngữ cảnh rời rạc (trùng phiếu thấp nhất trong nhóm mới);
    bắt tốt cầu nghiêng / trôi chậm và đổi chế độ mượt. Yếu: khó giải thích; có thể 'học' nhiễu (ridge λ lớn + cửa sổ 300 ván chỉ hạn chế chứ không loại bỏ); chậm nhất nhóm mới (~15 ms)."""
    y = S["y"]
    n = len(y)
    if n < 80:
        return None
    W, Win = _esn_net(R)
    x = [0.0] * R
    X = []
    for i in range(n):
        u = 2 * y[i] - 1
        nx = []
        for r in range(R):
            a = Win[r] * u
            Wr = W[r]
            for j in range(R):
                if Wr[j] != 0.0:
                    a += Wr[j] * x[j]
            nx.append((1 - leak) * x[r] + leak * math.tanh(a))
        x = nx
        X.append(x + [1.0])
    D = R + 1
    A = [[0.0] * D for _ in range(D)]
    bv = [0.0] * D
    for i in range(wash, n - 1):
        xi = X[i]
        tgt = 2 * y[i + 1] - 1
        for a in range(D):
            xa = xi[a]
            bv[a] += xa * tgt
            Aa = A[a]
            for c in range(D):
                Aa[c] += xa * xi[c]
    for a in range(D):
        A[a][a] += lam
    w = _esn_solve(A, bv)
    f = sum(w[a] * X[n - 1][a] for a in range(D))
    return 1 if f > 0 else 0 if f < 0 else None


# ── RLS: bộ lọc tuyến tính THÍCH NGHI (Recursive Least Squares, hệ số quên λ) ──
def lg_rlsar(S, p=6, lam=0.99, delta=50.0):
    """RLS: hồi quy tự hồi quy bậc 6 trên chuỗi ±1 (có hằng số), hệ số cập nhật từng ván bằng Recursive Least Squares với hệ số QUÊN λ=0.99 (trí nhớ hiệu dụng ~100 ván) -> dự đoán tuyến tính ván kế từ 6 ván cuối. Dấu = phiếu.
    Luôn bỏ phiếu. Mạnh: THEO KỊP cầu đổi chế độ (bệt <-> 1-1 <-> ngẫu nhiên) nhanh hơn các logic học cố định cả cửa sổ; rất nhẹ (~5 ms). Yếu: chỉ thấy quan hệ TUYẾN TÍNH ở 6 ván liền kề —
    mù với cầu lag thưa / XOR (SPARSE · CMIXL bù); trí nhớ ngắn nên hệ số ồn khi chuỗi ngẫu nhiên (≈ 50%, không hơn)."""
    y = S["y"]
    n = len(y)
    if n < 40:
        return None
    x = [2.0 * v - 1.0 for v in y]
    d = p + 1
    w = [0.0] * d
    P = [[delta if i == j else 0.0 for j in range(d)] for i in range(d)]
    for i in range(p, n):
        u = [1.0] + [x[i - 1 - k] for k in range(p)]
        Pu = [sum(P[a][b] * u[b] for b in range(d)) for a in range(d)]
        den = lam + sum(u[a] * Pu[a] for a in range(d))
        kk = [v / den for v in Pu]
        e = x[i] - sum(w[a] * u[a] for a in range(d))
        w = [w[a] + kk[a] * e for a in range(d)]
        P = [[(P[a][b] - kk[a] * Pu[b]) / lam for b in range(d)] for a in range(d)]
    u = [1.0] + [x[n - 1 - k] for k in range(p)]
    f = sum(w[a] * u[a] for a in range(d))
    return 1 if f > 0 else 0 if f < 0 else None


# ── CỬA SỔ DỮ LIỆU RIÊNG CỦA TỪNG LOGIC (SEQ13v6): mỗi logic CHỈ ĐỌC đúng số ván GẦN NHẤT mà nó mạnh nhất (compute_all cắt lịch sử trước khi gọi · chỉ khi DATA_WIN = 0) ───────────────────────────────
# Lý do: logic nhẹ/ngắn hạn (KNNH · REGIME · RLS…) càng đọc nhiều ván cũ càng bị pha loãng bởi chế độ cũ; logic mô hình-dày (CMIXL · SPARSE · CTW) cần nhiều ván mới đủ bằng chứng.
# Mọi ván trong cửa sổ có trọng số NHƯ NHAU (không decay). Đổi từng logic bằng env SUNVIW_WIN_<TÊN> (vd. SUNVIW_WIN_CTW=300); chạy tune_windows.py trên data thật để tìm cửa sổ tốt nhất cho từng logic.
# Chỉ có tác dụng khi DATA_WIN = 0. DATA_WIN > 0 thì BỎ QUA bảng này: mọi logic đọc đúng DATA_WIN ván gần nhất.
# Lịch sử tool giữ HIST_KEEP (mặc định 5000) ván — cửa sổ lớn hơn số ván đang có thì logic đọc hết số ván đang có.
LOGIC_WIN_DEFAULT = (("REGIME", 250), ("KNNH", 200), ("SPARSE", 500), ("BLKHAZ", 400), ("BOCPD", 400), ("GBS", 500), ("AFM", 450),
                     ("CTW", 450), ("MATCHR", 450), ("FTRL", 450), ("ESN2", 300), ("RLS", 400), ("CMIXL", 500))
LOGIC_WIN = {_nm: max(40, _env_num("SUNVIW_WIN_" + _nm, _w, int)) for _nm, _w in LOGIC_WIN_DEFAULT}


SUN_LOGICS = [
    ("REGIME", lambda S: lg_regime(S, 20, 250)),
    ("KNNH", lambda S: lg_knnh(S)),
    ("SPARSE", lambda S: lg_sparse(S)),
    ("BLKHAZ", lambda S: lg_blkhaz(S)),
    ("BOCPD", lambda S: lg_bocpd(S)),
    ("GBS", lambda S: lg_gbs(S)),
    ("AFM", lambda S: lg_afm(S)),
    ("CTW", lambda S: lg_ctw(S, 8)),
    ("MATCHR", lambda S: lg_matchr(S)),
    ("FTRL", lambda S: lg_ftrl(S)),
    ("ESN2", lambda S: lg_esn2(S)),
    ("RLS", lambda S: lg_rlsar(S, 6, 0.99)),
    ("CMIXL", lambda S: lg_cmixl(S)),
]


SUN_NAMES = [n for n, _ in SUN_LOGICS]
SUN_SIG = "SEQ13v6:" + ",".join(SUN_NAMES)         # dấu vân tay bộ logic SUN (bỏ dữ liệu graded của bộ logic cũ -> không lẫn data bộ 13 logic SEQ13v6)

# 13 logic là số LẺ nên đa số tất cả logic không bao giờ hoà, nhưng NHÓM CAO/THẤP của AF (kích thước bất kỳ) vẫn có thể hoà -> phiếu phá hoà: lấy phiếu của logic này (mặc định AFM; env SUNVIW_TIE_LOGIC).
SUN_TIE_LOGIC = os.environ.get("SUNVIW_TIE_LOGIC", "AFM")
if SUN_TIE_LOGIC not in SUN_NAMES:
    SUN_TIE_LOGIC = "AFM" if "AFM" in SUN_NAMES else SUN_NAMES[0]


def _sun_tiebreak(votes, cfg=SUN):
    """Phiếu phá hoà của SUN: phiếu của logic SUN_TIE_LOGIC."""
    i = SUN_NAMES.index(cfg.TIE_LOGIC if cfg.TIE_LOGIC in SUN_NAMES else SUN_TIE_LOGIC)
    return votes[i] if i < len(votes) else votes[0]


# ─── WR · QUYẾT ĐỊNH CUỐI · ĐỘ TIN CẬY ───────────────────────────────────
def wr_weights(n, decay=None, floor=None, newest=None, flip=None):
    """Trọng số của n ván gần nhất, thứ tự cũ nhất -> mới nhất (kiểu Fraction = chính xác tuyệt đối khi so với 50%).
    Mặc định: trọng số(tuổi a) = WR_FLOOR + (WR_WEIGHT_NEWEST - WR_FLOOR) * WR_DECAY ** a, a = 0 là ván mới nhất (= WR_WEIGHT_NEWEST).
    Vd n=11, DECAY=0.75, FLOOR=0.35, NEWEST=1.00 -> [0.39, 0.40, 0.42, 0.44, 0.47, 0.50, 0.56, 0.62, 0.72, 0.84, 1.00].
    flip=True (WR_FLIP_WEIGHT) -> ĐẢO NGƯỢC bảng: ván CŨ nhất nặng nhất, giảm dần tới ván MỚI nhất
    -> [1.00, 0.84, 0.72, 0.62, 0.56, 0.50, 0.47, 0.44, 0.42, 0.40, 0.39]."""
    decay = _W_DECAY if decay is None else decay      # None -> config Sun; LC truyền config riêng
    floor = _W_FLOOR if floor is None else floor
    newest = _W_NEWEST if newest is None else newest
    flip = WR_FLIP_WEIGHT if flip is None else flip   # None -> công tắc flip của Sun; LC truyền công tắc riêng
    w = [floor + (newest - floor) * decay ** (n - 1 - k) for k in range(n)]
    return w[::-1] if flip else w


def wr_weights_full():
    """Bảng trọng số đầy đủ của SUN (cũ nhất -> mới nhất, đã tính flip nếu đang bật) - chỉ để hiển thị ở /health và khi khởi động."""
    return [round(float(w), 4) for w in wr_weights(WR_WINDOW)]


def wr_decision(votes, graded, window=None, decay=None, floor=None, min_games=None, newest=None, flip=None):
    """Giống wrDecision() trong HTML + thêm avg (độ tin cậy = TB WR của các logic đang dùng, 0-100).
    CHỈ KHÁC bản gốc ở chỗ WR có TRỌNG SỐ: ván mới nhất = WR_WEIGHT_NEWEST, ván cũ giảm theo hàm mũ nhưng không thấp hơn
    WR_FLOOR (xem CONFIG WR CÓ TRỌNG SỐ). Nếu flip bật thì đảo ngược: ván CŨ nhất nặng nhất -> giảm dần tới ván MỚI nhất.
    Cách chia nhóm / chọn nhóm / hoà phiếu giữ NGUYÊN như bản gốc."""
    all_vote = vote_result(votes)
    flip = WR_FLIP_WEIGHT if flip is None else flip        # None -> công tắc flip của Sun; LC truyền công tắc riêng
    window = WR_WINDOW if window is None else window        # None -> config Sun; LC truyền config riêng
    min_games = WR_MIN_GAMES if min_games is None else min_games
    win = graded[-window:]                            # cũ -> mới
    n = len(win)
    if n < min_games:
        return {"mode": "ALL", "n": n, "final": all_vote, "wins": [], "low": [], "high": [],
                "gT": 0, "gX": 0, "tie": False, "avg": None, "wsum": 0.0, "weights": [], "flip": flip}
    weights = wr_weights(n, decay, floor, newest, flip)
    wsum = sum(weights)                               # tổng trọng số (mẫu số của WR)
    # wins[i] = tổng trọng số các ván logic i đoán đúng (Fraction -> so với 50% chính xác, không sai số float)
    wins = [sum((wt for wt, g in zip(weights, win) if g["votes"][i] == g["actual"]), Fraction(0))
            for i in range(len(votes))]
    low, high = [], []
    for i, w in enumerate(wins):
        (low if w * 2 < wsum else high).append(i)    # WR <50% -> thấp · WR ≥50% -> cao (WR có trọng số)
    use_low = len(low) > len(high)
    idx = low if use_low else high
    gv = [votes[i] for i in idx]
    gT = sum(1 for x in gv if x == TAI)
    gX = len(gv) - gT
    final, tie = vote_result(gv), False
    if final == 'SKIP':
        final, tie = all_vote, True
    avg = float(sum(wins) / (len(wins) * wsum) * 100)  # TB WR có trọng số của các logic đang dùng
    return {"mode": "LOW" if use_low else "HIGH", "n": n, "final": final, "wins": [float(w) for w in wins],
            "low": low, "high": high, "gT": gT, "gX": gX, "tie": tie, "avg": avg,
            "wsum": float(wsum), "weights": [float(w) for w in weights], "flip": flip}


def _wr_decision_cfg(votes, graded, cfg=SUN):
    """wr_decision (cách chốt cũ / dự phòng) với tham số WR của `cfg`. cfg = SUN -> y hệt wr_decision(votes, graded)."""
    return wr_decision(votes, graded, cfg.WR_WINDOW, cfg.W_DECAY, cfg.W_FLOOR, cfg.WR_MIN_GAMES, cfg.W_NEWEST, cfg.WR_FLIP_WEIGHT)


def af_mode_wr(graded, cfg=SUN):
    """WR của 3 chế độ CAO / THẤP / ALL trên AF_MODE_WINDOW ván gần nhất CỦA CHẾ ĐỘ ĐÓ — mỗi chế độ được xét RIÊNG.
    Dữ liệu = vote gốc của nhóm CAO (hv) / nhóm THẤP (lv) / pool ALL = đa số tất cả logic sau bẻ logic (av) đã LƯU trong từng ván đã chấm (cả khi tool đang chạy chế độ khác),
    chấm với kết quả thật. Ván không có vote của chế độ đó (nhóm rỗng / hoà phiếu / chưa đủ ván / ván cũ chưa lưu av) thì bỏ qua.
    Trả {"CAO": {...}, "THAP": {...}, "ALL": {...}}, mỗi chế độ có: n · w (số ván đúng) · need · wr (% hoặc None nếu chưa đủ ván) · flip (True = WR < AF_MODE_BELOW) · chuoi (cũ -> mới, True = đúng)."""
    need = max(1, min(cfg.AF_MODE_MIN, cfg.AF_MODE_WINDOW))
    out = {}
    for mode, key in (("CAO", "hv"), ("THAP", "lv"), ("ALL", "av")):
        rows = []
        for g in reversed(graded):                       # đi từ ván mới nhất lùi về, lấy đủ AF_MODE_WINDOW ván có vote của chế độ này
            v = g.get(key)
            if v in (TAI, XIU):
                rows.append(v == g["actual"])
                if len(rows) >= cfg.AF_MODE_WINDOW:
                    break
        rows.reverse()
        n, w = len(rows), sum(rows)
        ready = n >= need
        out[mode] = {"n": n, "w": w, "need": need, "wr": (w * 100.0 / n) if ready else None,
                     "flip": bool(cfg.AF_MODE_FLIP and ready and w * 100 < cfg.AF_MODE_BELOW * n), "chuoi": rows}   # AF_MODE_FLIP tắt -> flip luôn False (không bẻ chế độ)
    return out


def _af_prev_mode(graded):
    """Chế độ (ALL | CAO | THAP) của ván đã chấm GẦN NHẤT — dùng để xét đổi chế độ. Ván đầu / ván cũ chưa lưu chế độ (AF tắt lúc đó) -> ALL."""
    if graded:
        m = graded[-1].get("mode")
        if m in ("ALL", "CAO", "THAP"):
            return m
    return "ALL"


AF_SWITCH_PRIO_ORDER = {"ALL": "CAO", "CAO": "ALL", "THAP": "CAO"}   # ván trước ở chế độ nào -> khi 2 chế độ còn lại cùng đủ phiếu thì ưu tiên chế độ này


def _af_pick_mode(mvotes, cur, need, lead=False, prio=False):
    """ĐỔI CHẾ ĐỘ DỄ HƠN (AF_SWITCH): từ chế độ hiện tại `cur`, chọn chế độ cho ván này theo phiếu của 3 chế độ `mvotes` ({"ALL","CAO","THAP"} -> số logic).
    lead=False (mặc định, đúng ý "chỉ cần N phiếu"): chế độ KHÁC có >= `need` phiếu (vd 6/13; bản gốc phải đa số 7/13) là ĐỔI, kể cả khi chế độ hiện tại đang nhiều phiếu hơn.
        Nhiều chế độ khác cùng đủ `need` -> lấy chế độ nhiều phiếu nhất; bằng nhau ở đầu bảng, hoặc không chế độ khác nào đủ `need` -> GIỮ `cur`.
        prio=True (AF_SWITCH_PRIO): khi CẢ 2 chế độ còn lại cùng đủ `need` phiếu thì KHÔNG so số phiếu nữa mà ưu tiên theo chế độ ván trước:
            đang ALL -> ưu tiên CAO · đang CAO -> ưu tiên ALL · đang THẤP -> ưu tiên CAO (xem AF_SWITCH_PRIO_ORDER). Chỉ 1 chế độ đủ phiếu -> đổi sang chế độ đó như thường.
    lead=True (êm hơn): chế độ mới còn phải DẪN ĐẦU DUY NHẤT (nhiều phiếu hơn mọi chế độ khác, kể cả chế độ đang chạy) mới đổi.
        Lưu ý: 13 logic chia cho 3 chế độ thì bên dẫn đầu luôn >= 5 phiếu nên với lead=True mọi `need` <= 5 cho kết quả y hệt nhau."""
    if lead:
        ok = {m: c for m, c in mvotes.items() if c >= need}
        if not ok:
            return cur
        best = max(ok.values())
        top = [m for m, c in ok.items() if c == best]
        if cur in top or len(top) != 1:
            return cur
        return top[0]
    cand = {m: c for m, c in mvotes.items() if m != cur and c >= need}
    if not cand:
        return cur
    if prio and len(cand) >= 2:                           # cả 2 chế độ còn lại đều đủ phiếu -> ưu tiên theo chế độ ván trước
        pm = AF_SWITCH_PRIO_ORDER.get(cur)
        if pm in cand:
            return pm
    best = max(cand.values())
    top = [m for m, c in cand.items() if c == best]
    return top[0] if len(top) == 1 else cur


def af_decision(votes, graded, cfg=SUN):
    """AF (auto-flip + CAO/THẤP + bẻ theo WR chế độ) của SUN — port từ SUNVIW_9logics_autoflip_auto.html (xem khối CONFIG AF).
    Trả dict: mode (CAO | THAP | ALL) · final (SAU bẻ chế độ) · base (TRƯỚC bẻ chế độ) · mflip (đã bẻ chế độ) · tie (pool hoà phiếu -> dùng đa số tất cả logic)
    preds (phiếu sau bẻ logic) · flips[i] (LOW | HIGH | None) · wins / wsum (trọng số) · eff[i] (WR dùng, 0-100) · group[i] (CAO | THAP | None) · hi / lo (chỉ số logic mỗi nhóm)
    hv / lv / av (vote gốc của nhóm CAO / nhóm THẤP / pool ALL — LƯU vào ván đã chấm) · gT / gX (phiếu TÀI / XỈU trong pool) · avg (TB WR dùng của pool, độ tin cậy) · mw (WR 3 chế độ CAO / THAP / ALL)
    demoted (True = nhóm CAO / THẤP được chọn ít hơn đa số toàn bộ logic -> đã hạ về ALL) · need_maj (số logic tối thiểu để một nhóm được dùng).
    prev (chế độ ván trước) · mvotes (phiếu 3 chế độ: ALL = logic không thuộc nhóm nào · CAO · THAP) · sw_need (số phiếu để đổi chế độ, AF_SWITCH_NEED) · switched (True = chế độ ván này khác ván trước).
    AF_SWITCH bật: chế độ NHỚ ván trước, chế độ khác đủ sw_need phiếu (6/13) là đổi (xem _af_pick_mode); AF_SWITCH tắt: nhóm đông hơn thắng + đa số 7/13 như bản gốc.
    AF_GROUP_FLIPPED_ONLY: chỉ logic bị bẻ mới có group (CAO | THAP); logic không bẻ -> group None = mặc định ALL."""
    nl = len(votes)
    all_vote = vote_result(votes)
    win = graded[-cfg.WR_WINDOW:]                             # cũ -> mới (cùng cửa sổ WR với cách cũ của SUN)
    n = len(win)
    need = max(1, min(cfg.AF_MIN_GAMES, cfg.WR_WINDOW))
    mw = af_mode_wr(graded, cfg)
    out = {"mode": "ALL", "n": n, "need": need, "final": all_vote, "base": all_vote, "mflip": False, "tie": False, "demoted": False,
           "need_maj": nl // 2 + 1,
           "prev": _af_prev_mode(graded), "mvotes": {"ALL": nl, "CAO": 0, "THAP": 0}, "sw_need": max(1, min(int(cfg.AF_SWITCH_NEED), nl)),     # chưa đủ ván -> chưa chia nhóm: mọi logic = phiếu ALL
           "switched": _af_prev_mode(graded) != "ALL",
           "preds": list(votes), "flips": [None] * nl, "wins": [], "wsum": 0.0, "weights": [], "eff": [None] * nl,
           "group": [None] * nl, "hi": [], "lo": [], "hv": None, "lv": None, "av": all_vote if all_vote in (TAI, XIU) else None, "pool": list(range(nl)),     # pool = logic THỰC SỰ tham gia vote ván này (chưa đủ ván -> vote tất cả)
           "gT": sum(1 for v in votes if v == TAI), "gX": sum(1 for v in votes if v == XIU), "avg": None, "mw": mw}
    if n < need:                                          # chưa đủ ván -> không bẻ, vote tất cả (như file HTML)
        return out
    weights = wr_weights(n, cfg.W_DECAY, cfg.W_FLOOR, cfg.W_NEWEST, cfg.WR_FLIP_WEIGHT)                               # trọng số WR của SUN (cũ nhất -> mới nhất)
    wsum = sum(weights)
    wins = [sum((wt for wt, g in zip(weights, win) if g["votes"][i] == g["actual"]), Fraction(0)) for i in range(nl)]
    thr_lo, thr_hi = Fraction(str(cfg.AF_FLIP_LOW)), Fraction(str(cfg.AF_FLIP_HIGH))
    b_lo = (Fraction(str(cfg.AF_FLIP_LOW_MIN)), Fraction(str(cfg.AF_FLIP_LOW_MAX)))                       # vùng bẻ THẤP [min, max] (%)
    b_hi = (Fraction(str(cfg.AF_FLIP_HIGH_MIN)), Fraction(str(cfg.AF_FLIP_HIGH_MAX)))                     # vùng bẻ CAO  [min, max] (%)

    def _flip_kind(w):
        x = w * 100                                                                               # so với (% × tổng trọng số) -> chính xác, không sai số float
        if cfg.AF_FLIP_BAND:                                                                          # chỉ bẻ khi WR nằm TRONG vùng (gồm đầu mút); ngoài vùng -> không bẻ
            if b_lo[0] * wsum <= x <= b_lo[1] * wsum:
                return "LOW"
            if b_hi[0] * wsum <= x <= b_hi[1] * wsum:
                return "HIGH"
            return None
        return "LOW" if x < thr_lo * wsum else ("HIGH" if x > thr_hi * wsum else None)             # cách cũ: không có cận

    preds, flips, effw, group = [], [], [], []
    for i, w in enumerate(wins):
        f = _flip_kind(w)                                                                         # Bước 1: bẻ logic
        e = (wsum - w) if f else w                        # trọng số đúng SAU bẻ -> WR dùng = 100 − WR gốc khi bị bẻ
        preds.append(flip_pred(votes[i]) if f else votes[i])
        flips.append(f)
        effw.append(e)
        if cfg.AF_GROUP_FLIPPED_ONLY and not f:                                                         # Bước 2: logic KHÔNG bẻ (WR ngoài vùng bẻ) -> không thuộc nhóm nào = mặc định ALL
            group.append(None)
        else:                                                                                         # nhóm theo WR dùng (sau bẻ)
            group.append("CAO" if e * 2 > wsum else ("THAP" if e * 2 < wsum else None))
    hi = [i for i, g in enumerate(group) if g == "CAO"]
    lo = [i for i, g in enumerate(group) if g == "THAP"]
    need_maj = nl // 2 + 1                                # đa số của TOÀN BỘ logic (12 -> 7)

    def _pv(idx):
        return vote_result([preds[i] for i in idx]) if idx else None

    hv, lv = _pv(hi), _pv(lo)
    av = vote_result(preds)                               # vote gốc của pool ALL (đa số tất cả logic sau bẻ logic) — lưu để đo WR riêng của chế độ ALL
    mvotes = {"ALL": nl - len(hi) - len(lo), "CAO": len(hi), "THAP": len(lo)}    # "phiếu chọn chế độ" của từng logic: nhóm CAO -> CAO · nhóm THẤP -> THẤP · không thuộc nhóm nào -> ALL
    prev_mode = _af_prev_mode(graded)                     # chế độ của ván trước (ván đầu / ván cũ chưa lưu -> ALL)
    sw_need = max(1, min(int(cfg.AF_SWITCH_NEED), nl))
    demoted = False
    if cfg.AF_SWITCH:                                     # ĐỔI CHẾ ĐỘ DỄ HƠN: chế độ khác đủ sw_need phiếu (mặc định 6/13) là đổi, thay vì phải đa số 7/13
        mode = _af_pick_mode(mvotes, prev_mode, sw_need, bool(cfg.AF_SWITCH_LEAD), bool(cfg.AF_SWITCH_PRIO))
        if mode == "CAO":
            pool, base = hi, hv
        elif mode == "THAP":
            pool, base = lo, lv
        else:
            pool, base = list(range(nl)), vote_result(preds)
        if mode != "ALL" and not pool:                    # đang giữ CAO / THẤP mà nhóm hết logic -> không ai vote, tạm dùng ALL ván này
            demoted = True
            mode, pool, base = "ALL", list(range(nl)), vote_result(preds)
    else:                                                 # cách gốc: nhóm đông hơn thắng · nhóm CAO / THẤP phải >= đa số (7/13) nếu AF_GROUP_NEED_MAJORITY
        if len(hi) > len(lo):
            mode, pool, base = "CAO", hi, hv
        elif len(lo) > len(hi):
            mode, pool, base = "THAP", lo, lv
        else:
            mode, pool = "ALL", list(range(nl))
            base = vote_result(preds)
        if cfg.AF_GROUP_NEED_MAJORITY and mode != "ALL" and len(pool) < need_maj:    # nhóm được chọn ít hơn đa số của pool ALL -> bỏ nhóm, dùng ALL
            demoted = True
            mode, pool = "ALL", list(range(nl))
            base = vote_result(preds)
    tie = False
    if base == "SKIP":                                    # pool hoà phiếu -> đa số tất cả logic (đã bẻ logic); vẫn hoà -> đa số gốc (như cách cũ)
        tie = True
        base = vote_result(preds)
        if base == "SKIP":
            base = all_vote
    mflip, final = False, base
    if cfg.AF_MODE_FLIP and not tie and mw[mode]["flip"]:    # Bước 3: bẻ theo WR RIÊNG của chế độ đang chạy (CAO / THẤP / ALL — chỉ khi AF_MODE_FLIP bật)
        mflip, final = True, flip_pred(base)
    pv = [preds[i] for i in pool]
    vpool = list(range(nl)) if tie else list(pool)         # logic THAM GIA vote ván này (nhóm hoà phiếu -> thực tế dùng pool ALL) — panel hiện "logic đang dự đoán"
    out.update(mode=mode, final=final, base=base, mflip=mflip, tie=tie, demoted=demoted, need_maj=need_maj, pool=vpool, preds=preds, flips=flips,
               prev=prev_mode, mvotes=mvotes, sw_need=sw_need, switched=(mode != prev_mode),
               wins=[float(w) for w in wins], wsum=float(wsum), weights=[float(w) for w in weights],
               eff=[float(e / wsum * 100) for e in effw], group=group, hi=hi, lo=lo,
               hv=hv if hv in (TAI, XIU) else None, lv=lv if lv in (TAI, XIU) else None, av=av if av in (TAI, XIU) else None,
               gT=sum(1 for x in pv if x == TAI), gX=sum(1 for x in pv if x == XIU),
               avg=(float(sum(effw[i] for i in pool) / (len(pool) * wsum) * 100) if pool else None))
    return out


def decide_final(votes, graded, dec_wr=None, cfg=SUN):
    """Chốt final của SUN: AF (nếu bật) -> cách cũ (wr_decision). Trả (final, af). `af` = dict của af_decision khi final do AF chốt, không thì None.
    `dec_wr` truyền sẵn thì không tính lại wr_decision; chỉ tính khi thật sự cần quay về cách cũ (AF tắt)."""
    if cfg.AF_ENABLED:
        af = af_decision(votes, graded, cfg)
        if af["final"] not in (TAI, XIU):                 # hoà tới tận bước cuối (nhóm CAO/THẤP có thể chẵn) -> phá hoà, không để 'SKIP' lọt ra API
            tb = _sun_tiebreak(votes, cfg)
            af["final"] = tb
            if af["base"] not in (TAI, XIU):
                af["base"] = tb
        return af["final"], af
    if dec_wr is None:
        dec_wr = _wr_decision_cfg(votes, graded, cfg)
    fin = dec_wr["final"]
    if fin not in (TAI, XIU):
        fin = _sun_tiebreak(votes, cfg)
    return fin, None


def af_flip_applies(mode, cfg=SUN):
    """Final của ván AF ở chế độ `mode` (CAO | THAP | ALL) có bị bẻ thêm không.
    AF_FLIP_FINAL = bẻ mọi chế độ · AF_FLIP_FINAL_CAO = chỉ CAO · AF_FLIP_FINAL_THAP = chỉ THẤP · AF_FLIP_FINAL_CT = gộp CAO + THẤP (ALL giữ nguyên) · AF_FLIP_FINAL_ALL = chỉ ALL (CAO/THẤP giữ nguyên).
    Phép HOẶC: có ít nhất 1 công tắc áp dụng cho chế độ đó thì bẻ ĐÚNG 1 lần."""
    if cfg.AF_FLIP_FINAL:
        return True
    if mode == "ALL":
        return bool(cfg.AF_FLIP_FINAL_ALL)
    if mode == "CAO":
        return bool(cfg.AF_FLIP_FINAL_CAO or cfg.AF_FLIP_FINAL_CT)
    if mode == "THAP":
        return bool(cfg.AF_FLIP_FINAL_THAP or cfg.AF_FLIP_FINAL_CT)
    return False


def out_final_sun(final, used_af=False, mode=None, cfg=SUN):
    """Final SUN đã đưa ra API. Ván do AF chốt: bẻ theo af_flip_applies(mode) — AF_FLIP_FINAL (mọi chế độ) / AF_FLIP_FINAL_CT (chỉ CAO/THẤP) / AF_FLIP_FINAL_ALL (chỉ ALL)
    (KHÔNG dính FLIP_FINAL chung — AF đã tự bẻ logic + chế độ). Ván quay về cách cũ (AF tắt): bẻ theo FLIP_FINAL như trước."""
    if used_af:
        return flip_pred(final) if af_flip_applies(mode, cfg) else final
    return flip_pred(final) if cfg.FLIP_FINAL else final


def out_final_g(g, cfg=SUN):
    """Final đã đưa ra API của 1 ván đã chấm (entry không có khoá 'af' = ván chốt bằng cách cũ; entry AF có 'mode' = CAO | THAP | ALL)."""
    return out_final_sun(g["final"], g.get("af", False), g.get("mode"), cfg)


def be_final_g(g, cfg=SUN):
    """Ván đã chấm này có bị bẻ final (theo cấu hình HIỆN TẠI: AF_FLIP_FINAL / _CT / _ALL · cách cũ -> FLIP_FINAL) khi đưa ra API không."""
    return af_flip_applies(g.get("mode"), cfg) if g.get("af", False) else bool(cfg.FLIP_FINAL)


# ─── LỊCH SỬ SUN ────────────────────────────────────────────────────
def _parse_int(v):
    m = re.match(r"\s*[+-]?\d+", str(v))
    return int(m.group()) if m else None


_hist_store = {}            # phien -> record (các phiên nhận được từ WebSocket Sun.Win, tool tự tích lũy)
_hist_loaded = False


def hist_update(records):
    """Gộp các phiên vừa quét vào lịch sử (nạp từ HIST_PATH lần đầu, lưu lại sau mỗi lần), trả về list cũ -> mới.
    Chỉ gọi trong refresh() (đã có _refresh_lock)."""
    global _hist_loaded
    if not _hist_loaded:
        _hist_loaded = True
        try:
            with open(HIST_PATH, "r", encoding="utf-8") as f:
                for r in json.load(f):
                    if isinstance(r, dict) and all(k in r for k in ("phien", "d1", "d2", "d3", "total", "actual")):
                        _hist_store[r["phien"]] = r
        except Exception:  # noqa: BLE001
            pass
    changed = False
    for r in records:
        if _hist_store.get(r["phien"]) != r:
            changed = True
        _hist_store[r["phien"]] = r
    for k in sorted(_hist_store)[:-HIST_KEEP]:
        del _hist_store[k]
        changed = True
    out = [_hist_store[k] for k in sorted(_hist_store)]
    if changed or not os.path.exists(HIST_PATH):       # lịch sử tới 5000 ván: CHỈ ghi file khi có phiên mới / bị cắt (không ghi lại mỗi 3 giây)
        try:
            tmp = HIST_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(out, f, ensure_ascii=False)
            os.replace(tmp, HIST_PATH)
        except Exception:  # noqa: BLE001
            pass
    return out


def persist_load():
    """Load danh sách graded đã lưu từ file JSON. Trả về [] nếu không có / lỗi."""
    try:
        with open(PERSIST_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            # bỏ entry lưu từ bộ logic khác (vd. file cũ dùng logic MD5) -> tránh lệch chỉ số vote
            return [g for g in data if isinstance(g, dict) and g.get("sig") == SUN_SIG]
    except Exception:  # noqa: BLE001
        pass
    return []


def persist_save(graded):
    """Ghi tối đa PERSIST_KEEP entry cuối vào file JSON (atomic write)."""
    try:
        chunk = graded[-PERSIST_KEEP:]
        tmp = PERSIST_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(chunk, f, ensure_ascii=False)
        os.replace(tmp, PERSIST_PATH)
    except Exception:  # noqa: BLE001
        pass


def merge_graded(saved, fresh):
    """Ghép saved (từ file) + fresh (rebuild từ hist hiện tại), dedup + sort theo session.
    fresh luôn được ưu tiên (overwrite saved nếu trùng session)."""
    by_sess = {g["session"]: g for g in saved}
    for g in fresh:
        by_sess[g["session"]] = g
    return [by_sess[k] for k in sorted(by_sess)]


def rebuild_graded(hist, saved_graded=None, cfg=SUN):
    """Chấm lại lịch sử: dự đoán phiên k+1 từ LỊCH SỬ tới phiên k (13 logic SEQ13v6 cần cả chuỗi chứ không chỉ xúc xắc phiên k), chấm bằng kết quả thật.
    Ván ĐÃ lưu trong saved_graded giữ nguyên, không tính lại -> nhanh và dự đoán đã đưa ra không đổi; chỉ chấm thêm các ván MỚI hơn ván đã lưu (file trống: tối đa SUN_REBUILD_MAX ván gần nhất)."""
    fresh = []
    seed = list(saved_graded) if saved_graded else []
    newest = max((g["session"] for g in seed), default=-1)
    oldest = min((g["session"] for g in seed), default=None)
    backfill = oldest is not None and len(seed) < cfg.PERSIST_KEEP     # file chưa đủ PERSIST_KEEP ván (vd. file cũ chỉ có 50) -> chấm BÙ các ván CŨ hơn ván cũ nhất đã lưu
    for i in range(max(0, len(hist) - 1 - cfg.REBUILD_MAX), len(hist) - 1):
        cur, nxt = hist[i], hist[i + 1]
        if getattr(cfg, "CONSEC_CHECK", True) and nxt["phien"] != cur["phien"] + 1:
            continue
        if not (nxt["phien"] > newest or (backfill and nxt["phien"] < oldest)):    # chỉ ván MỚI hơn ván đã lưu, hoặc (khi chấm bù) ván CŨ hơn ván cũ nhất đã lưu
            continue
        votes = compute_all(hist[:i + 1], cfg.DATA_WIN)
        # Chỉ dùng các ván đã chấm TRƯỚC phiên nxt (seed có thể chứa ván mới hơn -> nhìn trước đáp án, làm lệch đánh giá)
        combined = [g for g in merge_graded(seed, fresh) if g["session"] < nxt["phien"]]
        final, af = decide_final(votes, combined, None, cfg)                          # AF -> cách cũ
        entry = {"session": nxt["phien"], "total": nxt["total"], "actual": nxt["actual"],
                 "votes": votes, "final": final, "ok": final == nxt["actual"],
                 "sig": SUN_SIG, "dw": cfg.DATA_WIN, "dwv": DATA_WIN_SEM}                              # dw = số ván data lúc tính 13 vote (để nút "Tính lại" biết ván nào cần chạy lại logic)
        if af is not None:                                                # lưu dữ liệu 3 chế độ: vote gốc của nhóm CAO (hv) · nhóm THẤP (lv) · pool ALL (av) của ván này
            entry.update(af=True, mode=af["mode"], mflip=af["mflip"], hv=af["hv"], lv=af["lv"], av=af["av"])
        fresh.append(entry)
    return merge_graded(seed, fresh)


def regrade_graded(graded, cfg=SUN, hist=None, stats=None):
    """CHẤM LẠI toàn bộ các ván đã lưu theo CONFIG HIỆN TẠI (ngưỡng AF · vùng bẻ · bẻ final · WR_*...).
    Mặc định dùng lại `votes` (13 logic) đã lưu trong từng ván -> nhanh (vài trăm ms).
    NGOẠI LỆ: nếu truyền `hist` (lịch sử đã lưu, cũ -> mới) và ván nào được tính bằng SỐ VÁN DATA khác hiện tại (entry["dw"] != cfg.DATA_WIN, hoặc DATA_WIN > 0 mà ván tính theo cách cũ chưa có dwv; ván cũ chưa có dw = 0)
    thì CHẠY LẠI 13 logic cho ván đó từ lịch sử tới ván liền trước (cắt theo cfg.DATA_WIN) rồi mới chốt lại final. Ván đã tính đúng số ván data hiện tại thì bỏ qua -> bấm lần 2 gần như tức thì.
    stats (dict, tuỳ chọn) nhận: votes = số ván đã chạy lại logic · bo_qua = số ván cần chạy lại nhưng lịch sử không còn đủ (giữ vote cũ).
    Đi từ ván cũ -> mới: ván k được chốt bằng WR của các ván đã chấm lại TRƯỚC nó (y hệt lúc chạy live, không nhìn trước đáp án).
    Giữ nguyên phiên · tổng · kết quả thật; tính lại final / ok / af / mode / mflip / hv / lv / av (+ votes / dw khi chạy lại logic). Ván không có votes thì giữ nguyên."""
    cap = cfg.DATA_WIN
    phs = [r["phien"] for r in hist] if hist else []
    redo = skipped = 0
    out = []
    for g in graded:
        votes = g.get("votes")
        if not isinstance(votes, list) or not votes or g.get("actual") not in (TAI, XIU):
            out.append(g)
            continue
        redone = False
        if hist and (int(g.get("dw") or 0) != cap or (cap and int(g.get("dwv") or 0) != DATA_WIN_SEM)):
            pos = bisect.bisect_left(phs, g["session"]) - 1          # vị trí ván liền TRƯỚC phiên g (đúng đầu vào lúc dự đoán phiên g)
            if pos >= 0:
                try:
                    votes = compute_all(hist[:pos + 1], cap)
                    redone = True
                    redo += 1
                except Exception:  # noqa: BLE001 - 1 ván lỗi không làm hỏng cả lượt tính lại
                    votes = g["votes"]
                    skipped += 1
            else:
                skipped += 1
        final, af = decide_final(votes, out, None, cfg)
        e = {k: v for k, v in g.items() if k not in ("af", "mode", "mflip", "hv", "lv", "av")}
        e.update(final=final, ok=final == g["actual"])
        if redone:
            e.update(votes=votes, dw=cap, dwv=DATA_WIN_SEM)
        if af is not None:
            e.update(af=True, mode=af["mode"], mflip=af["mflip"], hv=af["hv"], lv=af["lv"], av=af["av"])
        out.append(e)
    if stats is not None:
        stats.update(votes=redo, bo_qua=skipped)
    return out


def _regrade_report(before, after, cfg):
    """So sánh trước / sau khi chấm lại: số ván đổi dự đoán + đúng/sai trong EVAL_WINDOW ván gần nhất."""
    changed = sum(1 for a, b in zip(before, after) if out_final_g(a, cfg) != out_final_g(b, cfg))
    ba, aa = _recent_accuracy(before, cfg.EVAL_WINDOW, cfg=cfg), _recent_accuracy(after, cfg.EVAL_WINDOW, cfg=cfg)
    return {"so_van": len(after), "doi_du_doan": changed,
            "truoc": {"dung": ba["dung"], "tong": ba["tong"]}, "sau": {"dung": aa["dung"], "tong": aa["tong"]}}


def sun_regrade():
    """Nút \"Tính lại theo config\" của SUN: chấm lại file graded bằng config hiện tại rồi dựng lại kết quả hiển thị. Giữ nguyên lịch sử."""
    with _refresh_lock:
        saved = persist_load()
        if not saved:
            return {"so_van": 0, "doi_du_doan": 0, "truoc": {"dung": 0, "tong": 0}, "sau": {"dung": 0, "tong": 0}}
        hist = [_hist_store[k] for k in sorted(_hist_store)]
        st = {}
        new = regrade_graded(saved, SUN, hist, st)                   # số ván data đổi -> chạy lại 13 logic cho các ván cũ
        rep = _regrade_report(saved, new, SUN)
        rep.update(tinh_lai_logic=st.get("votes", 0), bo_qua_logic=st.get("bo_qua", 0), van_data=SUN.DATA_WIN)
        persist_save(new)
        if hist:
            res = build_result(hist)                      # dựng lại dự đoán + lich_su từ graded đã chấm lại (không có ván mới nên rất nhanh)
            with _state_lock:
                _state.update(result=res, latest=hist[-1]["phien"], updated=_now())
        return rep


def build_result(hist, cfg=SUN, persist=None):
    """Từ lịch sử (cũ -> mới) -> dict kết quả dự đoán cho phiên kế tiếp.
    cfg = SUN (mặc định) hoặc TableCfg của 1 bàn HITCLUB · persist = (load, save) nơi lưu các ván đã chấm (None -> file graded của SUN)."""
    latest = hist[-1]
    load, save = persist if persist else (persist_load, persist_save)
    saved = load()
    graded = rebuild_graded(hist, saved_graded=saved, cfg=cfg)
    save(graded)
    votes = compute_all(hist, cfg.DATA_WIN)
    dec = _wr_decision_cfg(votes, graded, cfg)                                   # cách chốt cũ: luôn tính (phương án dự phòng + hiển thị WR cũ)
    final, af = decide_final(votes, graded, dec, cfg)                       # AF -> cách cũ
    used_af = af is not None
    avg = af["avg"] if used_af else dec["avg"]
    mwc = af["mw"].get(af["mode"]) if used_af and cfg.AF_MODE_FLIP and af["mode"] in ("CAO", "THAP", "ALL") else None     # WR RIÊNG của CHẾ ĐỘ đang chạy (CAO / THAP / ALL · AF_MODE_FLIP tắt -> None, panel ẩn dòng này)
    base = {
        "ok": True,
        "phien": latest["phien"] + 1,
        "du_doan": out_final_sun(final, used_af, af["mode"] if used_af else None, cfg),
        "be_final": af_flip_applies(af["mode"], cfg) if used_af else cfg.FLIP_FINAL,   # bẻ ĐANG ÁP DỤNG cho ván này (AF -> theo chế độ: AF_FLIP_FINAL / _CT / _ALL · cách cũ -> FLIP_FINAL)
        "af": used_af,                                                 # True = final ván này do AF chốt (auto-flip + CAO/THẤP + bẻ chế độ)
        "che_do": af["mode"] if used_af else None,                     # CAO | THAP | ALL (chỉ khi AF chốt)
        "be_che_do": af["mflip"] if used_af else False,                # True = ván này đã bẻ theo WR chế độ (WR 7 ván của chế độ đang chạy < 45%)
        "du_doan_goc": final,                                          # final SAU bẻ chế độ, TRƯỚC bẻ final (AF_FLIP_FINAL / _CT / _ALL) — panel dùng để hiện chuỗi gốc -> bẻ
        "du_doan_truoc_be_che_do": af["base"] if used_af else None,    # final TRƯỚC bẻ chế độ (chỉ khi AF chốt)
        "wr_che_do_hien_tai": None if mwc is None else {               # WR 7 ván của chế độ đang chạy (CAO | THAP) -> panel hiện "vì sao bẻ / không bẻ chế độ"
            "che_do": af["mode"], "so_van": mwc["n"], "dung": mwc["w"], "van_toi_thieu": mwc["need"],
            "wr": None if mwc["wr"] is None else round(mwc["wr"], 1),
            "cua_so": cfg.AF_MODE_WINDOW, "nguong_be": cfg.AF_MODE_BELOW, "se_be": mwc["flip"]},
        "do_tin_cay": None if avg is None else round(avg, 1),
        "phien_truoc": latest["phien"],
        "xuc_xac": [latest["d1"], latest["d2"], latest["d3"]],
        "tong": latest["total"],
        "ket_qua_truoc": latest["actual"],
        "so_van_wr": af["n"] if used_af else dec["n"],
        "tool_dung_sai_10_van": _recent_accuracy(graded, cfg.EVAL_WINDOW, with_chuoi=True, cfg=cfg),
    }
    tai = sum(1 for v in votes if v == TAI)
    detail = {
        "vote_21": {"TÀI": tai, "XỈU": len(votes) - tai},        # tên khóa giữ nguyên cho tương thích; giờ đếm trên các logic đang dùng
        "so_logic": len(votes),
        "bo_logic": "SEQ13v6 (chuoi + xuc xac + tong + so phien, khong dung MD5)",
        "nhom_theo": ({"ALL": "AF · da so", "CAO": "AF · WR cao", "THAP": "AF · WR thap"}[af["mode"]] if used_af
                      else {"ALL": "da so", "LOW": "WR thap", "HIGH": "WR cao"}[dec["mode"]]),
        "nhom_tai_xiu": ({"TÀI": af["gT"], "XỈU": af["gX"]} if used_af else {"TÀI": dec["gT"], "XỈU": dec["gX"]}),
        "hoa_dung_da_so_21": dec["tie"],
        "af": {                                                    # AF (auto-flip + CAO/THẤP + bẻ theo WR chế độ) — xem khối CONFIG AF
            "bat": cfg.AF_ENABLED,
            "dang_dung": used_af,                                  # True = final ván này do AF chốt
            "bat_be_che_do": cfg.AF_MODE_FLIP,                         # công tắc bước 3 (bẻ chế độ): False = TẮT (mặc định)
            "che_do": af["mode"] if used_af else None,             # CAO | THAP | ALL
            "be_che_do": af["mflip"] if used_af else False,        # True = đã bẻ theo WR chế độ ở ván này
            "final_truoc_be_che_do": af["base"] if used_af else None,
            "hoa_phieu_nhom": af["tie"] if used_af else False,     # True = nhóm được chọn hoà phiếu -> dùng đa số tất cả logic
            "so_van_wr": af["n"] if used_af else None,
            "van_toi_thieu": max(1, min(cfg.AF_MIN_GAMES, cfg.WR_WINDOW)),
            "nguong_be_logic": {"thap": cfg.AF_FLIP_LOW, "cao": cfg.AF_FLIP_HIGH},
            "gioi_han_vung_be": {                                  # chỉ bẻ logic khi WR nằm TRONG vùng (bat=False -> dùng nguong_be_logic như cũ)
                "bat": cfg.AF_FLIP_BAND,
                "thap": [cfg.AF_FLIP_LOW_MIN, cfg.AF_FLIP_LOW_MAX],
                "cao": [cfg.AF_FLIP_HIGH_MIN, cfg.AF_FLIP_HIGH_MAX]},
            "so_logic_nhom": {"CAO": len(af["hi"]), "THAP": len(af["lo"])} if used_af else None,
            "logic_du_doan": [SUN_NAMES[i] for i in af["pool"]] if used_af else [],      # logic THAM GIA vote ván này 
            "chi_be_vao_nhom": cfg.AF_GROUP_FLIPPED_ONLY,              # True = chỉ logic ĐÃ BỊ BẺ mới vào nhóm CAO / THẤP, logic không bẻ mặc định ALL
            "can_da_so_nhom": cfg.AF_GROUP_NEED_MAJORITY,              # True = nhóm CAO / THẤP phải có >= đa số toàn bộ logic, không thì dùng ALL
            "da_so_toi_thieu": af["need_maj"] if used_af else (len(votes) // 2 + 1),
            "ha_xuong_all": af["demoted"] if used_af else False,   # True = nhóm CAO / THẤP chọn được ít hơn đa số -> đã hạ về ALL ở ván này
            "uu_tien_doi_che_do": cfg.AF_SWITCH_PRIO,                   # True = 2 chế độ còn lại cùng đủ phiếu -> ưu tiên theo chế độ ván trước (ALL->CAO · CAO->ALL · THẤP->CAO)
            "doi_che_do_de": cfg.AF_SWITCH,                            # True = đổi chế độ ALL / CAO / THẤP chỉ cần `phieu_doi_che_do` phiếu (thay vì đa số 7/13)
            "phieu_doi_che_do": af["sw_need"] if used_af else max(1, min(int(cfg.AF_SWITCH_NEED), len(votes))),
            "che_do_truoc": af["prev"] if used_af else None,           # chế độ của ván trước (cơ sở để xét đổi chế độ)
            "phieu_che_do": af["mvotes"] if used_af else None,         # số logic bỏ phiếu cho từng chế độ: ALL (không bẻ) · CAO · THAP
            "da_doi_che_do": af["switched"] if used_af else False,     # True = chế độ ván này khác ván trước
            "logic_bi_be": [SUN_NAMES[i] for i, f in enumerate(af["flips"]) if f] if used_af else [],
            "wr_che_do": {                                         # WR của từng chế độ trên AF_MODE_WINDOW ván gần nhất CỦA CHẾ ĐỘ ĐÓ (vote gốc, chưa bẻ chế độ)
                m: {"so_van": x["n"], "dung": x["w"], "wr": None if x["wr"] is None else round(x["wr"], 1),
                    "be": x["flip"],                               # True = WR < AF_MODE_BELOW -> chế độ này sẽ bị bẻ khi được chọn
                    "chuoi": "".join(ICON_DUNG if ok else ICON_SAI for ok in reversed(x["chuoi"]))}   # mới -> cũ
                for m, x in (af["mw"] if used_af else af_mode_wr(graded, cfg)).items()},
            "cua_so_che_do": cfg.AF_MODE_WINDOW,
            "van_toi_thieu_che_do": max(1, min(cfg.AF_MODE_MIN, cfg.AF_MODE_WINDOW)),
            "nguong_be_che_do": cfg.AF_MODE_BELOW,
            "be_final_af": cfg.AF_FLIP_FINAL,                          # bẻ final của AF ở MỌI chế độ
            "be_final_cao_thap": cfg.AF_FLIP_FINAL_CT,                 # công tắc GỘP: bẻ final cả CAO lẫn THẤP (ALL giữ nguyên)
            "be_final_cao": cfg.AF_FLIP_FINAL_CAO,                     # CHỈ bẻ final khi chế độ CAO (THẤP / ALL giữ nguyên)
            "be_final_thap": cfg.AF_FLIP_FINAL_THAP,                   # CHỈ bẻ final khi chế độ THẤP (CAO / ALL giữ nguyên)
            "be_final_all": cfg.AF_FLIP_FINAL_ALL,                     # CHỈ bẻ final khi chế độ ALL (CAO / THẤP giữ nguyên)
        },
        "trong_so_wr": {                                          # cơ chế WR có trọng số (cách cũ / dự phòng)
            "so_van": dec["n"],
            "trong_so": dec["weights"],                           # cũ nhất -> mới nhất (đã tính flip nếu bật)
            "flip_trong_so": dec["flip"],                         # True = ván CŨ nhất nặng nhất -> giảm dần tới ván MỚI nhất
            "van_moi_nhat": cfg.WR_WEIGHT_NEWEST,                     # trọng số CAO NHẤT (WR_WEIGHT_NEWEST; gán cho ván mới nhất, hoặc ván cũ nhất nếu flip)
            "he_so_giam": cfg.WR_DECAY,                               # WR_DECAY: tốc độ quên ván cũ
            "san_trong_so": cfg.WR_FLOOR,                             # WR_FLOOR: sàn trọng số ván cũ
        },
        "logic": [
            {"ten": SUN_NAMES[i], "du_doan": votes[i],
             "wr": (round(dec["wins"][i] / dec["wsum"] * 100, 1) if dec["wins"] else None),       # WR có trọng số (cách cũ)
             "nhom": (None if not dec["wins"] else ("THAP" if i in dec["low"] else "CAO")),
             "af_be": (af["flips"][i] if used_af else None),                                         # LOW | HIGH | None: logic có bị bẻ ở bước 1 của AF không
             "af_du_doan": (af["preds"][i] if used_af else None),                                    # phiếu SAU khi bẻ logic
             "af_wr": (round(af["eff"][i], 1) if used_af and af["eff"][i] is not None else None),    # WR dùng (100 − WR gốc nếu bị bẻ)
             "af_nhom": (af["group"][i] if used_af else None),                                       # CAO | THAP | None
             "af_vote": ((i in af["pool"]) if used_af else None)}                                    # True = logic THAM GIA vote ván này (nằm trong nhóm / pool được chọn)
            for i in range(len(votes))
        ],
        "final_goc": final,                                       # final trước khi bẻ chung (của AF nếu AF chốt (đã gồm bẻ logic + bẻ chế độ) · không thì của cách cũ)
        "tool_dung_sai_15_van": _recent_accuracy(graded, cfg.WR_WINDOW, cfg=cfg),
    }
    hist_rows = [{"phien": g["session"], "du_doan": out_final_g(g, cfg), "ket_qua": g["actual"], "tong": g.get("total"),
                  "dung": out_final_g(g, cfg) == g["actual"],
                  "af": g.get("af", False), "che_do": g.get("mode"), "be_che_do": g.get("mflip", False),
                  "be_final": be_final_g(g, cfg)} for g in reversed(graded[-HIST_MAX:])]   # mới -> cũ
    return {"base": base, "detail": detail, "hist": hist_rows}


def _recent_accuracy(graded, size, with_chuoi=False, cfg=SUN):
    """Đúng/sai của final ĐÃ ĐƯA RA API (sau bẻ nếu đang bật) ở `size` ván gần nhất."""
    win = graded[-size:]
    oks = [out_final_g(g, cfg) == g["actual"] for g in win]
    out = {"dung": sum(oks), "tong": len(win)}
    if with_chuoi:
        out = {"dung": out["dung"], "sai": len(win) - out["dung"], "tong": len(win),
               "chuoi": "".join(ICON_DUNG if ok else ICON_SAI for ok in reversed(oks))}     # mới -> cũ
    return out


# ─── NGUỒN SUN.WIN: WEBSOCKET + TỰ ĐĂNG NHẬP / TỰ ĐỔI TOKEN (port từ apitxsun.py) ─────────────────────
# Chỉ port phần LẤY DỮ LIỆU. Các route HTTP công khai của apitxsun (/api/ditmemaysun, /api/history, /api/auth/renew ...) KHÔNG đem sang:
# mọi dữ liệu ra ngoài đều đi qua cổng key / HWID / panel duyệt của sunviw (không mở thêm đường nào không cần key).
_SUN_REDACT_RE = re.compile(
    r"eyJ[A-Za-z0-9_\-]{6,}\.[A-Za-z0-9_\-]{6,}(?:\.[A-Za-z0-9_\-]+)?"                                                  # JWT (wsToken / accessToken)
    r"|(?:refresh_?token|access_?token|ws_?token|token|signature|password|authorization)[\"']?\s*[=:]\s*[\"']?[^\s&\"',}]+"   # token=... · "signature":"..."
    r"|[A-Fa-f0-9]{24,}(?:\.[A-Fa-f0-9]{16,})?"                                                                          # refreshToken / signature dạng hex
    r"|(?:https?|wss?)://\S+",                                                                                           # URL (có thể kèm token)
    re.I)


def _sun_redact(text):
    """Xoá mọi thứ giống token / mật khẩu / URL khỏi chuỗi trước khi ghi log hoặc lưu vào trạng thái (last_error, stale...) — không lộ cả khi lỗi thư viện in kèm URL / header."""
    t = str(text)
    secrets = [SUNWIN_PASSWORD, SUNWIN_USERNAME, SUNWIN_REFRESH_TOKEN, SUNWIN_SIGNATURE]
    feed = globals().get("SUN_FEED")
    ses = getattr(getattr(feed, "auth", None), "session", None)
    if isinstance(ses, dict):
        secrets += [ses.get(k) for k in ("accessToken", "refreshToken", "wsToken", "signature")]
    for sec in sorted({x for x in secrets if isinstance(x, str) and len(x) >= 6}, key=len, reverse=True):
        t = t.replace(sec, "[da an]")
    return _SUN_REDACT_RE.sub("[da an]", t)


def _sun_log(msg):
    try:
        print("[SUN] " + _sun_redact(msg), flush=True)
    except Exception:  # noqa: BLE001 - stdout lỗi mã hoá không được làm sập luồng nền
        pass


def _sun_ms():
    return int(time.time() * 1000)


def _sun_time_str():
    """Giờ VN theo đúng dạng thoi_gian của API cũ ('11-10-2026 13:50:38 UTC+7') -> lịch sử đã lưu từ trước vẫn đồng dạng."""
    return time.strftime("%d-%m-%Y %H:%M:%S", time.gmtime(time.time() + 7 * 3600)) + " UTC+7"


def _sun_static_username():
    try:
        return json.loads(SUNWIN_INFO).get("username") or "GM_apivopnhaan"
    except Exception:  # noqa: BLE001
        return "GM_apivopnhaan"


SUN_STATIC_USERNAME = _sun_static_username()


class SunAuthNotReady(Exception):
    """Chưa điền đủ thông tin cho đăng nhập bằng tài khoản / mật khẩu."""


def sun_login_with_password(username, password):
    """
    >>> CHƯA LÀM ĐƯỢC <<<  (giữ nguyên như apitxsun.py)
    Web đăng nhập tk/mk qua thư viện OAuth iframe `auth-lib-prod.es.js` (trang login.<domain>/auth/authorize + /auth/token), file đó chưa có trong code đã gửi.
    Khi có, hàm này cần trả về {"accessToken": ..., "refreshToken": ...}.
    Trong lúc chờ, tool chạy bằng refreshToken (SUNWIN_REFRESH_TOKEN) và tự đổi liên tục.
    """
    raise SunAuthNotReady("dang nhap bang tk/mk chua lam duoc (thieu auth-lib-prod.es.js)")


class SunAuth:
    """Tự đăng nhập + tự thay token Sun.Win: refreshToken -> accessToken -> (info + signature + wsToken). Phiên lưu ở SUNWIN_SESSION_FILE."""

    def __init__(self, feed):
        self.feed = feed
        self.enabled = SUNWIN_AUTO_LOGIN
        self._lock = threading.RLock()     # bảo vệ self.session
        self._op_lock = threading.Lock()   # chỉ 1 lần login/refresh tại một thời điểm
        self.force = threading.Event()     # yêu cầu đổi token ngay
        self.wake = threading.Event()      # đánh thức vòng lặp
        self.session = None
        self.last_error = None
        self.last_renew_ts = None
        self.last_method = None
        self.renew_count = 0
        self._id_url_cache = None
        self._load()

    # ---- lưu / nạp phiên ---------------------------------------------------
    def _load(self):
        try:
            with open(SUNWIN_SESSION_FILE, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and data.get("signature") and data.get("info") and data.get("wsToken"):
                self.session = data
                _sun_log("da nap phien dang nhap da luu")
        except FileNotFoundError:
            pass
        except Exception as e:  # noqa: BLE001
            _sun_log(f"khong doc duoc file phien: {type(e).__name__}")
        if not self.session and SUNWIN_REFRESH_TOKEN:
            # chỉ có refreshToken -> vòng lặp sẽ đổi lấy phiên đầy đủ
            self.session = {"refreshToken": SUNWIN_REFRESH_TOKEN, "expireIn": 0}

    def _save(self):
        try:
            tmp = SUNWIN_SESSION_FILE + ".tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(self.session, f, ensure_ascii=False)
            os.replace(tmp, SUNWIN_SESSION_FILE)
        except Exception as e:  # noqa: BLE001
            _sun_log(f"khong luu duoc phien: {type(e).__name__}")

    # ---- truy cập an toàn --------------------------------------------------
    def usable_session(self):
        """Phiên có đủ info + signature + wsToken để bắt tay WebSocket, hoặc None."""
        with self._lock:
            s = self.session
            if s and s.get("info") and s.get("signature") and s.get("wsToken"):
                return dict(s)
            return None

    def seconds_left(self):
        with self._lock:
            s = self.session
            if not s or not s.get("signature"):
                return -1
            return s.get("expireIn", 0) / 1000 - time.time()

    # ---- gọi API (giống hệt cách web gọi) ------------------------------------
    def _get_json(self, url, token="", need_ok=True):
        headers = {
            "Origin": SUNWIN_AUTH_ORIGIN,
            "Referer": SUNWIN_AUTH_ORIGIN + "/",
            "User-Agent": SUN_WS_UA,
            "Accept": "application/json",
        }
        if token:
            headers["Authorization"] = token  # web gửi token trần, không có "Bearer"
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                body = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"HTTP {e.code}") from None          # không đưa URL (có refreshToken) vào thông báo lỗi
        except urllib.error.URLError as e:
            raise RuntimeError(f"khong goi duoc API dang nhap ({getattr(e, 'reason', e)})") from None
        if not isinstance(body, dict):
            raise RuntimeError("API dang nhap tra du lieu la")
        status = body.get("status")
        if status == 500 or (need_ok and status != 0):
            msg = str(body.get("message") or (body.get("data") or {}).get("message") or "")[:120]
            raise RuntimeError(f"server tra status={status} {msg}".strip())
        return body

    def _id_url(self):
        """IDdomainURL: lấy từ biến môi trường, hoặc tự tìm như web (distributor -> acs)."""
        if SUNWIN_AUTH_URL:
            return SUNWIN_AUTH_URL
        if self._id_url_cache:
            return self._id_url_cache
        host = SUNWIN_HOST_DOMAIN if SUNWIN_HOST_DOMAIN.endswith("/") else SUNWIN_HOST_DOMAIN + "/"
        dist = self._get_json(
            f"{host}distributor?command=regdis&bundle={SUNWIN_BUNDLE_ID}&appName={SUNWIN_APP_NAME}",
            need_ok=False,
        )
        d = dist.get("data") or {}
        dist_id, app_id = d.get("distId"), d.get("applicationId")
        if not (dist_id and app_id):
            raise RuntimeError("distributor khong tra distId/applicationId")
        acs = self._get_json(
            f"{host}acs?command=get-bid&distId={urllib.parse.quote(str(dist_id), safe='')}"
            f"&versionId={SUNWIN_CONFIG_VERSION}&platformId={SUNWIN_PLATFORM_ID}"
            f"&appId={urllib.parse.quote(str(app_id), safe='')}",
            need_ok=False,
        )
        url = (((acs.get("data") or {}).get("config") or {}).get("services") or {}).get("id")
        if not url:
            raise RuntimeError("acs khong tra config.services.id")
        self._id_url_cache = url
        _sun_log("da tim duoc dia chi API dang nhap")
        return url

    def _refresh_access(self, refresh_token, old_access=""):
        """refreshToken -> accessToken mới (web: ?command=refreshToken&refreshToken=...)."""
        url = f"{self._id_url()}?command=refreshToken&refreshToken={urllib.parse.quote(refresh_token, safe='')}"
        access = (self._get_json(url, old_access).get("data") or {}).get("accessToken")
        if not access:
            raise RuntimeError("refreshToken khong tra accessToken")
        return access

    def _fetch_session(self, access_token, refresh_token):
        """accessToken -> info + signature + wsToken (web: /?command=loginAccessToken)."""
        body = self._get_json(f"{self._id_url()}/?command=loginAccessToken", access_token)
        data = body.get("data") or {}
        info, signature = data.get("info"), data.get("signature")
        ws_token = data.get("wsToken") or (info or {}).get("wsToken")
        if not (info and signature and ws_token):
            raise RuntimeError("loginAccessToken thieu info/signature/wsToken")
        expire = int(data.get("expireIn") or 0) or _sun_ms() + 55 * 60 * 1000
        return {
            "accessToken": data.get("accessToken") or access_token,
            "refreshToken": data.get("refreshToken") or info.get("refreshToken") or refresh_token,
            "wsToken": ws_token,
            "signature": signature,
            "info": info,          # giữ nguyên thứ tự key của server
            "expireIn": expire,
            "saved_at": _sun_ms(),
        }

    def _accept(self, new, method):
        with self._lock:
            self.session = new
            self.last_error = None
            self.last_renew_ts = time.time()
            self.last_method = method
            self.renew_count += 1
        self._save()
        mins = max(0, int(self.seconds_left() // 60))
        _sun_log(f"da lay token moi bang {method}, het han sau ~{mins} phut")

    # ---- đổi token: refreshToken trước, tk/mk sau --------------------------
    def renew(self):
        with self._op_lock:
            errors = []
            with self._lock:
                cur = dict(self.session or {})
            refresh_token = cur.get("refreshToken")
            if refresh_token:
                try:
                    access = self._refresh_access(refresh_token, cur.get("accessToken") or "")
                    self._accept(self._fetch_session(access, refresh_token), "refreshToken")
                    return
                except Exception as e:  # noqa: BLE001
                    self._id_url_cache = None  # lần sau tìm lại địa chỉ API
                    errors.append(f"refresh: {e}")
            else:
                errors.append("chua co refreshToken (dat SUNWIN_REFRESH_TOKEN)")
            if SUNWIN_USERNAME and SUNWIN_PASSWORD:
                try:
                    tokens = sun_login_with_password(SUNWIN_USERNAME, SUNWIN_PASSWORD)
                    self._accept(
                        self._fetch_session(tokens["accessToken"], tokens.get("refreshToken")),
                        "tai khoan/mat khau",
                    )
                    return
                except SunAuthNotReady as e:
                    errors.append(str(e))
                except Exception as e:  # noqa: BLE001
                    errors.append(f"login: {e}")
            raise RuntimeError("; ".join(errors))

    def request_renew(self):
        if not self.enabled:
            return False
        self.force.set()
        self.wake.set()
        return True

    # ---- vòng lặp nền ------------------------------------------------------
    def loop(self):
        backoff = 0
        while True:
            wait = 30
            try:
                forced = self.force.is_set()
                left = self.seconds_left()
                recent = (
                    self.last_renew_ts is not None
                    and time.time() - self.last_renew_ts < SUN_MIN_RENEW_GAP
                )
                if (forced or left < SUN_REFRESH_MARGIN) and not (recent and not forced):
                    self.renew()
                    self.force.clear()
                    backoff = 0
                    if SUN_RECONNECT_AFTER_RENEW:
                        self.feed.reconnect()  # kết nối lại bằng token mới
                    left = self.seconds_left()
                wait = max(10, min(left - SUN_REFRESH_MARGIN, 300))
            except Exception as e:  # noqa: BLE001
                msg = _sun_redact(e)[:240]
                if msg != self.last_error:
                    _sun_log(f"auto-login loi: {msg}")
                self.last_error = msg
                backoff = min(max(backoff * 2, 30), 600)
                wait = backoff
            self.wake.wait(timeout=wait)
            self.wake.clear()

    def status(self):
        left = self.seconds_left()
        with self._lock:
            return {
                "bat": self.enabled,
                "co_phien": self.usable_session() is not None,
                "het_han_sau_giay": int(left) if left >= 0 else None,
                "cach_dang_nhap_cuoi": self.last_method,
                "doi_token_cuoi": (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_renew_ts)) if self.last_renew_ts else None),
                "so_lan_doi_token": self.renew_count,
                "loi": self.last_error,
                "che_do_token_url": SUN_WS_TOKEN_MODE,
            }


class SunFeed:
    """WebSocket Sun.Win -> bộ đệm các phiên mới nhận được. refresh() lấy bộ đệm (drain) rồi gộp vào lịch sử SUN (hist_update).
    cmd 1008 = phiên mới (sid) · cmd 1003 + gBB = kết quả (d1, d2, d3) của phiên đang giữ."""

    def __init__(self):
        self._lock = threading.Lock()
        self._start_lock = threading.Lock()
        self._pending = {}              # phien -> record, chờ refresh() nhét vào lịch sử
        self.current_sid = None         # phiên mới nhất vừa báo (cmd 1008), chờ kết quả
        self.last_result_sid = None     # phiên của kết quả gần nhất (chống ghi trùng)
        self.got_total = 0              # số kết quả nhận được từ lúc server chạy
        self.last_result_ts = None
        self.ws_lib = None              # module websocket (nạp lười để thiếu thư viện thì server vẫn chạy)
        self.ws_app = None
        self.connected = False
        self.last_msg_time = 0.0        # lần cuối nhận dữ liệu ván (cmd 1003/1008)
        self.conn_started = 0.0         # lúc mở kết nối hiện tại
        self.conn_got_msg = False       # kết nối hiện tại đã nhận dữ liệu ván chưa
        self.last_error = None
        self.url_flip = False           # đảo kiểu token trên URL khi kết nối liên tục thất bại
        self.started = False
        self.auth = SunAuth(self)

    # ---- khởi động -----------------------------------------------------------
    def start(self):
        with self._start_lock:
            if self.started:
                return
            self.started = True
        if not SUNWIN_ENABLED:
            _sun_log("nguon SUN dang TAT (SUNWIN_ENABLED=0) -> khong ket noi WebSocket")
            return
        try:
            import websocket  # pip install websocket-client
        except ImportError:
            _sun_log("THIEU thu vien websocket-client -> chay: pip install websocket-client roi khoi dong lai server")
            return
        self.ws_lib = websocket
        if self.auth.enabled:
            _sun_log("auto-login: BAT")
            threading.Thread(target=self.auth.loop, daemon=True, name="sun-auth").start()
        else:
            _sun_log("auto-login: TAT (SUNWIN_AUTO_LOGIN=0) -> dung token co dinh")
        _sun_log("dang ket noi WebSocket Sun.Win...")
        threading.Thread(target=self._ws_loop, daemon=True, name="sun-ws").start()
        threading.Thread(target=self._watchdog_loop, daemon=True, name="sun-watchdog").start()

    # ---- bộ đệm phiên mới ----------------------------------------------------
    def drain(self):
        """Lấy (và xoá) các phiên mới nhận được, cũ -> mới."""
        with self._lock:
            recs = [self._pending[k] for k in sorted(self._pending)]
            self._pending.clear()
        return recs

    def requeue(self, recs):
        """Trả lại bộ đệm nếu gộp vào lịch sử bị lỗi (không mất phiên)."""
        with self._lock:
            for r in recs:
                self._pending.setdefault(r["phien"], r)

    def problem(self):
        """None = nguồn đang khoẻ. Ngược lại: câu ngắn mô tả vì sao dữ liệu có thể chưa mới (vào _state['error'] -> cờ stale)."""
        if not SUNWIN_ENABLED:
            return "nguon SUN dang tat (SUNWIN_ENABLED=0)"
        if self.ws_lib is None:
            return "server thieu thu vien websocket-client (pip install websocket-client)"
        if not self.connected:
            return "WebSocket Sun.Win chua ket noi"      # câu chung: chi tiết lỗi (đăng nhập / WS) CHỈ nằm ở /api/admin/health -> nguon_sun, đã xoá token
        idle = time.time() - max(self.last_msg_time, self.conn_started)
        if idle > SUN_STALE_AFTER:
            return f"WebSocket Sun.Win dang mo nhung {int(idle)}s khong co du lieu van"
        if not self.got_total:
            return "dang cho ket qua van dau tien tu Sun.Win"
        return None

    def status(self):
        with self._lock:
            cho = len(self._pending)
        return {
            "bat": SUNWIN_ENABLED,
            "thu_vien_ws": self.ws_lib is not None,
            "ket_noi": bool(self.connected),
            "phien_dang_cho": self.current_sid,
            "so_van_nhan": self.got_total,
            "van_cuoi_cach_day_giay": (int(time.time() - self.last_result_ts) if self.last_result_ts else None),
            "cho_nap_lich_su": cho,
            "loi_ws": self.last_error,
            "dang_nhap": self.auth.status(),
        }

    # ---- thông tin kết nối ---------------------------------------------------
    def _use_fresh_url_token(self, has_session):
        if not has_session:
            return False
        if SUN_WS_TOKEN_MODE == "fresh":
            return True
        if SUN_WS_TOKEN_MODE == "static":
            return False
        return not self.url_flip  # auto: ưu tiên wsToken mới, lỗi liên tục thì đảo

    def _credentials(self):
        """(url, messages) dùng cho lần kết nối tới: phiên mới nhất, hoặc cấu hình cố định."""
        session = self.auth.usable_session()
        if session:
            info = session["info"]
            username = info.get("username") or SUN_STATIC_USERNAME
            info_str = json.dumps(info, separators=(",", ":"), ensure_ascii=False)
            signature = session["signature"]
            if self._use_fresh_url_token(True):
                url = f"{SUN_WS_BASE_URL}?token={session['wsToken']}"
            else:
                url = SUN_WS_URL
        else:
            username, info_str, signature, url = SUN_STATIC_USERNAME, SUNWIN_INFO, SUNWIN_SIGNATURE, SUN_WS_URL
        messages = [
            [1, "MiniGame", username, "WangLin", {"info": info_str, "signature": signature}],
            [6, "MiniGame", "taixiuPlugin", {"cmd": 1005}],
            [6, "MiniGame", "lobbyPlugin", {"cmd": 10001}],
        ]
        return url, messages

    def reconnect(self):
        """Đóng kết nối hiện tại; _ws_loop sẽ tự mở lại bằng thông tin mới nhất."""
        app_ = self.ws_app
        if app_ is not None:
            try:
                app_.close()
            except Exception:  # noqa: BLE001
                pass

    # ---- callback WebSocket --------------------------------------------------
    def _on_open(self, ws, messages):
        self.connected = True
        self.conn_started = time.time()
        _sun_log("WebSocket da ket noi toi Sun.Win")

        def send_initial():
            for i, msg in enumerate(messages):
                if i:
                    time.sleep(SUN_SEND_GAP)
                try:
                    if ws.sock and ws.sock.connected:
                        ws.send(json.dumps(msg, separators=(",", ":"), ensure_ascii=False))
                except Exception as e:  # noqa: BLE001
                    _sun_log(f"loi gui message khoi tao: {type(e).__name__}")
                    return

        threading.Thread(target=send_initial, daemon=True, name="sun-init").start()

    def _on_message(self, ws, message):
        try:
            data = json.loads(message)
            if not isinstance(data, list) or len(data) < 2 or not isinstance(data[1], dict):
                return
            payload = data[1]
            cmd, sid = payload.get("cmd"), payload.get("sid")
            d1, d2, d3, gbb = payload.get("d1"), payload.get("d2"), payload.get("d3"), payload.get("gBB")

            if cmd in (1003, 1008):          # có dữ liệu ván -> kết nối đang sống tốt
                self.last_msg_time = time.time()
                self.conn_got_msg = True

            if cmd == 1008 and sid:          # phiên mới
                with self._lock:
                    self.current_sid = sid
                _sun_log(f"phien moi: {sid}")

            if cmd == 1003 and gbb:          # kết quả phiên
                if not d1 or not d2 or not d3:
                    return
                with self._lock:
                    session = self.current_sid or sid
                    if not session:
                        return               # kết quả "phát lại" lúc mới nối, chưa biết phiên -> bỏ qua
                    if session == self.last_result_sid:
                        return               # kết quả trùng của cùng một phiên
                    rec = _hit_rec(session, d1, d2, d3)       # kiểm tra xúc xắc 1..6 + chấm Tài/Xỉu (tổng >= 11 = Tài)
                    if rec is None:
                        return
                    rec["time"] = _sun_time_str()
                    self.last_result_sid = session
                    self._pending[rec["phien"]] = rec
                    self.current_sid = None
                    self.got_total += 1
                    self.last_result_ts = time.time()
                _sun_log(f"phien {rec['phien']}: {rec['d1']}-{rec['d2']}-{rec['d3']} = {rec['total']} ({rec['actual']})")
        except Exception as e:  # noqa: BLE001
            _sun_log(f"loi xu ly message: {type(e).__name__}: {e}")

    def _on_error(self, ws, error):
        self.last_error = _sun_redact(f"{type(error).__name__}: {str(error)[:300]}")[:160]
        _sun_log(f"WebSocket error: {self.last_error}")

    def _on_close(self, ws, code=None, reason=None):
        self.connected = False
        _sun_log(f"WebSocket da dong. code={code} reason={str(reason)[:80]}")

    # ---- vòng lặp nền --------------------------------------------------------
    def _ws_loop(self):
        """Tự kết nối lại; mỗi lần kết nối đều lấy token mới nhất. Lỗi liên tục thì tự đảo kiểu token trên URL (mỗi 2 lần) và ép đăng nhập lại (mỗi 3 lần)."""
        fail_streak = 0
        while True:
            self.conn_got_msg = False
            try:
                url, messages = self._credentials()
                self.ws_app = self.ws_lib.WebSocketApp(
                    url,
                    header=[f"User-Agent: {SUN_WS_UA}"],
                    on_open=lambda w, m=messages: self._on_open(w, m),
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close,
                )
                self.ws_app.run_forever(
                    origin=SUN_WS_ORIGIN,
                    ping_interval=SUN_PING_INTERVAL,
                    ping_timeout=SUN_PING_TIMEOUT,
                )
            except Exception as e:  # noqa: BLE001
                self.last_error = _sun_redact(f"{type(e).__name__}: {str(e)[:300]}")[:160]
                _sun_log(f"WebSocket crash: {self.last_error}")
            self.connected = False

            if self.conn_got_msg:                    # kết nối này có nhận dữ liệu ván
                fail_streak = 0
            else:
                fail_streak += 1
                if self.auth.enabled and fail_streak >= 2:
                    if fail_streak % 2 == 0 and self.auth.usable_session() and SUN_WS_TOKEN_MODE == "auto":
                        self.url_flip = not self.url_flip
                        _sun_log("dao kieu token tren URL websocket")
                    if fail_streak % 3 == 0:
                        _sun_log("ket noi loi lien tuc -> ep dang nhap lai")
                        self.auth.request_renew()
            time.sleep(min(SUN_RECONNECT_DELAY * (1 + fail_streak), 30))

    def _watchdog_loop(self):
        """Kết nối còn mở nhưng lâu không có dữ liệu ván (token chết âm thầm) -> reconnect."""
        while True:
            time.sleep(10)
            if self.connected and time.time() - max(self.last_msg_time, self.conn_started) > SUN_STALE_AFTER:
                _sun_log(f"{SUN_STALE_AFTER}s khong co du lieu -> ket noi lai")
                self.conn_got_msg = False            # tính là kết nối lỗi để _ws_loop leo thang
                self.reconnect()


SUN_FEED = SunFeed()


# ─── TRẠNG THÁI NỀN + NHẬN DỮ LIỆU SUN (WEBSOCKET) ──────────────────────
_state = {"result": None, "latest": None, "error": None, "updated": None, "checked": None, "polls": 0}
_state_lock = threading.Lock()
_refresh_lock = threading.Lock()
_poller_started = False


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def refresh():
    """Lấy các phiên mới Sun.Win vừa nhận qua WebSocket (SUN_FEED) -> gộp vào lịch sử; chỉ tính lại khi có phiên mới. Ném exception nếu chưa có dữ liệu nào (poller sẽ ghi lại)."""
    with _refresh_lock:
        recs = SUN_FEED.drain()
        try:
            hist = hist_update(recs)                  # gộp phiên mới vào lịch sử tích lũy (nạp file lần đầu)
        except Exception:  # noqa: BLE001 - không làm mất phiên đã nhận
            SUN_FEED.requeue(recs)
            raise
        if not hist:
            raise ValueError(SUN_FEED.problem() or "chua nhan duoc phien nao tu WebSocket Sun.Win (dang cho ket noi / dang nhap)")
        latest = hist[-1]["phien"]
        feed_err = SUN_FEED.problem()                 # None = nguồn khoẻ; còn lại = cờ stale (WS mất kết nối / im lặng / thiếu thư viện)
        with _state_lock:
            same = _state["result"] is not None and _state["latest"] == latest
        if same:
            with _state_lock:
                _state["error"] = feed_err
                _state["checked"] = _now()
            return
        res = build_result(hist)
        with _state_lock:
            _state.update(result=res, latest=latest, error=feed_err, updated=_now(), checked=_now())


def _poll_loop():
    while True:
        try:
            refresh()
        except Exception as e:  # noqa: BLE001 - giữ poller sống dù nguồn SUN lỗi
            with _state_lock:
                _state["error"] = f"{type(e).__name__}: {e}"
                _state["checked"] = _now()
        with _state_lock:
            _state["polls"] += 1
        time.sleep(POLL_SEC)


def ensure_poller():
    global _poller_started
    if _poller_started:
        return
    _poller_started = True
    SUN_FEED.start()                              # SUN: nối WebSocket Sun.Win + tự đăng nhập / đổi token (nguồn dữ liệu, thay API ngoài)
    threading.Thread(target=_poll_loop, daemon=True, name="sunviw-poller").start()
    hit_ensure_pollers()                          # HITCLUB: bật poller 2 bàn (TX thường + TX MD5)
    _ab_boot = globals().get("ab_boot")           # AUTO CƯỢC LC79: nạp phiên đã lưu (khối định nghĩa ở gần cuối file)
    if _ab_boot:
        _ab_boot()
    _ch_boot = globals().get("ch_boot")           # AUTO CHAT LC79: nạp tk + cấu hình đã lưu, nối WebSocket, chạy bộ hẹn giờ chat tự động
    if _ch_boot:
        _ch_boot()


def _acc_rows(rows, n=10):
    w = rows[:n]
    dung = sum(1 for r in w if r["dung"])
    return {"dung": dung, "sai": len(w) - dung, "tong": len(w),
            "chuoi": "".join(ICON_DUNG if r["dung"] else ICON_SAI for r in w)}      # mới -> cũ


# ─── HITCLUB (GAME 3): 2 BÀN · HTTP POLLING · MỖI BÀN MỘT FILE DATA RIÊNG ───
# Port từ hittxthuong.js / hittxmd5.js. Mỗi bàn = 1 HitTable: poller riêng + config riêng (xem CONFIG HITCLUB) + file riêng (hit15_txthuong.json / hit15_txmd5.json
# chứa lịch sử xúc xắc + các ván đã chấm). Dự đoán dùng bộ 13 logic SEQ13v6 / AF / WR của SUN qua build_result(hist, cfg, persist).
def _hit_fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": HIT_UA, "Accept": "application/json", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=UPSTREAM_TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


def _hit_rec(sid, d1, d2, d3):
    """1 phiên hợp lệ (xúc xắc 1..6) -> record như hist của SUN; không hợp lệ -> None. Tổng >= 11 = Tài (như file JS)."""
    p = _parse_int(sid)
    ds = [_parse_int(x) for x in (d1, d2, d3)]
    if p is None or None in ds or any(d < 1 or d > 6 for d in ds):
        return None
    tot = sum(ds)
    return {"phien": p, "d1": ds[0], "d2": ds[1], "d3": ds[2], "total": tot, "actual": actual_of(tot), "time": _now()}


def _hit_cmd(g):
    return _parse_int(g.get("cmd")) if isinstance(g, dict) else None


def _hit_parse_md5(tb, data):
    """TX MD5 (gid vgmn_101): mục cmd 2006 có sid + d1 d2 d3. Lấy MỌI mục hợp lệ trong payload (bản JS chỉ giữ mục cuối)."""
    out = {}
    for g in data:
        if _hit_cmd(g) == 2006:
            r = _hit_rec(g.get("sid"), g.get("d1"), g.get("d2"), g.get("d3"))
            if r:
                out[r["phien"]] = r
    return list(out.values())


def _hit_parse_thuong(tb, data):
    """TX THƯỜNG (gid vgmn_100): cmd 1008 nhả sid (nhớ lại qua các lần quét) · cmd 1003 nhả xúc xắc -> ghép sid + xúc xắc. Mỗi sid chỉ ghi 1 lần (y như file JS)."""
    for g in data:
        if _hit_cmd(g) == 1008 and g.get("sid"):
            p = _parse_int(g["sid"])
            if p is not None:
                tb.pending_sid = p
    out = {}
    for g in data:
        if _hit_cmd(g) == 1003 and g.get("d1") is not None and tb.pending_sid is not None:
            sid = tb.pending_sid
            if sid != tb.last_sid and sid not in tb.hist and sid not in out:
                r = _hit_rec(sid, g.get("d1"), g.get("d2"), g.get("d3"))
                if r:
                    out[sid] = r
                    tb.last_sid = sid
    return list(out.values())


class HitTable:
    """1 bàn HitClub: quét API nền, tích lũy lịch sử, tính dự đoán bằng config RIÊNG (self.cfg), lưu data vào file RIÊNG (self.path)."""

    def __init__(self, key, label, cfg, path, parser):
        self.key, self.label, self.cfg, self.path, self.parse = key, label, cfg, path, parser
        self.url = HIT_API_URL.replace("{GID}", cfg.GID)
        self.rlock = threading.RLock()                 # tuần tự hoá refresh()
        self.slock = threading.Lock()                  # bảo vệ self.state (giữ ngắn)
        self.state = {"result": None, "latest": None, "error": None, "updated": None, "checked": None, "polls": 0}
        self.hist = {}                                 # phien -> record xúc xắc
        self.graded = []                               # các ván đã chấm (cũ -> mới)
        self.loaded = False
        self.pending_sid = None                        # TX THƯỜNG: sid mới nhất từ cmd 1008
        self.last_sid = None
        self.started = False
        self.dbg = {}                                  # tóm tắt payload quét gần nhất (để /health chẩn đoán)

    game = "hitclub"            # giá trị trường "game" trong JSON
    kgame = "hit"               # game của KEY được phép dùng bàn này
    pending = None              # dự đoán đang chờ kết quả: {"phien": n, "du_doan": "TÀI"|"XỈU"}

    def _fetch_items(self):
        data = _hit_fetch_json(self.url)
        if not isinstance(data, dict) or data.get("status") != "OK" or not isinstance(data.get("data"), list):
            raise ValueError("API Hit tra ve khong hop le (status != OK hoac thieu data)")
        return data["data"]

    @property
    def active(self):
        return bool(HIT_ENABLED and self.cfg.ENABLED)

    # ── file data riêng của bàn ──
    def _load(self):
        if self.loaded:
            return
        self.loaded = True
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
        except Exception:  # noqa: BLE001
            return
        if not isinstance(d, dict):
            return
        for r in d.get("hist") or []:
            if isinstance(r, dict) and all(k in r for k in ("phien", "d1", "d2", "d3", "total", "actual")):
                self.hist[r["phien"]] = r
        for k in sorted(self.hist)[:-self.cfg.HIST_KEEP]:
            del self.hist[k]
        self.graded = [g for g in (d.get("graded") or []) if isinstance(g, dict) and g.get("sig") == SUN_SIG]   # bỏ ván của bộ logic khác
        if self.hist:
            self.last_sid = max(self.hist)
        pd = d.get("pending")
        if isinstance(pd, dict) and isinstance(pd.get("phien"), int):
            self.pending = pd

    def _write(self):
        try:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"ban": self.key, "gid": self.cfg.GID, "luu_luc": _now(),
                           "pending": self.pending,
                           "hist": [self.hist[k] for k in sorted(self.hist)],
                           "graded": self.graded[-self.cfg.PERSIST_KEEP:]}, f, ensure_ascii=False)
            os.replace(tmp, self.path)
        except Exception:  # noqa: BLE001
            pass

    def _graded_load(self):
        return list(self.graded)

    def _graded_save(self, graded):
        self.graded = list(graded[-self.cfg.PERSIST_KEEP:])      # ghi file 1 lần sau build_result (_write), không ghi ở đây

    # ── quét API + tính lại khi có phiên mới ──
    def refresh(self):
        with self.rlock:
            self._load()
            items = self._fetch_items()
            cmds = {}
            for g in items:
                c = _hit_cmd(g)
                if c is not None:
                    cmds[c] = cmds.get(c, 0) + 1
            self.dbg = {"so_muc": len(items), "cmd": cmds, "pending_sid": self.pending_sid}
            recs = self.parse(self, items)
            new = [r for r in recs if r["phien"] not in self.hist]
            for r in new:
                self.hist[r["phien"]] = r
            for k in sorted(self.hist)[:-self.cfg.HIST_KEEP]:
                del self.hist[k]
            if not self.hist:                           # API trả hợp lệ nhưng chưa có kết quả phiên nào
                with self.slock:
                    self.state.update(error=None, checked=_now())
                return
            hist = [self.hist[k] for k in sorted(self.hist)]
            latest = hist[-1]["phien"]
            with self.slock:
                same = self.state["result"] is not None and self.state["latest"] == latest
            if same:
                if new:                                 # chỉ lấp phiên cũ còn thiếu -> lưu lại, không tính lại
                    self._write()
                with self.slock:
                    self.state.update(error=None, checked=_now())
                return
            res = build_result(hist, self.cfg, (self._graded_load, self._graded_save))
            self.pending = {"phien": res["base"]["phien"], "du_doan": res["base"]["du_doan"]}   # dự đoán phiên kế tiếp, giữ tới khi API trả kết quả phiên đó
            self._write()                               # 1 lần ghi: lịch sử xúc xắc + ván đã chấm + dự đoán đang chờ
            with self.slock:
                self.state.update(result=res, latest=latest, error=None, updated=_now(), checked=_now())

    def wipe(self):
        """XÓA SẠCH data của bàn này (lịch sử xúc xắc + ván đã chấm + dự đoán chờ) rồi ghi file rỗng. Poller quét lại API và tích lũy lại từ đầu."""
        with self.rlock:
            self._load()
            n = len(self.hist)
            self.hist.clear()
            self.graded = []
            self.pending = None
            self.last_sid = None
            self._write()
            hist_unhide(self.key)
            with self.slock:
                self.state.update(result=None, latest=None)
            return {"phien_da_xoa": n}

    def regrade(self):
        """Nút \"Tính lại theo config\": chấm lại các ván đã lưu của bàn này bằng config HIỆN TẠI (giữ nguyên lịch sử xúc xắc + ván đã chấm)."""
        with self.rlock:
            self._load()
            if not self.graded:
                return {"so_van": 0, "doi_du_doan": 0, "truoc": {"dung": 0, "tong": 0}, "sau": {"dung": 0, "tong": 0}}
            before = list(self.graded)
            hist = [self.hist[k] for k in sorted(self.hist)]
            st = {}
            self.graded = regrade_graded(before, self.cfg, hist, st)[-self.cfg.PERSIST_KEEP:]   # số ván data đổi -> chạy lại 13 logic cho các ván cũ
            rep = _regrade_report(before, self.graded, self.cfg)
            rep.update(tinh_lai_logic=st.get("votes", 0), bo_qua_logic=st.get("bo_qua", 0), van_data=self.cfg.DATA_WIN)
            if hist:
                res = build_result(hist, self.cfg, (self._graded_load, self._graded_save))
                self.pending = {"phien": res["base"]["phien"], "du_doan": res["base"]["du_doan"]}
                with self.slock:
                    self.state.update(result=res, latest=hist[-1]["phien"], updated=_now())
            self._write()
            return rep

    def _loop(self):
        while True:
            try:
                self.refresh()
            except Exception as e:  # noqa: BLE001 - giữ poller sống dù API lỗi
                with self.slock:
                    self.state["error"] = f"{type(e).__name__}: {e}"
                    self.state["checked"] = _now()
            with self.slock:
                self.state["polls"] += 1
            time.sleep(self.cfg.POLL_SEC)

    def start(self):
        with self.slock:
            if self.started or not self.active:
                return
            self.started = True
        threading.Thread(target=self._loop, daemon=True, name=f"hit-{self.key}").start()

    def health(self):
        with self.slock:
            st = {k: self.state[k] for k in ("latest", "error", "updated", "checked", "polls")}
        c = self.cfg
        st.update(ok=st["error"] is None and st["latest"] is not None, bat=self.active, ten=self.label, gid=c.GID, file=self.path,
                  so_phien_luu=len(self.hist), so_van_cham=len(self.graded), poll_sec=c.POLL_SEC, hist_keep=c.HIST_KEEP,
                  an_den_phien=hist_hidden_upto(self.key), payload_cuoi=self.dbg, du_doan_cho_ket_qua=self.pending, config=c.as_dict())
        return st



def _lc_parse(tb, data):
    """LC MD5 + LC HŨ (nguồn tele68): {"list":[{id, resultTruyenThong, dices:[a,b,c], point}, ...]} (phiên đầu = mới nhất). Lấy MỌI phiên hợp lệ; HitTable.refresh chỉ lưu thêm phiên CHƯA có."""
    out = {}
    for g in data:
        if not isinstance(g, dict):
            continue
        d = g.get("dices")
        if not isinstance(d, (list, tuple)) or len(d) != 3:
            continue
        r = _hit_rec(g.get("id"), d[0], d[1], d[2])
        if r:
            out[r["phien"]] = r
    return list(out.values())


class LcTable(HitTable):
    """Bàn LC (LC MD5 + LC HŨ): cùng cơ chế HitTable (poller riêng · config riêng · file riêng), chỉ khác cách đọc API (list nhiều phiên) và URL nguồn riêng của từng bàn."""
    game = "lc79"
    kgame = "lc79"              # key game LC79 dùng được cả 2 bàn LC

    def __init__(self, key, label, cfg, path, parser, url):
        super().__init__(key, label, cfg, path, parser)
        self.url = url

    @property
    def active(self):
        return bool(LC_ENABLED and self.cfg.ENABLED)

    def _ref(self):
        """Referer gửi kèm khi quét nguồn (bàn con ghi đè để dùng Referer riêng)."""
        return LC_REFERER

    def _get_json(self):
        """GET nguồn của bàn rồi parse JSON. Lỗi -> RuntimeError nói rõ bàn nào + nguyên nhân (panel / admin xem được; tool khách chỉ nhận câu chung qua _pub_err, URL / token không lộ)."""
        h = {"User-Agent": HIT_UA, "Accept": "application/json", "Cache-Control": "no-cache"}
        ref = self._ref()
        if ref:
            h["Referer"] = ref
            h["Origin"] = ref.rstrip("/")
        req = urllib.request.Request(self.url, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=UPSTREAM_TIMEOUT) as r:
                raw = r.read()
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(f"{self.label}: khong ket noi duoc nguon ({type(e).__name__}: {e}) - nguon chet / bi chan mang / token hoac domain da doi") from None
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(f"{self.label}: nguon tra ve khong phai JSON ({type(e).__name__}) - token co the da het han") from None

    def _fetch_items(self):
        data = self._get_json()
        lst = data.get("list") if isinstance(data, dict) else data
        if not isinstance(lst, list):
            raise ValueError(f"API {self.label} ({self.key}) tra ve khong hop le (thieu 'list') - kiem tra token at= trong URL nguon cua ban nay")
        return lst


class BvTable(LcTable):
    """Bàn BETVIP (MD5 + Hũ): nguồn cùng định dạng list với LC nên dùng lại LcTable (poller riêng · config riêng · file riêng), chỉ khác game / key game / cờ bật tắt / Referer."""
    game = "betvip"
    kgame = "betvip"            # key game BetVip dùng được cả 2 bàn BetVip (và CHỈ key BetVip)

    @property
    def active(self):
        return bool(BV_ENABLED and self.cfg.ENABLED)

    def _ref(self):
        return BV_REFERER


def _mx_parse(tb, data):
    """MAX789 MD5 + HŨ: mảng JSON [{"SessionId", "FirstDice", "SecondDice", "ThirdDice", "DiceSum", "BetSide", "CreatedDate"}, ...] (phiên đầu = mới nhất). Chỉ lấy SessionId + 3 xúc xắc; Tài/Xỉu tự tính theo tổng (>= 11 = Tài). HitTable.refresh chỉ lưu thêm phiên CHƯA có."""
    out = {}
    for g in data:
        if not isinstance(g, dict):
            continue
        r = _hit_rec(g.get("SessionId"), g.get("FirstDice"), g.get("SecondDice"), g.get("ThirdDice"))
        if r:
            out[r["phien"]] = r
    return list(out.values())


class MxTable(LcTable):
    """Bàn MAX789 (MD5 + Hũ): cùng cơ chế LcTable (poller riêng · config riêng · file riêng), khác tên trường (_mx_parse) / game / key game / cờ bật tắt / Referer / thông báo lỗi token."""
    game = "max789"
    kgame = "max789"            # key game Max789 dùng được cả 2 bàn Max789 (và CHỈ key Max789)

    @property
    def active(self):
        return bool(MX_ENABLED and self.cfg.ENABLED)

    def _ref(self):
        return MX_REFERER

    def _fetch_items(self):
        data = self._get_json()
        lst = data
        if isinstance(data, dict):                       # phòng khi nguồn bọc list trong object
            lst = data.get("list") or data.get("data") or data.get("Data")
        if not isinstance(lst, list):
            raise ValueError(f"API {self.label} ({self.key}) tra ve khong hop le (khong phai mang phien) - access_token co the da het han, lay token moi dat vao MX_ACCESS_TOKEN")
        return lst


HIT_TABLES = {
    "hittxthuong": HitTable("hittxthuong", "TX Thường", HIT_TXTHUONG_CFG, HIT_TXTHUONG_PATH, _hit_parse_thuong),
    "hittxmd5": HitTable("hittxmd5", "TX MD5", HIT_TXMD5_CFG, HIT_TXMD5_PATH, _hit_parse_md5),
    "lcmd5": LcTable("lcmd5", "LC MD5", LC_MD5_CFG, LC_MD5_PATH, _lc_parse, LC_MD5_API_URL),
    "lchu": LcTable("lchu", "LC Hũ", LC_HU_CFG, LC_HU_PATH, _lc_parse, LC_HU_API_URL),
    "betvipmd5": BvTable("betvipmd5", "BetVip MD5", BV_MD5_CFG, BV_MD5_PATH, _lc_parse, BV_MD5_API_URL),
    "betviphu": BvTable("betviphu", "BetVip Hũ", BV_HU_CFG, BV_HU_PATH, _lc_parse, BV_HU_API_URL),
    "max789md5": MxTable("max789md5", "Max789 MD5", MX_MD5_CFG, MX_MD5_PATH, _mx_parse, MX_MD5_API_URL),
    "max789hu": MxTable("max789hu", "Max789 Hũ", MX_HU_CFG, MX_HU_PATH, _mx_parse, MX_HU_API_URL),
}
BV_TABLE_KEYS = tuple(k for k, tb in HIT_TABLES.items() if tb.kgame == "betvip")
MX_TABLE_KEYS = tuple(k for k, tb in HIT_TABLES.items() if tb.kgame == "max789")


def hit_ensure_pollers():
    for tb in HIT_TABLES.values():
        tb.start()


# ─── XÓA LỊCH SỬ DỰ ĐOÁN (chỉ ẩn phần hiển thị — xem khối CONFIG XÓA LỊCH SỬ) ───
_hc_lock = threading.Lock()
_hc = {"loaded": False, "d": {"sun": {"den": 0, "luc": None},
                              "hittxthuong": {"den": 0, "luc": None}, "hittxmd5": {"den": 0, "luc": None},
                              "lcmd5": {"den": 0, "luc": None}, "lchu": {"den": 0, "luc": None},
                              "betvipmd5": {"den": 0, "luc": None}, "betviphu": {"den": 0, "luc": None},
                              "max789md5": {"den": 0, "luc": None}, "max789hu": {"den": 0, "luc": None}}}


def _hc_load_locked():
    """Nạp mốc đã lưu (1 lần). Gọi trong _hc_lock."""
    if _hc["loaded"]:
        return
    _hc["loaded"] = True
    try:
        with open(HIST_CLEAR_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        for g in list(_hc["d"]):
            r = data.get(g) if isinstance(data, dict) else None
            if r is None and g == "lcmd5" and isinstance(data, dict):
                r = data.get("tele68txmd5")                      # mốc cũ của bàn Tele68 MD5 (đã đổi tên thành LC MD5)
            if isinstance(r, dict) and isinstance(r.get("den"), int) and r["den"] > 0:
                _hc["d"][g] = {"den": r["den"], "luc": r.get("luc")}
    except Exception:  # noqa: BLE001
        pass


def hist_hidden_upto(game):
    """Mốc phiên: ván có phiên <= mốc bị ẩn khỏi lịch sử hiển thị (0 = chưa xóa lần nào)."""
    with _hc_lock:
        _hc_load_locked()
        return _hc["d"][game]["den"]


def hist_clear(game, upto):
    """Đặt mốc xóa lịch sử của `game` = `upto` (chỉ tiến, không lùi). Chỉ ghi file mốc riêng — KHÔNG đụng dữ liệu nào khác. Trả mốc mới."""
    with _hc_lock:
        _hc_load_locked()
        cur = _hc["d"][game]
        if upto > cur["den"]:
            cur["den"] = int(upto)
            cur["luc"] = _now()
        try:
            tmp = HIST_CLEAR_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(_hc["d"], f, ensure_ascii=False)
            os.replace(tmp, HIST_CLEAR_PATH)
        except Exception:  # noqa: BLE001
            pass
        return cur["den"]


def hist_unhide(game):
    """Đặt lại mốc \"Xóa lịch sử\" của `game` về 0 (dùng khi XÓA SẠCH data của game để đếm lại từ đầu)."""
    with _hc_lock:
        _hc_load_locked()
        _hc["d"][game] = {"den": 0, "luc": None}
        try:
            tmp = HIST_CLEAR_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(_hc["d"], f, ensure_ascii=False)
            os.replace(tmp, HIST_CLEAR_PATH)
        except Exception:  # noqa: BLE001
            pass


def sun_wipe():
    """XÓA SẠCH data của SUN: lịch sử xúc xắc + các ván đã chấm + kết quả đang giữ. Tool nhận lại phiên mới từ WebSocket Sun.Win và tích lũy lại từ đầu."""
    global _hist_loaded
    with _refresh_lock:
        n = len(_hist_store)
        _hist_store.clear()
        _hist_loaded = True                                # không nạp lại file cũ
        for path in (HIST_PATH, PERSIST_PATH):
            try:
                os.remove(path)
            except OSError:
                pass
        hist_unhide("sun")
        with _state_lock:
            _state.update(result=None, latest=None)
        return {"phien_da_xoa": n}


# ─── PANEL HTML (/api/html) ──────────────────────────────────────────────
HWID_JS = r"""
function _hw128(s){let a=1779033703,b=3144134277,c=1013904242,d=2773480762;for(let i=0,k;i<s.length;i++){k=s.charCodeAt(i);a=b^Math.imul(a^k,597399067);b=c^Math.imul(b^k,2869860233);c=d^Math.imul(c^k,951274213);d=a^Math.imul(d^k,2716044179)}
  a=Math.imul(c^(a>>>18),597399067);b=Math.imul(d^(b>>>19),2869860233);c=Math.imul(a^(c>>>17),951274213);d=Math.imul(b^(d>>>19),2716044179);a^=(b^c^d);b^=a;c^=a;d^=a;
  return[a,b,c,d].map(x=>(x>>>0).toString(16).padStart(8,'0')).join('')}
/* HWID = mã thiết bị, KHÔNG liên quan IP / mạng. Cách làm (đổi Wi-Fi <-> 4G <-> VPN không đổi mã):
   1) Mã đã lưu (localStorage + cookie dự phòng, lưu 2 năm; mất 1 trong 2 thì tự phục hồi từ cái còn lại) được dùng TRƯỚC.
   2) Chưa có mã -> tính từ dấu vân tay PHẦN CỨNG ổn định (bỏ UA / ngôn ngữ / múi giờ / zoom / xoay màn hình / canvas là các thứ hay đổi) -> cùng máy xoá dữ liệu trình duyệt vẫn ra đúng mã cũ.
   3) HWID_ALT = mã phụ của CHÍNH máy này để server nhận ra máy khi công thức / bộ nhớ thay đổi: bình thường là mã phần cứng ổn định; máy vừa mất bộ nhớ (HWID_FRESH) thì là mã theo công thức cũ. */
const HWID_ALT=[];
let HWID_FRESH=false;
const HWID=(function(){
  const RX=/^[0-9a-f]{32}$/,n=navigator,s=screen;
  const rdLS=()=>{try{return localStorage.getItem('hwid')||''}catch(e){return ''}};
  const rdCK=()=>{try{const m=document.cookie.match(/(?:^|;\s*)hwid=([0-9a-f]{32})(?:;|$)/);return m?m[1]:''}catch(e){return ''}};
  const save=h=>{
    try{localStorage.setItem('hwid',h)}catch(e){}
    try{document.cookie='hwid='+h+'; max-age=63072000; path=/; SameSite=Lax'+(location.protocol==='https:'?'; Secure':'')}catch(e){}};
  let gpu='';
  try{const g=document.createElement('canvas').getContext('webgl');if(g){const x=g.getExtension('WEBGL_debug_renderer_info');gpu=String(x?g.getParameter(x.UNMASKED_VENDOR_WEBGL)+'|'+g.getParameter(x.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER))}}catch(e){}
  let stable='';
  try{const sp=[n.platform,n.hardwareConcurrency,n.deviceMemory,n.maxTouchPoints,Math.max(s.width,s.height)+'x'+Math.min(s.width,s.height),s.colorDepth,gpu];
    if(sp.join('').length>=12)stable=_hw128('v2||'+sp.join('||'))}catch(e){}
  let legacy='';
  try{const p=[];
    try{p.push(n.userAgent,n.platform,n.hardwareConcurrency,n.deviceMemory,n.language,n.maxTouchPoints,s.width+'x'+s.height,s.colorDepth,devicePixelRatio,Intl.DateTimeFormat().resolvedOptions().timeZone)}catch(e){}
    if(gpu)p.push(gpu);
    try{const cv=document.createElement('canvas');cv.width=220;cv.height=40;const x=cv.getContext('2d');x.textBaseline='top';x.font='14px Arial';x.fillStyle='#f60';x.fillRect(100,1,60,20);x.fillStyle='#069';x.fillText('SUNVIW hwid Cwm fjord',2,10);p.push(cv.toDataURL())}catch(e){}
    if(p.join('').length>=40)legacy=_hw128(p.join('||'))}catch(e){}
  let id=rdLS();if(!RX.test(id))id=rdCK();if(!RX.test(id))id='';
  HWID_FRESH=!id;
  if(!id)id=stable||legacy||_hw128('r'+Math.random()+Date.now()+String(n.userAgent||''));
  save(id);
  const alt=HWID_FRESH?legacy:stable;
  if(alt&&alt!==id)HWID_ALT.push(alt);
  return id})();
const HWID_HDR=Object.assign({'X-HWID':HWID},HWID_ALT.length?{'X-HWID-ALT':HWID_ALT.join(',')}:{},HWID_FRESH?{'X-HWID-FRESH':'1'}:{});
""".strip()


PANEL_HTML = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>SUNVIW · Radar Tài Xỉu</title>
<meta name="theme-color" content="#090b10">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" media="print" onload="this.media='all'">
<style>
:root{
  --bg:#090b10;
  --s1:#10131c;
  --s2:#161a26;
  --s3:#1d2232;
  --ln:rgba(255,255,255,.075);
  --ln2:rgba(255,255,255,.15);
  --tx:#f1f5f9;
  --mu:#94a3b8;
  --mu2:#64748b;
  --tai:#f97316;--tai2:#fb7185;--tai-bg:rgba(249,115,22,.13);--tai-bd:rgba(249,115,22,.34);
  --xiu:#38bdf8;--xiu2:#3b82f6;--xiu-bg:rgba(56,189,248,.13);--xiu-bd:rgba(56,189,248,.34);
  --ok:#10b981;--no:#f43f5e;--warn:#f59e0b;
  --cao:#a78bfa;--thap:#fbbf24;--ac:#e2e8f0;
  --r:18px;
  --f:"Inter","Segoe UI",system-ui,-apple-system,Roboto,sans-serif;
  --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Consolas,monospace;
  color-scheme:dark;
}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{background:var(--bg);scrollbar-color:#2b3248 transparent}
body{margin:0;min-height:100vh;color:var(--tx);font:400 14px/1.5 var(--f);font-variant-numeric:tabular-nums;overflow-x:hidden;background:var(--bg)}
button{font:inherit;color:inherit;cursor:pointer}
input{font:inherit;color:inherit}
[hidden]{display:none!important}
::selection{background:rgba(56,189,248,.28);color:#fff}
b,strong{font-weight:700}
.mu{color:var(--mu)}.tai{color:#fb923c}.xiu{color:#38bdf8}.okc{color:var(--ok)}.noc{color:var(--no)}

/* ── Subtle Ambient Backdrop (Clean, not loud) ── */
.amb{position:fixed;inset:0;z-index:-1;pointer-events:none;background:var(--bg)}
.amb i{position:absolute;inset:0;opacity:0;transition:opacity .7s ease}
.amb .n{opacity:1;background:radial-gradient(900px 440px at 50% -12%,rgba(148,163,184,.07),transparent 65%)}
.amb .t{background:radial-gradient(860px 440px at 26% -8%,rgba(249,115,22,.12),transparent 62%)}
.amb .x{background:radial-gradient(860px 440px at 26% -8%,rgba(56,189,248,.12),transparent 62%)}
body.ft .amb .t{opacity:1}
body.fx .amb .x{opacity:1}

/* ── Main Shell ── */
.shell{max-width:1320px;margin:0 auto;padding:18px 22px 56px;display:flex;flex-direction:column;gap:16px}

/* ── Top Command Header ── */
.topbar{position:sticky;top:10px;z-index:40;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;
  padding:11px 16px;border-radius:16px;background:rgba(16,19,28,.88);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);
  border:1px solid var(--ln);box-shadow:0 12px 32px -16px rgba(0,0,0,.75)}
.brand{display:flex;align-items:center;gap:11px}
.logo{width:38px;height:38px;border-radius:11px;display:grid;place-items:center;background:var(--s2);border:1px solid var(--ln2);flex:none}
.logo svg{width:24px;height:24px;display:block}
.bn b{display:block;font:800 17px/1.1 var(--f);letter-spacing:.03em;color:var(--tx)}
.bn span{display:block;font-size:11px;color:var(--mu);font-weight:500}

.top-right{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.radar-sum{display:inline-flex;align-items:center;gap:8px;padding:6px 12px;border-radius:10px;background:var(--s2);border:1px solid var(--ln);font-size:12px;font-weight:600}
.radar-sum .st-t{color:#fb923c}.radar-sum .st-x{color:#38bdf8}
.live{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border-radius:10px;background:var(--s2);border:1px solid var(--ln);font-size:12px;font-weight:500;color:var(--mu);white-space:nowrap}
.live i{width:7px;height:7px;border-radius:50%;background:var(--ok);flex:none;box-shadow:0 0 0 3px rgba(16,185,129,.18)}
.live.bad{border-color:rgba(244,63,94,.35);color:#fda4af}.live.bad i{background:var(--no);box-shadow:none}
.live.idle{border-color:rgba(245,158,11,.35);color:#fcd34d}.live.idle i{background:var(--warn);box-shadow:none}
.live em{font-style:normal;font-weight:700;color:#fff;font-size:10px;letter-spacing:.06em;padding:2px 7px;border-radius:6px;background:var(--no)}
.ip-btn{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:10px;border:1px solid var(--ln2);background:var(--s2);font-size:12px;font-weight:600;color:var(--tx);transition:background .15s,border-color .15s}
.ip-btn:hover{background:var(--s3);border-color:rgba(255,255,255,.26)}
.ip-btn.on{background:var(--tx);color:#090b10;border-color:transparent}
.dev-tag{padding:6px 10px;border-radius:10px;background:var(--s2);border:1px solid var(--ln);font:500 11px var(--mono);color:var(--mu2)}

/* ── Clean Table Selector Strip ── */
.deck{display:grid;grid-template-columns:repeat(auto-fit,minmax(122px,1fr));gap:8px}
.gcard{display:flex;flex-direction:column;gap:6px;padding:10px 12px;border-radius:13px;border:1px solid var(--ln);background:var(--s1);text-align:left;transition:background .15s,border-color .15s,transform .15s}
.gcard:hover{background:var(--s2);border-color:var(--ln2);transform:translateY(-1px)}
.gcard.on{background:var(--s2);border-color:var(--gc);box-shadow:inset 0 2px 0 0 var(--gc)}
.gc-top{display:flex;align-items:center;justify-content:space-between;gap:6px}
.gc-ic{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;font:700 10.5px var(--f);color:var(--gc);background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.07)}
.gcard.on .gc-ic{background:var(--gc);color:#090b10;border-color:transparent}
.gc-pp{font:700 10.5px var(--f);letter-spacing:.04em;padding:2px 8px;border-radius:99px;min-width:38px;text-align:center}
.gc-pp.tai{color:#fdba74;background:var(--tai-bg);border:1px solid var(--tai-bd)}
.gc-pp.xiu{color:#7dd3fc;background:var(--xiu-bg);border:1px solid var(--xiu-bd)}
.gc-pp.no{color:var(--mu2);background:rgba(255,255,255,.04)}
.gc-mid b{display:block;font:600 13px/1.2 var(--f);color:var(--tx);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gc-mid small{display:block;font-size:11px;color:var(--mu);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* ── Card & Utility ── */
.card{background:var(--s1);border:1px solid var(--ln);border-radius:var(--r);box-shadow:inset 0 1px 0 rgba(255,255,255,.04)}
.main{min-width:0}
#banner{display:flex;flex-direction:column;gap:8px;margin-bottom:14px}
#banner:empty{display:none}
.bnr{display:flex;gap:10px;align-items:center;padding:11px 15px;border-radius:13px;font-size:13px;border:1px solid var(--ln2);background:var(--s2)}
.bnr.bad{background:rgba(244,63,94,.1);border-color:rgba(244,63,94,.35);color:#fecdd3}
.bnr.warn{background:rgba(245,158,11,.1);border-color:rgba(245,158,11,.35);color:#fde68a}
.bnr button{margin-left:auto;flex:none;border:1px solid currentColor;background:none;border-radius:8px;padding:3px 11px;font-size:12px;font-weight:600;color:inherit}

.pill{display:inline-flex;align-items:center;justify-content:center;min-width:56px;padding:3px 12px;border-radius:99px;font-weight:700;font-size:12px;letter-spacing:.04em;white-space:nowrap}
.pill.tai{color:#fdba74;background:var(--tai-bg);border:1px solid var(--tai-bd)}
.pill.xiu{color:#7dd3fc;background:var(--xiu-bg);border:1px solid var(--xiu-bd)}
.bd{display:inline-flex;align-items:center;gap:5px;padding:2px 9px;border-radius:99px;font-size:11.5px;font-weight:600;color:var(--mu);background:var(--s2);border:1px solid var(--ln);white-space:nowrap}
.bd:before{content:"";width:5px;height:5px;border-radius:50%;background:currentColor}
.bd.ALL{color:#cbd5e1}
.bd.CAO{color:#c4b5fd;background:rgba(167,139,250,.11);border-color:rgba(167,139,250,.32)}
.bd.THAP{color:#fcd34d;background:rgba(251,191,36,.11);border-color:rgba(251,191,36,.32)}
.bd.flip{color:#fda4af;background:rgba(244,63,94,.12);border-color:rgba(244,63,94,.35)}
.bd.off{opacity:.55}
.bd.live2{color:#6ee7b7;background:rgba(16,185,129,.12);border-color:rgba(16,185,129,.35)}
.chips{display:flex;flex-wrap:wrap;gap:7px}
.note{font-size:12.5px;color:var(--mu);line-height:1.55}

/* ── Hero Prediction Stage ── */
.stage{display:grid;grid-template-columns:auto minmax(0,1fr) 238px;gap:28px;align-items:center;padding:26px 28px;position:relative;overflow:hidden}
.stage:before{content:"";position:absolute;inset:0;background:radial-gradient(500px 280px at 14% 50%,var(--glow,transparent),transparent 70%);pointer-events:none}
.stage.t{--c1:#f97316;--c2:#fb7185;--glow:rgba(249,115,22,.13);border-color:rgba(249,115,22,.24)}
.stage.x{--c1:#38bdf8;--c2:#3b82f6;--glow:rgba(56,189,248,.13);border-color:rgba(56,189,248,.24)}
.stage>*{position:relative}

.orb{position:relative;width:196px;height:196px;border-radius:50%;display:grid;place-items:center;flex:none}
.orb:before{content:"";position:absolute;inset:-6px;border-radius:50%;background:conic-gradient(from 0deg,var(--c1,#475569),transparent 35%,var(--c2,#64748b) 65%,transparent 90%,var(--c1,#475569));animation:spin 9s linear infinite;-webkit-mask:radial-gradient(farthest-side,transparent calc(100% - 3px),#000 calc(100% - 2px));mask:radial-gradient(farthest-side,transparent calc(100% - 3px),#000 calc(100% - 2px))}
.orb-core{position:absolute;inset:4px;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;
  background:radial-gradient(circle at 32% 24%,rgba(255,255,255,.12),transparent 42%),linear-gradient(165deg,var(--s2),#0c0f18 85%);
  border:1px solid rgba(255,255,255,.14);box-shadow:inset 0 -16px 28px rgba(0,0,0,.45),0 20px 44px -20px var(--c1,#000)}
.orb-core small{font-size:10px;letter-spacing:.26em;text-transform:uppercase;color:var(--mu);font-weight:700}
.orb-core b{font:800 clamp(38px,5vw,50px)/1 var(--f);letter-spacing:.02em;color:var(--tx)}
.stage.t .orb-core b{color:#fb923c}
.stage.x .orb-core b{color:#38bdf8}
.orb-core span{font:600 12px var(--mono);color:var(--mu);padding:2px 9px;border-radius:99px;background:rgba(255,255,255,.05)}
@keyframes spin{to{transform:rotate(360deg)}}

.eyebrow{display:flex;align-items:center;gap:10px;font-size:13px;color:var(--mu);margin-bottom:14px;flex-wrap:wrap}
.eyebrow .gtag{padding:3px 10px;border-radius:8px;background:var(--s2);border:1px solid var(--ln2);color:var(--gc,var(--tx));font-weight:700;font-size:12px}
.eyebrow b{color:var(--tx);font:700 14.5px var(--mono)}

.conf-h{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px}
.conf-h span{font-size:11.5px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--mu)}
.conf-h b{font:800 30px/1 var(--f);color:var(--tx)}
.bar{position:relative;height:10px;border-radius:99px;background:rgba(255,255,255,.07);overflow:hidden}
.bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--c1,#64748b),var(--c2,#94a3b8));transition:width .55s cubic-bezier(.2,.8,.2,1)}
.bar:after{content:"";position:absolute;left:50%;top:0;bottom:0;width:1.5px;background:rgba(255,255,255,.32)}
.bar.sm{height:6px}.bar.sm:after{display:none}
.stage .chips{margin-top:14px}
.stage .note{margin-top:9px}

.prev{padding:18px;border-radius:16px;background:var(--bg);border:1px solid var(--ln);text-align:center}
.prev>small{display:block;font-size:10.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--mu)}
.prev .dice{display:flex;justify-content:center;gap:9px;margin:13px 0 11px}
.die{width:44px;height:44px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))}
.prev .sum{font:800 30px/1 var(--f);color:var(--tx)}.prev .sum small{font-size:12px;color:var(--mu);font-weight:500;margin-right:4px}
.prev .pill{margin-top:10px}

/* ── 4 KPI Tiles ── */
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:14px}
.kpi{padding:15px 17px;display:flex;align-items:center;gap:14px;min-width:0}
.kpi .v{font:800 28px/1 var(--f);letter-spacing:-.02em}
.kpi small{display:block;font-size:11.5px;color:var(--mu);margin-top:4px;line-height:1.3}
.ring{position:relative;width:58px;height:58px;border-radius:50%;flex:none;background:conic-gradient(var(--rc,var(--ok)) calc(var(--p,0)*1%),rgba(255,255,255,.08) 0)}
.ring:before{content:"";position:absolute;inset:6px;border-radius:50%;background:var(--s1)}
.ring b{position:absolute;inset:0;display:grid;place-items:center;font-size:12.5px;font-weight:700}
.kpi .ic{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;font-size:19px;font-weight:700;flex:none}
.ic.g{background:rgba(16,185,129,.12);color:var(--ok)}.ic.r{background:rgba(244,63,94,.12);color:var(--no)}.ic.f{background:rgba(245,158,11,.12);color:var(--warn)}

/* ── Road & Sparkline ── */
.road{margin-top:14px;padding:18px 20px;display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:24px;align-items:center}
.road h3,.sec h3{margin:0 0 11px;font:600 11.5px var(--f);letter-spacing:.12em;text-transform:uppercase;color:var(--mu);display:flex;justify-content:space-between;gap:10px}
.road h3 span,.sec h3 span{letter-spacing:.01em;text-transform:none;font-weight:400}
.beads{display:flex;flex-wrap:wrap;gap:6px}
.bead{width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:11.5px;font-weight:800;color:#052e1e;transition:transform .12s}
.bead:hover{transform:scale(1.2)}
.bead.ok{background:#34d399}.bead.no{background:#fb7185;color:#fff}
.bead.m-CAO{box-shadow:0 0 0 2px var(--s1),0 0 0 3.5px var(--cao)}
.bead.m-THAP{box-shadow:0 0 0 2px var(--s1),0 0 0 3.5px var(--thap)}
.spark{width:100%;height:92px;display:block;overflow:visible}
.spk-s{display:flex;justify-content:space-between;font-size:11.5px;color:var(--mu);margin-top:6px}
.spk-s b{color:var(--tx)}

/* ── Tabs & Controls ── */
.pbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin:18px 0 4px}
.seg{display:inline-flex;gap:3px;padding:4px;border-radius:13px;background:var(--s1);border:1px solid var(--ln)}
.seg button{border:0;background:none;padding:7px 15px;border-radius:9px;color:var(--mu);font-weight:500;font-size:13px;white-space:nowrap;transition:all .15s}
.seg button:hover{color:var(--tx)}
.seg button.on{background:var(--tx);color:#090b10;font-weight:700}
.seg button em{font-style:normal;font-size:11px;margin-left:5px;opacity:.65}

.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:8px 14px;border-radius:11px;border:1px solid var(--ln2);background:var(--s2);color:var(--tx);font-size:13px;font-weight:500;transition:all .15s}
.btn:hover{border-color:rgba(255,255,255,.3);background:var(--s3)}
.btn:disabled{opacity:.5;cursor:wait}
.btn.pri{background:var(--tx);color:#090b10;border-color:transparent;font-weight:700}.btn.pri:hover{opacity:.92}
.btn.dng{color:#fda4af;border-color:rgba(244,63,94,.38);background:rgba(244,63,94,.08)}.btn.dng:hover{background:rgba(244,63,94,.16)}
.btn.dng.solid{background:var(--no);color:#fff;border-color:transparent}
.btn.sm{padding:6px 12px;font-size:12px;border-radius:9px}

.hbar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;margin:12px 0 12px}
.hbar .grp{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.hbar label{font-size:12px;color:var(--mu);margin-right:2px}
.hbar input{width:70px;padding:6px 9px;border-radius:9px;border:1px solid var(--ln2);background:var(--s1);outline:0;text-align:center;font-weight:600}
.hbar input:focus{border-color:var(--xiu)}
.cx{border:1px solid var(--ln);background:var(--s1);padding:5px 12px;border-radius:99px;font-size:12px;color:var(--mu);display:inline-flex;gap:6px;align-items:center;transition:all .15s}
.cx:hover{color:var(--tx);border-color:var(--ln2)}
.cx.on{background:var(--s3);border-color:rgba(255,255,255,.3);color:var(--tx);font-weight:600}
.cx b{font-weight:700}.cx.CAO b{color:var(--cao)}.cx.THAP b{color:var(--thap)}
.mtog{display:inline-flex;align-items:center;gap:7px;padding:5px 12px;border-radius:99px;border:1px solid var(--ln2);background:var(--s1);font-size:12px;color:var(--mu);transition:all .15s}
.mtog i{width:8px;height:8px;border-radius:50%;background:var(--mu2)}
.mtog.on{color:var(--tx);border-color:rgba(167,139,250,.45);background:rgba(167,139,250,.1)}
.mtog.on i{background:var(--cao)}

/* ── History Rows ── */
.hl{display:flex;flex-direction:column;gap:5px}
.hh,.hr{display:grid;grid-template-columns:112px minmax(0,1fr) minmax(0,1fr) 42px;gap:12px;align-items:center}
.hh{padding:2px 16px;font-size:10.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--mu2)}
.hr{padding:10px 16px 10px 18px;border-radius:13px;background:var(--s1);border:1px solid var(--ln);position:relative;overflow:hidden;transition:background .12s}
.hr:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--ok)}
.hr.no:before{background:var(--no)}
.hr:hover{background:var(--s2)}
.hr-id{font:600 13px var(--mono);color:#cbd5e1;line-height:1.35}
.hr-id span{display:flex;flex-wrap:wrap;gap:4px;margin-top:3px}
.hr-id .bd{font:600 10px var(--f);padding:1px 7px}
.hr-r{display:flex;align-items:center;gap:9px;min-width:0}
.hr-r small{color:var(--mu);font-size:12px}
.hr-k{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:14px;justify-self:end}
.hr.ok .hr-k{background:rgba(16,185,129,.14);color:var(--ok)}.hr.no .hr-k{background:rgba(244,63,94,.14);color:var(--no)}
.legend{font-size:12px;color:var(--mu2);margin-top:12px;line-height:1.6}
.empty{padding:32px 20px;text-align:center;color:var(--mu);border:1px dashed var(--ln2);border-radius:16px;background:rgba(255,255,255,.01)}

/* ── Logic Grid ── */
.vs{display:flex;gap:4px;height:36px;margin:12px 0}
.vs div{display:flex;align-items:center;padding:0 16px;font-weight:700;font-size:13px;min-width:0;white-space:nowrap;overflow:hidden;transition:flex .45s}
.vs .a{border-radius:12px 4px 4px 12px;background:linear-gradient(90deg,#ea580c,#fb923c);color:#fff}
.vs .b{border-radius:4px 12px 12px 4px;background:linear-gradient(90deg,#2563eb,#38bdf8);color:#fff;justify-content:flex-end}
.vs .a:empty,.vs .b:empty{display:none}
.callout{padding:12px 16px;border-radius:14px;background:var(--s1);border:1px solid var(--ln);display:flex;flex-direction:column;gap:5px;margin-bottom:12px}
.callout p{margin:0;font-size:12.5px;color:var(--mu);padding-left:14px;position:relative}
.callout p:before{content:"";position:absolute;left:0;top:.62em;width:5px;height:5px;border-radius:50%;background:var(--mu2)}
.lg{display:grid;grid-template-columns:repeat(auto-fill,minmax(226px,1fr));gap:10px}
.lc{padding:14px 15px;border-radius:14px;background:var(--s1);border:1px solid var(--ln);display:flex;flex-direction:column;gap:9px;transition:border-color .15s}
.lc:hover{border-color:var(--ln2)}
.lc.out{opacity:.48}
.lc-h{display:flex;justify-content:space-between;align-items:center;gap:8px}
.lc-h b{font-weight:600;font-size:13px;min-width:0;overflow:hidden;text-overflow:ellipsis}
.lc-wr{display:flex;align-items:center;gap:10px;font-size:12px;font-weight:600}
.lc-wr .bar{flex:1}.lc-wr em{font-style:normal;color:#fda4af;margin-left:4px;font-weight:600}
.lc-wr .bar i{background:#64748b}
.lc-f{display:flex;flex-wrap:wrap;gap:5px;min-height:22px;align-items:center;font-size:11.5px}
.was{text-decoration:line-through;opacity:.75}

/* ── Tools Tab ── */
.tl-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;margin-top:12px;padding:16px 18px}
.tl-head h4{margin:0;font-size:15px;font-weight:600}
.tl-head p{margin:4px 0 0;font-size:12.5px;color:var(--mu);line-height:1.55}
.tl-list{display:flex;flex-direction:column;gap:10px;margin-top:10px}
.tl{display:grid;grid-template-columns:46px minmax(0,1fr) auto;gap:15px;align-items:center;padding:16px 18px}
.tl .ti{width:46px;height:46px;border-radius:13px;display:grid;place-items:center;font-size:21px;background:var(--s2);border:1px solid var(--ln)}
.tl h5{margin:0;font-size:14.5px;font-weight:600;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.tl h5 em{font-style:normal;font-size:10.5px;font-weight:700;padding:2px 8px;border-radius:99px;background:rgba(16,185,129,.14);color:var(--ok)}
.tl p{margin:4px 0 0;font-size:12.5px;color:var(--mu);line-height:1.55}
.tl p b{color:var(--tx)}
.tl .btn{min-width:158px;padding:10px 16px;font-size:13px}
.tl.danger{border-color:rgba(244,63,94,.28)}
.tl-zone{margin:18px 4px 0;font:700 11px var(--f);letter-spacing:.09em;text-transform:uppercase;color:var(--mu)}
.tl-zone.dz{color:#fda4af}
.tl-res{margin-top:12px;padding:13px 16px;border-left:3px solid var(--ok)}
.tl-res.bad{border-left-color:var(--no)}
.tl-res b{display:block;font-size:13.5px}
.tl-res small{color:var(--mu);font-size:11.5px;font-weight:400;margin-left:6px}
.tl-res ul{margin:8px 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:3px;font-size:12.5px;color:var(--mu)}
.tl-res li b{display:inline;color:var(--tx);font-weight:600;font-size:12.5px}
.mbox input.mi{width:100%;margin:-6px 0 18px;padding:10px 14px;border-radius:11px;border:1px solid var(--ln2);background:var(--bg);color:var(--tx);outline:0;font:600 14px var(--mono);letter-spacing:.06em;text-transform:uppercase}
.mbox input.mi:focus{border-color:var(--no)}
.btn:disabled.dng.solid{opacity:.35}

/* ── IP Monitor Tab ── */
.ipstat{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.ipstat .card{padding:16px 18px}
.ipstat .v{font:800 30px/1 var(--f)}.ipstat small{display:block;color:var(--mu);font-size:12px;margin-top:6px;line-height:1.4}
.ip-games{display:flex;flex-wrap:wrap;gap:7px;align-items:center;margin-top:12px;padding:12px 16px}
.ip-games .lbl{font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--mu);margin-right:4px}
.ip-toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-top:12px}
.ip-toolbar .grp{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ip-search{padding:7px 12px;border-radius:10px;border:1px solid var(--ln2);background:var(--s1);color:var(--tx);outline:0;font-size:12.5px;min-width:200px}
.ip-search:focus{border-color:var(--xiu)}
.ipl{display:flex;flex-direction:column;gap:6px;margin-top:12px}
.ipr{display:grid;grid-template-columns:14px minmax(0,1.65fr) minmax(0,1fr) 86px;gap:14px;align-items:center;padding:12px 16px;border-radius:14px;background:var(--s1);border:1px solid var(--ln)}
.ipr.on{border-color:rgba(16,185,129,.35)}
.ipr .dot{width:9px;height:9px;border-radius:50%;background:#334155}.ipr.on .dot{background:var(--ok);box-shadow:0 0 0 3px rgba(16,185,129,.18)}
.ipr b{font:600 14px var(--mono);word-break:break-all}.ipr small{display:block;color:var(--mu);font-size:11.5px;line-height:1.45;margin-top:2px}
.ipr .rq{text-align:right;font:700 17px var(--f)}.ipr .rq small{font-weight:400}
.kbadges{display:flex;flex-wrap:wrap;gap:5px;margin-top:5px}
.kb{display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:99px;font:600 11px var(--f);border:1px solid var(--ln);background:var(--s2);color:var(--tx)}
.kb.sun{color:#fde047;border-color:rgba(253,224,71,.28)}
.kb.hit{color:#f472b6;border-color:rgba(244,114,182,.28)}
.kb.lc{color:#2dd4bf;border-color:rgba(45,212,191,.28)}
.kb.betvip{color:#60a5fa;border-color:rgba(96,165,250,.28)}
.kb.max789{color:#fb923c;border-color:rgba(251,146,60,.28)}
.kb.autolc{color:#c084fc;border-color:rgba(192,132,252,.28)}
.kb.panel{color:#94a3b8;border-color:var(--ln)}
.kb.src-key{color:#34d399;background:rgba(16,185,129,.1);border-color:rgba(16,185,129,.32)}
.kb.src-panel{color:#60a5fa;background:rgba(59,130,246,.1);border-color:rgba(59,130,246,.32)}
.kb.src-old{color:#fbbf24;background:rgba(245,158,11,.1);border-color:rgba(245,158,11,.3)}
.lock{padding:32px;text-align:center}.lock .row{display:flex;gap:10px;justify-content:center;margin-top:16px;flex-wrap:wrap}
.lock input{width:240px;max-width:100%;padding:9px 13px;border-radius:11px;border:1px solid var(--ln2);background:var(--bg);outline:0}
.lock input:focus{border-color:var(--xiu)}

/* ── Skeleton / State / Gate / Modals / Dock ── */
.sk{border-radius:12px;background:linear-gradient(100deg,rgba(255,255,255,.04) 30%,rgba(255,255,255,.09) 50%,rgba(255,255,255,.04) 70%);background-size:220% 100%;animation:sh 1.5s linear infinite}
@keyframes sh{to{background-position:-220% 0}}
.skel{display:grid;grid-template-columns:196px 1fr 220px;gap:28px;align-items:center;padding:26px 28px}
.skel .o{width:196px;height:196px;border-radius:50%}
.state{padding:52px 24px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:10px}
.state .em{font-size:38px;line-height:1}.state h3{margin:6px 0 0;font:700 19px var(--f)}.state p{margin:0;color:var(--mu);max-width:500px;font-size:13px}
.state code{display:block;margin-top:6px;padding:8px 13px;border-radius:10px;background:var(--bg);border:1px solid var(--ln);font:12px var(--mono);color:#fda4af;max-width:100%;word-break:break-word}
.spin{width:40px;height:40px;border-radius:50%;border:3px solid rgba(255,255,255,.1);border-top-color:var(--tx);animation:spin 1s linear infinite}

.dock{display:none}.dock::-webkit-scrollbar{display:none}
.gate{position:fixed;inset:0;z-index:100;display:none;place-items:center;padding:20px;background:rgba(9,11,16,.84);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}
.gate.on{display:grid}
.gbox{width:100%;max-width:400px;text-align:center;padding:32px 26px 26px;border-radius:22px;background:var(--s1);border:1px solid var(--ln2);box-shadow:0 32px 80px -24px #000}
.gic{width:76px;height:76px;margin:0 auto 18px;border-radius:50%;display:grid;place-items:center;font-size:32px;position:relative;background:var(--s2)}
.gic.scan:before,.gic.scan:after{content:"";position:absolute;inset:-5px;border-radius:50%;border:2px solid var(--xiu);opacity:0;animation:rad 2.2s ease-out infinite}
.gic.scan:after{animation-delay:1.1s}
@keyframes rad{0%{transform:scale(.82);opacity:.85}100%{transform:scale(1.4);opacity:0}}
.gbox h2{margin:0 0 8px;font:700 19px var(--f)}.gbox p{margin:0;color:var(--mu);font-size:13px;line-height:1.6}
.gcode{margin:18px 0;padding:10px 13px;border-radius:12px;background:var(--bg);border:1px solid var(--ln);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--mu)}
.gcode b{display:block;margin-top:3px;font:600 13.5px var(--mono);letter-spacing:.05em;color:var(--tx);text-transform:none}
.gbox .btn{width:100%;padding:11px}

.modal{position:fixed;inset:0;z-index:90;display:grid;place-items:center;padding:20px;background:rgba(4,5,10,.76);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.mbox{width:100%;max-width:410px;padding:24px;border-radius:20px;background:var(--s1);border:1px solid var(--ln2);box-shadow:0 32px 80px -24px #000;animation:up .2s ease-out}
.mbox h3{margin:0 0 8px;font:700 17px var(--f)}.mbox p{margin:0 0 18px;color:var(--mu);font-size:13px;line-height:1.6;white-space:pre-line}
.mbox .row{display:flex;gap:10px;justify-content:flex-end}
#toasts{position:fixed;right:20px;bottom:20px;z-index:95;display:flex;flex-direction:column;gap:8px;align-items:flex-end;pointer-events:none}
.toast{pointer-events:auto;max-width:380px;padding:12px 16px;border-radius:13px;background:var(--s2);border:1px solid var(--ln2);box-shadow:0 16px 40px -12px #000;font-size:13px;line-height:1.5;animation:up .22s ease-out;border-left:3px solid var(--ok);white-space:pre-line}
.toast.bad{border-left-color:var(--no)}
@keyframes up{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.pop>*{animation:up .28s ease-out both}

@media(max-width:1080px){
  .stage{grid-template-columns:auto minmax(0,1fr)}
  .stage .prev{grid-column:1/-1;display:flex;align-items:center;justify-content:space-between;gap:16px;text-align:left}
  .stage .prev .dice{margin:0}.stage .prev>div{display:flex;align-items:center;gap:16px}
  .kpis,.ipstat{grid-template-columns:repeat(2,minmax(0,1fr))}
  .road{grid-template-columns:1fr}
}
@media(max-width:900px){
  .shell{padding:12px 12px 104px;gap:12px}
  .topbar{position:static;padding:10px 14px}
  .dev-tag,.radar-sum{display:none}
  .deck{display:none}
  .dock{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(52px,1fr);overflow-x:auto;scrollbar-width:none;position:fixed;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:35;padding:5px;border-radius:20px;background:rgba(16,19,28,.94);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);border:1px solid var(--ln2);box-shadow:0 16px 40px -10px #000}
  .dk{position:relative;display:flex;flex-direction:column;align-items:center;gap:3px;padding:7px 2px;border:0;background:none;border-radius:14px;font-size:9.5px;font-weight:500;white-space:nowrap;color:var(--mu);min-width:0;line-height:1.1}
  .dk span{width:29px;height:29px;border-radius:9px;display:grid;place-items:center;font:700 10px var(--f);color:var(--gc);background:rgba(255,255,255,.05)}
  .dk.on{background:rgba(255,255,255,.08);color:var(--tx)}.dk.on span{background:var(--gc);color:#090b10}
  .dk i{position:absolute;top:5px;right:calc(50% - 20px);width:8px;height:8px;border-radius:50%;border:2px solid var(--s1)}
  .dk i.tai{background:var(--tai)}.dk i.xiu{background:var(--xiu)}
  #toasts{right:12px;left:12px;bottom:98px;align-items:stretch}.toast{max-width:none}
}
@media(max-width:700px){
  .stage{grid-template-columns:1fr;justify-items:center;text-align:center;padding:22px 16px;gap:20px}
  .stage .chips,.eyebrow{justify-content:center}
  .stage>div:nth-child(2){width:100%}
  .orb{width:176px;height:176px}
  .prev{width:100%}
  .skel{grid-template-columns:1fr;justify-items:center}
  .ipstat{grid-template-columns:1fr}
  .hh{display:none}
  .hh,.hr{grid-template-columns:84px minmax(0,1fr) minmax(0,1fr) 34px;gap:8px}
  .hr{padding:10px 12px 10px 14px}
  .hr-r{flex-direction:column;align-items:flex-start;gap:3px}
  .ipr{grid-template-columns:12px minmax(0,1fr) 64px}.ipr>div:nth-child(3){display:none}
  .seg button{padding:7px 12px}
  .tl{grid-template-columns:44px minmax(0,1fr);gap:12px}.tl .ti{width:44px;height:44px;font-size:19px}.tl .btn{grid-column:1/-1;width:100%}
}
@media(max-width:420px){.kpi{padding:13px 12px;gap:10px}.kpi .v{font-size:24px}.ring{width:52px;height:52px}.ring:before{inset:5px}.kpi .ic{width:38px;height:38px;font-size:17px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
</style></head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <linearGradient id="dg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffdf8"/><stop offset="1" stop-color="#dfe4f0"/></linearGradient>
</defs></svg>
<div class="amb"><i class="n"></i><i class="t"></i><i class="x"></i></div>

<div class="shell">
  <header class="topbar">
    <div class="brand">
      <div class="logo">
        <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <rect x="2.5" y="2.5" width="19" height="19" rx="5" stroke="#94a3b8" stroke-width="1.6"/>
          <circle cx="8" cy="8" r="1.8" fill="#fb923c"/><circle cx="16" cy="8" r="1.8" fill="#38bdf8"/>
          <circle cx="12" cy="12" r="2" fill="#f1f5f9"/><circle cx="8" cy="16" r="1.8" fill="#38bdf8"/><circle cx="16" cy="16" r="1.8" fill="#fb923c"/>
        </svg>
      </div>
      <div class="bn"><b>SUNVIW</b><span>Radar Tài Xỉu Live</span></div>
    </div>
    <div class="top-right">
      <div class="radar-sum" id="rsum"></div>
      <div class="live idle" id="live"><i></i><span>Đang khởi động…</span></div>
      <button class="ip-btn" id="ipbtn" data-g="ip" type="button">🌐 IP</button>
      <div class="dev-tag" id="sfoot"></div>
    </div>
  </header>

  <section class="deck" id="nav" aria-label="Chọn bàn theo dõi"></section>

  <main class="main">
    <div id="banner"></div>
    <div id="view"></div>
  </main>
</div>

<nav class="dock" id="dock"></nav>
<div id="toasts"></div>
<div class="modal" id="modal" hidden></div>
<div class="gate on" id="gate"><div class="gbox" id="gbox"><div class="gic scan"><div class="spin" style="width:32px;height:32px"></div></div><h2>Đang kiểm tra quyền truy cập…</h2><p>Chờ một chút, panel đang hỏi server về thiết bị này.</p></div></div>
<noscript><div style="position:fixed;inset:0;display:grid;place-items:center;background:#090b10;color:#fff;z-index:200;padding:20px;text-align:center">Panel cần bật JavaScript để hoạt động.</div></noscript>

<script>
/*__HWID_JS__*/
</script>
<script>
"use strict";
const HDR=(typeof HWID_HDR!=='undefined')?HWID_HDR:{};
const DEVID=(typeof HWID!=='undefined')?HWID:'unknown';
const MAXN=__MAX__,POLL=3000,POLL_BG=9000,TMO=12000;
const G=[
  {k:'sun', n:'Sun',       sn:'Sun',    s:'SU',u:'/api/predictsun',         g:'sun',        c:'#f59e0b'},
  {k:'hitt',n:'Hit Thường',sn:'Hit TT', s:'HT',u:'/api/predicthittxthuong', g:'hittxthuong',c:'#ec4899'},
  {k:'hitm',n:'Hit MD5',   sn:'Hit MD5',s:'HM',u:'/api/predicthittxmd5',    g:'hittxmd5',   c:'#a78bfa'},
  {k:'lcm', n:'LC MD5',    sn:'LC MD5', s:'LM',u:'/api/predictlcmd5',       g:'lcmd5',      c:'#2dd4bf'},
  {k:'lch', n:'LC Hũ',     sn:'LC Hũ',  s:'LH',u:'/api/predictlchu',        g:'lchu',       c:'#84cc16'},
  {k:'bvm', n:'BetVip MD5',sn:'BV MD5', s:'BM',u:'/api/predictbetvipmd5',   g:'betvipmd5',  c:'#38bdf8'},
  {k:'bvh', n:'BetVip Hũ', sn:'BV Hũ',  s:'BH',u:'/api/predictbetviphu',    g:'betviphu',   c:'#fb7185'},
  {k:'mxm', n:'Max789 MD5',sn:'MX MD5', s:'XM',u:'/api/predictmax789md5',   g:'max789md5',  c:'#fb923c'},
  {k:'mxh', n:'Max789 Hũ', sn:'MX Hũ',  s:'XH',u:'/api/predictmax789hu',    g:'max789hu',   c:'#34d399'}
];
const GM={};G.forEach(x=>GM[x.k]=x);
const IPC='#94a3b8';
const MN={ALL:'ALL',CAO:'CAO',THAP:'THẤP'},MS=['ALL','CAO','THAP'];
const MTIP={ALL:'Không chia nhóm: vote tất cả logic',CAO:'Nhóm logic WR cao đông hơn → chỉ vote nhóm CAO',THAP:'Nhóm logic WR thấp đông hơn → chỉ vote nhóm THẤP'};
const KIND_META={
  sun:{n:'SUN',cls:'sun'},
  hit:{n:'HIT',cls:'hit'},
  lc:{n:'LC',cls:'lc'},
  betvip:{n:'BETVIP',cls:'betvip'},
  max789:{n:'MAX789',cls:'max789'},
  autolc:{n:'AUTO LC',cls:'autolc'},
  panel:{n:'PANEL',cls:'panel'}
};

const $=(s,r)=>(r||document).querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cl=v=>v==='TÀI'?'tai':v==='XỈU'?'xiu':'';
const ls={g:k=>{try{return localStorage.getItem(k)}catch(e){return null}},s:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}}};
const clampN=v=>Math.max(1,Math.min(Math.floor(+v)||1,MAXN));
const pc=v=>Math.max(0,Math.min(100,+v||0));
const ago=ms=>{const s=Math.max(0,Math.round(ms/1000));return s<60?s+'s':s<3600?Math.floor(s/60)+'p':s<86400?Math.floor(s/3600)+'g':Math.floor(s/86400)+'n'};
const agoSec=s=>ago(s*1000);

const S={};G.forEach(x=>S[x.k]={d:null,err:'',t:0,fails:0,busy:false,full:false,seq:0,ctl:null});
let IPD=null,ipErr='',ipT=0,ipBusy=false,ipFilter='all',ipQ='';
let ACC=false,banned=false,accBusy=false,accFails=0,GV='';
let cur=(ls.g('g')==='ip'||GM[ls.g('g')])?ls.g('g'):'sun';
let N=clampN(ls.g('n')||__SHOW__);
let MF=MS.includes(ls.g('mf'))?ls.g('mf'):'';
let showMode=ls.g('smode')!=='0';
let pane=['hist','logic','tools'].includes(ls.g('pane'))?ls.g('pane'):'hist';
let shell='';
let TS=ls.g('ts')==='all'?'all':'one',ACTB='',TRES=null;

async function api(url,o){
  o=o||{};
  const ctl=o.ctl||new AbortController(),tm=o.timeout||TMO,to=setTimeout(()=>{ctl.__to=1;ctl.abort()},tm);
  try{
    const r=await fetch(url,{method:o.method||'GET',cache:'no-store',signal:ctl.signal,
      headers:Object.assign({},HDR,o.json?{'Content-Type':'application/json'}:{},o.headers||{}),
      body:o.json?JSON.stringify(o.json):undefined});
    let j=null;try{j=await r.json()}catch(e){}
    if(r.status===401&&ACC&&url.indexOf('/api/panel/')!==0){ACC=false;GV='';access()}
    return{status:r.status,j};
  }finally{clearTimeout(to)}
}

const LAST=new WeakMap();
function put(sel,html){
  const el=typeof sel==='string'?$(sel):sel;if(!el)return false;
  if(LAST.get(el)===html)return false;
  const a=document.activeElement;
  if(a&&el.contains(a)&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))return false;
  LAST.set(el,html);
  const y=window.scrollY;el.innerHTML=html;
  if(window.scrollY!==y)window.scrollTo(0,y);
  return true;
}
function pop(el){el=el||$('#view');if(!el)return;el.classList.remove('pop');void el.offsetWidth;el.classList.add('pop')}
function safe(fn,label){try{return fn()}catch(e){console.error(label,e);return `<div class="empty" style="margin:10px 0">⚠ Lỗi hiển thị mục “${esc(label)}”: ${esc(e&&e.message||e)}</div>`}}
let rq=0;
function paint(){if(rq)return;rq=requestAnimationFrame(()=>{rq=0;try{draw()}catch(e){console.error(e)}})}

function acc(d){
  const h=d&&d.lich_su;
  if(Array.isArray(h)){const k=h.filter(x=>x.dung).length;return{k,t:h.length,p:h.length?Math.round(k*100/h.length):null,full:true}}
  const t=d&&d.tool_dung_sai_10_van;
  if(t&&t.tong)return{k:t.dung,t:t.tong,p:Math.round(t.dung*100/t.tong),full:false};
  return{k:0,t:0,p:null,full:false};
}
const modeAcc=(h,m)=>{const r=h.filter(x=>x.che_do===m),k=r.filter(x=>x.dung).length;return{k,t:r.length,p:r.length?Math.round(k*100/r.length):null}};
function streak(h){if(!h||!h.length)return null;const f=!!h[0].dung;let n=0;for(const x of h){if(!!x.dung===f)n++;else break}return{ok:f,n}}
const P={1:[[20,20]],2:[[11,11],[29,29]],3:[[11,11],[20,20],[29,29]],4:[[11,11],[29,11],[11,29],[29,29]],5:[[11,11],[29,11],[20,20],[11,29],[29,29]],6:[[11,10],[29,10],[11,20],[29,20],[11,30],[29,30]]};
const die=n=>`<svg class="die" viewBox="0 0 40 40" aria-hidden="true"><rect x="1.5" y="1.5" width="37" height="37" rx="10" fill="url(#dg)"/><rect x="1.5" y="1.5" width="37" height="37" rx="10" fill="none" stroke="rgba(0,0,0,.18)"/>${(P[n]||[]).map(([x,y])=>`<circle cx="${x}" cy="${y}" r="${n===1?6:3.7}" fill="${n===1?'#e11d48':'#0f172a'}"/>`).join('')}</svg>`;
const bd=(c,t,tip)=>`<span class="bd ${c}"${tip?` title="${esc(tip)}"`:''}>${t}</span>`;

/* ── Navigation Deck & Mobile Dock ── */
function navHtml(dock){
  const items=G.map(g=>({k:g.k,n:g.n,sn:g.sn,s:g.s,c:g.c}));
  if(dock)items.push({k:'ip',n:'IP truy cập',sn:'IP',s:'IP',c:IPC});
  return items.map(g=>{
    const on=g.k===cur;let pred='',sub='',cls='';
    if(g.k==='ip'){
      const onl=IPD&&IPD.ok&&IPD.dang_dung;
      return `<button class="dk${on?' on':''}" data-g="ip" style="--gc:${g.c}" aria-label="IP truy cập"><span>IP</span>IP${onl?'<i class="xiu"></i>':''}</button>`;
    }
    const st=S[g.k],d=st.d,a=acc(d);cls=d?cl(d.du_doan):'';
    sub=d?(a.p===null?'Đang chờ…':`${a.p}% · ${a.t} ván`):(st.err?'Chưa có data':'Đang tải…');
    pred=d?d.du_doan:'';
    if(dock)return `<button class="dk${on?' on':''}" data-g="${g.k}" style="--gc:${g.c}" aria-label="${esc(g.n)}"><span>${g.s}</span>${esc(g.sn)}${cls?`<i class="${cls}"></i>`:''}</button>`;
    return `<button class="gcard${on?' on':''}" data-g="${g.k}" style="--gc:${g.c}">
      <div class="gc-top"><span class="gc-ic">${g.s}</span><span class="gc-pp ${cls||'no'}">${pred?(pred==='TÀI'?'TÀI':'XỈU'):'···'}</span></div>
      <div class="gc-mid"><b>${esc(g.n)}</b><small>${esc(sub)}</small></div>
    </button>`;
  }).join('');
}

/* ── Hero Stage ── */
function modeInfo(d){
  if(!d.che_do)return d.be_final?`<div class="chips">${bd('flip','Đã bẻ final')}</div>`:'';
  const m=d.che_do,w=d.wr_che_do_hien_tai,goc=d.du_doan_goc||d.du_doan;
  const parts=[bd(m,'Chế độ '+MN[m],MTIP[m]),bd(d.be_final?'flip':'off','Bẻ final '+(d.be_final?'BẬT':'TẮT'),'Bẻ final theo cấu hình hiện tại, áp dụng cho chế độ '+MN[m])];
  if(m!=='ALL'||w)parts.push(bd(d.be_che_do?'flip':'off','Bẻ chế độ '+(d.be_che_do?'BẬT':'TẮT'),'Bẻ theo WR của chế độ đang chạy'));
  const ex=w?`<div class="note">WR chế độ ${MN[w.che_do]} (${w.cua_so} ván gần nhất): ${w.wr==null?`chưa đủ ván (${w.so_van}/${w.van_toi_thieu})`:`<b>${w.dung}/${w.so_van} = ${w.wr}%</b> ${w.se_be?'&lt; '+w.nguong_be+'% → bẻ chế độ':'≥ '+w.nguong_be+'% → giữ nguyên'}`}</div>`:'';
  const seq=d.be_che_do&&d.du_doan_truoc_be_che_do?[d.du_doan_truoc_be_che_do,goc]:[goc];
  if(d.be_final)seq.push(d.du_doan);
  const how=[d.be_che_do?'bẻ chế độ':'',d.be_final?'bẻ final':''].filter(Boolean).join(' + ');
  const ch=seq.length>1?`<div class="note">Gốc ${seq.map(v=>`<b class="${cl(v)}">${esc(v)}</b>`).join(' → ')} <span>(${how})</span></div>`:'';
  return `<div class="chips">${parts.join('')}</div>${ex}${ch}`;
}
function prevHtml(d){
  if(d.phien_truoc==null)return `<div class="prev"><small>Phiên trước</small><div class="note" style="margin-top:12px">Chưa có kết quả phiên trước</div></div>`;
  const dc=Array.isArray(d.xuc_xac)?`<div class="dice">${d.xuc_xac.map(die).join('')}</div>`:'';
  return `<div class="prev"><small>Phiên trước · #${esc(d.phien_truoc)}</small>${dc}<div>${d.tong==null?'':`<span class="sum"><small>Tổng</small>${esc(d.tong)}</span>`}</div><span class="pill ${cl(d.ket_qua_truoc)}">${esc(d.ket_qua_truoc)}</span></div>`;
}
function stageHtml(g,d){
  const c=cl(d.du_doan),sd=c==='tai'?'t':c==='xiu'?'x':'',conf=d.do_tin_cay;
  return `<section class="card stage ${sd}" style="--gc:${g.c}">
    <div class="orb"><div class="orb-core"><small>Dự đoán</small><b>${esc(d.du_doan)}</b><span>#${esc(d.phien)}</span></div></div>
    <div>
      <div class="eyebrow"><span class="gtag">${esc(g.n)}</span><span>Phiên đang chờ <b>#${esc(d.phien)}</b></span></div>
      <div class="conf-h"><span>Độ tin cậy</span><b>${conf==null?'–':conf+'%'}</b></div>
      <div class="bar"><i style="width:${pc(conf)}%"></i></div>
      <div class="note" style="margin-top:8px">Trung bình WR có trọng số của các logic · xét ${esc(d.so_van_wr==null?'?':d.so_van_wr)} ván gần nhất</div>
      ${modeInfo(d)}
    </div>
    ${prevHtml(d)}
  </section>`;
}

/* ── KPIs & Road ── */
function kpiHtml(d){
  const a=acc(d),st=streak(d.lich_su);
  const rc=a.p==null?'#64748b':a.p>=55?'var(--ok)':a.p>=45?'var(--warn)':'var(--no)';
  return `<div class="card kpi"><div class="ring" style="--p:${a.p||0};--rc:${rc}"><b>${a.p==null?'–':a.p+'%'}</b></div><div><div class="v">${a.p==null?'–':a.p+'%'}</div><small>Tỉ lệ đúng<br>${a.t} ván</small></div></div>
  <div class="card kpi"><div class="ic g">✓</div><div><div class="v okc">${a.k}</div><small>Ván đúng</small></div></div>
  <div class="card kpi"><div class="ic r">✕</div><div><div class="v noc">${a.t-a.k}</div><small>Ván sai</small></div></div>
  <div class="card kpi"><div class="ic f">${st?(st.ok?'▲':'▼'):'•'}</div><div><div class="v ${st?(st.ok?'okc':'noc'):''}">${st?st.n:'–'}</div><small>${st?(st.ok?'đúng liên tiếp':'sai liên tiếp'):'Chuỗi hiện tại'}</small></div></div>`;
}
function sparkHtml(h){
  const w=10,rows=h.slice().reverse();
  if(rows.length<w+2)return '';
  const pts=[];for(let i=w-1;i<rows.length;i++){let k=0;for(let j=i-w+1;j<=i;j++)if(rows[j].dung)k++;pts.push(k*100/w)}
  const W=600,H=92,sx=W/Math.max(1,pts.length-1),y=v=>H-6-(v/100)*(H-12);
  const line=pts.map((v,i)=>(i?'L':'M')+(i*sx).toFixed(1)+' '+y(v).toFixed(1)).join(' ');
  const mn=Math.min(...pts),mx=Math.max(...pts),last=pts[pts.length-1];
  return `<div><h3>Tỉ lệ đúng trượt 10 ván<span>cũ → mới</span></h3>
  <svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><defs>
    <linearGradient id="spf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#38bdf8" stop-opacity=".22"/><stop offset="1" stop-color="#38bdf8" stop-opacity="0"/></linearGradient>
  </defs>
  <line x1="0" x2="${W}" y1="${y(50)}" y2="${y(50)}" stroke="rgba(255,255,255,.18)" stroke-dasharray="4 5" vector-effect="non-scaling-stroke"/>
  <path d="${line} L${W} ${H} L0 ${H} Z" fill="url(#spf)"/><path d="${line}" fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>
  <div class="spk-s"><span>Thấp nhất <b>${Math.round(mn)}%</b></span><span>Hiện tại <b class="${last>=50?'okc':'noc'}">${Math.round(last)}%</b></span><span>Cao nhất <b>${Math.round(mx)}%</b></span></div></div>`;
}
function roadHtml(d){
  const h=d.lich_su;
  if(!Array.isArray(h))return `<div class="card road"><div class="sk" style="height:70px"></div><div class="sk" style="height:70px"></div></div>`;
  if(!h.length)return '';
  const cap=84,beads=h.slice(0,cap).map(x=>`<span class="bead ${x.dung?'ok':'no'}${showMode&&x.che_do?' m-'+x.che_do:''}" title="#${x.phien}${showMode&&x.che_do?' · '+MN[x.che_do]:''}${showMode&&x.be_final?' · bẻ final':''}">${x.dung?'✓':'✕'}</span>`).join('');
  const sp=sparkHtml(h);
  return `<div class="card road" style="${sp?'':'grid-template-columns:1fr'}"><div><h3>Dòng ván gần đây<span>mới nhất ở đầu${h.length>cap?` · ${cap}/${h.length}`:''}</span></h3><div class="beads">${beads}</div></div>${sp}</div>`;
}

/* ── History / Logic / Tools ── */
function histBar(d){
  const h=d.lich_su;
  const pre=[10,20,50,100,300].filter(v=>v<=MAXN);
  const hm=Array.isArray(h)&&h.some(x=>x.che_do);
  let f='';
  if(hm&&showMode){
    const a=acc(d);
    f=`<button class="cx${MF===''?' on':''}" data-m=""><span>Tất cả</span><b>${a.k}/${a.t}</b></button>${MS.map(m=>{const s=modeAcc(h,m);return `<button class="cx ${m}${MF===m?' on':''}" data-m="${m}" title="${esc(MTIP[m])}"><span>${MN[m]}</span><b>${s.k}/${s.t}</b><span>${s.p==null?'–':s.p+'%'}</span>${d.che_do===m?'<span class="okc">●</span>':''}</button>`}).join('')}`;
  }
  const tog=hm?`<button class="mtog${showMode?' on':''}" data-smode="1" type="button" title="Ẩn hoặc hiện chế độ CAO/THẤP/ALL và nhãn bẻ trong lịch sử"><i></i><span>${showMode?'Đang hiện chế độ':'Đang ẩn chế độ'}</span></button>`:'';
  return `<div class="hbar"><div class="grp"><label for="n">Số ván</label>${pre.map(v=>`<button class="cx${N===v?' on':''}" data-n="${v}">${v}</button>`).join('')}<input id="n" type="number" min="1" max="${MAXN}" value="${N}" aria-label="Số ván lịch sử"></div>${(tog||f)?`<div class="grp">${tog}${f}</div>`:''}</div>`;
}
function histHtml(d){
  const h=d.lich_su;
  if(!Array.isArray(h))return `<div class="hl">${'<div class="sk" style="height:50px"></div>'.repeat(6)}</div>`;
  const hm=h.some(x=>x.che_do),hv=(showMode&&MF&&hm)?h.filter(x=>x.che_do===MF):h;
  if(!hv.length)return h.length?`<div class="empty">Không có ván nào ở chế độ ${MN[MF]||''} trong ${h.length} ván đang hiển thị — tăng số ván hoặc bấm “Tất cả”.</div>`:`<div class="empty">Chưa có ván nào được chấm.<br><span class="mu" style="font-size:12px">Tool lưu dự đoán rồi chờ kết quả phiên đó — kết quả lấy từ API của bàn.</span></div>`;
  const rows=hv.map(x=>{
    const tags=(showMode&&x.che_do)?`<span>${bd(x.che_do,MN[x.che_do],MTIP[x.che_do])}${x.be_final?bd('flip','BẺ','Final bị bẻ theo cấu hình hiện tại'):''}${x.be_che_do?bd('flip','BẺ CĐ','Bẻ theo WR chế độ'):''}</span>`:'';
    return `<div class="hr ${x.dung?'ok':'no'}"><div class="hr-id">#${esc(x.phien)}${tags}</div><div class="hr-r"><span class="pill ${cl(x.du_doan)}">${esc(x.du_doan)}</span></div><div class="hr-r"><span class="pill ${cl(x.ket_qua)}">${esc(x.ket_qua)}</span>${x.tong==null?'':`<small>tổng ${esc(x.tong)}</small>`}</div><div class="hr-k" title="${x.dung?'Đúng':'Sai'}">${x.dung?'✓':'✕'}</div></div>`}).join('');
  return `<div class="hl"><div class="hh"><span>Phiên</span><span>Dự đoán</span><span>Kết quả</span><span></span></div>${rows}</div>${(hm&&showMode)?'<div class="legend">BẺ = final bị bẻ theo cấu hình hiện tại · BẺ CĐ = bẻ theo WR chế độ · viền màu quanh dấu ✓/✕ ở “Dòng ván” = chế độ của ván.<br>Đúng/sai được tính lại theo cấu hình bẻ hiện tại · bấm một chế độ để lọc hoặc bấm “Đang hiện chế độ” để ẩn.</div>':''}`;
}
function logicHtml(d){
  const ct=d.chi_tiet,L=ct&&ct.logic;
  if(!ct)return `<div class="lg">${'<div class="sk" style="height:106px"></div>'.repeat(8)}</div>`;
  if(!L||!L.length)return `<div class="empty">Chưa có dữ liệu từng logic.</div>`;
  const A=ct.af,af=!!(A&&A.dang_dung),use=x=>af?x.af_du_doan:x.du_doan;
  const nT=L.filter(x=>use(x)==='TÀI').length,nX=L.filter(x=>use(x)==='XỈU').length;
  const notes=[];
  if(af){
    const v=A.gioi_han_vung_be,ng=A.nguong_be_logic;
    if(v&&v.bat)notes.push(`Chỉ bẻ logic khi WR trong vùng THẤP ${v.thap[0]}–${v.thap[1]}% hoặc CAO ${v.cao[0]}–${v.cao[1]}% · ngoài vùng không bẻ`);
    else if(ng)notes.push(`Bẻ logic khi WR < ${ng.thap}% hoặc > ${ng.cao}%`);
    if(A.chi_be_vao_nhom)notes.push('Chỉ logic đã bẻ mới vào nhóm CAO/THẤP, logic không bẻ = ALL');
    if(A.doi_che_do_de){const pv=A.phieu_che_do,pr=A.che_do_truoc;
      notes.push('Đổi chế độ chỉ cần ≥ '+A.phieu_doi_che_do+'/'+L.length+' phiếu'+(pv?` (phiếu: ALL ${pv.ALL} · CAO ${pv.CAO} · THẤP ${pv.THAP}${pr?' · ván trước: '+(MN[pr]||pr):''}${A.da_doi_che_do?' → ĐÃ ĐỔI':' → giữ chế độ'})`:''))}
    else if(A.can_da_so_nhom)notes.push('Nhóm CAO/THẤP cần ≥ '+A.da_so_toi_thieu+' logic (đa số), ít hơn → dùng ALL');
    if(A.ha_xuong_all)notes.push(A.doi_che_do_de?'Ván này: nhóm đang giữ hết logic → dùng ALL':'Ván này: nhóm chưa đủ đa số → ĐÃ HẠ VỀ ALL');
  }
  notes.push('WR = tỉ lệ đúng có trọng số trong '+(d.so_van_wr||'?')+' ván gần nhất'+(af?' · khi bị bẻ, “→ x%” là WR sau bẻ (100 − WR) · lá phiếu hiển thị là phiếu sau khi bẻ logic':''));
  const cards=L.map(x=>{
    const v=use(x),flipped=af&&!!x.af_be,grp=af?x.af_nhom:x.nhom,out=af&&x.af_vote===false;
    const eff=(flipped&&x.af_wr!=null)?x.af_wr:x.wr;
    return `<div class="lc${out?' out':''}"><div class="lc-h"><b title="${esc(x.ten)}">${esc(x.ten)}</b><span class="pill ${cl(v)}">${esc(v)}</span></div>
      <div class="lc-wr"><div class="bar sm"><i style="width:${pc(eff)}%"></i></div><span>${x.wr==null?'–':x.wr+'%'}${flipped&&x.af_wr!=null?`<em>→ ${x.af_wr}%</em>`:''}</span></div>
      <div class="lc-f">${flipped?bd('flip',x.af_be==='LOW'?'BẺ · WR thấp':'BẺ · WR cao','Phiếu gốc '+x.du_doan+' bị đảo ở bước 1 của AF')+`<span class="was ${cl(x.du_doan)}">gốc ${esc(x.du_doan)}</span>`:''}${grp?bd(grp,MN[grp]||grp):(af?bd('ALL','ALL','Không bẻ → mặc định chế độ ALL'):'')}${out?'<span class="mu">ngoài nhóm vote</span>':''}</div></div>`}).join('');
  return `<div class="vs"><div class="a" style="flex:${nT} 1 0">${nT?'TÀI · '+nT:''}</div><div class="b" style="flex:${nX} 1 0">${nX?'XỈU · '+nX:''}</div></div>
    <div class="callout">${notes.map(n=>`<p>${esc(n)}</p>`).join('')}</div><div class="lg">${cards}</div>`;
}
function toolsHtml(g){
  const totalG=G.length,all=TS==='all',who=all?`cả ${totalG} bàn`:g.n,B=ACTB;
  const btn=(k,cls,label)=>`<button class="btn ${cls}" data-act="${k}"${B?' disabled':''}>${B===k?'⏳ Đang chạy…':label}</button>`;
  const res=TRES?`<div class="card tl-res${TRES.bad?' bad':''}"><b>${TRES.bad?'⚠ ':'✓ '}${esc(TRES.title)}<small>lúc ${esc(TRES.time)}</small></b>${TRES.lines.length?`<ul>${TRES.lines.map(l=>`<li>${l}</li>`).join('')}</ul>`:''}</div>`:'';
  return `<div class="card tl-head"><div><h4>Công cụ áp dụng cho: ${esc(who)}</h4><p>${all?`Mỗi thao tác bên dưới sẽ chạy cho <b>tất cả ${totalG} bàn</b> cùng lúc.`:'Chỉ tác động tới bàn <b>'+esc(g.n)+'</b>. Muốn làm cho mọi bàn, chọn “Cả '+totalG+' bàn”.'}</p></div>
      <div class="seg" role="tablist"><button class="${all?'':'on'}" data-ts="one">Bàn ${esc(g.sn)}</button><button class="${all?'on':''}" data-ts="all">Cả ${totalG} bàn</button></div></div>
    ${res}
    <div class="tl-zone">An toàn — dùng thoải mái</div>
    <div class="tl-list">
      <div class="card tl"><div class="ti">🔄</div><div><h5>Tính lại đúng/sai <em>NÊN DÙNG</em></h5><p><b>Dùng khi:</b> vừa đổi config (ngưỡng AF, bẻ final, WR…) và muốn thấy kết quả mới ngay. Lịch sử vẫn giữ nguyên, chỉ chấm lại bằng config đang chạy — mất vài giây.</p></div>${btn('regrade','pri','Tính lại '+(all?totalG+' bàn':g.n))}</div>
      <div class="card tl"><div class="ti">🧹</div><div><h5>Xóa lịch sử hiển thị</h5><p><b>Dùng khi:</b> muốn bảng đúng/sai và thống kê đếm lại từ đầu. Chỉ ẩn danh sách đang hiển thị — <b>không</b> ảnh hưởng logic / WR dùng để dự đoán.</p></div>${btn('clear','','Xóa lịch sử '+(all?totalG+' bàn':g.n))}</div>
    </div>
    <div class="tl-zone dz">Nguy hiểm — không hoàn tác được</div>
    <div class="tl-list">
      <div class="card tl danger"><div class="ti">☠</div><div><h5>Xóa sạch data</h5><p><b>Dùng khi:</b> muốn làm lại từ số 0. Xóa <b>thật</b> lịch sử xúc xắc và mọi ván đã chấm của ${all?`<b>cả ${totalG} bàn</b>`:'bàn này'}; WR / AF / dự đoán đếm lại từ đầu. Cần gõ <b>XOA</b> để xác nhận.</p></div>${btn('wipe','dng','Xóa data '+(all?totalG+' bàn':g.n))}</div>
    </div>`;
}

function ensureShell(name,html){
  const v=$('#view');
  if(shell!==name){shell=name;v.innerHTML=html;pop(v)}
}
function drawGame(){
  const g=GM[cur],st=S[cur],d=st.d;
  ensureShell('game:'+cur,`<div id="v-stage"></div><div class="kpis" id="v-kpi"></div><div id="v-road"></div><div class="pbar" id="v-pbar"></div><div id="v-pbar2"></div><div id="v-body"></div>`);
  if(!d){
    if(st.err){
      put('#v-stage',`<div class="card state"><div class="em">📡</div><h3>Chưa có dữ liệu dự đoán</h3><p>Panel chưa nhận được kết quả từ bàn <b>${esc(g.n)}</b>. Nếu tool vừa khởi động, server cần vài giây để quét phiên đầu tiên — panel sẽ tự thử lại mỗi ${POLL/1000}s.</p><code>${esc(st.err)}</code><button class="btn pri" data-retry="1" style="margin-top:8px">Thử lại ngay</button></div>`);
    }else{
      put('#v-stage',`<div class="card skel"><div class="sk o"></div><div style="display:flex;flex-direction:column;gap:14px;width:100%"><div class="sk" style="height:20px;width:46%"></div><div class="sk" style="height:34px"></div><div class="sk" style="height:12px"></div><div class="sk" style="height:26px;width:62%"></div></div><div class="sk" style="height:170px;width:100%"></div></div>`);
    }
    put('#v-kpi',`${'<div class="card kpi"><div class="sk" style="height:44px;width:100%"></div></div>'.repeat(4)}`);put('#v-road','');put('#v-pbar','');put('#v-pbar2','');put('#v-body','');
    return;
  }
  put('#v-stage',safe(()=>stageHtml(g,d),'dự đoán'));
  put('#v-kpi',safe(()=>kpiHtml(d),'thống kê'));
  put('#v-road',safe(()=>roadHtml(d),'dòng ván'));
  const nh=Array.isArray(d.lich_su)?d.lich_su.length:null,nl=d.chi_tiet&&d.chi_tiet.logic?d.chi_tiet.logic.length:null;
  put('#v-pbar',`<div class="seg" role="tablist"><button class="${pane==='hist'?'on':''}" data-pane="hist">Lịch sử${nh==null?'':`<em>${nh}</em>`}</button><button class="${pane==='logic'?'on':''}" data-pane="logic">Logic${nl==null?'':`<em>${nl}</em>`}</button><button class="${pane==='tools'?'on':''}" data-pane="tools">Công cụ</button></div><button class="btn sm" data-retry="1" title="Tải lại ngay">⟳ Làm mới</button>`);
  if(pane==='hist'){put('#v-pbar2',safe(()=>histBar(d),'thanh lịch sử'));put('#v-body',safe(()=>histHtml(d),'lịch sử'))}
  else if(pane==='logic'){put('#v-pbar2','');put('#v-body',safe(()=>logicHtml(d),'logic'))}
  else{put('#v-pbar2','');put('#v-body',safe(()=>toolsHtml(g),'công cụ'))}
}

/* ── IP Monitor Tab ── */
const kindBadge=(k,v)=>{
  const m=KIND_META[k]||{n:String(k).toUpperCase(),cls:'panel'};
  return `<span class="kb ${esc(m.cls)}">${esc(m.n)} <b>${esc(v)}</b></span>`;
};
function ipHtml(){
  const d=IPD;
  if(!d)return `<div class="card state"><div class="spin"></div><h3>Đang tải danh sách IP…</h3></div>`;
  if(d.khoa)return `<div class="card lock"><div style="font-size:34px">🔒</div><h3 style="margin:8px 0 0;font:700 18px var(--f)">Cần admin key để xem danh sách IP</h3><p class="mu" style="margin:6px 0 0;font-size:13px">Nhập key một lần, trình duyệt sẽ nhớ.</p><div class="row"><input id="ak" type="password" placeholder="Admin key" autocomplete="off"><button class="btn pri" id="akb">Mở khóa</button></div></div>`;
  if(!d.ok)return `<div class="card state"><div class="em">⚠️</div><h3>Không tải được danh sách IP</h3><code>${esc(d.loi||'Lỗi không rõ')}</code><button class="btn pri" data-retry="1" style="margin-top:8px">Thử lại</button></div>`;

  const ks=d.key_stats||{};
  const totBy=d.theo_loai_tong||{};
  const order=['sun','hit','lc','betvip','max789','autolc','panel'];
  const allKinds=[...new Set([...order,...Object.keys(totBy)])].filter(k=>totBy[k]>0);
  const q=ipQ.trim().toLowerCase();
  const rows=(d.ips||[]).filter(x=>{
    if(ipFilter==='online'&&!x.dang_dung)return false;
    if(ipFilter==='key'&&!x.dang_dung_key&&!(x.theo_nguon&&x.theo_nguon.key))return false;
    if(ipFilter==='panel'&&!x.dang_dung_panel&&!(x.theo_nguon&&x.theo_nguon.panel))return false;
    if(q&&!((x.ip||'').toLowerCase().includes(q)||(x.ua||'').toLowerCase().includes(q)))return false;
    return true;
  });

  return `<div class="ipstat">
    <div class="card"><div class="v okc">${esc(d.dang_dung_key!=null?d.dang_dung_key:d.dang_dung)}</div><small>IP đang dùng Key (${esc(d.cua_so_giay)}s)<br>Tổng online: <b>${esc(d.dang_dung)}</b></small></div>
    <div class="card"><div class="v" style="color:#60a5fa">${esc(d.dang_dung_panel!=null?d.dang_dung_panel:0)}</div><small>IP đang xem Panel<br>Tổng IP đã ghi: <b>${esc(d.tong)}</b></small></div>
    <div class="card"><div class="v" style="color:#c4b5fd">${esc(ks.hoat_dong!=null?ks.hoat_dong:'–')}</div><small>Key đang hoạt động<br>${ks.chua_kich_hoat!=null?`Chưa kích hoạt: <b>${esc(ks.chua_kich_hoat)}</b> · Hết hạn: <b>${esc(ks.het_han||0)}</b>`:'Thống kê key'}</small></div>
    <div class="card"><div class="v" style="font:600 16px var(--mono);word-break:break-all;padding-top:7px">${esc(d.ban||'?')}</div><small>IP của bạn</small></div>
  </div>
  ${allKinds.length?`<div class="card ip-games"><span class="lbl">Request theo game</span>${allKinds.map(k=>kindBadge(k,totBy[k])).join('')}</div>`:''}
  <div class="ip-toolbar">
    <div class="grp">
      ${[['all','Tất cả ('+(d.ips||[]).length+')'],['online','Đang online ('+d.dang_dung+')'],['key','Có dùng Key'],['panel','Panel']].map(([k,t])=>`<button class="cx${ipFilter===k?' on':''}" data-ipf="${k}">${esc(t)}</button>`).join('')}
    </div>
    <div class="grp">
      <input class="ip-search" id="ipq" type="search" value="${esc(ipQ)}" placeholder="Tìm IP hoặc thiết bị…" aria-label="Tìm IP">
      ${d.legacy_count?`<button class="btn sm" data-ipclr="legacy" title="Xóa ${esc(d.legacy_count)} bản ghi cũ trước bản vá">🧹 Dọn ${esc(d.legacy_count)} log cũ</button>`:''}
      <button class="btn sm dng" data-ipclr="all" title="Xóa toàn bộ lịch sử IP đã lưu">🗑 Xóa log IP</button>
    </div>
  </div>
  <div class="ipl">${rows.length?rows.map(x=>{
    const kinds=Object.entries(x.theo_loai||{}).sort((a,b)=>b[1]-a[1]).map(([k,v])=>kindBadge(k,v)).join('');
    const ng=x.theo_nguon||{};
    const srcTags=(ng.key?`<span class="kb src-key">KEY · ${esc(ng.key)}</span>`:'')+(ng.panel?`<span class="kb src-panel">PANEL · ${esc(ng.panel)}</span>`:'')+(x.legacy?`<span class="kb src-old">CŨ</span>`:'');
    return `<div class="ipr${x.dang_dung?' on':''}"><span class="dot"></span><div><b title="${esc(x.ua||'')}">${esc(x.ip)}</b>${x.la_ban?' <span class="bd live2">bạn</span>':''}<div class="kbadges">${srcTags}${kinds}</div></div><div><small style="margin:0;color:${x.dang_dung?'var(--ok)':'var(--mu)'}">${x.dang_dung?(x.dang_dung_key?'● đang dùng Key':'● đang xem Panel'):'○ ngoại tuyến'}</small><small>${esc(x.gan_nhat)} · ${agoSec(x.truoc_giay)} trước<br>từ ${esc(x.lan_dau)}</small></div><div class="rq">${esc(x.so_request)}<small>request</small></div></div>`;
  }).join(''):`<div class="empty">Không có IP nào khớp bộ lọc hiện tại.</div>`}</div>`;
}
function drawIp(){
  ensureShell('ip','<div id="v-ip"></div>');
  put('#v-ip',safe(ipHtml,'danh sách IP'));
}

/* ── Status / Banner / Render Loop ── */
function bannerHtml(){
  if(!ACC)return '';
  const out=[];
  if(cur==='ip'){if(ipErr&&IPD&&IPD.ok)out.push(['bad',`Không cập nhật được danh sách IP: ${esc(ipErr)} — đang hiển thị dữ liệu cũ (${ago(Date.now()-ipT)} trước).`])}
  else{
    const st=S[cur],g=GM[cur];
    if(st.err&&st.d)out.push(['bad',`Bàn ${esc(g.n)} chưa cập nhật được: ${esc(st.err)}. Đang hiển thị dữ liệu cũ (${ago(Date.now()-st.t)} trước) — panel tự thử lại.`]);
    else if(st.d&&st.d.stale)out.push(['warn',`Nguồn dữ liệu của bàn ${esc(g.n)} đang lỗi${st.d.loi?': '+esc(st.d.loi):''} — dự đoán có thể chưa phải mới nhất.`]);
  }
  return out.map(([c,m])=>`<div class="bnr ${c}"><span>${c==='bad'?'📡':'⚠️'}</span><span>${m}</span><button data-retry="1">Thử lại</button></div>`).join('');
}
function liveTick(){
  const el=$('#live');if(!el)return;
  let cls='idle',txt='Đang chờ duyệt…',off=false;
  if(ACC){
    const st=cur==='ip'?null:S[cur];
    if(cur==='ip'){cls=ipErr&&!(IPD&&IPD.ok)?'bad':'';txt=ipT?'Cập nhật '+ago(Date.now()-ipT)+' trước':'Đang tải…'}
    else if(st.d){const bad=st.fails>=2||(st.err&&Date.now()-st.t>20000);cls=bad?'bad':'';txt=bad?'Mất kết nối · dữ liệu cũ '+ago(Date.now()-st.t):'LIVE · '+ago(Date.now()-st.t)+' trước';off=!!st.d.off_server}
    else if(st.err){cls='bad';txt='Chưa nhận được dữ liệu'}
    else{cls='idle';txt='Đang kết nối…'}
  }
  const html=`<i></i><span>${esc(txt)}</span>${off?'<em title="Bàn này đang OFF SERVER: tool ngoài không nhận được dự đoán, chỉ panel đã duyệt còn nhận">OFF SERVER</em>':''}`;
  if(el.className!=='live '+cls)el.className='live '+cls;
  if(LAST.get(el)!==html){LAST.set(el,html);el.innerHTML=html}
  put('#banner',bannerHtml());
}
function draw(){
  const g=cur!=='ip'?GM[cur]:null,d=g?S[cur].d:null;
  document.body.classList.toggle('ft',!!d&&d.du_doan==='TÀI');
  document.body.classList.toggle('fx',!!d&&d.du_doan==='XỈU');

  let nT=0,nX=0;G.forEach(x=>{const p=S[x.k].d&&S[x.k].d.du_doan;if(p==='TÀI')nT++;else if(p==='XỈU')nX++});
  put('#rsum',`<span class="st-t">TÀI ${nT}</span><span class="mu">·</span><span class="st-x">XỈU ${nX}</span>`);

  const ipb=$('#ipbtn');
  if(ipb){
    ipb.classList.toggle('on',cur==='ip');
    const lbl=IPD&&IPD.ok?`🌐 IP · ${IPD.dang_dung} online (${IPD.dang_dung_key||0} key)`:'🌐 IP';
    if(ipb.textContent!==lbl)ipb.textContent=lbl;
  }

  put('#nav',safe(()=>navHtml(false),'menu'));
  {const dk=$('#dock'),sx=dk?dk.scrollLeft:0;put('#dock',safe(()=>navHtml(true),'menu'));if(dk){dk.scrollLeft=sx;safe(()=>{const o=dk.querySelector('.dk.on');if(o)o.scrollIntoView({inline:'nearest',block:'nearest'})},'dock')}}
  if(cur==='ip')safe(drawIp,'IP');else safe(drawGame,'bàn');
  const t=d?`${d.du_doan} · #${d.phien} · ${g.n} — SUNVIW`:'SUNVIW · Radar Tài Xỉu';if(document.title!==t)document.title=t;
  put('#sfoot',`${esc(DEVID.slice(0,6))}…${esc(DEVID.slice(-4))}${d&&d.cap_nhat?` · ${esc(d.cap_nhat)}`:''}`);
  liveTick();
}

/* ── Polling ── */
async function pull(k,full,force){
  const st=S[k],g=GM[k];if(!g||banned)return;
  if(st.busy&&!force&&!(full&&!st.full))return;
  if(st.ctl){st.ctl.__sup=1;st.ctl.abort()}
  const my=++st.seq,ctl=new AbortController();st.ctl=ctl;st.busy=true;st.full=!!full;
  try{
    const r=await api(g.u+(full?`?hist=${N}&detail=1`:'?hist=0'),{ctl});
    if(my!==st.seq)return;
    const j=r.j;
    if(j&&j.ok!==false&&j.du_doan!=null){st.d=j;st.t=Date.now();st.err='';st.fails=0}
    else{st.err=(j&&j.loi)||('Server trả về HTTP '+r.status);st.fails++}
  }catch(e){
    if(my!==st.seq)return;
    st.err=ctl.__to?`Server phản hồi quá chậm (>${TMO/1000}s)`:'Mất kết nối tới server';st.fails++;
  }finally{if(my===st.seq){st.busy=false;st.ctl=null;paint()}}
}
async function pullIp(){
  if(ipBusy||banned)return;ipBusy=true;
  try{
    const k=ls.g('ak')||'';
    const r=await api('/api/ips',{headers:k?{'X-Admin-Key':k}:{}});
    if(r.j){IPD=r.j;ipT=Date.now();ipErr=''}
    else{ipErr='Server trả về HTTP '+r.status;if(!(IPD&&IPD.ok))IPD={ok:false,loi:ipErr}}
  }catch(e){ipErr=e&&e.name==='AbortError'?'Server phản hồi quá chậm':'Mất kết nối tới server';if(!(IPD&&IPD.ok))IPD={ok:false,loi:ipErr}}
  finally{ipBusy=false;paint()}
}
async function loop(k){
  if(banned)return;
  if(ACC&&!document.hidden)await pull(k,k===cur);
  setTimeout(()=>loop(k),k===cur?POLL:POLL_BG);
}
async function loopIp(){
  if(banned)return;
  if(ACC&&!document.hidden&&(cur==='ip'||!ipT))await pullIp();
  setTimeout(loopIp,5000);
}
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&ACC){cur==='ip'?pullIp():pull(cur,true)}});

/* ── HWID Gate ── */
function gate(st,msg){
  const key=st+'|'+(msg||''),el=$('#gate');
  if(GV===key&&el.classList.contains('on'))return;GV=key;
  const T={
    checking:['<div class="spin" style="width:32px;height:32px"></div>','scan','Đang kiểm tra quyền truy cập…','Chờ một chút, panel đang hỏi server về thiết bị này.'],
    pending:['<div class="spin" style="width:32px;height:32px"></div>','scan','Đang chờ admin duyệt','Yêu cầu truy cập của thiết bị này đã được gửi tới admin chính. Trang sẽ tự mở ngay khi được duyệt — không cần nhập key, không cần tải lại.'],
    denied:['⛔','','Thiết bị bị từ chối','Admin chính đã từ chối thiết bị này. Hãy liên hệ admin nếu cần được cấp quyền.'],
    limit:['⚠️','','Quá nhiều yêu cầu chờ duyệt','Mạng này đã gửi quá nhiều yêu cầu. Hãy nhờ admin xử lý bớt rồi bấm kiểm tra lại.'],
    error:['📡','','Chưa kết nối được',msg||'Đang thử lại…']}[st]||['⚠️','','Chưa vào được',msg||''];
  $('#gbox').innerHTML=`<div class="gic ${T[1]}">${T[0]}</div><h2>${esc(T[2])}</h2><p>${esc(T[3])}</p><div class="gcode">Mã thiết bị<b>${esc(DEVID.slice(0,8))}…${esc(DEVID.slice(-4))}</b></div><button class="btn pri" id="gre" type="button">Kiểm tra lại</button>`;
  el.classList.add('on');
}
function fake404(){
  banned=true;ACC=false;
  document.open();
  document.write('<!doctype html>\n<html lang=en>\n<title>404 Not Found</title>\n<h1>Not Found</h1>\n<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>\n');
  document.close();
}
async function access(){
  if(banned||accBusy)return;accBusy=true;
  try{
    const r=await api('/api/panel/status',{timeout:8000});
    if(r.status===404){fake404();return}
    const j=r.j||{};accFails=0;
    if(j.status==='approved'){
      if(!ACC){ACC=true;GV='';$('#gate').classList.remove('on');pull(cur,true,true);if(cur==='ip')pullIp()}
      return;
    }
    ACC=false;gate(['pending','denied','limit'].includes(j.status)?j.status:'error',j.loi||(r.j?'':'Server trả về HTTP '+r.status));
  }catch(e){
    accFails++;
    if(ACC)return;
    gate('error',ctlMsg(e));
  }finally{accBusy=false;paint()}
}
const ctlMsg=e=>e&&e.name==='AbortError'?'Server phản hồi quá chậm — đang thử lại…':'Mất kết nối tới server — đang thử lại…';

/* ── Toasts & Modal ── */
function toast(m,bad){const t=document.createElement('div');t.className='toast'+(bad?' bad':'');t.textContent=m;$('#toasts').appendChild(t);setTimeout(()=>{t.style.transition='opacity .3s';t.style.opacity='0';setTimeout(()=>t.remove(),320)},bad?6500:4800)}
function ask(o){
  return new Promise(res=>{
    const m=$('#modal');
    m.innerHTML=`<div class="mbox" role="dialog" aria-modal="true"><h3>${esc(o.title)}</h3><p>${esc(o.body)}</p>${o.type?`<input class="mi" id="mi" type="text" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Gõ ${esc(o.type)} để xác nhận" aria-label="Gõ ${esc(o.type)} để xác nhận">`:''}<div class="row"><button class="btn" data-mo="0">Hủy</button><button class="btn ${o.danger?'dng solid':'pri'}" data-mo="1"${o.type?' disabled':''}>${esc(o.ok||'Xác nhận')}</button></div></div>`;
    m.hidden=false;
    const done=v=>{m.hidden=true;m.innerHTML='';m.onclick=null;document.removeEventListener('keydown',kd);res(v)};
    const kd=e=>{if(e.key==='Escape')done(false)};
    document.addEventListener('keydown',kd);
    m.onclick=e=>{const b=e.target.closest('[data-mo]');if(b){if(b.dataset.mo==='1'&&b.disabled)return;done(b.dataset.mo==='1')}else if(e.target===m)done(false)};
    const b=m.querySelector('[data-mo="1"]'),inp=m.querySelector('#mi');
    if(inp&&b){inp.oninput=()=>{b.disabled=inp.value.trim().toUpperCase()!==String(o.type).toUpperCase()};inp.onkeydown=e=>{if(e.key==='Enter'&&!b.disabled)done(true)};inp.focus()}
    else if(b)b.focus();
  });
}

async function clearIpLog(mode){
  const isLeg=mode==='legacy';
  if(!await ask({
    title:isLeg?'Dọn bản ghi IP cũ?':'Xóa toàn bộ lịch sử IP?',
    body:isLeg?'Chỉ xóa các bản ghi IP được lưu trước bản vá (chưa xác thực key/panel).':'Xóa toàn bộ danh sách IP đã lưu trong file. Các thiết bị đang hoạt động sẽ được ghi nhận lại ngay ở request kế tiếp.',
    ok:isLeg?'Dọn log cũ':'Xóa hết',
    danger:!isLeg
  }))return;
  try{
    const k=ls.g('ak')||'';
    const r=await api('/api/ips/clear',{method:'POST',json:{mode},headers:k?{'X-Admin-Key':k}:{}});
    if(!r.j||r.j.ok===false){toast((r.j&&r.j.loi)||'Không xóa được log IP',1);return}
    toast(`Đã xóa ${r.j.da_xoa||0} bản ghi IP.`);
    pullIp();
  }catch(e){toast('Mất kết nối tới server',1)}
}

async function act(kind){
  const g=GM[cur];if(!g||ACTB)return;
  const totalG=G.length,all=TS==='all',gg=all?'all':g.g,who=all?`CẢ ${totalG} BÀN`:g.n;
  const GN={};G.forEach(x=>GN[x.g]=x.n);const nm=k=>esc(GN[k]||k);
  const run=async(url,json,tm)=>{ACTB=kind;paint();try{return await api(url,{method:'POST',json,timeout:tm})}finally{ACTB='';paint()}};
  const fin=(title,lines,bad)=>{
    TRES={title,lines:lines||[],bad:!!bad,time:new Date().toLocaleTimeString('vi-VN',{hour:'2-digit',minute:'2-digit',second:'2-digit'})};
    toast(title+(lines&&lines.length?'\n'+lines.map(l=>l.replace(/<[^>]+>/g,'')).join('\n'):''),bad);paint();
  };
  const bad=(r,def)=>{if(r.status!==401)fin((r.j&&r.j.loi)||def,[],1)};
  try{
    if(kind==='clear'){
      if(!await ask({title:'Xóa lịch sử '+who+'?',body:'Chỉ ẩn danh sách đúng/sai và số liệu thống kê đang hiển thị (từ nay đếm lại từ đầu).\nKhông xóa dữ liệu nào khác và không ảnh hưởng các logic / WR dùng để dự đoán.',ok:'Xóa lịch sử'}))return;
      const r=await run('/api/history/clear',{game:gg},30000);
      if(!r.j||r.j.ok===false){bad(r,'Không xóa được lịch sử');return}
      const da=r.j.da_xoa||{};
      fin('Đã xóa lịch sử '+who+'.',Object.keys(da).map(k=>`<b>${nm(k)}</b>: ẩn ${esc(da[k])} ván`));
    }else if(kind==='regrade'){
      if(!await ask({title:'Tính lại đúng/sai của '+who+'?',body:'Lịch sử vẫn được giữ nguyên. Tool chấm lại toàn bộ ván đã lưu bằng ngưỡng / bẻ / WR / số ván data đang chạy, không cần đợi ván mới. Nếu vừa đổi số ván data thì tool chạy lại 13 logic cho các ván đã lưu nên có thể mất vài chục giây — đợi đến khi báo xong.',ok:'Tính lại'}))return;
      const r=await run('/api/history/regrade',{game:gg},240000);
      if(!r.j||r.j.ok===false){bad(r,'Không tính lại được');return}
      const kq=r.j.ket_qua||{},ks=Object.keys(kq);
      fin('Đã chấm lại theo config hiện tại.',ks.map(k=>{const x=kq[k]||{};
        if(!x.truoc||!x.sau)return `<b>${nm(k)}</b>: xong`;
        return `<b>${nm(k)}</b>: ${esc(x.so_van)} ván · đổi dự đoán ${esc(x.doi_du_doan)} · đúng/sai ${esc(x.truoc.dung)}/${esc(x.truoc.tong)} → ${esc(x.sau.dung)}/${esc(x.sau.tong)}`+(x.tinh_lai_logic?` · chạy lại logic ${esc(x.tinh_lai_logic)} ván (data ${x.van_data?esc(x.van_data)+' ván':'không giới hạn'})`:'')}));
    }else if(kind==='wipe'){
      if(!await ask({title:'XÓA SẠCH DATA '+who+'?',body:'Xóa thật toàn bộ lịch sử xúc xắc + các ván đã chấm của '+(all?`cả ${totalG} bàn`:'bàn này')+'. WR / AF / dự đoán sẽ bắt đầu lại từ đầu.\nKHÔNG hoàn tác được.',ok:'Xóa vĩnh viễn',danger:true,type:'XOA'}))return;
      const r=await run('/api/history/wipe',{game:gg,confirm:true},60000);
      if(!r.j||r.j.ok===false){bad(r,'Không xóa được data');return}
      const da=r.j.da_xoa||{};
      fin('Đã xóa sạch data '+who+'. Tool sẽ quét lại từ đầu.',Object.keys(da).map(k=>{const x=da[k];
        return `<b>${nm(k)}</b>: đã xóa`+(x&&typeof x==='object'&&x.phien_da_xoa!=null?` ${esc(x.phien_da_xoa)} phiên`:'')}));
    }
  }catch(e){fin(e&&e.name==='AbortError'?'Server phản hồi quá chậm — thao tác có thể vẫn đang chạy, hãy làm mới sau ít giây.':'Mất kết nối tới server',[],1);return}
  if(all)G.forEach(x=>pull(x.k,true,true));else pull(cur,true,true);
}

/* ── Events ── */
function go(k){if(k===cur)return;cur=k;ls.s('g',k);shell='';paint();if(k==='ip')pullIp();else pull(k,true)}
function setN(v){N=clampN(v);ls.s('n',N);const a=document.activeElement;if(a&&a.id==='n')a.blur();paint();pull(cur,true,true)}
document.addEventListener('click',e=>{
  const t=e.target;if(!t||!t.closest)return;let b;
  if((b=t.closest('[data-g]'))){go(b.dataset.g);return}
  if((b=t.closest('[data-pane]'))){pane=b.dataset.pane;ls.s('pane',pane);pop($('#v-body'));paint();return}
  if((b=t.closest('[data-smode]'))){showMode=!showMode;ls.s('smode',showMode?'1':'0');if(!showMode){MF='';ls.s('mf','')}paint();return}
  if((b=t.closest('[data-m]'))){MF=(b.dataset.m===MF)?'':b.dataset.m;ls.s('mf',MF);paint();return}
  if((b=t.closest('[data-n]'))){setN(b.dataset.n);return}
  if((b=t.closest('[data-ts]'))){TS=b.dataset.ts==='all'?'all':'one';ls.s('ts',TS);paint();return}
  if((b=t.closest('[data-act]'))){act(b.dataset.act);return}
  if((b=t.closest('[data-ipf]'))){ipFilter=b.dataset.ipf;paint();return}
  if((b=t.closest('[data-ipclr]'))){clearIpLog(b.dataset.ipclr);return}
  if(t.closest('[data-retry]')){cur==='ip'?pullIp():pull(cur,true,true);return}
  if(t.closest('#akb')){const v=$('#ak');ls.s('ak',v?v.value.trim():'');pullIp();return}
  if(t.closest('#gre')){GV='';gate('checking');access()}
});
document.addEventListener('input',e=>{if(e.target&&e.target.id==='ipq'){ipQ=e.target.value;paint()}});
document.addEventListener('change',e=>{if(e.target&&e.target.id==='n')setN(e.target.value)});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target){if(e.target.id==='n')setN(e.target.value);else if(e.target.id==='ak'){const v=e.target.value.trim();ls.s('ak',v);pullIp()}}});

/* ── Boot ── */
draw();
access();setInterval(access,3000);setInterval(liveTick,1000);
[cur,...G.map(x=>x.k).filter(k=>k!==cur&&k!=='ip')].filter(k=>GM[k]).forEach((k,i)=>setTimeout(()=>loop(k),600+i*350));
loopIp();
</script></body></html>
"""


# ─── THEO DÕI IP TRUY CẬP (tab "IP" của panel) — xem khối CONFIG IP ──────────
_ip_lock = threading.Lock()
_ip_store = {}              # ip -> {"ip","first","last","hits","by":{loại: số request},"ua"}
_ip_state = {"loaded": False, "saved": 0.0, "dirty": False}


def ip_kind(path):
    """Loại request được tính vào danh sách IP (None = không tính: /health, /, /api/ips, /api/html shell ...)."""
    if path in ("/api/predictsun", "/api/predict"):
        return "sun"
    if path in ("/api/predicthittxthuong", "/api/predicthittxmd5"):
        return "hit"
    if path in ("/api/predictlcmd5", "/api/predictlchu", "/api/predicttele68txmd5"):
        return "lc"
    if path in ("/api/predictbetvipmd5", "/api/predictbetviphu"):
        return "betvip"
    if path in ("/api/predictmax789md5", "/api/predictmax789hu"):
        return "max789"
    if path == "/api/html/ui":
        return "panel"
    if path == AB_ENV_PATH or path.startswith(AB_API_PREFIX):
        return "autolc"
    return None


def _fmt_ts(ts):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))


def _ip_load_locked():
    """Nạp danh sách IP đã lưu (1 lần). Gọi trong _ip_lock."""
    if _ip_state["loaded"]:
        return
    _ip_state["loaded"] = True
    try:
        with open(IP_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:  # noqa: BLE001
        return
    for r in data if isinstance(data, list) else []:
        try:
            ip = str(r.get("ip", ""))
            if ip != "unknown":
                ip = str(ipaddress.ip_address(ip))
            by = {str(k): int(v) for k, v in (r.get("by") or {}).items()}
            auth = {str(k): int(v) for k, v in (r.get("auth") or {}).items()}
            _ip_store[ip] = {
                "ip": ip,
                "first": float(r["first"]),
                "last": float(r["last"]),
                "hits": int(r.get("hits", 0)),
                "by": by,
                "ua": str(r.get("ua", ""))[:120],
                "v": int(r.get("v", 1)),
                "auth": auth,
                "key_last": float(r.get("key_last") or 0.0),
                "panel_last": float(r.get("panel_last") or 0.0),
            }
        except Exception:  # noqa: BLE001
            continue


def _ip_save_locked(now):
    """Ghi danh sách IP ra file (atomic). Gọi trong _ip_lock."""
    try:
        tmp = IP_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(sorted(_ip_store.values(), key=lambda r: r["first"]), f, ensure_ascii=False)
        os.replace(tmp, IP_PATH)
        _ip_state["saved"] = now
        _ip_state["dirty"] = False
    except Exception:  # noqa: BLE001
        pass


def ip_flush():
    """Ghi nốt các request chưa kịp lưu (gọi khi tắt server) để không mất tối đa IP_SAVE_SEC giây dữ liệu."""
    with _ip_lock:
        if _ip_state["loaded"] and _ip_state["dirty"]:
            _ip_save_locked(time.time())


atexit.register(ip_flush)


def ip_touch(ip, kind, ua="", auth="key"):
    """Ghi 1 request hợp lệ của `ip` (loại `kind`, nguồn `auth`: 'key' | 'panel'). IP mới -> ghi file ngay; IP cũ -> tối đa mỗi IP_SAVE_SEC giây."""
    now = time.time()
    ua = re.sub(r"[\x00-\x1f\x7f]", " ", str(ua or ""))[:120]
    auth = "panel" if auth == "panel" else "key"
    with _ip_lock:
        _ip_load_locked()
        r = _ip_store.get(ip)
        is_new = r is None
        if is_new:
            r = _ip_store[ip] = {
                "ip": ip, "first": now, "last": now, "hits": 0, "by": {}, "ua": "",
                "v": 2, "auth": {}, "key_last": 0.0, "panel_last": 0.0,
            }
            while len(_ip_store) > IP_KEEP:                       # đầy -> bỏ IP lâu không thấy nhất
                del _ip_store[min(_ip_store, key=lambda k: _ip_store[k]["last"])]
        r["last"] = now
        r["v"] = 2
        r["hits"] += 1
        r["by"][kind] = r["by"].get(kind, 0) + 1
        au = r.setdefault("auth", {})
        au[auth] = au.get(auth, 0) + 1
        if auth == "panel":
            r["panel_last"] = now
        else:
            r["key_last"] = now
        if ua:
            r["ua"] = ua
        _ip_state["dirty"] = True
        if is_new or now - _ip_state["saved"] >= IP_SAVE_SEC:
            _ip_save_locked(now)


def ip_clear(mode="all"):
    """Xóa dữ liệu lịch sử IP đã lưu: mode='legacy' chỉ xóa bản ghi cũ chưa xác thực (v < 2), 'all' xóa toàn bộ."""
    now = time.time()
    with _ip_lock:
        _ip_load_locked()
        before = len(_ip_store)
        if mode == "legacy":
            for k in [k for k, v in _ip_store.items() if v.get("v", 1) < 2]:
                del _ip_store[k]
        else:
            _ip_store.clear()
        removed = before - len(_ip_store)
        _ip_save_locked(now)
    return {"ok": True, "da_xoa": removed, "con_lai": len(_ip_store)}


def _ip_key_stats(now):
    """Đếm nhanh trạng thái key người dùng hiện tại để hiển thị đối chiếu trên tab IP."""
    try:
        with _kv_lock:
            keys = _kv_load().get("keys") or {}
    except Exception:  # noqa: BLE001
        return {"tong": 0, "hoat_dong": 0, "chua_kich_hoat": 0, "het_han": 0}
    tot = act_live = unact = exp = 0
    for rec in keys.values():
        if not isinstance(rec, dict) or rec.get("type") != "user":
            continue
        tot += 1
        if _is_expired(rec, now):
            exp += 1
        elif _activated(rec):
            act_live += 1
        else:
            unact += 1
    return {"tong": tot, "hoat_dong": act_live, "chua_kich_hoat": unact, "het_han": exp}


def ip_snapshot(me=None):
    """Danh sách IP cho /api/ips: chỉ IP có request hợp lệ (v>=2) trong IP_ACTIVE_SEC mới tính đang dùng -> không còn ảo do bot/401/shell."""
    now = time.time()
    with _ip_lock:
        _ip_load_locked()
        rows = [dict(r, by=dict(r["by"]), auth=dict(r.get("auth") or {})) for r in _ip_store.values()]
    rows.sort(key=lambda r: (-r["first"], r["ip"]))
    out = []
    by_total = {}
    legacy_cnt = 0
    for r in rows:
        v = int(r.get("v", 1))
        if v < 2:
            legacy_cnt += 1
        age = max(0.0, now - r["last"])
        verified = v >= 2
        active = verified and age <= IP_ACTIVE_SEC
        kl = float(r.get("key_last") or 0.0)
        pl = float(r.get("panel_last") or 0.0)
        act_key = verified and kl > 0 and (now - kl) <= IP_ACTIVE_SEC
        act_panel = verified and pl > 0 and (now - pl) <= IP_ACTIVE_SEC
        for k, cnt in r["by"].items():
            by_total[k] = by_total.get(k, 0) + int(cnt)
        out.append({
            "ip": r["ip"],
            "dang_dung": active,
            "dang_dung_key": act_key,
            "dang_dung_panel": act_panel,
            "legacy": not verified,
            "lan_dau": _fmt_ts(r["first"]),
            "gan_nhat": _fmt_ts(r["last"]),
            "truoc_giay": int(age),
            "so_request": r["hits"],
            "theo_loai": r["by"],
            "theo_nguon": r["auth"],
            "ua": r.get("ua", ""),
            "la_ban": r["ip"] == me,
        })
    out.sort(key=lambda x: (not x["dang_dung"], not x["dang_dung_key"]))
    return {
        "ok": True,
        "tong": len(out),
        "dang_dung": sum(1 for x in out if x["dang_dung"]),
        "dang_dung_key": sum(1 for x in out if x["dang_dung_key"]),
        "dang_dung_panel": sum(1 for x in out if x["dang_dung_panel"]),
        "legacy_count": legacy_cnt,
        "theo_loai_tong": by_total,
        "key_stats": _ip_key_stats(int(now)),
        "cua_so_giay": IP_ACTIVE_SEC,
        "ban": me,
        "ips": out,
    }


def ip_health():
    with _ip_lock:
        _ip_load_locked()
        n = len(_ip_store)
    return dict(bat=IP_TRACK_ENABLED, tong=n, active_sec=IP_ACTIVE_SEC, khoa=bool(IP_ADMIN_KEY), tin_proxy=IP_TRUST_PROXY)


# ─── FLASK ────────────────────────────────────────────────────────────────
from flask import Flask, Response, abort, redirect, request  # noqa: E402
from flask import g as flask_g  # noqa: E402  (đặt tên khác vì nhiều hàm dùng biến cục bộ `g`)

os.umask(0o077)                                    # file dữ liệu (key / thiết bị / phiên) chỉ chủ tiến trình đọc được
app = Flask(__name__, static_folder=None)           # KHÔNG mở route /static -> không ai kéo file qua đường tĩnh

# ── [VÁ P5] Access log của Werkzeug / gunicorn ghi NGUYÊN request line (kể cả ?key=SUN-XXXX&hwid=...) -> ai xem được log (Railway, log drain) lấy được key khách. Che giá trị trước khi ghi.
import logging as _logging  # noqa: E402


class _RedactSecrets(_logging.Filter):
    _re = re.compile(r'([?&](?:key|hwid|hwid_alt|token|password|pw)=)[^&\s"]+', re.I)

    def filter(self, record):
        try:
            m = record.getMessage()
            r = self._re.sub(r"\1***", m)
            for _sl in (globals().get("ADMIN_SLUG"), globals().get("BOT_SLUG")):     # che luôn đường dẫn bí mật admin / bot khỏi log
                if _sl:
                    r = r.replace("/" + _sl, "/***")
            if r != m:
                record.msg, record.args = r, ()
        except Exception:  # noqa: BLE001
            pass
        return True


for _ln in ("werkzeug", "gunicorn.access", "gunicorn.error"):
    _logging.getLogger(_ln).addFilter(_RedactSecrets())

app.config.update(PROPAGATE_EXCEPTIONS=False, MAX_CONTENT_LENGTH=256 * 1024)   # lỗi không bay ra ngoài · body tối đa 256 KB


def _json(obj, status=200):
    return Response(json.dumps(obj, ensure_ascii=False), status=status,
                    content_type="application/json; charset=utf-8")


import collections as _collections  # noqa: E402
from werkzeug.exceptions import HTTPException as _HTTPExc, NotFound as _NotFound  # noqa: E402
HTTPException_ = _HTTPExc

# ═══════════════════════════════════════════════════════════════════════════
#  🛡  LỚP BẢO MẬT (SEC)  —  env chỉnh được
# ═══════════════════════════════════════════════════════════════════════════
#   SUNVIW_PROXY_HOPS   số proxy tin cậy đứng TRƯỚC app (mặc định 1 = Railway). IP thật = phần tử thứ N TÍNH TỪ CUỐI của X-Forwarded-For
#                       (phần đầu do CLIENT tự điền nên KHÔNG tin được). Nếu thêm Cloudflare trước Railway -> đặt 2.
#   SUNVIW_IP_HEADER    (tuỳ chọn) header IP do proxy ĐÁNG TIN ghi đè, vd CF-Connecting-IP — có đặt thì dùng nó thay cho X-Forwarded-For.
#   SUNVIW_IP_PROXY=0   KHÔNG đứng sau proxy (chạy trực tiếp ra internet) -> chỉ dùng remote_addr.
#   SUNVIW_RATE_TOOL    request / phút / KEY cho endpoint dự đoán (mặc định 90) · SUNVIW_RATE_IP / phút / IP (300) · SUNVIW_RATE_BADKEY key sai / phút / IP (20) · SUNVIW_RATE_PANEL / phút / thiết bị panel (900)
#   SUNVIW_TOOL_HIST_MAX  ?hist=N tối đa cho tool khách (mặc định 60); panel / admin vẫn dùng HIST_MAX.
#   SUNVIW_DEV_TOKEN_STRICT=1  thiết bị panel ĐÃ DUYỆT từ trước bản vá mà chưa có token thì KHÔNG còn được vào (phải gỡ + duyệt lại). Mặc định 0 = tự gắn token ở lần mở panel đầu tiên.
IP_PROXY_HOPS = max(1, _env_num("SUNVIW_PROXY_HOPS", 1, int))
RATE_TOOL_KEY = _env_num("SUNVIW_RATE_TOOL", 90, int)
RATE_IP = _env_num("SUNVIW_RATE_IP", 300, int)
RATE_BADKEY = _env_num("SUNVIW_RATE_BADKEY", 20, int)
RATE_PANEL = _env_num("SUNVIW_RATE_PANEL", 900, int)
TOOL_HIST_MAX = _env_num("SUNVIW_TOOL_HIST_MAX", 60, int)
DEV_TOKEN_STRICT = _env_bool("SUNVIW_DEV_TOKEN_STRICT", True)
DEV_COOKIE = "sv_dt"                                  # cookie HttpOnly chứa token thiết bị do SERVER cấp (JS không đọc được)

_rate_hits = {}
_rate_lock = threading.Lock()


def _rate_ok(bucket, limit, window=60.0):
    """Cửa sổ trượt: True nếu `bucket` còn dưới `limit` lần trong `window` giây (và ghi nhận 1 lần). limit <= 0 = không giới hạn."""
    if limit <= 0:
        return True
    now = time.time()
    with _rate_lock:
        if len(_rate_hits) > 20000:
            cut_t = now - 300
            for b in [b for b, dq in _rate_hits.items() if not dq or dq[-1] < cut_t]:
                del _rate_hits[b]
            if len(_rate_hits) > 20000:
                _rate_hits.clear()
        dq = _rate_hits.get(bucket)
        if dq is None:
            dq = _rate_hits[bucket] = _collections.deque()
        lim = now - window
        while dq and dq[0] <= lim:
            dq.popleft()
        if len(dq) >= limit:
            return False
        dq.append(now)
        return True


def _too_many(msg="qua nhieu request, thu lai sau it giay", sec=20):
    r = _json({"ok": False, "rate_limited": True, "loi": msg}, 429)
    r.headers["Retry-After"] = str(sec)
    return r


def _err500(e, where=""):
    """Lỗi nội bộ: chi tiết chỉ ghi log server, KHÔNG trả ra ngoài (tên lỗi / đường dẫn / URL upstream đều không lộ)."""
    try:
        import traceback
        print(f"[ERR] {where} {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
    except Exception:  # noqa: BLE001
        pass
    return _json({"ok": False, "loi": "loi may chu"}, 500)


def _is_panel():
    """Request này đến từ panel đã duyệt / admin chính (được xem chi tiết) — cờ do _gate_key đặt."""
    return bool(getattr(flask_g, "panel", False))


def _pub_err(err, dflt):
    """Chuỗi lỗi chỉ cho panel/admin xem; tool khách chỉ nhận câu chung (lỗi gốc có thể chứa URL upstream / tên exception)."""
    return (err or dflt) if _is_panel() else dflt


_CORS_EXACT = {"/", "/health", "/api/key/check", "/api/predictsun", "/api/predict", "/api/predicthittxthuong", "/api/predicthittxmd5",
               "/api/predictlcmd5", "/api/predictlchu", "/api/predicttele68txmd5", "/api/predictbetvipmd5", "/api/predictbetviphu", "/api/predictmax789md5", "/api/predictmax789hu", "/api/notice"}
_NOFRAME_PREFIX = ("/api/admin", "/tool/autocuoc", "/api/autocuoc", "/autocuoc")

# ── AUTO CƯỢC: GIAO DIỆN TÁCH RA FILE HTML RIÊNG (autocuoc.html), server chỉ còn là API ──────────────────────────
#   AUTOBET_SERVE_UI=0 (mặc định)  server KHÔNG còn trả giao diện: /tool/autocuoc, /tool/autocuoc/ui (+ alias) -> 404. =1 để bật lại giao diện cũ.
#   AUTOBET_ALLOWED_ORIGINS        danh sách origin của PANEL chứa file autocuoc.html, cách nhau dấu phẩy, vd: https://panel.example.com
#                                  (file mở thẳng từ ổ đĩa có Origin "null" -> phải ghi rõ "null"; "*" = mọi origin, KHÔNG khuyên dùng).
#                                  Chỉ origin trong danh sách mới được gọi chéo /tool/autocuoc/api/* từ trình duyệt; origin khác bị chặn như cũ.
#   Mọi request vẫn BẮT BUỘC X-User-Key (key autolc) + X-HWID: CORS chỉ quyết định trình duyệt có cho trang khác đọc phản hồi hay không,
#   KHÔNG thay cho xác thực. Xác thực và gắn thiết bị vẫn nằm hoàn toàn ở server (_ab_gate).
#   AUTOBET_UI_URL                 LINK GIAO DIỆN AUTO CƯỢC (mặc định https://toolautocuoclc79.netlify.app/). Khi AUTOBET_SERVE_UI=0, mở /tool/autocuoc
#                                  (và /api/autocuoc, /autocuoc) sẽ tự chuyển hướng sang link này. Origin của link này luôn được tự thêm vào
#                                  AUTOBET_ALLOWED_ORIGINS để trang đó gọi được API. Đặt AUTOBET_UI_URL="" để tắt chuyển hướng (quay lại trả 404).
AB_SERVE_UI = _env_bool("AUTOBET_SERVE_UI", False)
AB_REDIRECT = _env_bool("AUTOBET_REDIRECT", False)      # 1 = /tool/autocuoc (+ alias) chuyển hướng 302 sang AUTOBET_UI_URL. MẶC ĐỊNH 0 = 404 (không lộ link giao diện / không lộ đường này tồn tại)
AB_API_PREFIX = "/tool/autocuoc/api/"
AB_UI_URL = os.environ.get("AUTOBET_UI_URL", "https://toolautocuoclc79.netlify.app/").strip()
if AB_UI_URL and not AB_UI_URL.lower().startswith(("http://", "https://")):
    AB_UI_URL = ""                                       # chỉ nhận link http(s) — tránh chuyển hướng tới scheme lạ (javascript:, data:...)
AB_ALLOWED_ORIGINS = {o.strip().rstrip("/").lower() for o in os.environ.get("AUTOBET_ALLOWED_ORIGINS", "*").split(",") if o.strip()}
if AB_UI_URL:                                            # origin của trang giao diện luôn được phép gọi chéo API (vẫn bắt buộc key + HWID)
    _ab_ui_p = urllib.parse.urlsplit(AB_UI_URL)
    if _ab_ui_p.scheme and _ab_ui_p.netloc:
        AB_ALLOWED_ORIGINS.add(f"{_ab_ui_p.scheme}://{_ab_ui_p.netloc}".lower())


def _ab_origin_ok():
    """Request tới /tool/autocuoc/api/* có Origin nằm trong AUTOBET_ALLOWED_ORIGINS không (chỉ để cho phép gọi chéo từ file HTML auto cược)."""
    if not AB_ALLOWED_ORIGINS or not request.path.startswith(AB_API_PREFIX):
        return False
    o = request.headers.get("Origin", "").strip().rstrip("/").lower()
    return bool(o) and ("*" in AB_ALLOWED_ORIGINS or o in AB_ALLOWED_ORIGINS)


def _is_https():
    return request.is_secure or request.headers.get("X-Forwarded-Proto", "").split(",")[-1].strip().lower() == "https"


@app.after_request
def _cors(resp):
    p = request.path
    if p in _CORS_EXACT:                                # CORS CHỈ cho endpoint dự đoán / key-check (xác thực bằng header key, không bằng cookie). Admin / panel / history / ips: KHÔNG mở CORS
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        resp.headers["Access-Control-Allow-Headers"] = request.headers.get("Access-Control-Request-Headers") or "Content-Type, X-User-Key, X-HWID, X-HWID-ALT, X-HWID-FRESH, X-Device-Token"
        resp.headers["Access-Control-Max-Age"] = "600"
    elif _ab_origin_ok():                               # API auto cược: CHỈ origin của panel (AUTOBET_ALLOWED_ORIGINS) mới được trình duyệt cho đọc phản hồi
        resp.headers["Access-Control-Allow-Origin"] = "*" if "*" in AB_ALLOWED_ORIGINS else request.headers.get("Origin", "")
        resp.headers["Vary"] = "Origin"
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type" if AB_ENC_REQUIRED else "Content-Type, X-User-Key, X-HWID, X-HWID-ALT, X-HWID-FRESH"
        resp.headers["Access-Control-Max-Age"] = "600"
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Server"] = "web"                      # không lộ Werkzeug / gunicorn / phiên bản Python
    if "Content-Security-Policy" not in resp.headers:
        resp.headers["Content-Security-Policy"] = "frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self'"
    resp.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    resp.headers["Cross-Origin-Resource-Policy"] = "same-origin" if (p not in _CORS_EXACT and not _ab_origin_ok()) else "cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=()"
    if _is_https():
        resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if p.startswith(_NOFRAME_PREFIX):
        resp.headers["X-Frame-Options"] = "DENY"        # chống clickjacking trang admin / auto cược
    tok = getattr(flask_g, "_new_dev_tok", None)
    if tok:                                             # cấp token thiết bị (xem _panel_access)
        resp.set_cookie(DEV_COOKIE, tok, max_age=2 * 365 * 86400, httponly=True, samesite="Lax", secure=_is_https(), path="/")
    atok = getattr(flask_g, "_new_adm_tok", None)
    if atok:                                            # token thiết bị của CỔNG ADMIN (xem _ag_access)
        resp.set_cookie(AG_COOKIE, atok, max_age=2 * 365 * 86400, httponly=True, samesite="Lax", secure=_is_https(), path="/")
    return resp


def _ip_parse(v):
    v = (v or "").split(",")[0].strip()
    if v.startswith("["):
        v = v[1:].split("]")[0]
    elif v.count(":") == 1:                             # IPv4:port
        v = v.split(":")[0]
    if not v:
        return None
    try:
        return str(ipaddress.ip_address(v))
    except ValueError:
        return None


# ── [VÁ P1] Chỉ tin X-Forwarded-For / SUNVIW_IP_HEADER khi kết nối TCP đến từ PROXY đáng tin (mạng nội bộ của nền tảng).
#    Trước đây: ai gọi thẳng vào server (không qua proxy) tự điền X-Forwarded-For được -> lách khóa đăng nhập / rate-limit / khóa quét / giới hạn chờ duyệt.
#    SUNVIW_TRUSTED_PROXIES = danh sách CIDR cách nhau dấu phẩy (mặc định: loopback + dải riêng + CGNAT 100.64/10 + ULA IPv6 — đúng với Railway).
#    Dùng Cloudflare phía trước thì thêm dải IP Cloudflare vào đây; "*" = tin mọi nguồn (hành vi cũ, KHÔNG khuyên dùng).
_TRUSTED_PROXIES_RAW = os.environ.get("SUNVIW_TRUSTED_PROXIES", "127.0.0.0/8,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,100.64.0.0/10,fc00::/7,fe80::/10,::1/128")
_TRUST_ANY_PROXY = "*" in _TRUSTED_PROXIES_RAW
_TRUSTED_NETS = []
_PROXY_WARNED = []
for _c in _TRUSTED_PROXIES_RAW.split(","):
    _c = _c.strip()
    if _c and _c != "*":
        try:
            _TRUSTED_NETS.append(ipaddress.ip_network(_c, strict=False))
        except ValueError:
            print(f"[SEC] SUNVIW_TRUSTED_PROXIES: bo qua CIDR sai '{_c}'", file=sys.stderr)


def _proxy_trusted():
    if _TRUST_ANY_PROXY:
        return True
    try:
        a = ipaddress.ip_address(request.remote_addr or "")
    except ValueError:
        return False
    if getattr(a, "ipv4_mapped", None):
        a = a.ipv4_mapped
    ok = any(a in n for n in _TRUSTED_NETS)
    if not ok and not _PROXY_WARNED and (request.headers.get("X-Forwarded-For") or (IP_HEADER and request.headers.get(IP_HEADER))):
        _PROXY_WARNED.append(1)
        print(f"[SEC] Nhan X-Forwarded-For tu peer {request.remote_addr} NGOAI SUNVIW_TRUSTED_PROXIES -> BO QUA header, IP client = {request.remote_addr}. "
              "Neu server chay sau proxy / Cloudflare (moi khach dang bi tinh chung 1 IP) thi them CIDR cua proxy vao SUNVIW_TRUSTED_PROXIES.", file=sys.stderr)
    return ok


def client_ip():
    """IP của client. Sau proxy: lấy phần tử thứ IP_PROXY_HOPS TÍNH TỪ CUỐI của X-Forwarded-For (proxy tin cậy là bên THÊM vào cuối; phần đầu client tự điền được -> không tin).
    SUNVIW_IP_HEADER đặt thì dùng header đó (proxy phải ghi đè). Không hợp lệ -> IP kết nối trực tiếp (remote_addr)."""
    if IP_TRUST_PROXY and _proxy_trusted():
        if IP_HEADER:
            v = _ip_parse(request.headers.get(IP_HEADER, ""))
            if v:
                return v
        else:
            parts = [x.strip() for x in request.headers.get("X-Forwarded-For", "").split(",") if x.strip()]
            if len(parts) >= IP_PROXY_HOPS:
                v = _ip_parse(parts[-IP_PROXY_HOPS])
                if v:
                    return v
    return _ip_parse(request.remote_addr or "") or "unknown"


# ─ chặn máy quét: dò .env / .git / *.py / wp-admin... hoặc dồn dập 404 -> tạm khoá IP (trả 404 như web không tồn tại) ─
PG_LIMIT, PG_WINDOW, PG_BLOCK = 10, 600.0, 900.0        # >= 10 điểm trong 10 phút -> khoá 15 phút
_pg = {}
_pg_lock = threading.Lock()
_PROBE_RE = re.compile(r"(?i)(\.env|\.git|\.svn|\.htaccess|\.ds_store|\.py($|[/?;])|\.pyc|\.bak|\.old|\.swp|\.sql|\.zip|\.tar|\.gz|\.log($|[/?;])|wp-(admin|login|content|includes)|phpmyadmin"
                       r"|/console|/actuator|/server-status|/__debug__|/debug|/static/|/proc/|/etc/passwd|\.\./|%2e%2e|%252e|\\x00|%00)")


def _pg_strike(ip, pts):
    if not ip or ip == "unknown":
        return
    now = time.time()
    with _pg_lock:
        if len(_pg) > 5000:
            for k in [k for k, v in _pg.items() if v[2] < now and now - v[1] > PG_WINDOW]:
                del _pg[k]
        r = _pg.get(ip)
        if r is None or (r[2] < now and now - r[1] > PG_WINDOW):
            r = _pg[ip] = [0, now, 0.0]
        r[0] += pts
        if r[0] >= PG_LIMIT and r[2] < now:
            r[2] = now + PG_BLOCK
            print(f"[SEC] khoa IP {ip} {PG_BLOCK:.0f}s (quet duong dan / loi lien tuc)", file=sys.stderr)


def _pg_blocked(ip):
    with _pg_lock:
        r = _pg.get(ip)
        return bool(r and r[2] > time.time())


@app.before_request
def _probe_guard():
    ip = client_ip()
    if _pg_blocked(ip):
        abort(404)
    if _PROBE_RE.search(request.path) or _PROBE_RE.search(request.query_string.decode("latin-1", "ignore")[:300]):
        _pg_strike(ip, 4)
        abort(404)
    return None


@app.before_request
def _csrf_origin():
    """POST / PUT / DELETE có Origin khác host (trang web lạ gọi chéo) -> 403, trừ các endpoint công khai dùng key (có CORS)."""
    if _ab_origin_ok():                                 # panel auto cược đã khai báo (AUTOBET_ALLOWED_ORIGINS) -> bỏ qua kiểm origin; xác thực vẫn bằng key + HWID trong _ab_gate
        return None
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and request.path not in _CORS_EXACT:
        o = request.headers.get("Origin", "")
        if o and o != "null":
            from urllib.parse import urlsplit
            if urlsplit(o).netloc.lower() != request.host.lower():
                _audit("csrf_block", origin=o[:80])
                return _json({"ok": False, "loi": "forbidden"}, 403)
        elif o == "null":
            return _json({"ok": False, "loi": "forbidden"}, 403)
    return None


@app.errorhandler(Exception)
def _on_exception(e):
    if isinstance(e, _HTTPExc):
        if e.code == 405:
            e = _NotFound()                              # sai method cũng 404: không lộ đường nào có thật
        if e.code == 404 and request.path not in ("/api/html", "/api/html/ui", "/api/panel/status", "/api/admin/ui", "/api/admin/gate/status"):     # 2 đường này trả 404 có chủ ý cho thiết bị bị ban -> không tính là dò quét
            _pg_strike(client_ip(), 1)
        if e.code == 413:
            return _json({"ok": False, "loi": "payload qua lon"}, 413)
        return e
    return _err500(e, request.path)


@app.after_request
def _track_ip_after(resp):
    """Ghi IP CHỈ sau khi request đã qua cổng xác thực và thành công (2xx/3xx).
    Không bao giờ ghi nhận 401/403/404/429/503, bot quét, key hết hạn/sai, hay /api/html chưa duyệt."""
    if not IP_TRACK_ENABLED or request.method == "OPTIONS":
        return resp
    try:
        if not (200 <= resp.status_code < 400):
            return resp
        p = request.path
        kind = ip_kind(p)
        if not kind:
            return resp
        auth = None
        if kind == "panel":
            auth = "panel"
        elif kind == "autolc":
            if (p == AB_ENV_PATH and getattr(flask_g, "ab_ok", False)) or (p != AB_ENV_PATH and getattr(flask_g, "ab_key", "")):
                auth = "key"
        elif getattr(flask_g, "key_ok", False):
            auth = "key"
        elif _is_panel():
            auth = "panel"
        if auth:
            ip_touch(client_ip(), kind, request.headers.get("User-Agent", ""), auth=auth)
    except Exception:  # noqa: BLE001
        pass
    return resp


# ─── KEY NGƯỜI DÙNG + TRANG ADMIN (/api/admin) ────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════
#  🔑  CONFIG KEY / ADMIN  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Trang quản trị: GET /api/admin  (KHÔNG hiện ở trang chủ "/").  CHỈ MỘT Ô NHẬP KEY — server tự phân loại:
#     · Admin chính : nhập MẬT KHẨU admin chính vào chính ô đó (kiểm tra Ở SERVER, trình duyệt / view-source KHÔNG chứa mật khẩu). Tạo key admin phụ + key người dùng (chọn số thiết bị tối đa cho từng key),
#                     xóa key (tích chọn nhiều key rồi xóa một lượt), xem mọi key (ai tạo, hạn, số thiết bị đang gắn, LẦN DÙNG GẦN NHẤT, từng thiết bị) và RESET / GỠ THIẾT BỊ.
#     · Admin phụ   : nhập key admin phụ (do admin chính tạo). Key chưa ai dùng -> nhập username (vd. Dark) -> key gắn với username đó VÀ gắn với HWID của thiết bị đăng nhập đầu tiên.
#                     Key dùng được tối đa N thiết bị (N do admin chính chọn lúc tạo key): máy thứ N+1 bị chặn cho tới khi admin chính reset / gỡ thiết bị.
#                     Admin phụ tạo / xóa KEY NGƯỜI DÙNG (chỉ key mình tạo; cũng chọn được số thiết bị tối đa, tích chọn xóa nhiều key, reset thiết bị key của mình) với hạn 1 ngày · 3 ngày · 1 tuần · 1 tháng · 2 tháng · 3 tháng.
#     · Key người dùng / key không tồn tại -> trang admin báo rõ là key người dùng (không phải admin) hoặc không tìm thấy key.
#   Người dùng nhập KEY NGƯỜI DÙNG ở panel /api/html (hoặc tool gọi POST /api/key/check {"key": "...", "hwid": "..."}).
#   HWID = mã thiết bị. KHÔNG dùng IP / mạng để chặn: đổi Wi-Fi <-> 4G <-> VPN, đổi IP thoải mái, cùng máy vẫn dùng bình thường (server chỉ GHI IP để admin xem). Chỉ MÁY KHÁC mới bị chặn khi key đã đủ thiết bị.
#   Panel tự tạo mã: ưu tiên mã đã lưu (localStorage + cookie dự phòng 2 năm, mất 1 trong 2 thì tự phục hồi từ cái còn lại); chưa có thì tính từ dấu vân tay PHẦN CỨNG ổn định (nền tảng, số nhân CPU, RAM,
#   cảm ứng, kích thước màn hình không phân biệt xoay ngang/dọc, GPU) — không dùng UA / ngôn ngữ / múi giờ / zoom / canvas vì các thứ này tự đổi, nên xoá dữ liệu trình duyệt rồi vào lại vẫn ra ĐÚNG mã cũ.
#   Panel còn gửi mã phụ của chính máy đó (header X-HWID-ALT; X-HWID-FRESH: 1 khi máy vừa mất bộ nhớ) -> server nhớ mã phụ cho từng thiết bị (_dev_learn) và tự nhận lại máy cũ khi công thức / bộ nhớ đổi.
#   Giới hạn không tránh được: trình duyệt không đọc được số serial phần cứng, nên 2 máy CÙNG ĐỜI y hệt nhau (vd. 2 iPhone cùng model) mà đều mới xoá sạch dữ liệu có thể ra cùng mã. Chặn chia sẻ key thông thường, không chống được người cố tình giả mạo.
#   Tool tự viết: gửi header X-HWID (hoặc ?hwid= / body {"hwid"}) = mã MÁY THẬT của tool (8-64 ký tự A-Z a-z 0-9 _ -), nên băm từ mã cài đặt hệ điều hành (Windows: HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid ·
#   Linux: /etc/machine-id · macOS: IOPlatformUUID) và TUYỆT ĐỐI KHÔNG dùng MAC / IP / tên mạng / SSID (các thứ này đổi khi đổi mạng hoặc cắm card mới -> chính là lỗi "đổi mạng là mất key").
#   Khi KEY_GATE_API bật: /api/predictsun · /api/predicthittxthuong · /api/predicthittxmd5 · /api/ips · /api/history/clear đòi key hợp lệ (header X-User-Key hoặc ?key=; riêng /api/ips chỉ nhận header).
#
#   🎮 KEY THEO GAME: mỗi KEY NGƯỜI DÙNG chỉ thuộc ĐÚNG 1 GAME, chọn lúc tạo ở trang admin (không có key gộp chung):
#       · key game SUN (tiền tố SUN-)  -> chỉ gọi được /api/predictsun (+ /api/predict tên cũ)
#       · key game HIT (tiền tố HIT-)  -> chỉ gọi được /api/predicthittxthuong + /api/predicthittxmd5 (cả 2 bàn Hit)
#       · dùng key sai game -> HTTP 403 {"sai_game":true,"game_can":"sun"|"hit"}; KHÔNG gắn thiết bị khi sai game. Panel /api/html tự chỉ hiện tab đúng game của key.
#       · /api/ips và /api/history/clear nhận mọi key hợp lệ; riêng xóa lịch sử chỉ xóa được game mà key thuộc về.
#       · POST /api/key/check trả thêm "game" của key; truyền {"game":"sun"|"hit"} (hoặc ?game=) để kiểm tra key có đúng game đó không.
#   KEY_LEGACY_GAME: key tạo TRƯỚC bản có chia game (không có trường game) -> "all" = vẫn dùng được mọi game (mặc định, không khóa ai) · "sun" / "hit" = gán luôn cho game đó (env SUNVIW_KEY_LEGACY_GAME).
#
#   SUNVIW_MAIN_PASS   (KHUYẾN NGHỊ) mật khẩu admin chính đặt ở biến môi trường Railway -> trong code không còn dấu vết mật khẩu nào. Không đặt = dùng hash mặc định trong code.
#   SUNVIW_KEYS_PATH   file lưu key (mặc định <DATA_DIR>/sunviw_keys.json; DATA_DIR = Volume Railway nếu có, không thì /tmp). Railway: PHẢI gắn Volume, không thì MẤT KEY mỗi lần deploy.
#   SUNVIW_SECRET      (tuỳ chọn) khoá ký phiên đăng nhập admin; không đặt = tự sinh và lưu chung file key.
#   SUNVIW_GATE_API    1 = bắt buộc key cho các endpoint ở trên (mặc định) · 0 = chỉ nới các endpoint PHỤ (/api/notice ...). Endpoint DỰ ĐOÁN (/api/predict*) LUÔN đòi key admin tạo, không tắt được.
#   SUNVIW_KEY_START_ON_ACTIVATE  1 = (mặc định) key mới tạo CHƯA tính hạn: hạn chỉ chạy từ lần dùng THÀNH CÔNG đầu tiên (key người dùng: lần gọi hợp lệ đầu tiên đúng game + gắn được thiết bị · key admin phụ: lần đăng nhập đầu tiên). 0 = tính hạn từ lúc tạo như cũ. Key tạo TRƯỚC bản này giữ nguyên hạn cũ.
#   SUNVIW_HWID_REQUIRED  1 = request dùng key người dùng mà KHÔNG kèm HWID bị từ chối (mặc định) · 0 = cho qua (không gắn thiết bị). Có gửi HWID thì luôn được kiểm tra + gắn thiết bị.
ADMIN_MAIN_NAME = "admin chính"
_ADMIN_SALT = b"sunviw-admin-v1:93eacb1bcbb59252"
ADMIN_PASS_HASH_DEFAULT = ""                          # SEC2: đã GỠ hash mặc định khỏi code (lộ file code không còn dò được mật khẩu offline). Đặt SUNVIW_MAIN_PASS ở Railway
KEYS_PATH = os.environ.get("SUNVIW_KEYS_PATH", _data_path("sunviw_keys.json"))
KEY_GATE_API = _env_bool("SUNVIW_GATE_API", True)
KEY_START_ON_ACTIVATE = _env_bool("SUNVIW_KEY_START_ON_ACTIVATE", True)   # True (mặc định) = key mới tạo CHƯA tính hạn; hạn chỉ bắt đầu chạy từ lần dùng THÀNH CÔNG đầu tiên (kích hoạt). False = như cũ (tính từ lúc tạo)
KEY_DAYS = (1, 3, 7, 30, 60, 90)                     # hạn key cho phép khi TẠO (ngày) = 1 ngày · 3 ngày · 1 tuần · 1 tháng · 2 tháng · 3 tháng. Key cũ có hạn khác (2/14/180/365 ngày) vẫn dùng + hiển thị bình thường
# 💰 GIÁ BÁN KEY (VNĐ) theo số ngày của gói — dùng để TỰ TÍNH DOANH THU khi key được KÍCH HOẠT (áp dụng cho cả key Sun · Hit · LC79).
#    Gói không có trong bảng (60 / 90 ngày, hoặc key cũ 2 / 14 / 180 / 365 ngày) = chưa có giá -> không tính vào doanh thu (chỉ đếm riêng ở "chưa có giá"). Muốn tính thêm gói nào thì thêm vào đây.
#    Giá được CHỐT vào sổ doanh thu ngay lúc kích hoạt -> sau này đổi bảng giá không làm đổi doanh thu cũ. Doanh thu chỉ ADMIN CHÍNH xem được (GET /api/admin/revenue + khối "Doanh thu" ở /api/admin).
KEY_PRICE = {1: 10000, 3: 25000, 7: 75000, 30: 250000}
REV_KEEP_SEC = 400 * 86400                            # sổ doanh thu giữ tối đa bấy lâu (đủ cho doanh thu hôm nay / tuần này / 30 ngày)
VN_UTC_OFFSET = 7 * 3600                              # giờ Việt Nam (UTC+7): mốc 00:00 để RESET doanh thu NGÀY / TUẦN (Railway chạy giờ UTC nên KHÔNG dùng giờ máy chủ)
AB_KEY_BIND_DEVICE = _env_bool("SUNVIW_AB_BIND_DEVICE", True)   # True (mặc định) = key AUTO CƯỢC LC cũng GẮN THIẾT BỊ như key khác -> trang admin hiện đúng số máy (1/1…) + chặn máy vượt max_dev · False = như cũ (không gắn, không giới hạn, admin luôn 0/N)
KEY_MAX_TOTAL = 5000                                  # trần số key lưu trong file
ADMIN_SESSION_SEC = 12 * 3600                         # phiên đăng nhập admin sống bao lâu
LOGIN_MAX_FAIL = 8                                    # sai quá N lần trong LOGIN_LOCK_SEC -> khóa IP đó LOGIN_LOCK_SEC giây
LOGIN_LOCK_SEC = 900
KEY_DEV_OPTIONS = (1, 2, 3, 5, 10, 20, 50)            # số thiết bị tối đa chọn được khi tạo key (1 key dùng được trên N thiết bị)
KEY_DEV_DEFAULT = 1                                   # mặc định (cũng là số thiết bị của key cũ tạo trước bản này)
KEY_GAMES = ("sun", "hit", "lc79", "betvip", "max789", "autolc")                            # game gắn được vào key người dùng — MỖI KEY CHỈ THUỘC 1 GAME, không gộp chung
_KEY_DEAD_GAMES = ("gb68",)                          # game ĐÃ GỠ: key cũ của game này vẫn nằm trong file nhưng KHÔNG dùng được game nào (không biến thành key "mọi game")
KEY_GAME_LABEL = {"sun": "Sun", "hit": "Hit", "lc79": "LC79", "betvip": "BetVip", "max789": "Max789", "gb68": "68GB (đã gỡ)", "autolc": "Auto cược LC"}
KEY_PREFIX = {"sun": "SUN", "hit": "HIT", "lc79": "LC79", "betvip": "BETVIP", "max789": "MAX789", "autolc": "AUTOLC"}             # tiền tố key để nhìn là biết game: SUN-XXXX-... / HIT-XXXX-...
_lg = os.environ.get("SUNVIW_KEY_LEGACY_GAME", "all").strip().lower()
_lg = "lc79" if _lg == "tele68" else _lg
KEY_LEGACY_GAME = _lg if _lg in ("all", "sun", "hit", "lc79") else "all"   # game của key cũ chưa có trường game (xem khối CONFIG KEY / ADMIN)
HWID_REQUIRED = _env_bool("SUNVIW_HWID_REQUIRED", True)
HWID_TOUCH_SEC = 60                                   # ghi "lần dùng gần nhất" tối đa 1 lần / phút / thiết bị (đỡ ghi file mỗi lần panel poll)


# 🛡 QUYỀN ADMIN PHỤ — admin chính tích quyền cho TỪNG admin phụ (tab "Key" -> bấm key admin phụ). Áp dụng ở CẢ panel /api/admin LẪN bot Telegram.
#    Mặc định (key admin phụ chưa được chỉnh): duyệt đơn nạp · duyệt feedback · broadcast. Muốn thêm quyền nào của admin chính thì tích quyền đó.
#    KHÔNG cấp được (luôn chỉ admin chính): tạo key admin phụ · phân quyền · sửa thông tin ngân hàng / admin chính của bot · bí mật bot API · cộng / trừ tiền khách · khóa tài khoản khách.
PERM_CATALOG = (   # id, nhãn, nơi áp dụng, mặc định
    ("deposit", "Duyệt đơn nạp tiền", "bot", True),
    ("feedback", "Duyệt feedback", "bot", True),
    ("broadcast", "Gửi thông báo tới toàn bot (broadcast)", "bot + panel", True),
    ("gift", "Tạo / xóa gifcode", "bot", False),
    ("promo", "Tạo / sửa ưu đãi", "bot", False),
    ("txhistory", "Xem lịch sử giao dịch (nạp tiền + mua key của mọi khách)", "bot", False),
    ("bcdel", "Xóa tin nhắn thông báo đã gửi (thu hồi ở mọi khách)", "bot + panel", False),
    ("mail", "Hòm thư góp ý (đọc & trả lời khách)", "bot", False),
    ("customers", "Quản lý khách (tìm / xem hồ sơ — KHÔNG gồm cộng trừ tiền, khóa tài khoản)", "bot", False),
    ("keys_all", "Quản lý MỌI key người dùng (không chỉ key mình tạo)", "panel", False),
    ("devices", "Duyệt / ban thiết bị vào panel HTML", "panel", False),
    ("offserver", "Bật / tắt server từng bàn", "panel", False),
    ("notice", "Gửi thông báo tới tool", "panel", False),
    ("revenue", "Xem doanh thu", "panel", False),
    ("autocuoc", "Xem / dừng auto cược", "panel", False),
    ("chat", "Chat LC79 tự động (nhiều tk · chat tự động · lịch sử chat)", "panel", False),
    ("botcfg", "Cấu hình bot (game, giá, link, CSKH, box...)", "panel", False),
)
PERM_IDS = tuple(p[0] for p in PERM_CATALOG)
PERM_DEFAULT = tuple(p[0] for p in PERM_CATALOG if p[3])


def _sub_perms(rec):
    """Quyền hiện có của key admin phụ (chưa từng chỉnh = mặc định)."""
    p = rec.get("perms")
    if isinstance(p, list):
        return [x for x in PERM_IDS if x in p]
    return list(PERM_DEFAULT)


def _has_perm(s, perm):
    """Phiên admin `s` có quyền `perm` không: admin chính luôn có; admin phụ theo danh sách quyền hiện tại (đọc lại mỗi request)."""
    return bool(s) and (s.get("r") == "main" or perm in (s.get("perms") or ()))


def _pw_hash(pw):
    return hashlib.pbkdf2_hmac("sha256", str(pw).encode("utf-8"), _ADMIN_SALT, 200000).hex()


_ENV_MAIN_PASS = os.environ.get("SUNVIW_MAIN_PASS", "")
# SUNVIW_ALLOW_DEFAULT_PASS=0 (KHUYẾN NGHỊ sau khi đã đặt SUNVIW_MAIN_PASS): bỏ hẳn hash mặc định nằm trong code -> lộ file code cũng không dò được mật khẩu admin offline
ALLOW_DEFAULT_PASS = False
_TEMP_PASS = ""
if not _ENV_MAIN_PASS:                                # chưa đặt SUNVIW_MAIN_PASS -> mật khẩu TẠM ngẫu nhiên (chỉ sống tới lần restart, chỉ hiện trong log server riêng của bạn)
    _TEMP_PASS = secrets.token_urlsafe(18)
    print("[SEC] !!! SUNVIW_MAIN_PASS CHUA DAT. Mat khau admin TAM (het hieu luc khi restart): " + _TEMP_PASS + "  -> dat SUNVIW_MAIN_PASS (>= 16 ky tu) o Railway Variables", file=sys.stderr)
ADMIN_PASS_HASH = _pw_hash(_ENV_MAIN_PASS or _TEMP_PASS)
_MEM_SECRET = secrets.token_hex(32)


def _admin_slug():
    """Đường dẫn BÍ MẬT của trang + API admin. Đặt SUNVIW_ADMIN_PATH (>= 8 ký tự a-z A-Z 0-9 _ -); không đặt thì suy ra cố định từ SUNVIW_SECRET / mật khẩu admin chính (HMAC, không đảo ngược được)."""
    v = re.sub(r"[^A-Za-z0-9_-]", "", os.environ.get("SUNVIW_ADMIN_PATH", "")).strip("-_")
    if len(v) >= 8:
        return v[:64]
    key = (os.environ.get("SUNVIW_SECRET") or _ENV_MAIN_PASS or _TEMP_PASS).encode("utf-8")
    return "c" + hmac.new(key, b"sunviw-admin-path", hashlib.sha256).hexdigest()[:23]


ADMIN_SLUG = _admin_slug()
if not os.environ.get("SUNVIW_ADMIN_PATH"):             # [VÁ P7] đã tự đặt đường dẫn thì KHÔNG in ra log (log lộ = lộ đường dẫn admin)
    print(f"[SEC] Trang admin CHI mo o /{ADMIN_SLUG}  (duong /api/admin cu va moi /api/admin/* tu ngoai deu tra 404) - hay luu lai, dat SUNVIW_ADMIN_PATH de tu chon", file=sys.stderr)
if not os.environ.get("SUNVIW_SECRET"):
    print("[SEC] !!! SUNVIW_SECRET CHUA DAT: khoa phu tro dang bi LUU CHUNG trong file key (lo file key = lo luon khoa). Dat SUNVIW_SECRET (>= 32 ky tu ngau nhien) o Railway Variables.", file=sys.stderr)


class _AdminMask:
    """Lớp WSGI ngoài cùng: /<ADMIN_SLUG>/... được ánh xạ nội bộ thành /api/admin/... (code bên trong + chữ ký HMAC vẫn dùng đường dẫn gốc);
    còn /api/admin* gọi trực tiếp từ bên ngoài -> 404 như đường không tồn tại (người dùng thường không dò ra được admin)."""

    def __init__(self, inner):
        self.inner = inner
        self.pfx = "/" + ADMIN_SLUG

    def __call__(self, environ, start_response):
        p = environ.get("PATH_INFO", "")
        if p == self.pfx or p.startswith(self.pfx + "/"):
            q = "/api/admin" + p[len(self.pfx):]
            environ["PATH_INFO"] = q.rstrip("/") if q.startswith("/api/admin/") and q.count("/") == 3 else q
        elif p.lower().startswith("/api/admin"):
            environ["PATH_INFO"] = "/__nf__"
        return self.inner(environ, start_response)


app.wsgi_app = _AdminMask(app.wsgi_app)
_kv_lock = threading.RLock()
_KEY_ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"        # bỏ 0/O/1/I cho dễ đọc


def _chmod600(path):
    """[VÁ P4] File key / thiết bị / admin chỉ chủ tiến trình đọc được (trước đây theo umask, thường 644)."""
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _kv_load():
    for pth in (KEYS_PATH, KEYS_PATH + ".bak"):       # file chính hỏng / mất -> đọc bản sao .bak (tránh lần lưu sau ghi đè mất sạch key)
        try:
            with open(pth, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict) and isinstance(d.get("keys"), dict):
                return d
        except Exception:  # noqa: BLE001
            pass
    return {"secret": "", "keys": {}}


def _kv_save(d):
    if not d.get("secret"):
        d["secret"] = _MEM_SECRET
    tmp = KEYS_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    try:
        if os.path.exists(KEYS_PATH) and os.path.getsize(KEYS_PATH) > 2:
            shutil.copyfile(KEYS_PATH, KEYS_PATH + ".bak")   # giữ bản trước đó
    except OSError:
        pass
    os.replace(tmp, KEYS_PATH)
    _chmod600(KEYS_PATH)
    _chmod600(KEYS_PATH + ".bak")


def _secret_bytes():
    s = os.environ.get("SUNVIW_SECRET", "")
    if not s:
        with _kv_lock:
            d = _kv_load()
            if not d.get("secret"):
                try:
                    _kv_save(d)
                except OSError:
                    pass
            s = d.get("secret") or _MEM_SECRET
    return s.encode("utf-8")


def _norm_key(s):
    return re.sub(r"[^A-Za-z0-9-]", "", str(s or "")).upper()[:40]


def _new_key(prefix, keys):
    while True:
        k = prefix + "-" + "-".join("".join(secrets.choice(_KEY_ALPHA) for _ in range(4)) for _ in range(4))
        if k not in keys:
            return k


def _clean_username(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    if not 2 <= len(s) <= 20 or not all(c.isalnum() or c in " _.-" for c in s):
        return None
    if s.lower() in ("admin", "admin chính", "admin chinh", "main"):
        return None
    return s


def _norm_hwid(s):
    """HWID hợp lệ = 8-64 ký tự [A-Za-z0-9_-] (panel gửi 32 hex). Sai định dạng -> "". Luôn chữ thường để so khớp."""
    s = str(s or "").strip()
    return s.lower() if re.fullmatch(r"[A-Za-z0-9_-]{8,64}", s) else ""


DEV_ALIAS_MAX = 6                                     # số mã phụ tối đa nhớ cho 1 thiết bị (mã cũ nhất bị bỏ khi đầy)


def req_hw_ids(body=None):
    """Mã thiết bị của request -> (hw, alts, fresh).
       hw    : mã CHÍNH = header X-HWID · ?hwid= · body {"hwid"} · cookie "hwid" (cookie để mở thẳng link API trên trình duyệt vẫn nhận ra máy).
       alts  : mã PHỤ của CHÍNH máy đó (header X-HWID-ALT, cách nhau dấu phẩy · ?hwid_alt= · body {"hwid_alt": [...]}): dấu vân tay phần cứng ổn định / công thức cũ.
       fresh : client báo "vừa mất bộ nhớ, không còn mã cũ" (header X-HWID-FRESH: 1 · ?hwid_fresh=1 · body {"hwid_fresh": true}) -> alts được dùng để NHẬN LẠI máy cũ.
       Tool tự viết chỉ cần gửi X-HWID như trước (không cần alts / fresh)."""
    b = body if isinstance(body, dict) else {}
    hw = ""
    for c in (request.headers.get("X-HWID"), request.args.get("hwid"), b.get("hwid"), request.cookies.get("hwid")):
        hw = _norm_hwid(c)
        if hw:
            break
    alts = []
    for raw in (request.headers.get("X-HWID-ALT"), request.args.get("hwid_alt"), b.get("hwid_alt")):
        parts = raw if isinstance(raw, (list, tuple)) else re.split(r"[,\s]+", str(raw or ""))
        for x in parts[:6]:
            n = _norm_hwid(x)
            if n and n != hw and n not in alts:
                alts.append(n)
    fresh = str(request.headers.get("X-HWID-FRESH") or request.args.get("hwid_fresh") or b.get("hwid_fresh") or "").strip().lower() in ("1", "true", "yes")
    return hw, tuple(alts[:4]), fresh


def req_hwid(body=None):
    """HWID chính của thiết bị gọi request (giữ để tool cũ không hỏng) — xem req_hw_ids."""
    return req_hw_ids(body)[0]


def _activated(rec):
    """Key đã kích hoạt (đã bắt đầu tính hạn) chưa. Key tạo TRƯỚC bản này (không có trường "act") = coi như đã kích hoạt từ lúc tạo -> hạn cũ giữ nguyên."""
    return "act" not in rec or bool(rec.get("act"))


def _is_expired(rec, now):
    """Hết hạn chưa. Key chưa kích hoạt thì KHÔNG BAO GIỜ hết hạn (hạn chưa chạy)."""
    return _activated(rec) and int(rec.get("exp") or 0) <= now


ADD_UNITS = {"hour": 3600, "day": 86400, "week": 7 * 86400, "month": 30 * 86400, "gio": 3600, "ngay": 86400, "tuan": 7 * 86400, "thang": 30 * 86400}   # đơn vị cộng thời gian (tháng = 30 ngày)
ADD_MAX_SEC = 365 * 86400                             # tối đa cộng MỖI LẦN gọi
BONUS_MAX_SEC = 3650 * 86400                          # tổng giờ cộng thêm tối đa của 1 key


def _parse_dur(b, ak="amount", uk="unit", hk="hours"):
    """Đọc {"amount": N, "unit": hour|day|week|month} (hoặc {"hours": N} kiểu cũ) -> số GIÂY > 0, không hợp lệ -> 0. N = số nguyên 1..99999, tối đa ADD_MAX_SEC."""
    try:
        if b.get(ak) is not None:
            a, unit = b.get(ak), str(b.get(uk) or "hour").strip().lower()
        elif b.get(hk) is not None:
            a, unit = b.get(hk), "hour"
        else:
            return 0
        if isinstance(a, bool) or (isinstance(a, float) and a != int(a)):
            return 0
        a = int(a)
    except (TypeError, ValueError, OverflowError):
        return 0
    mul = ADD_UNITS.get(unit)
    if not mul or a <= 0 or a > 99999:
        return 0
    return a * mul if a * mul <= ADD_MAX_SEC else 0


def _bonus(rec):
    """Tổng số GIÂY đã cộng thêm cho key (nút +1 giờ / tặng giờ lúc tạo). Key cũ không có trường này = 0."""
    try:
        return max(0, int(rec.get("bonus") or 0))
    except (TypeError, ValueError):
        return 0


def _add_time(rec, secs, now):
    """Cộng `secs` giây cho key. Đã kích hoạt: dời hạn (key đã hết hạn thì tính từ bây giờ). Chưa kích hoạt: cộng dồn vào bonus, áp dụng khi kích hoạt."""
    rec["bonus"] = _bonus(rec) + int(secs)
    if _activated(rec):
        rec["exp"] = max(int(rec.get("exp") or 0), int(now)) + int(secs)


def _pkg_secs(rec, default_days=1):
    """Thời lượng GÓI của key (giây). Key tặng theo GIỜ (gifcode) có trường "secs"; key thường = days * 86400."""
    try:
        sc = int(rec.get("secs") or 0)
    except (TypeError, ValueError):
        sc = 0
    if sc > 0:
        return sc
    try:
        d = int(rec.get("days") or 0)
    except (TypeError, ValueError):
        d = 0
    return max(d, default_days) * 86400


def _activate(rec, now):
    """Kích hoạt lần đầu: bắt đầu tính hạn từ `now` (exp = now + số ngày của gói). Trả True nếu VỪA kích hoạt (nơi gọi phải _kv_save)."""
    if _activated(rec):
        return False
    rec["act"] = now
    rec["exp"] = now + _pkg_secs(rec) + _bonus(rec)
    return True


def _left_sec(rec, now):
    """Số giây còn lại; key chưa kích hoạt = trọn gói (days * 86400)."""
    if _activated(rec):
        return max(0, int(rec.get("exp") or 0) - int(now))
    return _pkg_secs(rec, 0) + _bonus(rec)


def _max_dev(rec):
    """Số thiết bị tối đa của key (key cũ chưa có max_dev = KEY_DEV_DEFAULT)."""
    try:
        return max(1, int(rec.get("max_dev") or KEY_DEV_DEFAULT))
    except (TypeError, ValueError):
        return KEY_DEV_DEFAULT


def _dev_find(devs, hw, alts=(), fresh=False):
    """Khoá của thiết bị ĐÃ GẮN ứng với request, không có -> None. KHÔNG dùng IP.
       1) mã chính hw trùng khoá thiết bị, hoặc trùng 1 mã phụ máy đó đã được học  -> đúng máy.
       2) chỉ khi client báo fresh (máy vừa mất bộ nhớ nên không còn mã cũ): mã dự phòng alts trùng khoá / mã phụ -> nhận lại máy cũ.
          Máy KHÁC (còn mã riêng của nó) không bao giờ được nhận nhầm bằng alts."""
    if hw in devs:
        return hw
    for k, v in devs.items():
        if hw in (v.get("alt") or ()):
            return k
    if fresh:
        for a in alts:
            if a in devs:
                return a
        for k, v in devs.items():
            al = v.get("alt") or ()
            if any(a in al for a in alts):
                return k
    return None


def _dev_learn(dv, key, ids):
    """Nhớ thêm mã phụ cho thiết bị đã khớp (để lần sau mất bộ nhớ / đổi công thức vẫn nhận ra máy). Trả True nếu có thay đổi."""
    al = dv.get("alt")
    if not isinstance(al, list):
        al = dv["alt"] = []
    ch = False
    for i in ids:
        if i and i != key and i not in al:
            al.append(i)
            ch = True
    if len(al) > DEV_ALIAS_MAX:
        del al[:-DEV_ALIAS_MAX]
        ch = True
    return ch


def _dev_use(rec, hw, ip, ua, now, alts=(), fresh=False, bind=True):
    """Dùng key trên thiết bị hw: đã gắn -> cập nhật "lần dùng gần nhất" (tối đa 1 lần / HWID_TOUCH_SEC) + học mã phụ;
    chưa gắn -> gắn thêm nếu key còn chỗ (số thiết bị < max_dev) và bind=True. Gọi trong _kv_lock với rec lấy từ _kv_load().
    IP chỉ được GHI LẠI cho admin xem, KHÔNG bao giờ dùng để chặn -> đổi mạng / đổi IP không ảnh hưởng.
    Trả (ok, lỗi, changed): changed=True -> nơi gọi phải _kv_save."""
    devs = rec.get("devs")
    if not isinstance(devs, dict):
        devs = rec["devs"] = {}
    k = _dev_find(devs, hw, alts, fresh)
    if k is not None:
        dv = devs[k]
        ch = _dev_learn(dv, k, [hw] if fresh else [hw, *alts])
        if now - int(dv.get("last") or 0) >= HWID_TOUCH_SEC:
            dv["last"], dv["ip"] = now, ip
            rec["last"], rec["last_ip"] = now, ip
            ch = True
        return True, "", ch
    if not bind:
        return False, "thiet bi chua gan vao key", False
    cap = _max_dev(rec)
    if len(devs) >= cap:
        return False, (f"Key đã đủ {cap} thiết bị — thiết bị này chưa được gắn với key (đổi mạng / đổi IP KHÔNG ảnh hưởng, chỉ máy khác mới bị chặn). "
                       f"Nhờ admin reset / gỡ thiết bị cũ hoặc xin key có nhiều thiết bị hơn. Mã thiết bị của bạn: {hw[:8]}…{hw[-4:]}"), False
    dv = devs[hw] = {"first": now, "last": now, "ip": ip, "ua": str(ua or "")[:80]}
    if not fresh:
        _dev_learn(dv, hw, alts)
    rec["last"], rec["last_ip"] = now, ip
    return True, "", True


def _key_game(rec):
    """Game của key người dùng: "sun" | "hit"; key cũ chưa gán game -> KEY_LEGACY_GAME ("all" = mọi game)."""
    g = str(rec.get("game") or "").strip().lower()
    if g == "tele68":                                  # tên cũ -> LC79 (key TELE-... đã tạo trước vẫn dùng được, chỉ cho game LC79)
        g = "lc79"
    if g in _KEY_DEAD_GAMES:                           # game đã gỡ (68GB): key giữ nguyên game cũ -> không khớp endpoint nào, không lên quyền "mọi game"
        return g
    return g if g in KEY_GAMES else KEY_LEGACY_GAME


def _game_ok(kg, game):
    """Key thuộc game `kg` có được dùng cho `game` không (game None = endpoint không gắn game cụ thể -> mọi key hợp lệ)."""
    if kg == "autolc" or game == "autolc":                # key AUTO CƯỢC LC chỉ dùng cho /tool/autocuoc; key cũ "all" cũng KHÔNG vào được auto cược
        return kg == game
    if game in ("betvip", "max789"):                       # BetVip / Max789: CHỈ key đúng game đó — key cũ "mọi game" (all) không tự mở thêm game mới
        return kg == game
    return game is None or kg == "all" or kg == game


def _key_tables(kg):
    """Các khoá lịch sử (hist_clear) mà key thuộc game `kg` được thao tác."""
    out = set()
    if kg in ("all", "sun"):
        out.add("sun")
    for k, tb in HIT_TABLES.items():                   # mỗi bàn thuộc 1 game của key (Hit: 2 bàn · LC79: 2 bàn LC)
        if kg in ("all", tb.kgame):
            out.add(k)
    return out


def _path_game(p):
    """Game mà endpoint thuộc về (None = endpoint chung: mọi key hợp lệ đều gọi được)."""
    if p in ("/api/predictsun", "/api/predict"):
        return "sun"
    if p in ("/api/predicthittxthuong", "/api/predicthittxmd5"):
        return "hit"
    if p in ("/api/predictlcmd5", "/api/predictlchu", "/api/predicttele68txmd5"):
        return "lc79"
    if p in ("/api/predictbetvipmd5", "/api/predictbetviphu"):
        return "betvip"
    if p in ("/api/predictmax789md5", "/api/predictmax789hu"):
        return "max789"
    if p == "/api/notice":                                 # thông báo: game lấy từ ?game= (danh sách trắng) -> key game khác bị 403, KHÔNG đọc được thông báo game khác
        g = (request.args.get("game") or "").strip().lower()
        g = "lc79" if g == "tele68" else g
        return g if g in NOTICE_GAMES else None
    return None


WRONG_GAME_MSG = "Key này chỉ dùng cho game"


def _own_user_key(s, r):
    """Admin phụ chỉ động được vào key NGƯỜI DÙNG do chính mình tạo (hoặc MỌI key người dùng nếu được cấp quyền keys_all); admin chính động được mọi key."""
    if s["r"] == "main":
        return True
    if r.get("type") != "user":
        return False
    return "keys_all" in (s.get("perms") or ()) or (r.get("by") == "sub" and r.get("by_name") == s["n"])


# ─ phiên đăng nhập admin (SEC2): token NGẪU NHIÊN 256-bit, server chỉ lưu SHA-256 của nó (không có khoá ký nào để lộ / giả mạo) ─
#   · mỗi phiên có thêm KHOÁ KÝ RIÊNG `sk` (chỉ trả 1 lần lúc đăng nhập). MỌI request admin phải kèm X-Ts + X-Nonce + X-Sig = HMAC-SHA256(sk, METHOD\nPATH?QUERY\nTS\nNONCE\nSHA256(body)).
#     -> chặn: chèn / sửa request giữa đường, phát lại (replay) request cũ, dùng token bị lộ trong log / Referer mà không có `sk`.
#   · nonce chỉ dùng 1 lần (cache 3 phút), lệch giờ tối đa SEC_SIGN_SKEW giây · phiên chết sau SESS_IDLE giây không hoạt động / SESS_ABS giây tuyệt đối · bị gắn với User-Agent đã đăng nhập.
#   · chạy đúng với gunicorn --workers 1 (đã bắt buộc bởi auto cược). Restart server = phiên admin mất, đăng nhập lại.
SESS_IDLE = _env_num("SUNVIW_SESS_IDLE", 30 * 60, int)
SESS_ABS = _env_num("SUNVIW_SESS_ABS", 8 * 3600, int)
SEC_SIGN_ADMIN = _env_bool("SUNVIW_SIGN_ADMIN", True)
SEC_SIGN_SKEW = _env_num("SUNVIW_SIGN_SKEW", 60, int)
_sess = {}
_sess_lock = threading.Lock()
_nonce_seen = {}
SESS_MAX = 200


def _sh(x):
    return hashlib.sha256(("sunviw-sess:" + str(x)).encode("utf-8")).hexdigest()


def _ua_h():
    return hashlib.sha256(request.headers.get("User-Agent", "").encode("utf-8", "ignore")).hexdigest()[:24]


def _tok_make(role, name, key="", hw=""):
    """Tạo phiên. Trả token (chuỗi). Khoá ký sk lấy bằng _tok_sk(token) ngay sau đó (chỉ 1 lần)."""
    sid, sk = secrets.token_urlsafe(32), secrets.token_hex(32)
    now = time.time()
    with _sess_lock:
        for h in [h for h, v in _sess.items() if v["abs"] < now or v["last"] + SESS_IDLE < now]:
            del _sess[h]
        if len(_sess) >= SESS_MAX:                       # đầy -> bỏ phiên cũ nhất
            del _sess[min(_sess, key=lambda h: _sess[h]["last"])]
        _sess[_sh(sid)] = {"r": role, "n": name, "k": key, "h": hw, "ua": _ua_h(), "ip": client_ip(), "sk": sk,
                           "t0": now, "last": now, "abs": now + SESS_ABS}
    flask_g._sk_once = sk
    return sid


def _tok_pair(role, name, key="", hw=""):
    t = _tok_make(role, name, key, hw)
    return {"token": t, "sk": flask_g._sk_once}


def _tok_kill(token):
    with _sess_lock:
        _sess.pop(_sh(token), None)


def _audit(ev, **kw):
    """Nhật ký bảo mật (JSON / dòng). KHÔNG bao giờ ghi key / mật khẩu / token."""
    try:
        rec = {"t": int(time.time()), "ev": ev, "ip": client_ip(), "path": request.path, "ua": request.headers.get("User-Agent", "")[:60]}
        rec.update(kw)
        pth = os.environ.get("SUNVIW_AUDIT_PATH", _data_path("sunviw_audit.log"))
        if os.path.exists(pth) and os.path.getsize(pth) > 2 * 1024 * 1024:
            os.replace(pth, pth + ".1")
        with open(pth, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:  # noqa: BLE001
        pass


def _sig_ok(sess):
    """Kiểm chữ ký request admin (xem khối trên). True nếu hợp lệ + nonce chưa dùng."""
    if not SEC_SIGN_ADMIN:
        return True
    ts, nonce, sig = request.headers.get("X-Ts", ""), request.headers.get("X-Nonce", ""), request.headers.get("X-Sig", "")
    if not (ts.isdigit() and 8 <= len(nonce) <= 64 and re.fullmatch(r"[A-Za-z0-9_-]+", nonce) and re.fullmatch(r"[0-9a-f]{64}", sig)):
        return False
    now = time.time()
    if abs(now - int(ts)) > SEC_SIGN_SKEW:
        return False
    qs = request.query_string.decode("latin-1")
    msg = "\n".join((request.method, request.path + ("?" + qs if qs else ""), ts, nonce, hashlib.sha256(request.get_data(cache=True)).hexdigest()))
    good = hmac.new(sess["sk"].encode(), msg.encode("utf-8", "ignore"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(good, sig):
        return False
    nk = sess["sid_h"] + ":" + nonce
    with _sess_lock:
        if len(_nonce_seen) > 20000:
            for k in [k for k, e in _nonce_seen.items() if e < now]:
                del _nonce_seen[k]
        if nk in _nonce_seen:                              # PHÁT LẠI request cũ -> từ chối
            return False
        _nonce_seen[nk] = now + 180
    return True


def _tok_check():
    """Trả {"r","n","k"} nếu X-Admin-Token + chữ ký hợp lệ, ngược lại None (kết quả cache trong 1 request — nonce chỉ dùng 1 lần).
    Admin phụ: key còn tồn tại + còn hạn + đúng THIẾT BỊ đã đăng nhập + máy đó vẫn gắn vào key (admin chính reset / gỡ / xóa key -> phiên chết ngay). Không xét IP."""
    c = getattr(flask_g, "_tok_res", False)
    if c is not False:
        return c
    flask_g._tok_res = None
    t = request.headers.get("X-Admin-Token", "")
    if not t or len(t) > 100:
        return None
    sh = _sh(t)
    now = time.time()
    with _sess_lock:
        v = _sess.get(sh)
        if v is None:
            return None
        if v["abs"] < now or v["last"] + SESS_IDLE < now:
            _sess.pop(sh, None)
            return None
        if not hmac.compare_digest(v["ua"], _ua_h()):      # khác thiết bị: từ chối nhưng KHÔNG huỷ phiên (kẻ cắp token không được phép đá admin thật ra)
            return None
        sess = dict(v, sid_h=sh)
    if not _sig_ok(sess):
        _audit("sig_fail", role=sess["r"])
        return None
    with _sess_lock:
        if sh in _sess:
            _sess[sh]["last"] = now
    try:
        if sess["r"] == "main":
            flask_g._tok_res = {"r": "main", "n": ADMIN_MAIN_NAME, "k": "", "sh": sh, "perms": list(PERM_IDS)}
            return flask_g._tok_res
        if sess["r"] == "sub":
            hw, alts, hfresh = req_hw_ids()
            if not hw:
                return None
            inow = int(now)
            with _kv_lock:
                d = _kv_load()
                rec = d["keys"].get(sess["k"])
                if rec and rec.get("type") == "sub" and rec.get("owner") == sess["n"] and not _is_expired(rec, inow):
                    devs = rec.get("devs") if isinstance(rec.get("devs"), dict) else {}
                    kr = _dev_find(devs, hw, alts, hfresh)
                    if kr is not None and kr == _dev_find(devs, sess.get("h", "")):
                        _, _, ch = _dev_use(rec, hw, client_ip(), request.headers.get("User-Agent", ""), inow, alts, hfresh, bind=False)
                        if ch:
                            try:
                                _kv_save(d)
                            except OSError:
                                pass
                        flask_g._tok_res = {"r": "sub", "n": sess["n"], "k": sess["k"], "sh": sh, "perms": _sub_perms(rec)}
                        return flask_g._tok_res
    except Exception:  # noqa: BLE001
        pass
    return None


# ─ chống dò mật khẩu / key: sai quá LOGIN_MAX_FAIL lần thì khóa IP ─
_rl = {}
_rl_lock = threading.Lock()


def _rl_wait(ip):
    with _rl_lock:
        r = _rl.get(ip)
        return max(0, int(r[2] - time.time())) if r else 0


def _rl_fail(ip):
    now = time.time()
    with _rl_lock:
        if len(_rl) > 5000:
            _rl.clear()
        r = _rl.get(ip)
        if not r or now - r[1] > LOGIN_LOCK_SEC:
            r = _rl[ip] = [0, now, 0.0]
        r[0] += 1
        if r[0] >= LOGIN_MAX_FAIL:
            r[2] = now + LOGIN_LOCK_SEC


def _rl_reset(ip):
    with _rl_lock:
        _rl.pop(ip, None)


def _key_price(days):
    """Giá bán (VNĐ) của gói `days` ngày; gói chưa có giá -> 0."""
    try:
        return int(KEY_PRICE.get(int(days), 0))
    except (TypeError, ValueError):
        return 0


def _rev_record(d, k, rec, now):
    """(ĐÃ TẮT) Trước đây ghi doanh thu khi key được kích hoạt. Nay doanh thu CHỈ tính key bán qua bot Telegram (xem _bot_ledger_add) -> hàm này không làm gì."""
    return


def _vn_day_start(now):
    """Mốc 00:00 (giờ VN) của NGÀY chứa `now` (epoch giây). Tính bằng số học nên không phụ thuộc múi giờ máy chủ."""
    now = int(now)
    return now - (now + VN_UTC_OFFSET) % 86400


def _vn_week_start(now):
    """Mốc 00:00 THỨ HAI (giờ VN) của TUẦN chứa `now` (tuần tính T2 -> CN)."""
    ds = _vn_day_start(now)
    wd = ((ds + VN_UTC_OFFSET) // 86400 + 3) % 7          # 1970-01-01 là thứ Năm -> T2 = 0 … CN = 6
    return ds - wd * 86400


def _revenue_calc(d, now):
    """Doanh thu CHỈ từ key khách mua qua bot Telegram (số tiền khách trả), tách theo game:
         · "ngay"  = HÔM NAY: từ 00:00 hôm nay (giờ VN) — qua 00:00 là về 0
         · "tuan"  = TUẦN NÀY: từ 00:00 thứ Hai (giờ VN)
         · "thang" = 30 ngày gần nhất (hôm nay + 29 ngày trước)
       Key tạo ở panel admin + key tặng (gifcode) KHÔNG tính. Mỗi cửa sổ có thêm "tu" / "den" để trang admin tự làm mới khi qua mốc."""
    ds, ws = _vn_day_start(now), _vn_week_start(now)
    wins = (("ngay", ds, ds + 86400), ("tuan", ws, ws + 7 * 86400), ("thang", _vn_day_start(int(now) - 29 * 86400), None))
    games = list(BOT_GAMES)
    out = {w: {"tu": t0, "den": t1, "tong": 0, "so_key": 0, "chua_co_gia": 0, "key_tang": 0,
               "game": {g: {"tien": 0, "so_key": 0, "key_tang": 0} for g in games}} for w, t0, t1 in wins}
    for day, per in (((d.get("bot") or {}).get("days")) or {}).items():
        try:
            t = _calendar.timegm(time.strptime(day, "%Y%m%d")) - VN_UTC_OFFSET
        except (ValueError, OverflowError):
            continue
        if not isinstance(per, dict):
            continue
        for g, e in per.items():
            if g not in games or not isinstance(e, dict):
                continue
            for w, t0, t1 in wins:
                if t >= t0 and (t1 is None or t < t1):
                    o = out[w]
                    tien, n, tang = int(e.get("t") or 0), int(e.get("n") or 0), int(e.get("g") or 0)
                    o["tong"] += tien
                    o["so_key"] += n
                    o["key_tang"] += tang
                    o["game"][g]["tien"] += tien
                    o["game"][g]["so_key"] += n
                    o["game"][g]["key_tang"] += tang
    return out


# ── [VÁ P3] CHỐNG CHIA SẺ KEY: HWID do client tự gửi nên ai có (key + HWID) đều dùng được từ MỌI máy / MỌI IP cùng lúc.
#    Server không chặn được việc copy HWID, nhưng PHÁT HIỆN được: 1 key bị gọi từ quá nhiều IP KHÁC NHAU trong SHARE_WINDOW giây (sau khi đã qua kiểm tra thiết bị)
#    -> tạm khóa key SHARE_COOLDOWN giây + ghi nhật ký "key_share" (xem sunviw_audit.log). IPv6 gộp theo /64. Chỉ tính SAU khi key + HWID hợp lệ -> kẻ có key nhưng
#    không có HWID không thể làm khóa key của khách thật.
#    SUNVIW_SHARE_GUARD=1 (mặc định, khóa) | log (chỉ ghi nhật ký) | 0 (tắt) · SUNVIW_SHARE_IPS (ngưỡng tối thiểu, mặc định 6; ngưỡng thực = max(giá trị này, 3 × số thiết bị tối đa của key))
SHARE_GUARD = os.environ.get("SUNVIW_SHARE_GUARD", "1").strip().lower()
SHARE_WINDOW = _env_num("SUNVIW_SHARE_WINDOW", 600, int)
SHARE_MIN_IPS = _env_num("SUNVIW_SHARE_IPS", 6, int)
SHARE_COOLDOWN = _env_num("SUNVIW_SHARE_COOLDOWN", 600, int)
_share_seen, _share_block, _share_lock = {}, {}, threading.Lock()


def _ip_bucket(ip):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return str(ip)
    return str(ipaddress.ip_network(f"{a}/64", strict=False)) if a.version == 6 else str(a)


def _share_exceeded(k, rec, ip, now):
    """True nếu key `k` đang bị khóa tạm vì nghi chia sẻ (hoặc vừa vượt ngưỡng số IP khác nhau)."""
    if SHARE_GUARD in ("0", "off", "false", "no") or not ip or ip == "unknown":
        return False
    cap = max(SHARE_MIN_IPS, 3 * _max_dev(rec))
    b = _ip_bucket(ip)
    with _share_lock:
        if len(_share_seen) > 5000:
            for kk in [kk for kk, v in _share_seen.items() if not v or max(v.values()) < now - SHARE_WINDOW]:
                _share_seen.pop(kk, None)
            for kk in [kk for kk, t in _share_block.items() if t < now]:
                _share_block.pop(kk, None)
        if SHARE_GUARD != "log" and _share_block.get(k, 0) > now:
            return True
        seen = _share_seen.setdefault(k, {})
        seen[b] = now
        for x in [x for x, t in seen.items() if t < now - SHARE_WINDOW]:
            del seen[x]
        if len(seen) <= cap:
            return False
        n_ip = len(seen)
        _share_seen.pop(k, None)
        if SHARE_GUARD != "log":
            _share_block[k] = now + SHARE_COOLDOWN
    try:
        _audit("key_share", key=k[:9] + "…", ips=n_ip, cap=cap, mode=SHARE_GUARD)
    except Exception:  # noqa: BLE001
        pass
    return SHARE_GUARD != "log"


def _check_user_key(k, hw=None, ip="", ua="", alts=(), fresh=False, game=None, bind=True):
    """(record, lỗi, đã_tồn_tại, game_của_key). Chỉ key loại 'user' còn hạn VÀ đúng game (nếu `game` được truyền) mới qua; sai game -> lỗi bắt đầu bằng WRONG_GAME_MSG, KHÔNG gắn thiết bị. Có HWID -> kiểm tra / gắn thiết bị (đủ chỗ mới gắn thêm) và ghi "lần dùng gần nhất";
    không có HWID mà HWID_REQUIRED bật -> từ chối. `ip` chỉ để ghi lại, không dùng để chặn."""
    k = _norm_key(k)
    if not k:
        return None, "thieu key", False, None
    with _kv_lock:
        d = _kv_load()
        r = d["keys"].get(k)
        if not r or r.get("type") != "user":
            return None, "key khong hop le", False, None
        now = int(time.time())
        kg = _key_game(r)
        if _is_expired(r, now):
            return None, "key da het han", True, kg
        if not _game_ok(kg, game):
            return None, (f"{WRONG_GAME_MSG} {KEY_GAME_LABEL.get(kg, kg)} — không dùng được cho game {KEY_GAME_LABEL.get(game, game)}. "
                          f"Hãy dùng key {KEY_GAME_LABEL.get(game, game)} (hoặc xin admin tạo key {KEY_GAME_LABEL.get(game, game)})."), True, kg
        if not bind:                                     # bind=False: KHÔNG gắn / giới hạn thiết bị (auto cược LC chỉ vào nhánh này khi đặt SUNVIW_AB_BIND_DEVICE=0)
            ch = False
        elif hw:
            ok, err, ch = _dev_use(r, hw, ip, ua, now, alts, fresh)
            if not ok:
                return None, err, True, kg
        elif HWID_REQUIRED:
            return None, "Thiếu mã thiết bị (HWID) — gửi header X-HWID hoặc ?hwid= cùng key.", True, kg
        else:
            ch = False
        if _share_exceeded(k, r, ip, now):               # [VÁ P3] nghi chia sẻ key (quá nhiều IP khác nhau cùng dùng)
            return None, "Key đang được dùng từ quá nhiều địa chỉ mạng cùng lúc (nghi chia sẻ key) — thử lại sau vài phút hoặc liên hệ admin.", True, kg
        if _activate(r, now):                            # lần dùng THÀNH CÔNG đầu tiên (đúng game + gắn được thiết bị) -> bắt đầu tính hạn từ đây
            ch = True
            _rev_record(d, k, r, now)                    # ghi sổ doanh thu (giá chốt ngay lúc kích hoạt)
        if ch:
            try:
                _kv_save(d)
            except OSError:
                pass
        return r, "", True, kg


# ═══════════════════════════════════════════════════════════════════════════
#  🛂  DUYỆT THIẾT BỊ VÀO PANEL /api/html  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Panel /api/html KHÔNG còn ô nhập key. Ai mở trang cũng chỉ thấy bảng "Đang chờ admin duyệt": panel tự gửi yêu cầu (kèm HWID thiết bị) tới
#   POST/GET /api/panel/status -> thiết bị vào danh sách CHỜ DUYỆT. Admin CHÍNH vào /api/admin -> mục "Duyệt thiết bị vào panel HTML" -> Duyệt / Từ chối / Gỡ quyền.
#   Được duyệt xong, panel tự mở (không cần tải lại), KHÔNG cần key, và vào được CẢ SUN LẪN HIT (2 bàn).
#   Thiết bị đã duyệt cũng gọi thẳng được /api/predictsun · /api/predicthittxthuong · /api/predicthittxmd5 · /api/ips · /api/history/clear không cần key
#   (cổng _gate_key nhận HWID đã duyệt). Key người dùng + tool (X-User-Key + X-HWID) vẫn chạy y như trước, KHÔNG đổi.
#   Gỡ quyền / xóa thiết bị khỏi danh sách -> panel của máy đó bị khóa lại ngay (trong ~3 giây) và phải xin duyệt lại.
#   HWID nhận diện y như hệ key (mã đã lưu localStorage + cookie, mã phụ phần cứng): đổi mạng / đổi IP không ảnh hưởng, IP chỉ GHI LẠI để admin xem.
#   🚫 DANH SÁCH ĐEN (BAN): admin chính bấm "Ban" ở 1 thiết bị -> thiết bị đó (theo HWID) VÀ IP của nó bị chặn HOÀN TOÀN khỏi /api/html + /api/panel/status:
#      server trả HTTP 404 "Not Found" y như trang web không tồn tại / sập. Máy khác dùng cùng IP bị ban cũng 404. Ban KHÔNG ảnh hưởng tool: /api/predict* · /api/key/check ... vẫn chạy bình thường bằng key.
#      Bỏ ban: nút "Bỏ ban" ở tab "Danh sách đen" (gỡ cả thiết bị lẫn IP, máy đó phải xin duyệt lại từ đầu).
#   PANEL_DEV_PATH             file lưu danh sách thiết bị (env SUNVIW_PANEL_DEV_PATH; mặc định <DATA_DIR>/sunviw_panel_devices.json). Railway: nằm cùng Volume với file key.
#   PANEL_MAX_DEVICES          trần số thiết bị lưu (đầy -> bỏ yêu cầu CHỜ DUYỆT cũ nhất; thiết bị đã duyệt / từ chối không bị xóa tự động)
#   PANEL_MAX_PENDING_PER_IP   mỗi IP chỉ được có tối đa N yêu cầu đang chờ duyệt cùng lúc (chống spam HWID giả) — env SUNVIW_PANEL_PENDING_PER_IP
PANEL_DEV_PATH = os.environ.get("SUNVIW_PANEL_DEV_PATH", _data_path("sunviw_panel_devices.json"))
PANEL_MAX_DEVICES = 2000
PANEL_MAX_PENDING_PER_IP = _env_num("SUNVIW_PANEL_PENDING_PER_IP", 10, int)
PANEL_TOUCH_SEC = 60                                  # ghi "thấy lần cuối" tối đa 1 lần / phút / thiết bị
_pv_lock = threading.RLock()
_pv_cache = {"sig": None, "d": None}                  # cache theo (mtime, size) của file -> panel poll 3s/lần không đọc lại file; vẫn đúng khi nhiều worker cùng ghi


def _pv_load():
    """{"devs": {hwid: {"st": pending|approved|denied, "first", "last", "ip", "ua", "alt": [...], "dec_at", "dec_by"}}}. Gọi trong _pv_lock."""
    try:
        stt = os.stat(PANEL_DEV_PATH)
        sig = (stt.st_mtime_ns, stt.st_size)
    except OSError:
        return {"devs": {}}
    if _pv_cache["sig"] == sig and _pv_cache["d"] is not None:
        return _pv_cache["d"]
    try:
        with open(PANEL_DEV_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get("devs"), dict):
            _pv_cache.update(sig=sig, d=d)
            return d
    except Exception:  # noqa: BLE001
        pass
    return {"devs": {}}


def _pv_save(d):
    """Ghi file thiết bị (atomic). Trả True nếu ghi được. Gọi trong _pv_lock."""
    try:
        tmp = PANEL_DEV_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        os.replace(tmp, PANEL_DEV_PATH)
        _chmod600(PANEL_DEV_PATH)
        stt = os.stat(PANEL_DEV_PATH)
        _pv_cache.update(sig=(stt.st_mtime_ns, stt.st_size), d=d)
        return True
    except OSError:
        _pv_cache.update(sig=None, d=None)             # bỏ cache để lần sau đọc lại file thật (d có thể đã bị sửa dở)
        return False


def _tok_hash(t):
    return hashlib.sha256(("sunviw-devtok:" + str(t)).encode("utf-8")).hexdigest()


def _req_dev_token():
    """Token thiết bị: cookie HttpOnly `sv_dt` (panel tự gửi) hoặc header X-Device-Token (tool chạy trên máy đã duyệt)."""
    return (request.headers.get("X-Device-Token") or request.cookies.get(DEV_COOKIE) or "").strip()[:96]


def _tok_issue(dv):
    t = secrets.token_urlsafe(32)                       # 256-bit ngẫu nhiên; server chỉ lưu SHA-256
    dv["tok"] = _tok_hash(t)
    flask_g._new_dev_tok = t                            # _cors đặt cookie vào response
    return t


def _panel_access(hw, alts=(), fresh=False, ip="", ua="", create=True, bind=False):
    """Trạng thái của thiết bị với panel: 'approved' | 'pending' | 'denied' | 'limit' | 'none' (chưa có và create=False).
    ⚑ HWID do client tự gửi nên ai biết (hoặc đoán trùng) HWID của máy đã duyệt đều giả được -> mỗi thiết bị còn có TOKEN ngẫu nhiên do SERVER cấp (cookie HttpOnly).
       · token khớp 1 bản ghi -> chính là máy đó (token là thông tin xác thực chính).
       · HWID khớp bản ghi ĐÃ CÓ token nhưng request không mang token đúng -> KHÔNG phải máy đó (trùng / giả HWID): coi như thiết bị mới, tạo bản ghi riêng chờ duyệt.
       · bản ghi cũ (duyệt trước bản vá, chưa có token): bind=True (chỉ ở /api/panel/status, tức trình duyệt panel thật) thì gắn token ngay; DEV_TOKEN_STRICT bật thì chưa được vào tới khi admin gỡ + duyệt lại.
    create=True: thiết bị lạ -> tạo yêu cầu CHỜ DUYỆT. IP chỉ ghi lại, không dùng để chặn."""
    now = int(time.time())
    th = _tok_hash(_req_dev_token()) if _req_dev_token() else ""
    with _pv_lock:
        d = _pv_load()
        devs = d["devs"]
        k, legacy = None, False
        if th:
            for kk, vv in devs.items():
                if vv.get("tok") and hmac.compare_digest(str(vv["tok"]), th):
                    k = kk
                    break
        if k is None:
            k0 = _dev_find(devs, hw, alts, fresh)
            if k0 is not None and not devs[k0].get("tok"):
                k, legacy = k0, True
        if k is not None:
            dv = devs[k]
            st = dv.get("st") if dv.get("st") in ("approved", "pending", "denied", "banned") else "pending"
            ch = False
            if legacy:
                if st == "approved" and DEV_TOKEN_STRICT:
                    return "pending"                    # strict: máy cũ phải được admin gỡ + duyệt lại
                if bind:
                    _tok_issue(dv)
                    ch = True
            ch = _dev_learn(dv, k, [hw] if fresh else [hw, *alts]) or ch
            if now - int(dv.get("last") or 0) >= PANEL_TOUCH_SEC:
                dv["last"], dv["ip"], dv["ua"] = now, ip, str(ua or "")[:120]
                ch = True
            if ch:
                _pv_save(d)
            return st
        if not create:
            return "none"
        if sum(1 for v in devs.values() if v.get("st") == "pending" and v.get("ip") == ip) >= PANEL_MAX_PENDING_PER_IP:
            return "limit"
        if len(devs) >= PANEL_MAX_DEVICES:
            old = [x for x, v in devs.items() if v.get("st") == "pending"]
            if not old:
                return "limit"
            del devs[min(old, key=lambda x: devs[x].get("last") or 0)]
        key = hw
        while key in devs:                              # HWID này đã thuộc máy khác (có token riêng) -> bản ghi riêng cho máy này
            key = hw[:40] + "-" + secrets.token_hex(4)
        dv = devs[key] = {"st": "pending", "first": now, "last": now, "ip": ip, "ua": str(ua or "")[:120], "alt": []}
        _tok_issue(dv)
        if not fresh:
            _dev_learn(dv, key, alts)
        _pv_save(d)
        return "pending"


def _panel_approved(hw, alts=(), fresh=False, ip="", ua=""):
    """Thiết bị này đã được admin chính duyệt vào panel chưa (không tạo yêu cầu mới)."""
    return bool(hw) and _panel_access(hw, alts, fresh, ip, ua, create=False) == "approved"


def _panel_banned(hw, alts=(), fresh=False, ip=""):
    """Request này có bị BAN khỏi panel /api/html không: IP nằm trong danh sách đen HOẶC thiết bị (HWID) bị ban. Chỉ đọc, không tạo yêu cầu mới."""
    with _pv_lock:
        d = _pv_load()
        if ip and ip != "unknown" and ip in (d.get("bans") or {}):
            return True
        if hw:
            devs = d["devs"]
            k = _dev_find(devs, hw, alts, fresh)
            if k is not None and devs[k].get("st") == "banned":
                return True
        th = _tok_hash(_req_dev_token()) if _req_dev_token() else ""
        if th:                                          # thiết bị bị ban cũng bị nhận ra bằng token (đổi HWID không thoát ban)
            for v in d["devs"].values():
                if v.get("st") == "banned" and v.get("tok") and hmac.compare_digest(str(v["tok"]), th):
                    return True
    return False


def panel_health():
    with _pv_lock:
        d = _pv_load()
        devs = d["devs"]
        c = {"pending": 0, "approved": 0, "denied": 0, "banned": 0}
        for v in devs.values():
            if v.get("st") in c:
                c[v["st"]] += 1
        c["ip_banned"] = len(d.get("bans") or {})
    return dict(tong=len(devs), **c)


_PANEL_MSG = {"approved": "Thiết bị đã được duyệt.",
              "pending": "Đang chờ admin chính duyệt thiết bị này.",
              "denied": "Admin chính đã từ chối thiết bị này.",
              "limit": "Mạng này đã gửi quá nhiều yêu cầu chờ duyệt — nhờ admin xử lý bớt rồi thử lại."}


@app.route("/api/panel/status", methods=["GET", "POST"])
def api_panel_status():
    """Panel /api/html gọi 3 giây / lần: gửi yêu cầu duyệt (lần đầu) và hỏi trạng thái. Trả {"ok": true, "status": "approved"} khi đã được duyệt,
    còn lại "pending" | "denied" | "limit". Không cần key."""
    hw, alts, hfresh = req_hw_ids(request.get_json(silent=True) or {})
    if _panel_banned(hw, alts, hfresh, client_ip()):
        abort(404)                                      # bị ban -> giả như trang không tồn tại
    if not hw:
        abort(404)                                      # không có HWID = không phải panel thật -> 404 (không lộ đường này tồn tại)
    if not _rate_ok(f"ps:{hw}:{client_ip()}", 90):
        return _too_many()
    st = _panel_access(hw, alts, hfresh, client_ip(), request.headers.get("User-Agent", ""), bind=True)
    return _json({"ok": st == "approved", "status": st, "loi": _PANEL_MSG.get(st, "")}, 429 if st == "limit" else 200)


_GATED_EXACT = {"/api/notice", "/api/predictsun", "/api/predict", "/api/predicthittxthuong", "/api/predicthittxmd5", "/api/predictlcmd5", "/api/predictlchu", "/api/predicttele68txmd5", "/api/predictbetvipmd5", "/api/predictbetviphu", "/api/predictmax789md5", "/api/predictmax789hu", "/api/ips", "/api/ips/clear", "/api/history/clear", "/api/history/regrade", "/api/history/wipe"}


# ═══════════════════════════════════════════════════════════════════════════
#  🔌  OFF SERVER THEO TỪNG BÀN / GAME (tab "Off server" ở /api/admin, CHỈ ADMIN CHÍNH bật/tắt)  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Mỗi bàn có công tắc RIÊNG:  sun · hittxthuong (Hit · TX Thường) · hittxmd5 (Hit · TX MD5) · lcmd5 (LC · MD5) · lchu (LC · Hũ) · betvipmd5 (BetVip · MD5) · betviphu (BetVip · Hũ)
#   Có nút nhóm theo game (Sun · Hit · LC79) và nút TẤT CẢ. Tắt bàn nào thì CHỈ tool dùng bàn đó không lấy được dự đoán, các bàn còn lại chạy bình thường.
#   Bàn OFF: server VẪN chạy (poller quét API, 13 logic / WR / AF / lưu ván đã chấm không đổi) và panel HTML /api/html VẪN cập nhật dự đoán của bàn đó như thường,
#   NHƯNG endpoint dự đoán của bàn đó chỉ trả dữ liệu cho thiết bị ĐÃ ĐƯỢC ADMIN CHÍNH DUYỆT vào panel (và request đó KHÔNG gửi key) hoặc phiên admin chính.
#   Mọi tool ngoài (key người dùng, kể cả máy lạ / không HWID, kể cả tool chạy trên máy đã duyệt nhưng có gửi key) nhận HTTP 503 {"ok": false, "server_off": true, "loi": ...} -> KHÔNG có dự đoán.
#   Request tool bị chặn TRƯỚC khi kiểm key -> không kích hoạt key / không gắn thiết bị / không tính "lần dùng gần nhất". Hạn key đã kích hoạt vẫn chạy bình thường trong lúc off.
#   Auto cược LC: bàn nguồn (AB_FEED_KEY = lcmd5) OFF -> auto cược KHÔNG nhận dự đoán mới => không đặt cược mới (ván đang mở vẫn được chấm), tự chạy lại khi bật server.
#   Auto cược LC CÓ CÔNG TẮC RIÊNG "autolc" (tab Off server, hàng "Auto cược LC"): OFF -> mọi API tool auto cược (/tool/autocuoc/api/*, kể cả cổng mã hoá /x) nhận HTTP 503
#      {"ok": false, "server_off": true, ...} TRƯỚC khi kiểm key (không kích hoạt / không gắn thiết bị), phiên đang chạy không đặt cược mới (ván đang mở vẫn được chấm), bật lại là tự chạy tiếp.
#      Bot Telegram ngừng bán key Auto LC khi "autolc" hoặc 1 bàn LC đang OFF. Admin (/api/admin/cuocstatus) vẫn xem được.
#   Không chặn: /api/panel/status · /api/html · /api/key/check · /health · /api/admin* (nên vẫn bật lại được).
#   🔒 CHỐNG BYPASS (nhiều lớp, lớp nào hỏng thì lớp sau vẫn chặn):
#      1) _gate_offserver  (before_request)  — bàn OFF -> 503 cho mọi request không phải admin chính / panel đã duyệt.
#      2) _gate_key        (before_request)  — endpoint dự đoán LUÔN đòi key admin tạo (kể cả khi SUNVIW_GATE_API=0) + đúng game + HWID.
#      3) _view_guard      (NGAY TRONG view) — kiểm lại key đã được xác thực + đúng bàn + bàn không OFF, KHÔNG dựa vào before_request: nếu ai đó lỡ xoá / đổi thứ tự cổng thì view vẫn từ chối.
#      4) _security_selfcheck lúc khởi động — route nào bắt đầu bằng /api/predict mà chưa nằm trong bảng bàn / cổng key thì tự vá vào cổng key và báo lỗi ở /api/admin/health.
#      5) Danh sách trắng đầu ra (_tool_view): tool khách không bao giờ nhận chi_tiet / AF / vùng bẻ / chế độ / phiếu logic / WR / lỗi upstream / config.
#   Trạng thái lưu trong file riêng (OFFSRV_PATH, cùng Volume) -> còn nguyên sau restart / deploy, đồng bộ giữa nhiều worker (đọc theo mtime+inode, cache). File hỏng -> giữ trạng thái hợp lệ gần nhất.
#   Định dạng file v2: {"v": 2, "tables": {"lcmd5": {"off": true, "at": epoch, "by": "admin chính"}, ...}} · file cũ {"off": true} (1 công tắc chung) vẫn đọc được: off cũ = TẤT CẢ bàn off.
#   Môi trường: SUNVIW_OFFSRV=1 -> khởi động (khi chưa có file) với TẤT CẢ bàn off · SUNVIW_OFFSRV_TABLES=lcmd5,hit -> chỉ các bàn / game này off (nhận tên bàn, hoặc game sun|hit|lc79) · SUNVIW_OFFSRV_PATH.
#   Endpoint: GET /api/admin/offserver (xem) · POST /api/admin/offserver {"tables":["lcmd5"],"off":true} | {"games":["lc79"],"off":true} | {"all":true,"off":false} | {"off":true} (cũ = tất cả) — cần phiên admin CHÍNH.
OFFSRV_PATH = os.environ.get("SUNVIW_OFFSRV_PATH", _data_path("sunviw_offserver.json"))
OFFSRV_TABLES = ("sun", "hittxthuong", "hittxmd5", "lcmd5", "lchu", "betvipmd5", "betviphu", "max789md5", "max789hu", "autolc")
OFFSRV_LABEL = {"sun": "Sun", "hittxthuong": "Hit · TX Thường", "hittxmd5": "Hit · TX MD5", "lcmd5": "LC · MD5", "lchu": "LC · Hũ",
                "betvipmd5": "BetVip · MD5", "betviphu": "BetVip · Hũ", "max789md5": "Max789 · MD5", "max789hu": "Max789 · Hũ",
                "autolc": "Auto cược LC"}
OFFSRV_GAME_TABLES = {"sun": ("sun",), "hit": ("hittxthuong", "hittxmd5"), "lc79": ("lcmd5", "lchu"), "betvip": ("betvipmd5", "betviphu"), "max789": ("max789md5", "max789hu"),
                      "autolc": ("autolc",)}
OFFSRV_GAME_LABEL = {"sun": "Sun", "hit": "Hitclub", "lc79": "LC79", "betvip": "BetVip", "max789": "Max789", "autolc": "Auto cược LC"}
OFFSRV_GAME_ALIAS = {"hitclub": "hit", "lc": "lc79", "tele68": "lc79", "bv": "betvip", "mx": "max789", "max": "max789", "autocuoc": "autolc", "auto": "autolc"}
OFFSRV_TABLE_ALIAS = {"tele68txmd5": "lcmd5"}
OFFSRV_PATH_TABLE = {"/api/predictsun": "sun", "/api/predict": "sun",
                     "/api/predicthittxthuong": "hittxthuong", "/api/predicthittxmd5": "hittxmd5",
                     "/api/predictlcmd5": "lcmd5", "/api/predicttele68txmd5": "lcmd5", "/api/predictlchu": "lchu",
                     "/api/predictbetvipmd5": "betvipmd5", "/api/predictbetviphu": "betviphu",
                     "/api/predictmax789md5": "max789md5", "/api/predictmax789hu": "max789hu"}
OFFSRV_PATHS = frozenset(OFFSRV_PATH_TABLE)
OFFSRV_MSG = "đang OFF — tạm ngừng cấp dự đoán cho tool. Vui lòng thử lại sau."


def _offsrv_msg(tk):
    if tk == "autolc":                                                  # công tắc riêng của tool Auto cược LC (không phải bàn dự đoán)
        return f"Server {OFFSRV_LABEL['autolc']} đang OFF — tạm ngừng auto cược (phiên đang chạy không đặt cược mới). Vui lòng thử lại sau."
    return f"Server {OFFSRV_LABEL.get(tk, '')} {OFFSRV_MSG}".replace("  ", " ")


def _offsrv_norm_table(x):
    x = str(x or "").strip().lower()
    x = OFFSRV_TABLE_ALIAS.get(x, x)
    return x if x in OFFSRV_TABLES else None


def _offsrv_norm_game(x):
    x = str(x or "").strip().lower()
    x = OFFSRV_GAME_ALIAS.get(x, x)
    return x if x in OFFSRV_GAME_TABLES else None


def _offsrv_env_default():
    """Tập bàn OFF khi CHƯA có file: SUNVIW_OFFSRV=1 -> tất cả · SUNVIW_OFFSRV_TABLES=lcmd5,hit,... -> các bàn / game liệt kê."""
    if _env_bool("SUNVIW_OFFSRV", False):
        return frozenset(OFFSRV_TABLES)
    out = set()
    for x in os.environ.get("SUNVIW_OFFSRV_TABLES", "").replace(";", ",").split(","):
        t, g = _offsrv_norm_table(x), _offsrv_norm_game(x)
        if t:
            out.add(t)
        elif g:
            out.update(OFFSRV_GAME_TABLES[g])
    return frozenset(out)


OFFSRV_DEFAULT_TABLES = _offsrv_env_default()
OFFSRV_DEFAULT = bool(OFFSRV_DEFAULT_TABLES)            # giữ tên cũ (có bàn nào mặc định off không)
_os_lock = threading.Lock()                              # bảo vệ cache
_os_wlock = threading.Lock()                             # tuần tự hoá đọc-sửa-ghi file
_os_cache = {"sig": None, "t": None, "good": None}       # cache theo (mtime, size, inode) của file -> mỗi request chỉ tốn 1 lần os.stat


def _offsrv_defaults():
    return {k: {"off": k in OFFSRV_DEFAULT_TABLES, "at": None, "by": None} for k in OFFSRV_TABLES}


def _offsrv_parse(o):
    """Nội dung file -> {bàn: {"off","at","by"}}. Hiểu v2 {"tables": {...}} và file cũ {"off": bool} (off cũ = TẤT CẢ bàn). Sai cấu trúc -> ném ValueError."""
    if not isinstance(o, dict):
        raise ValueError("offserver: file khong phai object")
    t = _offsrv_defaults()

    def _meta(e):
        at = e.get("at")
        return (int(at) if isinstance(at, (int, float)) and not isinstance(at, bool) else None), (str(e.get("by") or "")[:40] or None)

    if isinstance(o.get("tables"), dict):
        for k in OFFSRV_TABLES:
            e = o["tables"].get(k)
            if isinstance(e, dict):
                at, by = _meta(e)
                t[k] = {"off": bool(e.get("off")), "at": at, "by": by}
    elif "off" in o:
        at, by = _meta(o)
        for k in OFFSRV_TABLES:
            t[k] = {"off": bool(o.get("off")), "at": at, "by": by}
    else:
        raise ValueError("offserver: file khong co tables / off")
    return t


def _offsrv_read_file():
    """Đọc thẳng file (không cache). Thiếu file -> None; hỏng -> ném."""
    try:
        with open(OFFSRV_PATH, "r", encoding="utf-8") as f:
            return _offsrv_parse(json.load(f))
    except FileNotFoundError:
        return None


def _offsrv_tables():
    """{bàn: {"off","at","by"}} (KHÔNG sửa đối tượng trả về — đang dùng chung với cache). Chưa có file -> mặc định; file hỏng -> trạng thái hợp lệ gần nhất."""
    try:
        stt = os.stat(OFFSRV_PATH)
        sig = (stt.st_mtime_ns, stt.st_size, stt.st_ino)
    except OSError:
        return _offsrv_defaults()
    with _os_lock:
        if _os_cache["sig"] == sig and _os_cache["t"] is not None:
            return _os_cache["t"]
        good = _os_cache["good"]
    try:
        t = _offsrv_read_file()
    except Exception:  # noqa: BLE001
        return good if good is not None else _offsrv_defaults()
    if t is None:
        return _offsrv_defaults()
    with _os_lock:
        _os_cache.update(sig=sig, t=t, good=t)
    return t


def offsrv_table_off(key):
    """Bàn `key` đang OFF SERVER không (khoá lạ -> False)."""
    return bool(_offsrv_tables().get(key, {}).get("off"))


def offsrv_state():
    """Tổng hợp: {"tables": {...}, "off": TẤT CẢ bàn đang off, "any": có bàn nào off, "off_list": [...]}."""
    t = _offsrv_tables()
    offs = [k for k in OFFSRV_TABLES if t[k]["off"]]
    return {"tables": t, "off": len(offs) == len(OFFSRV_TABLES), "any": bool(offs), "off_list": offs}


def offsrv_set_tables(keys, off, by):
    """Bật / tắt OFF SERVER cho các bàn `keys` (chỉ đổi đúng các bàn đó, ghi nguyên tử). Ném OSError nếu không ghi được. Trả {bàn: {...}}."""
    keys = [k for k in OFFSRV_TABLES if k in set(keys)]
    now, off = int(time.time()), bool(off)
    with _os_wlock:
        try:
            base = _offsrv_read_file()
        except Exception:  # noqa: BLE001
            base = None
        t = {k: dict(v) for k, v in (base or _offsrv_defaults()).items()}
        for k in keys:
            if t[k]["off"] != off or t[k]["at"] is None:
                t[k] = {"off": off, "at": now, "by": str(by or "")[:40] or None}
        tmp = OFFSRV_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"v": 2, "tables": t}, f, ensure_ascii=False)
        os.replace(tmp, OFFSRV_PATH)
        with _os_lock:
            _os_cache.update(sig=None, t=None, good=t)           # bỏ cache -> lần đọc sau lấy đúng file mới
    return t


def offsrv_set(off, by):
    """(giữ tên cũ) bật / tắt TẤT CẢ bàn."""
    return offsrv_set_tables(OFFSRV_TABLES, off, by)


def _offsrv_view():
    t = _offsrv_tables()
    rows = [{"key": k, "ten": OFFSRV_LABEL[k], "game": next(g for g, ks in OFFSRV_GAME_TABLES.items() if k in ks),
             "off": t[k]["off"], "luc": t[k]["at"], "boi": t[k]["by"]} for k in OFFSRV_TABLES]
    games = []
    for g, ks in OFFSRV_GAME_TABLES.items():
        n = sum(1 for k in ks if t[k]["off"])
        games.append({"key": g, "ten": OFFSRV_GAME_LABEL[g], "tables": list(ks), "off": n == len(ks), "mot_phan": 0 < n < len(ks)})
    n_off = sum(1 for r in rows if r["off"])
    last = max((r for r in rows if r["off"] and r["luc"]), key=lambda r: r["luc"], default=None)
    return {"ok": True, "off": n_off == len(rows), "any": n_off > 0, "n_off": n_off, "tables": rows, "games": games,
            "luc": last["luc"] if last else None, "boi": last["boi"] if last else None}


def _offsrv_pass():
    """Request này được lấy dự đoán của bàn đang OFF không: admin CHÍNH (phiên ký) hoặc thiết bị panel đã duyệt VÀ không gửi key (panel không bao giờ gửi key)."""
    if request.headers.get("X-Admin-Token"):
        _s = _tok_check()
        if _s and _s["r"] == "main":
            return True
    if request.headers.get("X-User-Key") or request.args.get("key", ""):
        return False
    hw, alts, hfresh = req_hw_ids()
    return bool(hw and _panel_approved(hw, alts, hfresh, client_ip(), request.headers.get("User-Agent", "")))


def _offsrv_block(tk):
    r = _json({"ok": False, "server_off": True, "loi": _offsrv_msg(tk)}, 503)
    r.headers["Retry-After"] = "30"
    return r


@app.before_request
def _gate_offserver():
    """Bàn của endpoint đang OFF SERVER -> chỉ panel (thiết bị admin chính đã duyệt, request KHÔNG gửi key) / admin chính nhận được dự đoán; tool ngoài nhận 503. Chạy TRƯỚC _gate_key."""
    if request.method == "OPTIONS":
        return None
    tk = OFFSRV_PATH_TABLE.get(request.path)
    if tk is None or not offsrv_table_off(tk):
        return None
    if not _rate_ok(f"off:{client_ip()}", RATE_IP):                # dội vào endpoint đang off: vẫn bị giới hạn tốc độ
        return _too_many()
    if _offsrv_pass():
        flask_g.off_ok = True                                       # view_guard đọc cờ này: không có cờ mà bàn đang off -> view tự từ chối
        return None
    return _offsrv_block(tk)


def _view_guard(tk):
    """LỚP PHÒNG THỦ NẰM TRONG VIEW (gọi đầu mỗi endpoint dự đoán): không dựa vào before_request. Trả Response nếu phải chặn, None nếu được qua.
    Chặn khi: (a) chưa qua cổng key / panel · (b) key không thuộc game của bàn này · (c) bàn đang OFF mà request chưa được _gate_offserver cho qua."""
    panel = _is_panel()
    if not panel and not getattr(flask_g, "key_ok", False):
        return _json({"ok": False, "can_key": True, "loi": "thieu key"}, 401)
    kg = getattr(flask_g, "key_game", "")
    if tk not in _key_tables(kg) or (not panel and tk in BV_TABLE_KEYS and kg != "betvip") or (not panel and tk in MX_TABLE_KEYS and kg != "max789"):
        return _json({"ok": False, "sai_game": True, "loi": "key khong thuoc game nay"}, 403)
    if offsrv_table_off(tk) and not getattr(flask_g, "off_ok", False):
        return _offsrv_block(tk)
    return None


@app.route("/api/admin/offserver", methods=["GET", "POST"])
def api_admin_offserver():
    """Xem / bật / tắt OFF SERVER theo bàn. CHỈ admin chính.
    POST {"off": true|false} + chọn phạm vi: "tables": ["lcmd5", ...] · "games": ["sun"|"hit"|"lc79", ...] · "all": true. Không chọn phạm vi (kiểu cũ {"off": true}) = tất cả bàn."""
    s, err = _need_admin()
    if err:
        return err
    if not _has_perm(s, "offserver"):
        _audit("perm_denied", role=s["r"], perm="offserver")
        return _json({"ok": False, "loi": "khong co quyen off server"}, 403)
    if request.method == "POST":
        b = request.get_json(silent=True) or {}
        if not isinstance(b.get("off"), bool):
            return _json({"ok": False, "loi": 'can {"off": true|false} (+ "tables": [...] | "games": [...] | "all": true)'}, 400)
        keys = set()
        if b.get("all") is True:
            keys.update(OFFSRV_TABLES)
        for fld, norm, expand in (("tables", _offsrv_norm_table, lambda v: (v,)), ("games", _offsrv_norm_game, lambda v: OFFSRV_GAME_TABLES[v])):
            vals = b.get(fld)
            if vals is None:
                continue
            if not isinstance(vals, list) or not vals or len(vals) > 16 or any(not isinstance(x, str) for x in vals):
                return _json({"ok": False, "loi": f'"{fld}" phai la danh sach khong rong cac chuoi'}, 400)
            for x in vals:
                v = norm(x)
                if v is None:
                    return _json({"ok": False, "loi": f'"{fld}" co gia tri khong hop le'}, 400)
                keys.update(expand(v))
        if not keys:
            if any(f in b for f in ("all", "tables", "games")):
                return _json({"ok": False, "loi": "chua chon ban / game nao"}, 400)
            keys.update(OFFSRV_TABLES)                              # kiểu cũ {"off": bool} = tất cả
        try:
            offsrv_set_tables(keys, b["off"], s["n"])
        except OSError as e:
            return _json({"ok": False, "loi": f"khong ghi duoc file off server: {e}"}, 500)
        _audit("offserver_set", by=s["n"], off=b["off"], tables=sorted(keys))
    return _json(_offsrv_view())


# ═══════════════════════════════════════════════════════════════════════════
#  📢  THÔNG BÁO TỚI TOOL (tab "Thông báo" ở /api/admin, CHỈ ADMIN CHÍNH dùng được)  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Admin chính chọn: game nhận (Sun · Hit · LC79, hoặc TẤT CẢ game = mọi tool HTML; KHÔNG áp dụng cho Auto cược LC) · nội dung · cỡ chữ · VỊ TRÍ chữ trên màn hình tool (kéo thả trên giao diện mô phỏng) · thời gian giữ.
#   Tool của game đó (file HTML) hỏi GET /api/notice?game=<game> mỗi vài giây: có thông báo -> hiện "📢 Có thông báo từ Admin" rồi hiện chữ đúng vị trí, tự biến mất khi hết hạn / bị gỡ.
#   🔒 BẢO MẬT — vì sao không ai gửi lén được:
#      · GỬI / GỠ chỉ qua POST /api/admin/notice/send · /api/admin/notice/delete và PHẢI có phiên admin CHÍNH: token + chữ ký HMAC theo từng request (X-Ts / X-Nonce / X-Sig, nonce dùng 1 lần, gắn User-Agent).
#        Admin phụ -> 403 · key người dùng / thiết bị panel đã duyệt / không đăng nhập -> 401 (không có đường nào khác để ghi). Có nhật ký audit (notice_send / notice_delete / notice_denied).
#      · /api/notice (tool đọc) CHỈ ĐỌC, qua cổng _gate_key: cần key hợp lệ ĐÚNG GAME + HWID (hoặc admin chính / thiết bị panel đã duyệt) — tool không có tham số nào để ghi, `game` chỉ nhận danh sách trắng.
#      · Server làm sạch nội dung (bỏ ký tự điều khiển / đảo chiều chữ, giới hạn độ dài + số dòng), kiểm tra mọi con số; tool đặt chữ bằng textContent nên không chạy được HTML / JS.
#      · Trần số thông báo đang chạy cùng lúc + giới hạn tốc độ gửi. File lưu NOTICE_PATH (cùng Volume), ghi nguyên tử, file hỏng -> coi như không có thông báo (không chặn tool).
#   NOTICE_PATH (env SUNVIW_NOTICE_PATH) · NOTICE_TEXT_MAX · NOTICE_LINES_MAX · NOTICE_SIZE_* (cỡ chữ px) · NOTICE_DUR_MIN / NOTICE_DUR_MAX (giây) · NOTICE_MAX_ACTIVE · NOTICE_SEND_RATE (lần / phút)
#   Endpoint: GET /api/admin/notice (xem + cấu hình) · POST /api/admin/notice/send {games, text, x, y, size, dur} · POST /api/admin/notice/delete {id} hoặc {all: true} — đều cần admin CHÍNH.
NOTICE_PATH = os.environ.get("SUNVIW_NOTICE_PATH", _data_path("sunviw_notice.json"))
NOTICE_GAMES = tuple(g for g in KEY_GAMES if g != "autolc")   # game nhận được thông báo = các tool HTML (Sun · Hit · LC79); Auto cược LC không dùng
NOTICE_TEXT_MAX = 300
NOTICE_LINES_MAX = 6
NOTICE_SIZE_MIN, NOTICE_SIZE_MAX, NOTICE_SIZE_DEFAULT = 12, 96, 28
NOTICE_DUR_MIN = 5                                       # giây
NOTICE_DUR_MAX = 30 * 86400
NOTICE_MAX_ACTIVE = 20
NOTICE_SEND_RATE = _env_num("SUNVIW_NOTICE_RATE", 20, int)
_NT_ID_RE = re.compile(r"[0-9a-f]{12}")
_nt_lock = threading.RLock()
_nt_cache = {"sig": None, "items": None}                 # cache theo (mtime, size) của file -> mỗi request chỉ tốn 1 lần os.stat


def _nt_clean_text(s):
    """Làm sạch nội dung: chuẩn hóa Unicode, bỏ ký tự điều khiển / ký tự đảo chiều chữ (giữ xuống dòng + ZWJ của emoji), cắt khoảng trắng đầu / cuối từng dòng."""
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFC", s).replace("\r\n", "\n").replace("\r", "\n")
    s = "".join(ch for ch in s if ch in ("\n", "\u200d") or unicodedata.category(ch)[0] != "C")
    s = "\n".join(ln.strip() for ln in s.split("\n")).strip()
    return re.sub(r"\n{3,}", "\n\n", s)


def _nt_num(v, lo, hi, clamp=False):
    """Số hợp lệ trong [lo, hi] (bool / NaN / chuỗi -> None). clamp=True: kẹp vào khoảng; ngược lại ngoài khoảng -> None."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v in (float("inf"), float("-inf")):
        return None
    if clamp:
        return min(hi, max(lo, v))
    return v if lo <= v <= hi else None


def _nt_norm_item(it):
    """Kiểm tra 1 thông báo đọc từ file; sai cấu trúc -> None (bỏ qua, không làm hỏng các thông báo khác)."""
    try:
        if not isinstance(it, dict) or not isinstance(it.get("id"), str) or not _NT_ID_RE.fullmatch(it["id"]):
            return None
        text = _nt_clean_text(it.get("text"))
        games = it.get("games")
        if not text or len(text) > NOTICE_TEXT_MAX or not isinstance(games, list) or not games:
            return None
        games = [g for g in games if g == "all" or g in NOTICE_GAMES]
        x, y = _nt_num(it.get("x"), 0, 100, True), _nt_num(it.get("y"), 0, 100, True)
        size, t, exp = _nt_num(it.get("size"), NOTICE_SIZE_MIN, NOTICE_SIZE_MAX, True), _nt_num(it.get("t"), 0, 4e9), _nt_num(it.get("exp"), 0, 4e9)
        if not games or None in (x, y, size, t, exp):
            return None
        return {"id": it["id"], "text": text, "games": ["all"] if "all" in games else games, "x": round(float(x), 2), "y": round(float(y), 2),
                "size": int(size), "t": int(t), "exp": int(exp), "by": str(it.get("by") or "")[:40]}
    except Exception:  # noqa: BLE001
        return None


def _nt_read(force=False):
    """Danh sách thông báo (cả đã hết hạn nếu chưa bị dọn). File thiếu / hỏng -> []."""
    with _nt_lock:
        try:
            stt = os.stat(NOTICE_PATH)
            sig = (stt.st_mtime_ns, stt.st_size)
        except OSError:
            _nt_cache.update(sig=None, items=[])
            return []
        if not force and _nt_cache["sig"] == sig and _nt_cache["items"] is not None:
            return _nt_cache["items"]
        items = []
        try:
            with open(NOTICE_PATH, "r", encoding="utf-8") as f:
                o = json.load(f)
            for raw in (o.get("items") if isinstance(o, dict) else None) or []:
                it = _nt_norm_item(raw)
                if it:
                    items.append(it)
        except Exception:  # noqa: BLE001
            items = []
        _nt_cache.update(sig=sig, items=items)
        return items


def _nt_write(items):
    """Ghi nguyên tử (file tạm rồi đổi tên). Ném OSError nếu không ghi được."""
    tmp = NOTICE_PATH + ".tmp"
    with _nt_lock:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"v": 1, "items": items}, f, ensure_ascii=False)
        os.replace(tmp, NOTICE_PATH)
        _nt_cache.update(sig=None, items=None)


def _nt_active(now):
    return [it for it in _nt_read() if it["exp"] > now]


def _nt_need_main():
    """Chỉ admin CHÍNH (phiên hợp lệ + chữ ký request). Trả (session, None) hoặc (None, response lỗi)."""
    s, err = _need_admin()
    if err:
        return None, err
    if not _has_perm(s, "notice"):
        _audit("notice_denied", role=s["r"])
        return None, _json({"ok": False, "loi": "khong co quyen thong bao"}, 403)
    return s, None


@app.route("/api/notice")
def api_notice():
    """Tool đọc thông báo (CHỈ ĐỌC). Cổng _gate_key đã bắt buộc key hợp lệ đúng game + HWID (hoặc admin chính / thiết bị panel đã duyệt)."""
    g = _path_game("/api/notice")                         # ?game= đã qua danh sách trắng (và đã khớp game của key ở _gate_key)
    if g is None:
        kg = getattr(flask_g, "key_game", None)
        g = kg if kg in NOTICE_GAMES else None
    now = time.time()
    out = [] if g is None else [{"id": it["id"], "text": it["text"], "x": it["x"], "y": it["y"], "size": it["size"], "con_lai": max(0, int(it["exp"] - now))}
                                for it in _nt_active(now) if "all" in it["games"] or g in it["games"]]
    return _json({"ok": True, "items": out})


@app.route("/api/admin/notice")
def api_admin_notice():
    """Danh sách thông báo đang chạy + cấu hình giới hạn cho form. CHỈ admin chính."""
    s, err = _nt_need_main()
    if err:
        return err
    now = time.time()
    items = sorted(_nt_active(now), key=lambda it: -it["t"])
    return _json({"ok": True, "now": int(now),
                  "items": [dict(it, con_lai=max(0, int(it["exp"] - now))) for it in items],
                  "cfg": {"games": [{"id": g, "ten": KEY_GAME_LABEL.get(g, g)} for g in NOTICE_GAMES], "text_max": NOTICE_TEXT_MAX, "lines_max": NOTICE_LINES_MAX,
                          "size": [NOTICE_SIZE_MIN, NOTICE_SIZE_MAX, NOTICE_SIZE_DEFAULT], "dur": [NOTICE_DUR_MIN, NOTICE_DUR_MAX], "max_active": NOTICE_MAX_ACTIVE}})


@app.route("/api/admin/notice/send", methods=["POST"])
def api_admin_notice_send():
    """Gửi thông báo mới. CHỈ admin chính. Body: {"games": ["lc79", ...] | ["all"], "text": "...", "x": 0-100, "y": 0-100, "size": px, "dur": giây}."""
    s, err = _nt_need_main()
    if err:
        return err
    if not _rate_ok(f"ntsend:{s['sh']}", NOTICE_SEND_RATE):
        return _too_many()
    b = request.get_json(silent=True)
    if not isinstance(b, dict):
        return _json({"ok": False, "loi": "du lieu gui len khong hop le"}, 400)
    text = _nt_clean_text(b.get("text"))
    if not text:
        return _json({"ok": False, "loi": "chua nhap noi dung thong bao"}, 400)
    if len(text) > NOTICE_TEXT_MAX or text.count("\n") + 1 > NOTICE_LINES_MAX:
        return _json({"ok": False, "loi": f"noi dung toi da {NOTICE_TEXT_MAX} ky tu / {NOTICE_LINES_MAX} dong"}, 400)
    raw = b.get("games")
    if not isinstance(raw, list) or not raw or len(raw) > len(NOTICE_GAMES) + 1:
        return _json({"ok": False, "loi": "chua chon game nhan thong bao"}, 400)
    games = []
    for g in raw:
        g = g.strip().lower() if isinstance(g, str) else ""
        if g != "all" and g not in NOTICE_GAMES:
            return _json({"ok": False, "loi": "game khong hop le"}, 400)
        if g not in games:
            games.append(g)
    if "all" in games:
        games = ["all"]
    x, y = _nt_num(b.get("x"), 0, 100, True), _nt_num(b.get("y"), 0, 100, True)
    size, dur = _nt_num(b.get("size"), NOTICE_SIZE_MIN, NOTICE_SIZE_MAX), _nt_num(b.get("dur"), NOTICE_DUR_MIN, NOTICE_DUR_MAX)
    if x is None or y is None:
        return _json({"ok": False, "loi": "vi tri khong hop le"}, 400)
    if size is None:
        return _json({"ok": False, "loi": f"co chu tu {NOTICE_SIZE_MIN} den {NOTICE_SIZE_MAX} px"}, 400)
    if dur is None:
        return _json({"ok": False, "loi": f"thoi gian giu tu {NOTICE_DUR_MIN} giay den {NOTICE_DUR_MAX // 86400} ngay"}, 400)
    now = int(time.time())
    try:
        with _nt_lock:                                    # đọc lại từ file ngay trong khóa (không dùng cache) rồi ghi -> không mất thông báo của lần gửi khác
            items = [it for it in _nt_read(force=True) if it["exp"] > now]
            if len(items) >= NOTICE_MAX_ACTIVE:
                return _json({"ok": False, "loi": f"dang co {len(items)} thong bao chay cung luc (toi da {NOTICE_MAX_ACTIVE}) — go bot roi gui tiep"}, 409)
            it = {"id": secrets.token_hex(6), "text": text, "games": games, "x": round(float(x), 2), "y": round(float(y), 2),
                  "size": int(size), "t": now, "exp": now + int(dur), "by": s["n"]}
            items.append(it)
            _nt_write(items)
    except OSError as e:
        return _json({"ok": False, "loi": f"khong ghi duoc file thong bao: {e}"}, 500)
    _audit("notice_send", by=s["n"], id=it["id"], games=games, dur=int(dur), text=text[:60])
    return _json({"ok": True, "item": dict(it, con_lai=int(dur))})


@app.route("/api/admin/notice/delete", methods=["POST"])
def api_admin_notice_delete():
    """Gỡ thông báo khỏi màn hình tool. CHỈ admin chính. Body: {"id": "..."} hoặc {"all": true}."""
    s, err = _nt_need_main()
    if err:
        return err
    b = request.get_json(silent=True)
    if not isinstance(b, dict):
        return _json({"ok": False, "loi": "du lieu gui len khong hop le"}, 400)
    now = int(time.time())
    nid = b.get("id")
    if b.get("all") is not True and not (isinstance(nid, str) and _NT_ID_RE.fullmatch(nid)):
        return _json({"ok": False, "loi": 'can {"id": "..."} hoac {"all": true}'}, 400)
    try:
        with _nt_lock:
            cur = [it for it in _nt_read(force=True) if it["exp"] > now]
            keep = [] if b.get("all") is True else [it for it in cur if it["id"] != nid]
            _nt_write(keep)
    except OSError as e:
        return _json({"ok": False, "loi": f"khong ghi duoc file thong bao: {e}"}, 500)
    _audit("notice_delete", by=s["n"], id=("all" if b.get("all") is True else nid), da_go=len(cur) - len(keep))
    return _json({"ok": True, "da_go": len(cur) - len(keep)})


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# 💬 AUTO CHAT LC79 — gộp từ lc79_chat.py · tab "Chat LC79" ở panel admin (/api/admin) · quyền "chat"
#    · Admin CHÍNH luôn dùng được; admin phụ chỉ dùng khi admin chính tích quyền "chat" (tab Key -> bấm key admin phụ).
#    · Tài khoản mặc định gắn cứng (đã CHE bằng XOR+base64 trong code — không còn dạng chữ thường; đổi bằng biến môi trường LC79CHAT_USER / LC79CHAT_PASS. Ai có file code vẫn giải được -> muốn an toàn thật hãy đặt biến môi trường rồi xóa 2 chuỗi _CH_DEF_*_MASK).
#    · Thêm được NHIỀU tài khoản cùng chat (tối đa 50, đổi bằng LC79CHAT_MAX_ACC; delay tối thiểu 1 giây, mỗi lượt gửi SONG SONG từ mọi tk; nối tk cách nhau LC79CHAT_START_GAP giây). TÀI KHOẢN + MẬT KHẨU tk thêm sau được MÃ HÓA (Fernet) trước khi ghi file: khóa lấy từ SUNVIW_SECRET (>= 24 ký tự) nếu có, không thì tự sinh file khóa riêng (LC79CHAT_KEY_PATH, quyền 600) — không còn lưu chữ thường nào.
#      Admin phụ chỉ thấy tên tk DẠNG CHE (vd Da****82) với tk không phải do mình thêm; mật khẩu KHÔNG BAO GIỜ trả ra API. Lịch sử chỉ lưu id nội bộ của tk, không lưu tên đăng nhập.
#    · Mở rộng: khung giờ chat (giờ VN) · giới hạn N tin / giờ · tự nối lại khi gửi lỗi liên tiếp · lưu nhiều bộ nội dung (preset) để nạp nhanh.
#    · Chat tự động: nội dung (mỗi dòng 1 tin) + delay (5s/10s/20s/30s/1p/5p/10p… hoặc tự nhập) — đã BẬT thì chạy liên tục (kể cả khi server restart) cho tới khi admin TẮT.
#    · Lịch sử: 500 tin gần nhất (tin mình gửi + tin người khác trong phòng) — nguồn là các WebSocket đang kết nối.
#    · Biến môi trường: LC79CHAT=0 (tắt hẳn) · LC79CHAT_PATH / LC79CHAT_HIST_PATH (file lưu) · LC79_CHAT_WS (URL websocket) · LC79_CHAT_ROOM (phòng, mặc định GENERAL)
#    ⚠ Chạy trong tiến trình server -> dùng 1 worker (gunicorn --workers 1 --threads 8); có khoá file chống 2 worker cùng chat.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
import random as _random  # noqa: E402

CH_ENABLED = _env_bool("LC79CHAT", True)
CH_PATH = os.environ.get("LC79CHAT_PATH", _data_path("lc79_chat.json"))
CH_HIST_PATH = os.environ.get("LC79CHAT_HIST_PATH", _data_path("lc79_chat_hist.json"))
CH_LOCK_PATH = CH_PATH + ".lock"
CH_WS_URL = os.environ.get("LC79_CHAT_WS", "wss://wchat.tele68.com/chat/?EIO=4&transport=websocket").strip()
CH_ROOM = os.environ.get("LC79_CHAT_ROOM", "GENERAL").strip() or "GENERAL"
CH_NS = "/chat"
CH_ORIGIN = "https://play.lc79x.bet"
CH_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
CH_HEADERS = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": CH_UA, "Origin": CH_ORIGIN, "Referer": CH_ORIGIN + "/"}
CH_P = {"cp": "R", "cl": "R", "pf": "web"}
_CH_DEF_USER_MASK = "hnIFJ9gPYw4="
_CH_DEF_PASS_MASK = "hiJEdNsMagw="


def _ch_unmask(b64):
    """Giải chuỗi che (XOR với keystream SHA-256 + base64). Chỉ để code không chứa mật khẩu dạng chữ — KHÔNG phải mã hóa thật."""
    raw = base64.b64decode(b64)
    ks = hashlib.sha256(b"sunviw-ch-def:v1").digest()
    return bytes(c ^ ks[i % 32] for i, c in enumerate(raw)).decode("utf-8")


CH_DEF_USER = (os.environ.get("LC79CHAT_USER") or _ch_unmask(_CH_DEF_USER_MASK)).strip()
CH_DEF_PASS = os.environ.get("LC79CHAT_PASS") or _ch_unmask(_CH_DEF_PASS_MASK)
CH_HIST_KEEP = 500                  # số tin giữ trong lịch sử
CH_MIN_GAP = max(0.0, min(5.0, _env_num("LC79CHAT_MIN_GAP", 0.9, float)))   # giây tối thiểu giữa 2 tin CỦA CÙNG 1 TÀI KHOẢN (< delay tối thiểu 1s để không làm trễ lượt; gửi dồn quá nhanh dễ bị server chặn / khóa chat)
CH_MAX_ACC = max(1, min(100, _env_num("LC79CHAT_MAX_ACC", 50, int)))   # số tài khoản tối đa (trước là 10, nay 50; đổi bằng biến môi trường LC79CHAT_MAX_ACC)
CH_START_GAP = max(0.0, min(5.0, _env_num("LC79CHAT_START_GAP", 0.4, float)))  # giây nghỉ giữa 2 tk khi nối hàng loạt (tránh 50 tk cùng đăng nhập LC79 một lúc)
CH_MAX_MSGS = 50                    # số tin tối đa trong danh sách chat tự động
CH_MSG_MAX = 300                    # độ dài tối đa 1 tin
CH_DELAY_MIN, CH_DELAY_MAX = 1, 86400                                  # delay tối thiểu 1 giây (trước là 3)
CH_REJ_STOP = max(0, _env_num("LC79CHAT_REJ_STOP", 10, int))            # chat tự động tự TẮT khi server từ chối N tin liền nhau mà không tin nào được nhận (0 = không tự tắt)
_ch_rejrun = [0]                                                        # số tin bị từ chối liên tiếp (mọi tk) — có tin được xác nhận thì về 0
_CH_ID_RE = re.compile(r"[0-9a-f]{8}")

_ch_lock = threading.RLock()
_ch_state = {"cfg": None, "auto": None}
_ch_accs = {}                       # id -> ChAcc
_ch_order = []                      # thứ tự hiển thị / luân phiên
_ch_hist = _collections.deque(maxlen=CH_HIST_KEEP)
_ch_hist_ver = [0]
_ch_hist_dirty = [False]
_ch_seq = [0]
_ch_seen = _collections.OrderedDict()      # khóa tin đã ghi -> thời điểm (chống ghi trùng khi nhiều tk cùng nhận 1 tin)
_ch_own_pend = []                          # [(text, t)] tin mình vừa gửi — để nhận ra bản "dội lại" từ server mà không ghi 2 lần
_ch_raw = _collections.deque(maxlen=40)    # sự kiện thô server gửi (chỉ admin chính xem — để dò định dạng khi nhà cái đổi)
_ch_logs = _collections.deque(maxlen=80)
_ch_leader = {"ok": None, "fd": None}
_ch_boot_lock = threading.Lock()
_ch_boot_done = [False]
_ch_save_t = [0.0]
_ch_auto_ts = _collections.deque(maxlen=5000)   # thời điểm các tin do CHAT TỰ ĐỘNG đã gửi (để áp giới hạn N tin / giờ)
_ch_orphans = []                                # bản ghi tk đã mã hóa nhưng không giải được (đổi khóa) — giữ nguyên để khỏi mất
CH_KEY_PATH = os.environ.get("LC79CHAT_KEY_PATH", _data_path("lc79_chat.key"))
CH_PRESET_MAX = 20                              # số bộ nội dung lưu sẵn tối đa
CH_HEAL_AFTER = 3                               # gửi lỗi liên tiếp N lần -> tk tự nối lại
_ch_ferns = {"l": None}


def _ch_log(msg):
    _ch_logs.append({"t": int(time.time()), "m": str(msg)[:200]})


# ───────────── MÃ HÓA TÀI KHOẢN + MẬT KHẨU TRƯỚC KHI GHI FILE ─────────────
def _ch_fernets():
    """Danh sách khóa Fernet: [0] dùng để MÃ HÓA, tất cả dùng để GIẢI MÃ (đổi SUNVIW_SECRET sau này vẫn đọc được dữ liệu cũ nếu file khóa còn).
    Có SUNVIW_SECRET (>= 24 ký tự) -> dùng nó. Không có -> tự sinh file khóa riêng CH_KEY_PATH (quyền 600). Thiếu thư viện cryptography -> [] (không lưu gì xuống đĩa)."""
    if _ch_ferns["l"] is not None:
        return _ch_ferns["l"]
    out = []
    try:
        from cryptography.fernet import Fernet
    except Exception:  # noqa: BLE001
        _ch_ferns["l"] = out
        return out

    def mk(mat):
        return Fernet(base64.urlsafe_b64encode(hashlib.sha256(b"sunviw-ch:" + mat).digest()))

    sec = os.environ.get("SUNVIW_SECRET", "")
    if len(sec) >= 24:
        out.append(mk(sec.encode("utf-8")))
    kf = None
    try:
        with open(CH_KEY_PATH, "rb") as f:
            kf = f.read().strip()
    except OSError:
        kf = None
    if not kf or len(kf) < 32:
        kf = None
        if not out:                                   # chưa có SUNVIW_SECRET -> tự sinh khóa riêng
            cand = secrets.token_urlsafe(48).encode("ascii")
            try:
                fd = os.open(CH_KEY_PATH, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "wb") as f:
                    f.write(cand)
                kf = cand
            except OSError as e:
                _ch_log(f"không tạo được file khóa mã hóa: {e}")
    if kf:
        out.append(mk(kf))
    _ch_ferns["l"] = out
    return out


def _ch_enc(user, pw):
    """(tài khoản, mật khẩu) -> chuỗi mã hóa; không mã hóa được -> \"\"."""
    fs = _ch_fernets()
    if not fs or not user or not pw:
        return ""
    try:
        return fs[0].encrypt(json.dumps({"u": user, "p": pw}, ensure_ascii=False).encode("utf-8")).decode("ascii")
    except Exception:  # noqa: BLE001
        return ""


def _ch_dec(tok):
    """-> (tài khoản, mật khẩu) hoặc (\"\", \"\") nếu không giải được."""
    for f in _ch_fernets():
        try:
            o = json.loads(f.decrypt(str(tok).encode("ascii")).decode("utf-8"))
            if isinstance(o, dict) and isinstance(o.get("u"), str) and isinstance(o.get("p"), str):
                return o["u"], o["p"]
        except Exception:  # noqa: BLE001
            continue
    return "", ""


def _ch_mask(s):
    """Che tên tk: Abc12345 -> Ab****45."""
    s = str(s or "")
    return (s[:2] + "*" * max(2, len(s) - 4) + s[-2:]) if len(s) > 4 else "*" * len(s)


# ───────────── ĐĂNG NHẬP (tách từ lc79_chat.py) ─────────────
def _ch_http(method, url, params=None, jwt=None, body=None, timeout=12):
    """HTTP bằng urllib -> (status, json|None, raw)."""
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    h = dict(CH_HEADERS)
    if jwt:
        h["Authorization"] = "Bearer " + jwt
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            st, raw = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        st = e.code
        try:
            raw = e.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            raw = ""
    try:
        js = json.loads(raw) if raw else None
    except ValueError:
        js = None
    return st, js, raw


def _ch_jwt_keys(jwt):
    """Tên các claim trong JWT (KHÔNG lấy giá trị) — để so JWT trên Railway với JWT chạy ở máy."""
    try:
        p = jwt.split(".")[1]
        return sorted(json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4))).keys())
    except Exception:  # noqa: BLE001
        return []


def _ch_login(username, password):
    """Đăng nhập LC79 -> (jwt, nick, lỗi). jwt = "" nếu thất bại."""
    pw_md5 = hashlib.md5(password.encode("utf-8")).hexdigest()
    access_token, nick = "", username
    try:                                                         # BƯỚC 1: accessToken + nickName
        st, g, raw1 = _ch_http("GET", "https://apifo88daigia.tele68.com/api", {"c": "3", "un": username, "pw": pw_md5, **CH_P, "at": ""})
        if not (st == 200 and isinstance(g, dict) and g.get("accessToken")):
            # TRƯỚC ĐÂY chỗ này im lặng bỏ qua -> JWT dự phòng (không có accessToken) vẫn vào được phòng nhưng gửi tin bị 400 "Send Message Error".
            # Rất hay xảy ra khi chạy trên Railway (IP datacenter bị nhà cái / Cloudflare chặn), còn chạy ở máy (IP nhà) thì bước 1 vẫn qua.
            _snip = " ".join((raw1 or "")[:70].split())
            _ch_log(f"[{username}] ⚠ bước 1 (lấy accessToken) THẤT BẠI: HTTP {st} · {_snip}")
        if st == 200 and isinstance(g, dict):
            access_token = g.get("accessToken") or ""
            sk = g.get("sessionKey") or ""
            if sk:
                try:
                    dec = base64.b64decode(sk + "=" * (-len(sk) % 4)).decode("utf-8", errors="ignore")
                    m = re.search(r'"nicknam[eE]"\s*:\s*"([^"]+)"', dec, re.I)
                    if m:
                        nick = m.group(1)
                except Exception:  # noqa: BLE001
                    pass
            if nick == username:
                nick = g.get("nickName") or g.get("username") or username
    except Exception as e:  # noqa: BLE001
        _ch_log(f"[{username}] ⚠ bước 1 (lấy accessToken) lỗi mạng: {type(e).__name__}")
    full = {"username": username, "password": password, "nickName": nick, "accessToken": access_token, "isLogin": bool(access_token), "money": 0}   # BƯỚC 2: JWT
    for body in ([{"nickName": nick, "accessToken": access_token}] if access_token else []) + [full]:
        try:
            st, d, _ = _ch_http("POST", "https://wlb.tele68.com/v1/lobby/auth/login", {**CH_P, "at": ""}, body=body)
        except Exception as e:  # noqa: BLE001
            return "", nick, f"Không kết nối được LC79 ({type(e).__name__})"
        if st == 200 and isinstance(d, dict) and d.get("token"):
            remote = d.get("remoteLoginResp") or {}
            _ch_log(f"[{username}] đăng nhập OK · accessToken={'có' if access_token else 'KHÔNG (JWT dự phòng, có thể không chat được)'} · claim JWT: {','.join(_ch_jwt_keys(d['token']))[:90]}")
            return d["token"], remote.get("nickName", nick), ""
    return "", nick, "Sai tên đăng nhập / mật khẩu (hoặc LC79 từ chối đăng nhập)"


def _ch_jwt_exp(jwt):
    try:
        p = jwt.split(".")[1]
        return int(json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4))).get("exp") or 0)
    except Exception:  # noqa: BLE001
        return 0


# ───────────── LÀM SẠCH / BIẾN TRONG NỘI DUNG ─────────────
def _ch_clean_line(s):
    """1 dòng chat: chuẩn hóa Unicode, bỏ ký tự điều khiển / xuống dòng (giữ ZWJ của emoji), gộp khoảng trắng."""
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFC", s).replace("\r", " ").replace("\n", " ")
    s = "".join(ch for ch in s if ch == "\u200d" or unicodedata.category(ch)[0] != "C")
    return re.sub(r"\s+", " ", s).strip()


def _ch_clean_user(s):
    s = str(s or "").strip()
    return s if re.fullmatch(r"[A-Za-z0-9_.@-]{3,32}", s) else ""


def _ch_render(t, acc=None, n=0):
    """Thay biến: {gio} {ngay} (giờ VN) · {tk} (nick tk gửi) · {stt} (số thứ tự tin) · {so:a-b} (số ngẫu nhiên từ a đến b, vd {so:10-99}) ·
    xoay chữ {a|b|c} (mỗi lần chọn ngẫu nhiên 1 từ — giúp các tin không bị trùng y hệt)."""
    t0 = time.gmtime(time.time() + 7 * 3600)
    t = t.replace("{gio}", time.strftime("%H:%M:%S", t0)).replace("{ngay}", time.strftime("%d/%m/%Y", t0))
    t = t.replace("{stt}", str(n)).replace("{tk}", (acc.nick if acc else "") or "")
    t = re.sub(r"\{so:(\d{1,9})-(\d{1,9})\}", lambda m: str(_random.randint(min(int(m.group(1)), int(m.group(2))), max(int(m.group(1)), int(m.group(2))))), t)
    t = re.sub(r"\{([^{}|]+(?:\|[^{}|]+)+)\}", lambda m: _random.choice(m.group(1).split("|")), t)
    return _ch_clean_line(t)[:CH_MSG_MAX]


def _ch_cfg_default():
    return {"msgs": [], "delay": 30, "delay_max": 0, "mode": "all", "order": "seq", "diff": False, "stop_n": 0, "stop_min": 0, "conn": True,
            "win_on": False, "win_from": 480, "win_to": 1320, "max_hour": 0, "presets": []}


def _ch_hm(v):
    """'HH:MM' hoặc số phút trong ngày -> phút (0..1439); sai -> None."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return int(v) if v == v and 0 <= v <= 1439 else None
    m = re.fullmatch(r"\s*([01]?\d|2[0-3]):([0-5]\d)\s*", str(v or ""))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _ch_in_window(cfg, now):
    """Giờ VN hiện tại có nằm trong khung giờ chat không (hỗ trợ khung qua đêm, vd 22:00 -> 02:00)."""
    tm = time.gmtime(now + 7 * 3600)
    cur = tm.tm_hour * 60 + tm.tm_min
    a, b = int(cfg.get("win_from", 0)), int(cfg.get("win_to", 1439))
    return (a <= cur <= b) if a <= b else (cur >= a or cur <= b)


def _ch_clean_cfg(b, base):
    """-> (cfg, lỗi). Chỉ ghi đè các trường có trong b."""
    cfg = dict(base)
    if "msgs" in b:
        raw = b["msgs"]
        if isinstance(raw, str):
            raw = raw.split("\n")
        if not isinstance(raw, list) or len(raw) > CH_MAX_MSGS * 4:
            return None, "danh sách tin không hợp lệ"
        out = []
        for x in raw:
            t = _ch_clean_line(x)
            if not t:
                continue
            if len(t) > CH_MSG_MAX:
                return None, f"mỗi tin tối đa {CH_MSG_MAX} ký tự"
            out.append(t)
        if len(out) > CH_MAX_MSGS:
            return None, f"tối đa {CH_MAX_MSGS} tin"
        cfg["msgs"] = out
    if "delay" in b:
        d = _nt_num(b["delay"], CH_DELAY_MIN, CH_DELAY_MAX)
        if d is None:
            return None, f"delay từ {CH_DELAY_MIN} giây đến 24 giờ"
        cfg["delay"] = int(round(d))
    if "delay_max" in b:                                                   # delay NGẪU NHIÊN: mỗi lượt chờ ngẫu nhiên trong [delay, delay_max] giây (0 = cố định) — nhìn "người" hơn, ít bị bắt nhịp
        dm = _nt_num(b["delay_max"], 0, CH_DELAY_MAX)
        if dm is None:
            return None, "delay ngẫu nhiên tối đa từ 0 (tắt) đến 24 giờ"
        cfg["delay_max"] = int(round(dm))
        if cfg["delay_max"] and cfg["delay_max"] <= cfg["delay"]:
            return None, "delay ngẫu nhiên tối đa phải lớn hơn delay tối thiểu (hoặc để 0)"
    elif cfg.get("delay_max") and cfg["delay_max"] <= cfg["delay"]:         # chỉ đổi delay mà delay_max cũ thành vô lý -> tắt random thay vì báo lỗi
        cfg["delay_max"] = 0
    if "mode" in b:
        if b["mode"] not in ("all", "rotate"):
            return None, "chế độ tài khoản không hợp lệ"
        cfg["mode"] = b["mode"]
    if "order" in b:
        if b["order"] not in ("seq", "rand"):
            return None, "thứ tự tin không hợp lệ"
        cfg["order"] = b["order"]
    for k in ("diff", "conn", "win_on"):
        if k in b:
            if not isinstance(b[k], bool):
                return None, "giá trị bật/tắt không hợp lệ"
            cfg[k] = b[k]
    for k in ("win_from", "win_to"):
        if k in b:
            v = _ch_hm(b[k])
            if v is None:
                return None, "giờ phải dạng HH:MM"
            cfg[k] = v
    if "max_hour" in b:
        v = _nt_num(b["max_hour"], 0, 3600)
        if v is None:
            return None, "giới hạn tin / giờ từ 0 đến 3600 (0 = không giới hạn)"
        cfg["max_hour"] = int(v)
    if "presets" in b:
        pl = b["presets"]
        if not isinstance(pl, list) or len(pl) > CH_PRESET_MAX:
            return None, "danh sách bộ nội dung không hợp lệ"
        out = []
        for p in pl:
            if not isinstance(p, dict):
                return None, "bộ nội dung không hợp lệ"
            nm = _ch_clean_line(p.get("n"))[:30]
            ms, _e = _ch_clean_cfg({"msgs": p.get("m")}, {}) if nm else (None, "")
            if not nm or not ms or not ms.get("msgs"):
                continue
            out.append({"n": nm, "m": ms["msgs"]})
        cfg["presets"] = out
    for k, hi in (("stop_n", 100000), ("stop_min", 10080)):
        if k in b:
            v = _nt_num(b[k], 0, hi)
            if v is None:
                return None, f"{k} phải từ 0 đến {hi}"
            cfg[k] = int(v)
    return cfg, ""


# ───────────── LỊCH SỬ ─────────────
def _ch_hist_add(src, nick, text, ts=None, acc="", ok=True, room=None):
    with _ch_lock:
        _ch_seq[0] += 1
        _ch_hist.append({"i": _ch_seq[0], "t": int(ts or time.time()), "src": src, "nick": str(nick or "?")[:40], "text": str(text)[:CH_MSG_MAX * 2],
                         "acc": acc, "ok": bool(ok), "room": (room or CH_ROOM)[:20]})
        _ch_hist_ver[0] += 1
        _ch_hist_dirty[0] = True


_CH_TXT = ("content", "message", "msg", "text", "body")
_CH_NICK = ("nickName", "nickname", "displayName", "display_name", "userName", "username", "name", "fromName", "senderName", "uname", "playerName", "sender", "from", "user", "author")
_CH_ID = ("id", "_id", "messageId", "msgId", "mid", "chatId")
_CH_TS = ("createdAt", "created_at", "createTime", "time", "timestamp", "ts", "sentAt", "date", "created")


def _ch_ts(v):
    """Thời điểm (epoch giây) từ số (giây / mili giây) hoặc chuỗi ISO; không đọc được -> 0."""
    try:
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            v = float(v)
            if v > 1e12:
                v /= 1000.0
            return v if v > 1e9 else 0
        if isinstance(v, str) and v:
            if v.replace(".", "", 1).isdigit():
                return _ch_ts(float(v))
            return _calendar.timegm(time.strptime(v.replace("Z", "").split(".")[0].replace("T", " ")[:19], "%Y-%m-%d %H:%M:%S"))
    except Exception:  # noqa: BLE001
        pass
    return 0


def _ch_pick_nick(d, depth=0):
    for k in _CH_NICK:
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
        if isinstance(v, dict) and depth < 2:
            r = _ch_pick_nick(v, depth + 1)
            if r:
                return r
    return ""


def _ch_extract(o, depth=0, out=None):
    """Tìm các tin nhắn trong payload server gửi (định dạng chưa biết trước): dict có trường nội dung (content / message / text…) = 1 tin; duyệt cả list lồng nhau (lịch sử khi vào phòng)."""
    if out is None:
        out = []
    if depth > 5 or len(out) >= 600:
        return out
    if isinstance(o, list):
        for x in o[:600]:
            _ch_extract(x, depth + 1, out)
    elif isinstance(o, dict):
        txt = None
        for k in _CH_TXT:
            v = o.get(k)
            if isinstance(v, str) and v.strip():
                txt = v.strip()
                break
        if txt is not None:
            mid = ""
            for k in _CH_ID:
                v = o.get(k)
                if isinstance(v, (str, int)) and not isinstance(v, bool) and str(v):
                    mid = str(v)[:64]
                    break
            ts = 0
            for k in _CH_TS:
                if k in o:
                    ts = _ch_ts(o[k])
                    if ts:
                        break
            out.append({"nick": _ch_pick_nick(o) or "?", "text": txt, "ts": ts or time.time(), "mid": mid, "room": o.get("room") if isinstance(o.get("room"), str) else None})
        else:
            for v in o.values():
                if isinstance(v, (dict, list)):
                    _ch_extract(v, depth + 1, out)
    return out


def _ch_names():
    with _ch_lock:
        s = set()
        for a in _ch_accs.values():
            s.add(a.user.lower())
            if a.nick:
                s.add(a.nick.lower())
        return s


def _ch_ingest(acc, name, payload):
    """Ghi các tin server gửi về vào lịch sử (bỏ trùng: nhiều tk cùng nhận 1 tin / bản dội lại của tin mình vừa gửi)."""
    now = time.time()
    try:
        _ch_raw.append({"t": int(now), "acc": acc.user, "ev": str(name)[:40], "body": json.dumps(payload, ensure_ascii=False)[:400]})
    except Exception:  # noqa: BLE001
        pass
    msgs = _ch_extract(payload)
    if not msgs:
        return
    own = _ch_names()
    for m in msgs:
        key = ("id:" + m["mid"]) if m["mid"] else ("tx:" + m["nick"].lower() + "|" + m["text"])
        with _ch_lock:
            t0 = _ch_seen.get(key)
            if t0 is not None and (m["mid"] or now - t0 < 8):
                continue
            _ch_seen[key] = now
            _ch_seen.move_to_end(key)
            while len(_ch_seen) > 3000:
                _ch_seen.popitem(last=False)
            is_own = m["nick"].lower() in own
            if is_own:
                _ch_own_pend[:] = [p for p in _ch_own_pend if p[1] >= now - 60]
                hit = next((p for p in _ch_own_pend if p[0] == m["text"]), None)
                if hit:                                                # bản dội lại của tin mình vừa gửi -> đã ghi lúc gửi, bỏ qua
                    _ch_own_pend.remove(hit)
                    continue
        _ch_hist_add("me" if is_own else "in", m["nick"], m["text"], m["ts"], acc=(acc.id if is_own else ""), room=m["room"])


def _ch_save_hist():
    with _ch_lock:
        data = {"v": 1, "items": list(_ch_hist)}
        _ch_hist_dirty[0] = False
    try:
        tmp = CH_HIST_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, CH_HIST_PATH)
    except OSError as e:
        _ch_hist_dirty[0] = True
        _ch_log(f"không ghi được lịch sử: {e}")


# ───────────── TÀI KHOẢN + WEBSOCKET ─────────────
class ChAcc:
    """1 tài khoản LC79: tự đăng nhập (lấy JWT), giữ 1 WebSocket Socket.IO /chat, tự nối lại khi rớt, gửi tin lên phòng."""

    def __init__(self, aid, user, pw, on=True, default=False, by=""):
        self.id, self.user, self.pw, self.on, self.default, self.by = aid, user, pw, bool(on), bool(default), by
        self.nick = user
        self.jwt, self.exp = "", 0
        self.ws = None
        self.ready = threading.Event()          # đã vào namespace /chat
        self.stop = False
        self.gen = 0                            # tăng mỗi lần start/halt -> vòng lặp cũ tự dừng
        self.noauth = False
        self.joined_once = False
        self.status = "off"
        self.err = ""
        self.sent = self.fail = 0
        self.fstreak = 0                        # số lần gửi lỗi liên tiếp -> tới CH_HEAL_AFTER thì tự nối lại
        self.last_heal = 0.0
        self.rej = 0                            # số lần server từ chối tin liên tiếp (event exception)
        self.last_text = ""                     # nội dung tin gửi gần nhất (để log khi bị từ chối)
        self.last_rej = 0.0
        self.last_send = 0.0
        self.last_rx = 0.0
        self.ping_to = 55.0
        self.thread = None
        self.lock = threading.Lock()            # đăng nhập
        self.slock = threading.Lock()           # gửi tin

    # ── vòng đời ──
    def start(self):
        if not self.on or not self.pw:
            return
        t = self.thread
        if t is not None and t.is_alive() and not self.stop:
            return
        self.stop = False
        self.gen += 1
        self.thread = threading.Thread(target=self._loop, args=(self.gen,), daemon=True, name="lc79-chat-" + self.id)
        self.thread.start()

    def halt(self):
        self.stop = True
        self.gen += 1
        self.ready.clear()
        ws = self.ws
        if ws is not None:
            try:
                ws.close()
            except Exception:  # noqa: BLE001
                pass
        self.status = "off"

    def reconnect(self):
        self.halt()
        self.jwt, self.exp = "", 0
        self.start()

    def _jwt(self, force=False):
        with self.lock:
            if not force and self.jwt and not (self.exp and time.time() > self.exp - 300):
                return self.jwt
            if not self.pw:
                self.err = "chưa có mật khẩu"
                return ""
            jwt, nick, err = _ch_login(self.user, self.pw)
            if not jwt:
                self.err = err
                _ch_log(f"[{self.user}] đăng nhập thất bại: {err}")
                return ""
            self.jwt, self.nick, self.exp = jwt, (nick or self.user), _ch_jwt_exp(jwt)
            self.err = ""
            return jwt

    def _loop(self, gen):
        try:
            import websocket as _wsl
        except ImportError:
            self.status, self.err = "error", "thiếu thư viện websocket-client (pip install websocket-client)"
            return
        fails = 0
        while not self.stop and gen == self.gen:
            self.ready.clear()
            self.joined_once = False
            self.status = "login"
            jwt = self._jwt(force=fails >= 2)
            if not jwt:                                         # sai mật khẩu / LC79 từ chối -> đợi lâu hơn, không dội liên tục (dễ khóa tk)
                self.status = "error"
                fails += 1
                for _ in range(int(min(20.0 * fails, 180.0) * 2)):
                    if self.stop or gen != self.gen:
                        break
                    time.sleep(0.5)
                continue
            self.status = "connecting"
            hdr = ["User-Agent: " + CH_UA, "Authorization: Bearer " + jwt]      # luôn kèm token — nối ẩn danh thì đọc được phòng nhưng gửi tin sẽ bị 400
            ws = _wsl.WebSocketApp(CH_WS_URL, header=hdr, on_message=self._on_msg, on_error=self._on_err, on_close=self._on_close)
            self.ws = ws
            self.last_rx = time.time()
            threading.Thread(target=self._watch, args=(ws, gen), daemon=True).start()
            try:
                ws.run_forever(ping_interval=0, origin=CH_ORIGIN)     # Origin qua tham số origin (không đưa vào header để khỏi gửi trùng 2 Origin)
            except Exception as e:  # noqa: BLE001
                self.err = f"WS lỗi: {type(e).__name__}"[:120]
            self.ready.clear()
            if self.stop or gen != self.gen:
                break
            self.status = "connecting"
            if self.joined_once:
                fails = 0
            else:
                fails += 1                                       # vào phòng thất bại -> vòng sau (fails >= 2) tự đăng nhập lại lấy JWT mới
            time.sleep(min(2.0 + fails, 10.0))
        if gen == self.gen:
            self.status = "off"

    def _watch(self, ws, gen):
        """Server im lặng quá ping_to giây (kết nối chết mà không báo) -> đóng để vòng lặp nối lại."""
        while not self.stop and gen == self.gen and self.ws is ws:
            time.sleep(5)
            if self.ws is not ws or self.stop or gen != self.gen:
                return
            if time.time() - self.last_rx > self.ping_to:
                _ch_log(f"[{self.user}] server im lặng quá lâu — nối lại")
                try:
                    ws.close()
                except Exception:  # noqa: BLE001
                    pass
                return

    def _on_err(self, *a):
        self.err = ("WS lỗi: " + str(a[-1] if a else ""))[:120]

    def _on_close(self, *a):
        self.ready.clear()
        if not self.stop:
            self.status = "connecting"
            _ch_log(f"[{self.user}] mất kết nối chat — đang nối lại")

    def _on_msg(self, *a):
        msg = a[-1] if a else None
        ws = a[0] if len(a) > 1 else self.ws
        if not isinstance(msg, str) or not msg:
            return
        self.last_rx = time.time()
        t = msg[0]
        try:
            if t == "0":                                       # Engine.IO open -> xin vào namespace /chat
                try:
                    o = json.loads(msg[1:])
                    self.ping_to = min(120.0, max(30.0, (float(o.get("pingInterval", 25000)) + float(o.get("pingTimeout", 20000))) / 1000.0 + 10.0))
                except Exception:  # noqa: BLE001
                    pass
                if not self.jwt:                                   # không có token -> không vào ẩn danh, đóng để vòng lặp đăng nhập lại
                    ws.close()
                    return
                ws.send("40" + CH_NS + "," + json.dumps({"token": self.jwt}, separators=(",", ":")))
            elif msg == "2":                                   # ping -> pong
                ws.send("3")
            elif msg.startswith("40"):                         # đã vào namespace
                if msg.startswith("40" + CH_NS) or msg.startswith("40{") or msg == "40":
                    self.joined_once = True
                    self.status, self.err = "online", ""
                    self.ready.set()
                    _ch_log(f"[{self.user}] đã vào phòng chat (phòng={CH_ROOM})")
            elif msg.startswith("41"):                         # server ngắt namespace
                ws.close()
            elif msg.startswith("44"):                         # connect_error (token sai / hết hạn) -> đăng nhập lại ở vòng sau
                self.err = ("Server từ chối vào phòng chat: " + msg[:80])[:120]
                _ch_log(f"[{self.user}] {self.err}")
                self.jwt, self.exp = "", 0
                ws.close()
            elif msg.startswith("43"):                         # ack
                if DEBUG_CH:
                    _ch_log(f"[{self.user}] ack {msg[2:][:100]}")
            elif msg.startswith("42"):
                body = msg[2:]
                if body.startswith(CH_NS + ","):
                    body = body[len(CH_NS) + 1:]
                body = body.lstrip("0123456789")
                ev = json.loads(body)
                if not (isinstance(ev, list) and ev):
                    return
                name = str(ev[0])
                payload = ev[1] if len(ev) == 2 else ev[1:]
                if name == "chat-result":                          # server trả lời mỗi tin mình gửi: {"oke": true} = đã lên phòng
                    _ch_ingest(self, name, payload)                # ghi vào "sự kiện thô" để admin thấy server có xác nhận hay không
                    if isinstance(payload, dict) and payload.get("oke") is True:
                        self.rej = 0                               # chỉ khi server XÁC NHẬN mới reset bộ đếm bị từ chối
                        _ch_rejrun[0] = 0
                        self.confirmed = getattr(self, "confirmed", 0) + 1
                    else:
                        _ch_log(f"[{self.user}] chat-result khác oke:true -> {json.dumps(payload, ensure_ascii=False)[:100]}")
                        self._rejected()
                elif name.lower() in ("exception", "exceptions") or "error" in name.lower() or "fail" in name.lower():
                    self.err = f"{name}: {json.dumps(payload, ensure_ascii=False)}"[:120]
                    _ch_log(f"[{self.user}] server {self.err}")
                    try:                                           # chỉ ghi "sự kiện thô" cho admin dò — KHÔNG đưa vào lịch sử (trường "message" sẽ bị nhận nhầm thành 1 tin chat)
                        _ch_raw.append({"t": int(time.time()), "acc": self.user, "ev": name[:40], "body": json.dumps(payload, ensure_ascii=False)[:400]})
                    except Exception:  # noqa: BLE001
                        pass
                    self._rejected()
                else:
                    _ch_ingest(self, name, payload)
        except Exception as e:  # noqa: BLE001
            if DEBUG_CH:
                _ch_log(f"[{self.user}] lỗi xử lý gói: {type(e).__name__}: {e}")

    def _rejected(self):
        """Server báo lỗi sau khi gửi (vd {"status":400,"message":"Send Message Error"}): tin gần nhất KHÔNG lên phòng.
        Trước đây bị tính là "đã gửi" nên chat tự động cứ chạy mà không tin nào lên + không bao giờ tự sửa.
        Giờ: đánh dấu tin lỗi, đếm lỗi; lỗi liên tiếp -> bỏ JWT cũ, đăng nhập lại từ đầu và nối lại."""
        with _ch_lock:
            for it in reversed(_ch_hist):
                if it.get("src") == "me" and it.get("acc") == self.id and it.get("ok"):
                    if time.time() - it.get("t", 0) <= 30:
                        it["ok"] = False
                        _ch_hist_ver[0] += 1
                        _ch_hist_dirty[0] = True
                    break
        self.sent = max(0, self.sent - 1)
        self.fail += 1
        _ch_rejrun[0] += 1
        _ch_log(f"[{self.user}] tin BỊ TỪ CHỐI · phòng={CH_ROOM} · dài {len(self.last_text)} ký tự · nội dung: {self.last_text[:80]!r}")
        now = time.time()
        self.rej = (self.rej + 1) if now - self.last_rej < 180 else 1
        self.last_rej = now
        if self.rej >= CH_HEAL_AFTER and time.time() - self.last_heal > 60:
            self.last_heal, self.rej = time.time(), 0
            _ch_log(f"[{self.user}] server từ chối tin {CH_HEAL_AFTER} lần liên tiếp — đăng nhập lại từ đầu")
            threading.Thread(target=self.reconnect, daemon=True).start()

    # ── gửi ──
    def send(self, text):
        """Gửi 1 tin lên phòng -> (ok, thông báo). Giữ khoảng cách tối thiểu CH_MIN_GAP giữa 2 tin của tk này."""
        if not (self.on and self.ready.is_set()):
            return False, "chưa online"
        pkt = "42" + CH_NS + "," + json.dumps(["chat", {"type": "TEXT", "room": CH_ROOM, "content": text}], ensure_ascii=False, separators=(",", ":"))
        with self.slock:
            w = CH_MIN_GAP - (time.time() - self.last_send)
            if w > 0:
                time.sleep(min(w, CH_MIN_GAP))
            self.last_text = text
            try:
                self.ws.send(pkt)
            except Exception as e:  # noqa: BLE001
                self.fail += 1
                self.fstreak += 1
                self.err = f"gửi lỗi: {type(e).__name__}"[:120]
                _ch_hist_add("me", self.nick, text, acc=self.id, ok=False)
                if self.fstreak >= CH_HEAL_AFTER and time.time() - self.last_heal > 60:
                    self.last_heal, self.fstreak = time.time(), 0
                    _ch_log(f"[{self.user}] gửi lỗi liên tiếp — tự nối lại")
                    threading.Thread(target=self.reconnect, daemon=True).start()
                return False, self.err
            self.fstreak = 0
            self.sent += 1
            self.last_send = time.time()
        with _ch_lock:
            _ch_own_pend.append((text, self.last_send))
            del _ch_own_pend[:-max(50, CH_MAX_ACC * 8)]            # đủ chứa tin của hết các tk trong vài lượt liền (50 tk × delay 1s) để vẫn nhận ra bản dội lại
        _ch_hist_add("me", self.nick, text, acc=self.id)
        return True, "đã gửi"

    def view(self, mask=False):
        st = self.status if self.on else "off"
        if self.on and not self.pw:
            st = "nopw"
        if st == "connecting" and self.ready.is_set():
            st = "online"
        uu = _ch_mask(self.user) if mask else self.user
        nn = (uu if (mask and self.nick.lower() == self.user.lower()) else self.nick)
        return {"id": self.id, "user": uu, "nick": nn, "on": self.on, "status": st, "err": self.err[:120], "sent": self.sent, "fail": self.fail,
                "last": int(self.last_send) or None, "def": self.default, "by": self.by}


DEBUG_CH = os.environ.get("LC79_DEBUG", "") == "1"


def _ch_order_accs():
    with _ch_lock:
        return [_ch_accs[i] for i in _ch_order if i in _ch_accs]


# ───────────── LƯU / NẠP ─────────────
def _ch_dump():
    with _ch_lock:
        accs = []
        for a in _ch_order_accs():
            r = {"id": a.id, "on": a.on, "by": a.by, "def": a.default}
            if not a.default:
                enc = _ch_enc(a.user, a.pw) if a.pw else ""
                if enc:
                    r["enc"] = enc                           # tài khoản + mật khẩu nằm trong 1 chuỗi mã hóa — file không có chữ thường nào
                else:
                    r["user"] = a.user                       # không mã hóa được (thiếu cryptography / không ghi được khóa) -> chỉ lưu tên tk, KHÔNG lưu mật khẩu
            accs.append(r)
        accs.extend(dict(o) for o in _ch_orphans)            # bản ghi không giải được (đổi khóa) — giữ nguyên, cắm lại khóa cũ là đọc lại được
        au = _ch_state["auto"]
        return {"v": 2, "cfg": dict(_ch_state["cfg"]), "accs": accs,
                "auto": {k: au.get(k) for k in ("on", "stop_n", "stop_at", "since", "run_sent", "ptr", "rot")}}


def _ch_save(force=False):
    now = time.time()
    if not force and now - _ch_save_t[0] < 1.0:
        return
    _ch_save_t[0] = now
    try:
        data = _ch_dump()
        tmp = CH_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, CH_PATH)
    except OSError as e:
        _ch_log(f"không ghi được cấu hình chat: {e}")


def _ch_auto_default():
    return {"on": False, "next": 0.0, "since": 0, "run_sent": 0, "ptr": 0, "rot": 0, "stop_n": 0, "stop_at": 0, "why": "", "wait": "", "last_m": -1}


def _ch_load():
    """Nạp cấu hình + tài khoản + lịch sử đã lưu; luôn đảm bảo có tk mặc định."""
    cfg, au = _ch_cfg_default(), _ch_auto_default()
    try:
        with open(CH_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
    except Exception:  # noqa: BLE001
        d = {}
    if isinstance(d, dict):
        c, _e = _ch_clean_cfg(d.get("cfg") if isinstance(d.get("cfg"), dict) else {}, cfg)
        cfg = c or cfg
        sa = d.get("auto") if isinstance(d.get("auto"), dict) else {}
        for k in ("run_sent", "ptr", "rot", "stop_n", "stop_at", "since"):
            v = sa.get(k)
            if isinstance(v, int) and not isinstance(v, bool) and v >= 0:
                au[k] = v
        au["on"] = sa.get("on") is True and bool(cfg["msgs"])
        if au["on"] and au["stop_at"] and au["stop_at"] <= time.time():
            au["on"], au["why"] = False, "hết giờ hẹn"
        au["next"] = time.time() + 3.0
        for r in d.get("accs") or []:
            try:
                if not isinstance(r, dict) or not _CH_ID_RE.fullmatch(str(r.get("id") or "")):
                    continue
                dflt = r.get("def") is True
                if dflt:
                    user, pw = CH_DEF_USER, CH_DEF_PASS
                elif r.get("enc"):
                    user, pw = _ch_dec(r["enc"])
                    if not user:
                        _ch_orphans.append(r)                # không giải mã được (đổi khóa / mất file khóa) -> giữ nguyên để không mất
                        continue
                else:                                        # định dạng cũ: user chữ thường + pw_enc (khóa SUNVIW_SECRET)
                    user, pw = r.get("user"), _ab_decrypt(r.get("pw_enc") or "")
                user = _ch_clean_user(user)
                if not user or len(_ch_accs) >= CH_MAX_ACC:
                    continue
                if any(x.user.lower() == user.lower() for x in _ch_accs.values()):
                    continue                                 # trùng tên tk (vd tk mặc định + tk thêm tay cùng Dark1382) -> chỉ nạp 1 lần, tránh 2 kết nối / gửi mỗi tin 2 lần
                a = ChAcc(r["id"], user, pw, r.get("on") is not False, dflt, str(r.get("by") or "")[:40])
                _ch_accs[a.id] = a
                _ch_order.append(a.id)
            except Exception:  # noqa: BLE001
                continue
    if not any(a.default for a in _ch_accs.values()) and not any(x.user.lower() == CH_DEF_USER.lower() for x in _ch_accs.values()):
        a = ChAcc("def00000", CH_DEF_USER, CH_DEF_PASS, True, True, "")
        _ch_accs[a.id] = a
        _ch_order.insert(0, a.id)
    _ch_state["cfg"], _ch_state["auto"] = cfg, au
    try:
        with open(CH_HIST_PATH, "r", encoding="utf-8") as f:
            h = json.load(f)
        for it in (h.get("items") if isinstance(h, dict) else None) or []:
            if isinstance(it, dict) and isinstance(it.get("text"), str) and isinstance(it.get("i"), int) and it.get("src") in ("me", "in"):
                _ch_hist.append({"i": it["i"], "t": int(it.get("t") or 0), "src": it["src"], "nick": str(it.get("nick") or "?")[:40], "text": it["text"][:CH_MSG_MAX * 2],
                                 "acc": (str(it.get("acc")) if _CH_ID_RE.fullmatch(str(it.get("acc") or "")) else ""), "ok": it.get("ok") is not False, "room": str(it.get("room") or CH_ROOM)[:20]})
        _ch_seq[0] = max([x["i"] for x in _ch_hist] or [0])
    except Exception:  # noqa: BLE001
        pass


def ch_is_leader():
    """Chỉ MỘT worker được giữ WebSocket chat + chạy chat tự động (khoá file) -> không bao giờ 2 tiến trình cùng chat."""
    if _ch_leader["ok"] is not None:
        return _ch_leader["ok"]
    if fcntl is None:
        _ch_leader["ok"] = True
        return True
    try:
        fd = open(CH_LOCK_PATH, "a+")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _ch_leader["fd"] = fd
        _ch_leader["ok"] = True
    except Exception:  # noqa: BLE001
        _ch_leader["ok"] = False
    return _ch_leader["ok"]


def _ch_start_many(accs):
    """Nối nhiều tk: 3 tk đầu nối ngay, các tk còn lại cách nhau CH_START_GAP giây (trong 1 luồng nền) — 50 tk không cùng đăng nhập LC79 một lúc nên ít bị chặn / quá tải."""
    accs = list(accs)
    for a in accs[:3]:
        a.start()
    rest = accs[3:]
    if not rest:
        return
    if not CH_START_GAP:
        for a in rest:
            a.start()
        return

    def _run():
        for a in rest:
            time.sleep(CH_START_GAP)
            try:
                a.start()
            except Exception as e:  # noqa: BLE001
                _ch_log(f"nối tk lỗi: {type(e).__name__}: {e}")

    threading.Thread(target=_run, daemon=True, name="lc79-chat-start").start()


def _ch_send_batch(plan, n0=0, wait=20.0):
    """Gửi 1 lượt SONG SONG: plan = [(tk, nội dung)] -> list bool (True = đã gửi).
    Trước đây gửi lần lượt, mỗi tk cách 0.4s => 50 tk mất ~20s/lượt, delay 1 giây không thể đúng. Mỗi tk có khóa gửi + CH_MIN_GAP riêng nên chạy song song vẫn an toàn."""
    res = [False] * len(plan)

    def one(i, a, m):
        try:
            res[i] = bool(a.send(_ch_render(m, a, n0 + i + 1))[0])
        except Exception as e:  # noqa: BLE001
            _ch_log(f"gửi lỗi: {type(e).__name__}: {e}")

    if len(plan) == 1:
        one(0, *plan[0])
        return res
    ths = [threading.Thread(target=one, args=(i, a, m), daemon=True, name="lc79-chat-tx") for i, (a, m) in enumerate(plan)]
    for t in ths:
        t.start()
    end = time.time() + wait
    for t in ths:
        t.join(max(0.0, end - time.time()))
    return res


def ch_boot():
    """Gọi 1 lần (ensure_poller / lần đầu admin mở tab chat): nạp dữ liệu, nối WebSocket các tk đang bật, chạy bộ hẹn giờ chat tự động."""
    if _ch_boot_done[0]:
        return
    with _ch_boot_lock:
        if _ch_boot_done[0]:
            return
        _ch_boot_done[0] = True
        if not CH_ENABLED or not ch_is_leader():
            return
        _ch_load()
        if _ch_state["cfg"]["conn"]:
            _ch_start_many(_ch_order_accs())
        threading.Thread(target=_ch_sched_loop, daemon=True, name="lc79-chat-sched").start()
        atexit.register(lambda: (_ch_save(True), _ch_save_hist()))
        if _ch_state["auto"]["on"]:
            _ch_log("Chat tự động đang BẬT từ trước -> tự chạy tiếp")


# ───────────── CHAT TỰ ĐỘNG ─────────────
def _ch_auto_stop(why):
    """Gọi khi đang giữ _ch_lock."""
    _ch_state["auto"].update(on=False, why=why)
    _ch_log("Chat tự động dừng: " + why)


def _ch_auto_set(on):
    with _ch_lock:
        au, cfg, now = _ch_state["auto"], _ch_state["cfg"], time.time()
        if on:
            if not cfg["msgs"]:
                return False, "chưa có nội dung chat tự động (mỗi dòng 1 tin)"
            _ch_rejrun[0] = 0
            au.update(on=True, since=int(now), next=now, run_sent=0, ptr=0, rot=0, why="", last_m=-1, stop_n=cfg["stop_n"], stop_at=int(now + cfg["stop_min"] * 60) if cfg["stop_min"] else 0)
            if not cfg["conn"]:                                    # bật tự động mà đang tắt kết nối -> tự bật kết nối
                cfg["conn"] = True
                _ch_start_many(_ch_order_accs())
        else:
            au.update(on=False, why="admin tắt")
    _ch_save(True)
    return True, ""


def _ch_rand_idx(n, k, avoid=-1):
    """k chỉ số tin ngẫu nhiên trong n tin: không trùng nhau trong cùng 1 lượt (nếu đủ tin) và tin đầu KHÔNG trùng tin cuối của lượt trước (avoid)."""
    pool = list(range(n))
    _random.shuffle(pool)
    if n > 1 and pool[0] == avoid:
        j = _random.randrange(1, n)
        pool[0], pool[j] = pool[j], pool[0]
    return [pool[i % n] for i in range(k)]


def _ch_next_delay(cfg):
    """Delay tới lượt kế: cố định, hoặc ngẫu nhiên trong [delay, delay_max] nếu có đặt delay_max."""
    d, dm = cfg["delay"], int(cfg.get("delay_max") or 0)
    return _random.uniform(d, dm) if dm > d else d


def _ch_tick():
    with _ch_lock:
        au, cfg, now = _ch_state["auto"], _ch_state["cfg"], time.time()
        if not au["on"] or now < au["next"]:
            return
        msgs = list(cfg["msgs"])
        if au["stop_at"] and now >= au["stop_at"]:
            return _ch_auto_stop("hết giờ hẹn")
        n_on = sum(1 for a in _ch_accs.values() if a.on and a.ready.is_set())
        rej_lim = max(CH_REJ_STOP, 2 * n_on) if CH_REJ_STOP else 0      # nhiều tk gửi cùng lượt => 1 lượt bị từ chối hết đã là N tin: ngưỡng tối thiểu = 2 lượt (không dừng oan khi có 50 tk)
        if rej_lim and _ch_rejrun[0] >= rej_lim:                        # server từ chối liên tiếp mà không nhận được tin nào -> dừng, khỏi spam + khỏi bị khóa thêm
            return _ch_auto_stop(f"server từ chối {_ch_rejrun[0]} tin liên tiếp (có thể bị khóa chat / delay quá nhanh) — tăng delay rồi bật lại")
        if au["stop_n"] and au["run_sent"] >= au["stop_n"]:
            return _ch_auto_stop(f"đã gửi đủ {au['stop_n']} tin")
        if not msgs:
            return _ch_auto_stop("danh sách tin trống")
        if cfg.get("win_on") and not _ch_in_window(cfg, now):      # ngoài khung giờ -> đứng chờ (vẫn BẬT, không tính lượt)
            au["next"], au["wait"] = now + 15.0, "ngoài khung giờ chat"
            return
        mh = int(cfg.get("max_hour") or 0)
        room = None
        if mh:
            while _ch_auto_ts and _ch_auto_ts[0] < now - 3600:
                _ch_auto_ts.popleft()
            room = mh - len(_ch_auto_ts)
            if room <= 0:
                au["next"], au["wait"] = now + 20.0, f"đạt giới hạn {mh} tin / giờ"
                return
        accs = [a for a in _ch_order_accs() if a.on and a.ready.is_set()]
        if not accs:                                                  # chưa tk nào online -> thử lại sau vài giây, KHÔNG tính là 1 lượt
            au["next"], au["wait"] = now + 3.0, "chưa có tk nào online"
            return
        au["wait"] = ""
        au["next"] = now + _ch_next_delay(cfg)
        if cfg["mode"] == "rotate":
            targets = [accs[au["rot"] % len(accs)]]
            au["rot"] += 1
        else:
            targets = accs
        if room is not None and len(targets) > room:
            targets = targets[:room]
        base = au["ptr"]
        plan = []
        if cfg["order"] == "rand":                                    # ngẫu nhiên nhưng KHÔNG lặp lại tin vừa gửi, và các tk trong cùng lượt không trùng tin nhau (nếu đủ tin)
            idx = _ch_rand_idx(len(msgs), len(targets) if cfg["diff"] else 1, au.get("last_m", -1))
            au["last_m"] = idx[-1]
            for i, a in enumerate(targets):
                plan.append((a, msgs[idx[i] if cfg["diff"] else idx[0]]))
        else:
            for i, a in enumerate(targets):
                plan.append((a, msgs[(base + (i if cfg["diff"] else 0)) % len(msgs)]))
        au["ptr"] = base + (len(targets) if cfg["diff"] else 1)
        n0 = au["run_sent"]
    res = _ch_send_batch(plan, n0)                                    # gửi song song cả lượt (trước: lần lượt cách 0.4s/tk => 50 tk trễ ~20s)
    sent = sum(1 for ok in res if ok)
    with _ch_lock:
        now2 = time.time()
        for _ in range(sent):
            _ch_auto_ts.append(now2)
        au["run_sent"] += sent
    _ch_save()


def _ch_sched_loop():
    last = 0.0
    while True:
        time.sleep(0.1)                                               # nhịp kiểm tra 0.1s (trước 0.5s) để delay 1 giây không bị lệch
        try:
            _ch_tick()
            now = time.time()
            if now - last >= 5.0:
                last = now
                if _ch_hist_dirty[0]:
                    _ch_save_hist()
        except Exception as e:  # noqa: BLE001
            _ch_log(f"bộ hẹn giờ lỗi: {type(e).__name__}: {e}")


# ───────────── API ADMIN (quyền "chat") ─────────────
def _ch_need():
    s, err = _need_perm("chat")
    if err:
        return None, err
    ch_boot()
    if not CH_ENABLED:
        return None, _json({"ok": False, "loi": "Chat LC79 đang tắt (biến môi trường LC79CHAT=0)."}, 503)
    if not ch_is_leader():
        return None, _json({"ok": False, "loi": "Tiến trình này không giữ chat (đang chạy nhiều worker) — chạy gunicorn với 1 worker."}, 503)
    return s, None


def _ch_bad(msg, code=400):
    return _json({"ok": False, "loi": msg}, code)


def _ch_view(s):
    now = time.time()
    with _ch_lock:
        out = {"ok": True, "now": now, "room": CH_ROOM, "cfg": dict(_ch_state["cfg"]), "auto": dict(_ch_state["auto"]), "accs": [a.view(mask=(s["r"] != "main" and a.by != s["n"])) for a in _ch_order_accs()],
               "lim": {"delay": [CH_DELAY_MIN, CH_DELAY_MAX], "rej_stop": CH_REJ_STOP, "msgs": CH_MAX_MSGS, "msg_len": CH_MSG_MAX, "acc": CH_MAX_ACC, "hist": CH_HIST_KEEP},
               "save_pw": bool(_ch_fernets())}
        hist = list(_ch_hist)
    cnt = _collections.Counter(h["nick"] for h in hist if h["src"] == "in")
    out["stats"] = {"total": len(hist), "me": sum(1 for h in hist if h["src"] == "me"), "in": sum(1 for h in hist if h["src"] == "in"),
                    "hour": sum(1 for h in hist if h["t"] >= now - 3600), "top": [[n, c] for n, c in cnt.most_common(5)]}
    if s["r"] == "main":                                                  # dữ liệu gỡ lỗi (có thể chứa nội dung thô của server) — chỉ admin chính
        out["debug"] = {"raw": list(_ch_raw)[-25:], "logs": list(_ch_logs)[-40:]}
    return out


@app.route("/api/admin/chat")
def api_admin_chat():
    s, err = _ch_need()
    if err:
        return err
    return _json(_ch_view(s))


@app.route("/api/admin/chat/history")
def api_admin_chat_history():
    """Lịch sử chat (mới nhất trước, tối đa 500). ?ver=N: không đổi kể từ lần trước -> {same:true} cho nhẹ."""
    s, err = _ch_need()
    if err:
        return err
    try:
        ver = int(request.args.get("ver", "-1"))
    except ValueError:
        ver = -1
    with _ch_lock:
        cur = _ch_hist_ver[0]
        if ver == cur:
            return _json({"ok": True, "same": True, "ver": cur})
        items = list(_ch_hist)[::-1]
    return _json({"ok": True, "ver": cur, "items": items})


@app.route("/api/admin/chat/send", methods=["POST"])
def api_admin_chat_send():
    """Gửi 1 tin ngay. Body: {"text": "...", "from": "all" | "<id tk>"}."""
    s, err = _ch_need()
    if err:
        return err
    if not _rate_ok(f"chsend:{s['sh']}", 60):
        return _too_many()
    b = request.get_json(silent=True)
    if not isinstance(b, dict):
        return _ch_bad("dữ liệu gửi lên không hợp lệ")
    text = _ch_clean_line(b.get("text"))
    if not text:
        return _ch_bad("chưa nhập nội dung")
    if len(text) > CH_MSG_MAX:
        return _ch_bad(f"tối đa {CH_MSG_MAX} ký tự")
    frm = b.get("from")
    accs = [a for a in _ch_order_accs() if a.on and a.ready.is_set()]
    if isinstance(frm, str) and frm != "all":
        accs = [a for a in accs if a.id == frm]
    if not accs:
        return _ch_bad("không có tài khoản nào đang online để gửi", 409)
    res = _ch_send_batch([(a, text) for a in accs])                    # song song: gửi từ 50 tk không phải chờ lần lượt
    sent = sum(1 for ok in res if ok)
    fail = len(res) - sent
    _audit("chat_send", by=s["n"], sent=sent, fail=fail, text=text[:40])
    return _json(dict(_ch_view(s), sent=sent, fail=fail))


@app.route("/api/admin/chat/cfg", methods=["POST"])
def api_admin_chat_cfg():
    """Lưu cấu hình chat tự động: {"msgs": [...], "delay": giây (tối thiểu 1), "delay_max": giây (0 = cố định; > delay = random trong khoảng), "mode": "all"|"rotate", "order": "seq"|"rand", "diff": bool, "stop_n": int, "stop_min": int, "conn": bool}."""
    s, err = _ch_need()
    if err:
        return err
    if not _rate_ok(f"chcfg:{s['sh']}", 30):
        return _too_many()
    b = request.get_json(silent=True)
    if not isinstance(b, dict):
        return _ch_bad("dữ liệu gửi lên không hợp lệ")
    with _ch_lock:
        cfg, e = _ch_clean_cfg(b, _ch_state["cfg"])
        if cfg is None:
            return _ch_bad(e)
        was_conn = _ch_state["cfg"]["conn"]
        _ch_state["cfg"] = cfg
        au = _ch_state["auto"]
        if au["on"]:                                                   # đang chạy: áp delay mới ngay + cập nhật hạn dừng
            au["next"] = min(au["next"], time.time() + cfg["delay"])
            au["stop_n"] = cfg["stop_n"]
            au["stop_at"] = (au["since"] + cfg["stop_min"] * 60) if cfg["stop_min"] else 0
            if not cfg["msgs"]:
                _ch_auto_stop("danh sách tin trống")
    if cfg["conn"] != was_conn:
        if cfg["conn"]:
            _ch_start_many(_ch_order_accs())
        else:
            for a in _ch_order_accs():
                a.halt()
    _ch_save(True)
    _audit("chat_cfg", by=s["n"], delay=cfg["delay"], delay_max=cfg.get("delay_max", 0), n=len(cfg["msgs"]), mode=cfg["mode"])
    return _json(_ch_view(s))


@app.route("/api/admin/chat/auto", methods=["POST"])
def api_admin_chat_auto():
    """Bật / tắt chat tự động: {"on": true|false}. Đã bật thì chạy liên tục (kể cả khi server restart) tới khi tắt."""
    s, err = _ch_need()
    if err:
        return err
    b = request.get_json(silent=True)
    if not isinstance(b, dict) or not isinstance(b.get("on"), bool):
        return _ch_bad('cần {"on": true|false}')
    ok, e = _ch_auto_set(b["on"])
    if not ok:
        return _ch_bad(e)
    _audit("chat_auto", by=s["n"], on=b["on"])
    return _json(_ch_view(s))


@app.route("/api/admin/chat/acc/add", methods=["POST"])
def api_admin_chat_acc_add():
    s, err = _ch_need()
    if err:
        return err
    if not _rate_ok(f"chacc:{s['sh']}", 30):                           # nâng từ 10 -> 30 / phút để thêm đủ 50 tk không bị chặn
        return _too_many()
    b = request.get_json(silent=True)
    if not isinstance(b, dict):
        return _ch_bad("dữ liệu gửi lên không hợp lệ")
    user, pw = _ch_clean_user(b.get("user")), b.get("pass")
    if not user:
        return _ch_bad("Tài khoản 3-32 ký tự (chữ, số, . _ - @)")
    if not isinstance(pw, str) or not (1 <= len(pw) <= 64):
        return _ch_bad("Mật khẩu 1-64 ký tự")
    with _ch_lock:
        if len(_ch_accs) >= CH_MAX_ACC:
            return _ch_bad(f"Tối đa {CH_MAX_ACC} tài khoản", 409)
        if any(a.user.lower() == user.lower() for a in _ch_accs.values()):
            return _ch_bad("Tài khoản này đã có trong danh sách", 409)
        a = ChAcc(secrets.token_hex(4), user, pw, True, False, s["n"])
        _ch_accs[a.id] = a
        _ch_order.append(a.id)
        conn = _ch_state["cfg"]["conn"]
    if conn:
        a.start()
    _ch_save(True)
    _audit("chat_acc_add", by=s["n"], user=user)
    return _json(dict(_ch_view(s), luu=bool(_ch_fernets())))


def _ch_acc_of(s, b, need_own=False):
    """-> (tk, lỗi). need_own: admin phụ chỉ được đụng tk do chính mình thêm (admin chính đụng được tất cả)."""
    aid = b.get("id") if isinstance(b, dict) else None
    with _ch_lock:
        a = _ch_accs.get(aid) if isinstance(aid, str) else None
    if a is None:
        return None, _ch_bad("không thấy tài khoản", 404)
    if need_own and s["r"] != "main" and a.by != s["n"]:
        return None, _ch_bad("chỉ admin chính hoặc người đã thêm tk này mới sửa / xóa được", 403)
    return a, None


@app.route("/api/admin/chat/acc/toggle", methods=["POST"])
def api_admin_chat_acc_toggle():
    s, err = _ch_need()
    if err:
        return err
    b = request.get_json(silent=True)
    if not isinstance(b, dict) or not isinstance(b.get("on"), bool):
        return _ch_bad("dữ liệu gửi lên không hợp lệ")
    a, e = _ch_acc_of(s, b)
    if e:
        return e
    a.on = b["on"]
    if a.on:
        if _ch_state["cfg"]["conn"]:
            a.start()
    else:
        a.halt()
    _ch_save(True)
    return _json(_ch_view(s))


@app.route("/api/admin/chat/acc/delete", methods=["POST"])
def api_admin_chat_acc_delete():
    s, err = _ch_need()
    if err:
        return err
    b = request.get_json(silent=True)
    a, e = _ch_acc_of(s, b, need_own=True)
    if e:
        return e
    if a.default:
        return _ch_bad("Không xóa được tài khoản mặc định (chỉ tắt được)", 400)
    a.halt()
    with _ch_lock:
        _ch_accs.pop(a.id, None)
        if a.id in _ch_order:
            _ch_order.remove(a.id)
    _ch_save(True)
    _audit("chat_acc_del", by=s["n"], user=a.user)
    return _json(_ch_view(s))


@app.route("/api/admin/chat/acc/reconnect", methods=["POST"])
def api_admin_chat_acc_reconnect():
    s, err = _ch_need()
    if err:
        return err
    if not _rate_ok(f"chrc:{s['sh']}", 20):
        return _too_many()
    a, e = _ch_acc_of(s, request.get_json(silent=True))
    if e:
        return e
    if a.on:
        a.reconnect()
    return _json(_ch_view(s))


@app.route("/api/admin/chat/preset", methods=["POST"])
def api_admin_chat_preset():
    """Lưu / xóa bộ nội dung chat soạn sẵn: {"act": "save", "name": "...", "msgs": [...]} · {"act": "delete", "name": "..."}."""
    s, err = _ch_need()
    if err:
        return err
    if not _rate_ok(f"chpre:{s['sh']}", 30):
        return _too_many()
    b = request.get_json(silent=True)
    if not isinstance(b, dict):
        return _ch_bad("dữ liệu gửi lên không hợp lệ")
    name = _ch_clean_line(b.get("name"))[:30]
    if not name:
        return _ch_bad("chưa nhập tên bộ nội dung")
    act = b.get("act")
    with _ch_lock:
        pre = [dict(p) for p in (_ch_state["cfg"].get("presets") or [])]
        if act == "save":
            c, e = _ch_clean_cfg({"msgs": b.get("msgs")}, {})
            if c is None:
                return _ch_bad(e)
            if not c.get("msgs"):
                return _ch_bad("bộ nội dung đang trống")
            pre = [p for p in pre if p["n"].lower() != name.lower()]
            if len(pre) >= CH_PRESET_MAX:
                return _ch_bad(f"tối đa {CH_PRESET_MAX} bộ nội dung — xóa bớt rồi lưu lại", 409)
            pre.append({"n": name, "m": c["msgs"]})
        elif act == "delete":
            n0 = len(pre)
            pre = [p for p in pre if p["n"].lower() != name.lower()]
            if len(pre) == n0:
                return _ch_bad("không thấy bộ nội dung này", 404)
        else:
            return _ch_bad('act phải là "save" hoặc "delete"')
        _ch_state["cfg"]["presets"] = pre
    _ch_save(True)
    _audit("chat_preset", by=s["n"], act=act, name=name[:20])
    return _json(_ch_view(s))


@app.route("/api/admin/chat/history/clear", methods=["POST"])
def api_admin_chat_history_clear():
    """CHỈ ADMIN CHÍNH: xóa toàn bộ lịch sử chat."""
    s, err = _ch_need()
    if err:
        return err
    if s["r"] != "main":
        _audit("perm_denied", role=s["r"], perm="chat_clear")
        return _ch_bad("chỉ admin chính mới xóa được lịch sử", 403)
    with _ch_lock:
        _ch_hist.clear()
        _ch_hist_ver[0] += 1
        _ch_hist_dirty[0] = True
    _ch_save_hist()
    _audit("chat_hist_clear", by=s["n"])
    return _json(_ch_view(s))


_PANEL_ONLY = {"/api/ips", "/api/ips/clear", "/api/history/clear", "/api/history/regrade", "/api/history/wipe"}   # CHỈ panel đã duyệt / admin chính — key khách KHÔNG bao giờ được gọi


@app.before_request
def _gate_key():
    """Cổng cho endpoint dữ liệu.
    1) Admin chính (X-Admin-Token) hoặc thiết bị panel ĐÃ DUYỆT (HWID + token server cấp) -> panel=True (được ?detail=1, mọi trường).
    2) _PANEL_ONLY (ips / history clear·regrade·wipe): ngoài (1) -> 403, key khách không được đụng.
    3) Còn lại cần key người dùng hợp lệ + HWID (KEY_GATE_API) và bị giới hạn tốc độ theo IP / key / số lần sai key."""
    p = request.path
    if request.method == "OPTIONS" or p not in _GATED_EXACT:
        return None
    ip = client_ip()
    ua = request.headers.get("User-Agent", "")
    hw, alts, hfresh = req_hw_ids()
    panel = False
    if request.headers.get("X-Admin-Token"):
        _s = _tok_check()
        if _s and _s["r"] == "main":
            panel = True
    if not panel and hw and _panel_approved(hw, alts, hfresh, ip, ua):
        panel = True
    if panel:
        if not _rate_ok(f"pn:{hw or ip}", RATE_PANEL):
            return _too_many()
        flask_g.key_game = "all"                        # vào cả SUN + HIT + LC, không cần key
        flask_g.panel = True
        return None
    if p in _PANEL_ONLY:
        abort(404)                                      # key khách gọi endpoint chỉ-panel -> 404 như đường không tồn tại
    if not KEY_GATE_API and p not in OFFSRV_PATHS:      # SUNVIW_GATE_API=0 chỉ nới các endpoint phụ — endpoint DỰ ĐOÁN luôn đòi key do admin tạo (không có chuyện dùng free)
        return None
    if not _rate_ok(f"ip:{ip}", RATE_IP):
        return _too_many()
    k = request.headers.get("X-User-Key", "")
    if not k:
        k = request.args.get("key", "")
    nk = _norm_key(k)
    if nk and not _rate_ok(f"key:{nk}", RATE_TOOL_KEY):
        return _too_many()
    rec, err, _, kg = _check_user_key(k, hw, ip, ua, alts, hfresh, _path_game(p))
    if rec:
        flask_g.key_game = kg                           # game của key
        flask_g.key_ok = True                           # _view_guard trong view đọc cờ này (key đã được xác thực)
        return None
    if err.startswith(WRONG_GAME_MSG):                 # key hợp lệ nhưng thuộc game khác
        return _json({"ok": False, "sai_game": True, "game_can": kg, "game": _path_game(p), "loi": err}, 403)
    if not _rate_ok(f"bad:{ip}", RATE_BADKEY):          # dò key / thử bừa: quá RATE_BADKEY lần sai / phút -> 429
        return _too_many("qua nhieu lan sai key, thu lai sau", 60)
    hint = " (gui header X-User-Key)" if err in ("thieu key", "key khong hop le") else ""
    return _json({"ok": False, "can_key": True, "dev_locked": err.startswith("Key đã đủ"), "loi": err + hint}, 401)


@app.route("/api/key/check", methods=["GET", "POST"])
def api_key_check():
    """Tool / panel xác thực key người dùng + gắn thiết bị: POST {"key": "...", "hwid": "..."} hoặc GET ?key=...&hwid=... (hoặc header X-User-Key / X-HWID)."""
    ip = client_ip()
    w = _rl_wait(ip)
    if w:
        return _json({"ok": False, "loi": f"nhap sai qua nhieu, thu lai sau {w}s"}, 429)
    if not _rate_ok(f"kc:{ip}", 30):
        return _too_many()
    b = request.get_json(silent=True)
    b = b if isinstance(b, dict) else {}                  # [VÁ P6] body "abc" / 123 không còn gây 500
    k = b.get("key") or request.headers.get("X-User-Key") or request.args.get("key", "")
    hw, alts, hfresh = req_hw_ids(b)
    gm = str(b.get("game") or request.args.get("game") or "").strip().lower()    # (tuỳ chọn) kiểm tra key có đúng game này không
    gm = "lc79" if gm == "tele68" else gm
    gm = gm if gm in KEY_GAMES else None
    rec, err, exists, kg = _check_user_key(k, hw, ip, request.headers.get("User-Agent", ""), alts, hfresh, gm)
    if not rec:
        if not exists:
            _rl_fail(ip)
        if err.startswith(WRONG_GAME_MSG):
            return _json({"ok": False, "sai_game": True, "game_can": kg, "loi": err}, 403)
        return _json({"ok": False, "dev_locked": err.startswith("Key đã đủ"), "loi": err}, 401)
    _rl_reset(ip)
    return _json({"ok": True, "het_han": rec["exp"], "con_lai_giay": _left_sec(rec, time.time()), "kich_hoat": rec.get("act") or None,
                  "game": kg, "game_ten": KEY_GAME_LABEL.get(kg, "Mọi game"),
                  "so_dev": len(rec.get("devs") or {}), "max_dev": _max_dev(rec)})


ADMIN_CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
             "connect-src 'self'; img-src data:; base-uri 'none'; object-src 'none'; frame-ancestors 'none'; form-action 'none'")


# ═══════════════════════════════════════════════════════════════════════════
#  🛂  CỔNG DUYỆT THIẾT BỊ VÀO TRANG ADMIN  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Giống cách /api/html hoạt động: đường dẫn admin (/<ADMIN_SLUG>) chỉ trả VỎ — khung "Đang chờ admin duyệt" + mã thiết bị, KHÔNG chứa giao diện / mã điều khiển.
#   Giao diện thật ở /<ADMIN_SLUG>/ui chỉ phát cho thiết bị đã được admin CHÍNH duyệt (token ngẫu nhiên do server cấp, cookie HttpOnly `sv_at`) — còn lại 404 như trang không tồn tại.
#   · Duyệt / từ chối / gỡ: tab "Cổng admin" (CHỈ admin chính; admin phụ không thấy tab này kể cả có quyền "devices").
#   · Admin chính mở khóa máy của mình bằng MẬT KHẨU ADMIN CHÍNH ở mục "Admin chính" trên vỏ (có chống dò mật khẩu như đăng nhập thường) -> máy đó được duyệt ngay.
#   · Admin phụ: máy phải được duyệt TRƯỚC thì mới thấy trang đăng nhập; đăng nhập bằng key cũng bị chặn nếu máy chưa duyệt (đăng nhập bằng mật khẩu admin chính không bị chặn).
#   · SUNVIW_ADMIN_GATE=0 tắt cổng (về cách cũ: mở thẳng giao diện). SUNVIW_ADMIN_DEV_PATH = file lưu danh sách thiết bị (mặc định <DATA_DIR>/sunviw_admin_devices.json).
AG_ENABLED = _env_bool("SUNVIW_ADMIN_GATE", True)
AG_PATH = os.environ.get("SUNVIW_ADMIN_DEV_PATH", _data_path("sunviw_admin_devices.json"))
AG_COOKIE = "sv_at"
AG_MAX_DEV = 300
AG_MAX_PENDING_IP = 5
AG_TOUCH = 60
_ag_lock = threading.RLock()


def _ag_load():
    try:
        with open(AG_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get("devs"), dict):
            return d
    except Exception:  # noqa: BLE001
        pass
    return {"devs": {}}


def _ag_save(d):
    try:
        tmp = AG_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        os.replace(tmp, AG_PATH)
        _chmod600(AG_PATH)
        return True
    except OSError:
        return False


def _ag_th(t):
    return hashlib.sha256(("sunviw-admtok:" + str(t)).encode("utf-8")).hexdigest()


def _ag_req_tok():
    return (request.headers.get("X-Admin-Device") or request.cookies.get(AG_COOKIE) or "").strip()[:96]


def _ag_issue(rec):
    t = secrets.token_urlsafe(32)                       # 256-bit ngẫu nhiên; server chỉ lưu SHA-256
    rec["tok"] = _ag_th(t)
    flask_g._new_adm_tok = t                            # _cors đặt cookie vào response


def _ag_access(hw, ip, ua, create=True, set_st=None, by=""):
    """Trạng thái thiết bị với trang admin: 'approved' | 'pending' | 'denied' | 'limit' | 'none' (chưa có và create=False).
    Danh tính = TOKEN do server cấp (HWID chỉ ghi lại để admin nhận ra máy, vì HWID do client tự gửi nên giả được).
    Không có token hợp lệ: chỉ nối lại bản ghi CHỜ DUYỆT cùng HWID (cấp token mới); bản ghi đã duyệt KHÔNG nhận lại bằng HWID -> máy mất cookie phải xin duyệt lại.
    set_st (approved/denied): ghi trạng thái cho thiết bị này (dùng khi admin chính mở khóa bằng mật khẩu)."""
    now = int(time.time())
    tok = _ag_req_tok()
    th = _ag_th(tok) if tok else ""
    ua = str(ua or "")[:120]
    with _ag_lock:
        d = _ag_load()
        devs = d["devs"]
        k, reissue = None, False
        if th:
            for kk, vv in devs.items():
                if vv.get("tok") and hmac.compare_digest(str(vv["tok"]), th):
                    k = kk
                    break
        if k is None and hw and (create or set_st):
            for kk, vv in devs.items():
                if vv.get("hw") == hw and vv.get("st") == "pending":
                    k, reissue = kk, True
                    break
        if k is not None:
            rec = devs[k]
            ch = False
            if reissue:
                _ag_issue(rec)
                ch = True
            if hw and rec.get("hw") != hw and rec.get("st") == "pending":
                rec["hw"] = hw
                ch = True
            if now - int(rec.get("last") or 0) >= AG_TOUCH:
                rec["last"], rec["ip"], rec["ua"] = now, ip, ua
                ch = True
            if set_st:
                rec["st"], rec["dec_at"], rec["dec_by"] = set_st, now, by
                ch = True
            if ch:
                _ag_save(d)
            return rec.get("st") if rec.get("st") in ("approved", "pending", "denied") else "pending"
        if not (create or set_st):
            return "none"
        if not set_st:
            if sum(1 for v in devs.values() if v.get("st") == "pending" and v.get("ip") == ip) >= AG_MAX_PENDING_IP:
                return "limit"
        if len(devs) >= AG_MAX_DEV:
            old = [x for x, v in devs.items() if v.get("st") == "pending"]
            if not old:
                return "limit"
            del devs[min(old, key=lambda x: devs[x].get("last") or 0)]
        k = secrets.token_hex(4)
        while k in devs:
            k = secrets.token_hex(4)
        rec = devs[k] = {"st": set_st or "pending", "hw": hw or "", "first": now, "last": now, "ip": ip, "ua": ua}
        if set_st:
            rec["dec_at"], rec["dec_by"] = now, by
        _ag_issue(rec)
        _ag_save(d)
        return rec["st"]


def _ag_approved():
    """Request này đến từ thiết bị đã được duyệt vào trang admin chưa (cổng tắt -> luôn True). Không tạo yêu cầu mới."""
    if not AG_ENABLED:
        return True
    hw, _a, _f = req_hw_ids()
    return _ag_access(hw or "", client_ip(), request.headers.get("User-Agent", ""), create=False) == "approved"


_AG_MSG = {"approved": "Thiết bị đã được duyệt.", "pending": "Đang chờ admin chính duyệt thiết bị này.", "denied": "Admin chính đã từ chối thiết bị này.",
           "limit": "Mạng này đã gửi quá nhiều yêu cầu chờ duyệt — nhờ admin xử lý bớt rồi thử lại."}

ADMIN_SHELL = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#07080d">
<title>SUNVIW</title>
<style>
html{background:#07080d}body{margin:0;min-height:100vh;display:grid;place-items:center;color:#e8eaf3;font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.b{max-width:380px;width:100%;text-align:center;padding:28px;box-sizing:border-box}.gi{font-size:34px;margin-bottom:8px}.mu{color:#8a90a8}.c{margin-top:16px;font-size:13px;color:#8a90a8}
.sp{width:30px;height:30px;border:3px solid #2a3050;border-top-color:#f2b33d;border-radius:50%;margin:0 auto 14px;animation:r 1s linear infinite}@keyframes r{to{transform:rotate(360deg)}}
details{margin-top:26px;font-size:13px;color:#8a90a8;text-align:left}summary{cursor:pointer;text-align:center}
input{margin-top:10px;width:100%;box-sizing:border-box;padding:10px 12px;border-radius:10px;border:1px solid #2a3050;background:#0e1018;color:#e8eaf3;font:inherit}
button{margin-top:10px;width:100%;padding:10px 14px;border-radius:10px;border:0;background:#f2b33d;color:#1a1305;font:inherit;font-weight:600;cursor:pointer}button:disabled{opacity:.6}
</style></head><body><div class="b"><div id="b"><div class="sp"></div></div>
<details id="d"><summary>Admin chính</summary><input id="pw" type="password" autocomplete="off" placeholder="Mật khẩu admin chính" spellcheck="false"><button id="ul" type="button">Mở khóa thiết bị này</button><div id="um" class="mu" style="margin-top:8px"></div></details></div>
<script>
(function(){
/*__HWID_JS__*/
const BASE=location.pathname.replace(/\/+$/,'');
const B=document.getElementById('b');let done=false,busy=false,last='';
const M={pending:['<div class="sp"></div>','Đang chờ admin duyệt','Yêu cầu truy cập của thiết bị này đã được gửi tới admin chính. Trang tự mở ngay khi được duyệt.'],
 denied:['<div class="gi">⛔</div>','Thiết bị bị từ chối','Admin chính đã từ chối thiết bị này.'],
 limit:['<div class="gi">⚠️</div>','Quá nhiều yêu cầu chờ duyệt','Mạng này đã gửi quá nhiều yêu cầu. Hãy nhờ admin xử lý bớt rồi thử lại.'],
 error:['<div class="gi">⚠️</div>','Chưa kết nối được','Đang thử lại…']};
function view(st){const k=M[st]?st:'error';if(last===k)return;last=k;const t=M[k];B.innerHTML=t[0]+'<b>'+t[1]+'</b><p class="mu">'+t[2]+'</p><div class="c">Mã thiết bị: '+HWID.slice(0,8)+'…'+HWID.slice(-4)+'</div>'}
function fake404(){done=true;document.open();document.write('<!doctype html>\n<html lang=en>\n<title>404 Not Found</title>\n<h1>Not Found</h1>\n<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>\n');document.close()}
async function tick(){
  if(done||busy)return;busy=true;
  try{
    const r=await fetch(BASE+'/gate/status',{cache:'no-store',headers:HWID_HDR,credentials:'same-origin'});
    if(r.status===404){fake404();return}
    const j=await r.json().catch(()=>({}));
    if(j.status==='approved'){done=true;location.replace(BASE+'/ui');return}
    view(j.status);
  }catch(e){view('error')}finally{busy=false}
}
const ul=document.getElementById('ul'),pw=document.getElementById('pw'),um=document.getElementById('um');
async function unlock(){
  const v=pw.value;if(!v){um.textContent='Nhập mật khẩu admin chính.';return}
  ul.disabled=true;um.textContent='';
  try{
    const r=await fetch(BASE+'/gate/unlock',{method:'POST',headers:Object.assign({'Content-Type':'application/json'},HWID_HDR),credentials:'same-origin',body:JSON.stringify({password:v})});
    const j=await r.json().catch(()=>({}));
    if(j.ok){pw.value='';um.textContent='Đã mở khóa — đang vào…';tick()}else um.textContent=j.loi||'Sai mật khẩu.';
  }catch(e){um.textContent='Không kết nối được server.'}finally{ul.disabled=false}
}
ul.onclick=unlock;pw.onkeydown=e=>{if(e.key==='Enter')unlock()};
tick();setInterval(tick,3000);
})();
</script></body></html>
"""
ADMIN_SHELL = ADMIN_SHELL.replace("/*__HWID_JS__*/", HWID_JS)


def _admin_resp(html):
    resp = Response(html, content_type="text/html; charset=utf-8")
    resp.headers["Content-Security-Policy"] = ADMIN_CSP
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@app.route("/api/admin")
def api_admin_page():
    """VỎ công khai (cổng bật): chỉ khung chờ duyệt + ô mở khóa của admin chính. Cổng tắt: giao diện đầy đủ như cũ."""
    return _admin_resp(ADMIN_SHELL if AG_ENABLED else ADMIN_HTML)


@app.route("/api/admin/ui")
def api_admin_ui():
    """Giao diện admin ĐẦY ĐỦ — chỉ thiết bị đã được admin chính duyệt (token cookie do server cấp); còn lại 404 như trang không tồn tại."""
    if AG_ENABLED:
        hw, _a, _f = req_hw_ids()
        ip = client_ip()
        if not _rate_ok(f"agui:{hw or ip}:{ip}", 60):
            return _too_many()
        if _ag_access(hw or "", ip, request.headers.get("User-Agent", ""), create=False) != "approved":
            abort(404)
    return _admin_resp(ADMIN_HTML)


@app.route("/api/admin/gate/status", methods=["GET", "POST"])
def api_admin_gate_status():
    """Vỏ hỏi 3 giây / lần: gửi yêu cầu duyệt (lần đầu) và đọc trạng thái. Không cần đăng nhập."""
    if not AG_ENABLED:
        abort(404)
    hw, _a, _f = req_hw_ids(request.get_json(silent=True) or {})
    if not hw:
        abort(404)                                      # không có HWID = không phải vỏ thật -> 404
    ip = client_ip()
    if not _rate_ok(f"ags:{hw}:{ip}", 90):
        return _too_many()
    st = _ag_access(hw, ip, request.headers.get("User-Agent", ""), create=True)
    return _json({"ok": st == "approved", "status": st, "loi": _AG_MSG.get(st, "")}, 429 if st == "limit" else 200)


@app.route("/api/admin/gate/unlock", methods=["POST"])
def api_admin_gate_unlock():
    """Admin CHÍNH tự duyệt máy đang dùng bằng mật khẩu admin chính: {"password": "..."}. Có chống dò mật khẩu (khóa IP khi sai nhiều lần)."""
    if not AG_ENABLED:
        abort(404)
    ip = client_ip()
    b = request.get_json(silent=True) or {}
    hw, _a, _f = req_hw_ids(b)
    if not hw:
        abort(404)
    w = _rl_wait(ip)
    if w:
        return _json({"ok": False, "loi": f"Nhập sai quá nhiều, thử lại sau {w} giây."}, 429)
    if not _rate_ok(f"agu:{ip}", 10) or not _rate_ok("agu-all", 300):      # PBKDF2 200k vòng / lần -> chặn dội mật khẩu làm cạn CPU
        return _too_many()
    raw = str(b.get("password") or "")[:128]
    if not (raw and ADMIN_PASS_HASH and hmac.compare_digest(_pw_hash(raw), ADMIN_PASS_HASH)):
        _rl_fail(ip)
        _audit("gate_unlock_fail")
        return _json({"ok": False, "loi": "Sai mật khẩu."}, 403)
    _rl_reset(ip)
    st = _ag_access(hw, ip, request.headers.get("User-Agent", ""), create=True, set_st="approved", by=ADMIN_MAIN_NAME)
    _audit("gate_unlock_ok")
    return _json({"ok": st == "approved", "status": st})


def _ag_main_only():
    s, err = _need_admin()
    if err:
        return None, err
    if s["r"] != "main":
        _audit("perm_denied", role=s["r"], perm="admin_gate")
        return None, _json({"ok": False, "loi": "chỉ admin chính"}, 403)
    return s, None


@app.route("/api/admin/gate/list")
def api_admin_gate_list():
    s, err = _ag_main_only()
    if err:
        return err
    with _ag_lock:
        devs = _ag_load()["devs"]
    rows = [{"id": k, "hw": v.get("hw", ""), "st": v.get("st"), "first": v.get("first"), "last": v.get("last"), "ip": v.get("ip"), "ua": v.get("ua", ""),
             "dec_at": v.get("dec_at"), "dec_by": v.get("dec_by")} for k, v in devs.items()]
    order = {"pending": 0, "approved": 1, "denied": 2}
    rows.sort(key=lambda r: (order.get(r["st"], 9), -(r["last"] or 0)))
    return _json({"ok": True, "enabled": AG_ENABLED, "devices": rows})


@app.route("/api/admin/gate/act", methods=["POST"])
def api_admin_gate_act():
    """Admin chính duyệt / từ chối / gỡ thiết bị: {"ids": ["..."], "act": "approve"|"deny"|"remove"}."""
    s, err = _ag_main_only()
    if err:
        return err
    b = request.get_json(silent=True) or {}
    act = b.get("act")
    ids = b.get("ids") if isinstance(b.get("ids"), list) else [b.get("id")]
    ids = list(dict.fromkeys(i for i in ids[:300] if isinstance(i, str) and re.fullmatch(r"[0-9a-f]{8}", i)))
    if act not in ("approve", "deny", "remove") or not ids:
        return _json({"ok": False, "loi": "dữ liệu không hợp lệ"}, 400)
    now, n = int(time.time()), 0
    with _ag_lock:
        d = _ag_load()
        for i in ids:
            rec = d["devs"].get(i)
            if not rec:
                continue
            if act == "remove":
                del d["devs"][i]
            else:
                rec["st"], rec["dec_at"], rec["dec_by"] = ("approved" if act == "approve" else "denied"), now, s["n"]
            n += 1
        if not n:
            return _json({"ok": False, "loi": "không thấy thiết bị"}, 404)
        if not _ag_save(d):
            return _json({"ok": False, "loi": "không ghi được file thiết bị admin"}, 500)
    _audit("admin_gate_" + act, by=s["n"], n=n)
    return _json({"ok": True, "n": n})


@app.route("/api/admin/login", methods=["POST"])
def api_admin_login():
    """Đăng nhập admin bằng MỘT ô key: {"key": "..."} (+ "username" khi key admin phụ chưa ai dùng) + HWID thiết bị (header X-HWID hoặc "hwid" trong body).
       Server tự phân loại: key admin phụ · key người dùng (không vào được trang admin) · mật khẩu admin chính · không tồn tại.
       Trả luôn "kind": main | sub | user | none | locked. (Còn nhận cả {"password"} cũ cho tool đã viết từ trước.)
       Admin chính (mật khẩu) không cần HWID. Key admin phụ: gắn thêm thiết bị nếu còn chỗ (max_dev), đủ chỗ rồi -> dev_locked."""
    ip = client_ip()
    w = _rl_wait(ip)
    if w:
        return _json({"ok": False, "kind": "locked", "loi": f"Nhập sai quá nhiều, thử lại sau {w} giây."}, 429)
    if not _rate_ok(f"adm-ip:{ip}", 20) or not _rate_ok("adm-all", 240):      # PBKDF2 200k vòng / lần -> chặn dội login làm cạn CPU (theo IP + toàn cục)
        return _json({"ok": False, "kind": "locked", "loi": "Quá nhiều lần đăng nhập, thử lại sau ít phút."}, 429)
    b = request.get_json(silent=True)
    b = b if isinstance(b, dict) else {}                  # [VÁ P6]
    raw = str(b.get("key") or b.get("password") or "")[:128]
    k = _norm_key(raw)
    hw, alts, hfresh = req_hw_ids(b)
    ua = request.headers.get("User-Agent", "")
    now = int(time.time())
    with _kv_lock:
        d = _kv_load()
        rec = d["keys"].get(k) if k else None
        if rec and rec.get("type") != "sub":             # key người dùng KHÔNG được lộ là "có thật": phản hồi y hệt key không tồn tại
            rec = None
        if rec:                                          # key admin phụ
            if _is_expired(rec, now):
                return _json({"ok": False, "kind": "sub", "loi": "Key này đã hết hạn."}, 403)
            if not _ag_approved():                       # CỔNG ADMIN: máy chưa được admin chính duyệt thì key admin phụ cũng không đăng nhập được
                return _json({"ok": False, "kind": "sub", "gate": True, "loi": "Thiết bị này chưa được admin chính duyệt vào trang admin."}, 403)
            if not hw:
                return _json({"ok": False, "kind": "sub", "loi": "Thiếu mã thiết bị (HWID) — hãy mở trang admin bằng trình duyệt, hoặc tool phải gửi header X-HWID."}, 400)
            fresh = False
            if not rec.get("owner"):                     # key admin phụ chưa ai dùng -> nhập username + Chat ID Telegram, gắn với thiết bị đầu tiên
                if not str(b.get("username") or "").strip() or not str(b.get("tg") or "").strip():
                    return _json({"ok": False, "kind": "sub", "need_username": True, "need_tg": True, "loi": "Nhập username VÀ Chat ID Telegram của bạn để kích hoạt (lấy Chat ID bằng lệnh /id trong bot). Key sẽ gắn với username, Chat ID và thiết bị (HWID) bạn đang dùng."})
                name = _clean_username(b.get("username"))
                if not name:
                    return _json({"ok": False, "kind": "sub", "need_username": True, "loi": "Username 2-20 ký tự (chữ, số, dấu cách . _ -), không dùng 'admin'."}, 400)
                if any(r.get("type") == "sub" and str(r.get("owner") or "").lower() == name.lower() for r in d["keys"].values()):
                    return _json({"ok": False, "kind": "sub", "need_username": True, "loi": "Username này đã có người dùng, chọn tên khác."}, 400)
                tg_new = _clean_tg(b.get("tg"))
                if tg_new is None:
                    return _json({"ok": False, "kind": "sub", "need_username": True, "need_tg": True, "loi": "Chat ID Telegram không hợp lệ (5-15 chữ số). Gõ /id trong bot để lấy."}, 400)
                if _tg_taken(d, tg_new, k):
                    return _json({"ok": False, "kind": "sub", "need_username": True, "need_tg": True, "loi": "Chat ID này đã gắn với admin khác."}, 400)
                rec["owner"], rec["bound"], rec["tg"] = name, now, tg_new
                fresh = True
            elif not rec.get("tg"):                      # key cũ (tạo trước bản có Chat ID) -> bắt bổ sung Chat ID 1 lần
                if not str(b.get("tg") or "").strip():
                    return _json({"ok": False, "kind": "sub", "need_tg": True, "loi": "Key này chưa có Chat ID Telegram — nhập Chat ID của bạn (lấy bằng /id trong bot) để dùng quyền admin phụ ở bot."})
                tg_new = _clean_tg(b.get("tg"))
                if tg_new is None or _tg_taken(d, tg_new, k):
                    return _json({"ok": False, "kind": "sub", "need_tg": True, "loi": "Chat ID không hợp lệ hoặc đã gắn với admin khác."}, 400)
                rec["tg"] = tg_new
                fresh = True
            ok, err, ch = _dev_use(rec, hw, ip, ua, now, alts, hfresh)  # thiết bị đã gắn -> cho vào · chưa gắn mà còn chỗ -> gắn thêm · hết chỗ -> chặn tới khi admin chính reset
            if not ok:
                _rl_fail(ip)
                return _json({"ok": False, "kind": "sub", "dev_locked": True, "loi": err}, 403)
            if _activate(rec, now):                      # đăng nhập thành công lần đầu -> bắt đầu tính hạn key admin phụ
                ch = True
            if ch or fresh:
                try:
                    _kv_save(d)
                except OSError as e:
                    return _json({"ok": False, "kind": "sub", "loi": f"Không ghi được file key: {e}"}, 500)
            name = rec["owner"]
            _rl_reset(ip)
            return _json({"ok": True, "kind": "sub", "role": "sub", "name": name, "dev": len(rec.get("devs") or {}), "max_dev": _max_dev(rec),
                          "perms": _sub_perms(rec), "tg": rec.get("tg"), **_tok_pair("sub", name, k, hw)})
    if raw and ADMIN_PASS_HASH and hmac.compare_digest(_pw_hash(raw), ADMIN_PASS_HASH):   # không phải key trong file -> thử mật khẩu admin chính
        _rl_reset(ip)
        _audit("login_main_ok")
        return _json({"ok": True, "kind": "main", "role": "main", "name": ADMIN_MAIN_NAME, "perms": list(PERM_IDS), **_tok_pair("main", ADMIN_MAIN_NAME)})
    _rl_fail(ip)
    _audit("login_fail")
    return _json({"ok": False, "kind": "none", "loi": "Không có key nào khớp (hoặc sai mật khẩu admin chính)."}, 403)


@app.route("/api/admin/logout", methods=["POST"])
def api_admin_logout():
    s = _tok_check()
    if s:
        with _sess_lock:
            _sess.pop(s["sh"], None)
        _audit("logout", role=s["r"])
    return _json({"ok": True})


def _need_admin():
    s = _tok_check()
    return s, (None if s else _json({"ok": False, "loi": "chua dang nhap / phien het han"}, 401))


def _need_perm(perm):
    """Phiên admin hợp lệ VÀ có quyền `perm` (admin chính luôn có). Thiếu quyền -> 403 + ghi audit."""
    s, err = _need_admin()
    if err:
        return None, err
    if not _has_perm(s, perm):
        _audit("perm_denied", role=s["r"], perm=perm)
        return None, _json({"ok": False, "loi": "khong co quyen"}, 403)
    return s, None


@app.route("/api/admin/keys")
def api_admin_keys():
    s, err = _need_admin()
    if err:
        return err
    now = time.time()
    keys = _kv_load()["keys"]
    made = {}
    for r in keys.values():
        if r.get("by") == "sub":
            made[r.get("by_name")] = made.get(r.get("by_name"), 0) + 1
    rows = []
    for k, r in keys.items():
        if s["r"] != "main" and not _own_user_key(s, r):
            continue                                    # admin phụ chỉ thấy key người dùng do chính mình tạo
        devs = r.get("devs") if isinstance(r.get("devs"), dict) else {}
        tb = sorted(({"hw": h, "lan_dau": v.get("first"), "gan_nhat": v.get("last"), "ip": v.get("ip"), "ua": v.get("ua", "")} for h, v in devs.items()),
                    key=lambda x: -(x["gan_nhat"] or 0))
        act = _activated(r)
        rows.append({"key": k, "loai": r.get("type"), "nguoi_tao": r.get("by_name"), "tao_luc": r.get("created"), "het_han": (r["exp"] if act else None),
                     "con_lai": _left_sec(r, now), "het": _is_expired(r, now), "ngay": r.get("days"), "gio": (int(r.get("secs") or 0) // 3600 or None), "ghi_chu": r.get("note", ""), "cong_gio": _bonus(r),
                     "kich_hoat": act, "kich_hoat_luc": (r.get("act") or None),               # kich_hoat=False: chưa ai dùng -> hạn chưa chạy
                     "dung_boi": r.get("owner"), "da_tao": made.get(r.get("owner"), 0) if r.get("type") == "sub" else None,
                     "max_dev": _max_dev(r), "so_dev": len(devs), "dung_luc": r.get("last"), "ip_cuoi": r.get("last_ip"), "thiet_bi": tb,
                     "game": _key_game(r) if r.get("type") == "user" else None,                                   # sun | hit | all (key cũ chưa gán game)
                     "game_cu": r.get("type") == "user" and str(r.get("game") or "").lower() not in KEY_GAMES + _KEY_DEAD_GAMES,   # True = key tạo trước khi có chia game
                     "perms": (_sub_perms(r) if r.get("type") == "sub" else None), "tg": r.get("tg")})
    rows.sort(key=lambda x: -(x["tao_luc"] or 0))
    return _json({"ok": True, "role": s["r"], "name": s["n"], "ngay": list(KEY_DAYS), "so_tb": list(KEY_DEV_OPTIONS),
                  "games": [{"id": g, "ten": KEY_GAME_LABEL[g]} for g in KEY_GAMES], "keys": rows,
                  "my_perms": list(s.get("perms") or []), "perm_catalog": [{"id": p[0], "ten": p[1], "noi": p[2], "mac_dinh": p[3]} for p in PERM_CATALOG]})


@app.route("/api/admin/revenue")
def api_admin_revenue():
    """Doanh thu bán key qua bot Telegram: HÔM NAY (reset 00:00 giờ VN) / TUẦN NÀY (reset 00:00 thứ Hai) / 30 ngày. Cần quyền revenue (admin chính luôn có)."""
    s, err = _need_perm("revenue")
    if err:
        return err
    now = int(time.time())
    with _kv_lock:
        d = _kv_load()
    rc = [{"t": x.get("t"), "tg": x.get("tg"), "g": x.get("g"), "d": x.get("d"), "h": x.get("h"), "p": x.get("p"), "s": x.get("s"), "k": x.get("k")}
          for x in (((d.get("bot") or {}).get("recent")) or [])[:60]]
    return _json({"ok": True, "don_vi": "VND", "bang_gia": {str(k): v for k, v in sorted(KEY_PRICE.items())},
                  "games": [{"id": g, "ten": KEY_GAME_LABEL[g]} for g in BOT_GAMES], "doanh_thu": _revenue_calc(d, now), "gan_day": rc})


@app.route("/api/admin/keys/create", methods=["POST"])
def api_admin_keys_create():
    s, err = _need_admin()
    if err:
        return err
    b = request.get_json(silent=True) or {}
    kind = "sub" if b.get("type") == "sub" else "user"
    if kind == "sub" and s["r"] != "main":
        return _json({"ok": False, "loi": "chi admin chinh moi tao duoc key admin phu"}, 403)
    game = str(b.get("game") or "").strip().lower()
    game = "lc79" if game == "tele68" else game
    if kind == "user" and game not in KEY_GAMES:       # key người dùng PHẢI chọn đúng 1 game (không có key gộp chung)
        return _json({"ok": False, "loi": "chua chon game cho key (sun, hit, lc79, betvip, max789 hoac autolc)"}, 400)
    try:
        days = int(b.get("days"))
    except (TypeError, ValueError):
        days = 0
    if days not in KEY_DAYS:
        return _json({"ok": False, "loi": "han key khong hop le"}, 400)
    try:
        mdev = int(b.get("max_dev", KEY_DEV_DEFAULT))
    except (TypeError, ValueError):
        mdev = 0
    if mdev not in KEY_DEV_OPTIONS:
        return _json({"ok": False, "loi": "so thiet bi khong hop le"}, 400)
    try:
        cnt = max(1, min(int(b.get("count", 1)), 20))
    except (TypeError, ValueError):
        cnt = 1
    note = re.sub(r"[\x00-\x1f\x7f]", " ", str(b.get("note") or "")).strip()[:40]
    bonus = _parse_dur(b, "bonus_amount", "bonus_unit", "bonus_hours")      # tặng thêm thời gian ngay lúc tạo (cộng vào hạn khi key kích hoạt)
    if (b.get("bonus_amount") or b.get("bonus_hours")) and not bonus:
        return _json({"ok": False, "loi": "thoi gian tang them khong hop le"}, 400)
    now = int(time.time())
    with _kv_lock:
        d = _kv_load()
        if len(d["keys"]) + cnt > KEY_MAX_TOTAL:
            return _json({"ok": False, "loi": "day file key, xoa bot key het han"}, 400)
        made = []
        for _ in range(cnt):
            k = _new_key("AD" if kind == "sub" else KEY_PREFIX[game], d["keys"])
            d["keys"][k] = {"type": kind, "by": s["r"], "by_name": s["n"], "created": now, "exp": (0 if KEY_START_ON_ACTIVATE else now + days * 86400 + bonus),
                            "days": days, "note": note, "owner": None, "max_dev": mdev, "devs": {}}
            if bonus:
                d["keys"][k]["bonus"] = bonus
            if KEY_START_ON_ACTIVATE:
                d["keys"][k]["act"] = 0                  # 0 = CHƯA KÍCH HOẠT: hạn (exp) chỉ được tính khi key được dùng thành công lần đầu
            if kind == "user":
                d["keys"][k]["game"] = game
            made.append(k)
        try:
            _kv_save(d)
        except OSError as e:
            return _json({"ok": False, "loi": f"khong ghi duoc file key: {e}"}, 500)
    return _json({"ok": True, "keys": made, "het_han": (None if KEY_START_ON_ACTIVATE else now + days * 86400), "tinh_han_tu_kich_hoat": KEY_START_ON_ACTIVATE, "ngay": days, "max_dev": mdev, "game": game if kind == "user" else None})


@app.route("/api/admin/keys/delete", methods=["POST"])
def api_admin_keys_delete():
    """Xóa 1 key {"key": "..."} · NHIỀU key {"keys": ["...", ...]} (admin phụ: key không phải của mình bị bỏ qua, đếm ở "bo_qua") · {"expired": true} (admin chính: dọn key hết hạn)."""
    s, err = _need_admin()
    if err:
        return err
    b = request.get_json(silent=True) or {}
    now = time.time()
    skipped = 0
    with _kv_lock:
        d = _kv_load()
        keys = d["keys"]
        if b.get("expired") and s["r"] == "main":        # dọn mọi key hết hạn
            dead = [k for k, r in keys.items() if _is_expired(r, now)]
        else:
            lst = b.get("keys") if isinstance(b.get("keys"), list) else [b.get("key")]
            want = list(dict.fromkeys(x for x in (_norm_key(v) for v in lst[:KEY_MAX_TOTAL]) if x))
            if not want:
                return _json({"ok": False, "loi": "chua chon key nao"}, 400)
            dead, miss, denied = [], 0, 0
            for k in want:
                r = keys.get(k)
                if not r:
                    miss += 1
                elif not _own_user_key(s, r):
                    denied += 1
                else:
                    dead.append(k)
            skipped = miss + denied
            if not dead:
                return (_json({"ok": False, "loi": "chi xoa duoc key do ban tao"}, 403) if denied
                        else _json({"ok": False, "loi": "khong thay key"}, 404))
        for k in dead:
            keys.pop(k, None)
        try:
            _kv_save(d)
        except OSError as e:
            return _json({"ok": False, "loi": f"khong ghi duoc file key: {e}"}, 500)
    return _json({"ok": True, "da_xoa": len(dead), "bo_qua": skipped})


@app.route("/api/admin/keys/reset-dev", methods=["POST"])
@app.route("/api/admin/keys/reset-ip", methods=["POST"])    # tên cũ — giữ để tool đã viết từ trước không hỏng
def api_admin_keys_reset_dev():
    """Gỡ thiết bị đã gắn của 1 key: {"key": "..."} = gỡ TOÀN BỘ (máy nào dùng key trước sẽ được gắn lại) · thêm "hwid" = chỉ gỡ thiết bị đó.
    Admin chính: mọi key · admin phụ: key người dùng do mình tạo. Phiên admin phụ chạy trên thiết bị bị gỡ chết ngay vì _tok_check đòi HWID vẫn đang gắn."""
    s, err = _need_admin()
    if err:
        return err
    b = request.get_json(silent=True) or {}
    k = _norm_key(b.get("key"))
    hw = ""
    if b.get("hwid"):
        hw = _norm_hwid(b.get("hwid"))
        if not hw:
            return _json({"ok": False, "loi": "hwid khong hop le"}, 400)
    with _kv_lock:
        d = _kv_load()
        rec = d["keys"].get(k)
        if not rec:
            return _json({"ok": False, "loi": "khong thay key"}, 404)
        if not _own_user_key(s, rec):
            return _json({"ok": False, "loi": "chi reset duoc key do ban tao"}, 403)
        devs = rec.get("devs") if isinstance(rec.get("devs"), dict) else {}
        if hw:
            if hw not in devs:
                return _json({"ok": False, "loi": "khong thay thiet bi nay trong key"}, 404)
            devs.pop(hw)
            n = 1
        else:
            n = len(devs)
            devs = {}
        rec["devs"] = devs
        rec.pop("ip", None)                              # dọn trường IP của bản cũ (gắn theo IP mạng)
        rec.pop("ip_at", None)
        rec["dev_reset"] = int(time.time())
        try:
            _kv_save(d)
        except OSError as e:
            return _json({"ok": False, "loi": f"khong ghi duoc file key: {e}"}, 500)
    return _json({"ok": True, "da_go": n})


@app.route("/api/admin/keys/add-time", methods=["POST"])
def api_admin_keys_add_time():
    """CỘNG GIỜ cho key: {"key": "..."} hoặc {"keys": [...]} + {"amount": N, "unit": "hour"|"day"|"week"|"month"} (tháng = 30 ngày; "hours": N vẫn nhận).
    Admin chính: mọi key (kể cả key admin phụ) · admin phụ: key người dùng do chính mình tạo. Key đã hết hạn được tính lại từ bây giờ.
    Key chưa kích hoạt: giờ cộng được giữ lại và áp dụng khi key kích hoạt. Không đổi doanh thu (giá đã chốt lúc kích hoạt)."""
    s, err = _need_admin()
    if err:
        return err
    b = request.get_json(silent=True) or {}
    if b.get("amount") is None and b.get("hours") is None:
        b = dict(b, hours=1)
    secs = _parse_dur(b)
    if not secs:
        return _json({"ok": False, "loi": f"thoi gian khong hop le (so nguyen duong + don vi hour|day|week|month, toi da {ADD_MAX_SEC // 86400} ngay moi lan)"}, 400)
    lst = b.get("keys") if isinstance(b.get("keys"), list) else [b.get("key")]
    want = list(dict.fromkeys(x for x in (_norm_key(v) for v in lst[:KEY_MAX_TOTAL]) if x))
    if not want:
        return _json({"ok": False, "loi": "chua chon key nao"}, 400)
    now = int(time.time())
    out, skipped = {}, 0
    with _kv_lock:
        d = _kv_load()
        for k in want:
            r = d["keys"].get(k)
            if not r or not _own_user_key(s, r):
                skipped += 1
                continue
            if _bonus(r) + secs > BONUS_MAX_SEC:
                skipped += 1
                continue
            _add_time(r, secs, now)
            act = _activated(r)
            out[k] = {"het_han": (int(r["exp"]) if act else None), "con_lai": _left_sec(r, now), "het": _is_expired(r, now), "kich_hoat": act, "cong_gio": _bonus(r)}
        if not out:
            return _json({"ok": False, "loi": "khong cong gio duoc (chi cong cho key do ban tao)"}, 403 if skipped else 404)
        try:
            _kv_save(d)
        except OSError as e:
            return _json({"ok": False, "loi": f"khong ghi duoc file key: {e}"}, 500)
    _audit("add_time", role=s["r"], n=len(out), giay=secs)
    return _json({"ok": True, "da_cong": len(out), "bo_qua": skipped, "giay": secs, "ket_qua": out})


# ═══════════════════════════════════════════════════════════════════════════
#  🤖  BOT TELEGRAM BÁN KEY  —  API NỘI BỘ (ẨN) · CẤU HÌNH BOT · DOANH THU TELE · BROADCAST  —  CHỈNH Ở ĐÂY
# ═══════════════════════════════════════════════════════════════════════════
#   Bot Telegram (bot.py, chạy riêng) MUA KEY qua API này. Key do CHÍNH tool này sinh (cùng hệ key / HWID / hạn như key tạo ở /api/admin).
#   🔒 BẢO MẬT — vì sao không ai gọi / dò ra được:
#      · Chỉ bật khi đặt SUNVIW_BOT_SECRET (>= 24 ký tự, dài + ngẫu nhiên). Không đặt = MỌI đường bot đều 404 như không tồn tại.
#      · Đường dẫn BÍ MẬT suy ra từ secret (HMAC) — /<slug>/<op>. Đường nội bộ /__bot/* gọi trực tiếp từ ngoài -> 404.
#      · MỌI request phải ký HMAC-SHA256(secret, METHOD\nOP\nTS\nNONCE\nSHA256(body)) trong X-B-Ts / X-B-Nonce / X-B-Sig: lệch giờ > SUNVIW_BOT_SKEW (90s),
#        nonce dùng lại (replay), sai chữ ký, sai IP (nếu đặt SUNVIW_BOT_IPS) -> 404 (KHÔNG phân biệt lý do) + cộng điểm khoá IP (cùng cơ chế chống dò quét).
#      · Phản hồi cũng được ký (X-B-Rsig) -> bot từ chối phản hồi giả (kể cả khi ai đó chen giữa đường truyền).
#      · Mua key có mã đơn (ref) duy nhất: gọi lại cùng ref KHÔNG tạo key mới (bot gặp lỗi mạng cứ thử lại an toàn, không trùng key / không mất key).
#      · Giá do SERVER giữ (panel chỉnh) — bot gửi giá nó thấy, lệch giá -> từ chối. Game đang OFF (bất kỳ bàn nào của game) / tắt bán -> từ chối.
#   💰 Doanh thu: CHỈ tính key khách mua qua bot (đúng số tiền khách trả). Key tạo ở panel / key tặng (gifcode) KHÔNG tính vào doanh thu.
#   Dữ liệu cấu hình bot (giá, link game, CSKH, box...) lưu ở BOT_CFG_PATH (env SUNVIW_BOT_PATH, cùng Volume); sổ doanh thu nằm trong file key (nguyên tử với việc tạo key).
#   Biến môi trường: SUNVIW_BOT_SECRET · SUNVIW_BOT_IPS=ip1,ip2 (tuỳ chọn, khuyên dùng nếu bot có IP cố định) · SUNVIW_BOT_SKEW · SUNVIW_BOT_PATH
import calendar as _calendar  # noqa: E402

BOT_SECRET = os.environ.get("SUNVIW_BOT_SECRET", "").strip()
BOT_ENABLED = len(BOT_SECRET) >= 24
BOT_CFG_PATH = os.environ.get("SUNVIW_BOT_PATH", _data_path("sunviw_bot.json"))
BOT_SKEW = max(10, _env_num("SUNVIW_BOT_SKEW", 90, int))
BOT_IPS = frozenset(x for x in (_ip_parse(v) for v in os.environ.get("SUNVIW_BOT_IPS", "").replace(";", ",").split(",")) if x)
BOT_GAMES = ("sun", "hit", "lc79", "betvip", "max789", "autolc")      # game bán được qua bot (thứ tự hiện trong bot)
BOT_GIFT_HOURS_MAX = max(1, _env_num("SUNVIW_BOT_GIFT_HOURS_MAX", 720, int))   # gifcode tặng key theo GIỜ: tối đa N giờ / key (mặc định 720 = 30 ngày)
BOT_RESET_MAX = max(0, _env_num("SUNVIW_BOT_RESET_MAX", 3, int))               # khách tự reset thiết bị trong bot: tối đa N lần / key (0 = không giới hạn)
BOT_RESET_COOLDOWN = max(0, _env_num("SUNVIW_BOT_RESET_COOLDOWN", 6 * 3600, int))   # giãn cách giữa 2 lần reset của cùng 1 key (giây)
BOT_RECENT_MAX = 150                                                    # số giao dịch gần nhất giữ để hiện ở panel
BOT_BC_MAX_TEXT = 3500
BOT_BC_KEEP = 30
BOT_BC_STALE = 15 * 60                                                  # broadcast "đang gửi" quá lâu mà bot không báo xong -> coi là gián đoạn
# 🗑 XÓA THÔNG BÁO ĐÃ GỬI Ở MỌI KHÁCH: bot báo lại (chat_id, message_id) của từng tin đã gửi (op bc_msgs / bc_done / bc_log) -> server lưu ở file riêng;
#    admin bấm "Xóa tin" ở panel -> trạng thái delq -> bot thấy trong catalog.bcdel -> bc_delclaim (nhận danh sách) -> deleteMessage từng tin -> bc_deldone.
#    Cần quyền bcdel (admin chính luôn có; admin phụ do admin chính tích). Admin cũng xóa được NGAY TRONG BOT (quyền bcdel ở bot) -> bot tự báo bc_deldone.
BOT_BC_MSGS_PATH = os.environ.get("SUNVIW_BOT_BCMSG_PATH", _data_path("sunviw_bot_bcmsg.json"))   # mã tin của từng broadcast (file riêng, cùng Volume)
BOT_BC_MSGS_MAX = 30000                                                 # tối đa số tin lưu cho 1 broadcast (vượt -> phần dư không xóa được)
BOT_BC_MSGS_CHUNK = 5000                                                # mỗi lần bot gửi mã tin tối đa N cặp (body request tối đa 256 KB)


def _bot_slug():
    if not BOT_ENABLED:
        return None
    return "b" + hmac.new(BOT_SECRET.encode("utf-8"), b"sunviw-bot-path-v1", hashlib.sha256).hexdigest()[:31]


BOT_SLUG = _bot_slug()
if BOT_ENABLED:
    print("[SEC] Bot Telegram API BAT (duong bi mat suy ra tu SUNVIW_BOT_SECRET, moi request ky HMAC, sai -> 404)" + (f" · chi nhan IP {sorted(BOT_IPS)}" if BOT_IPS else " · chua gioi han IP (dat SUNVIW_BOT_IPS neu bot co IP co dinh)"), file=sys.stderr)
else:
    print("[SEC] SUNVIW_BOT_SECRET chua dat / ngan (< 24 ky tu) -> bot Telegram API TAT (moi duong bot = 404). Goi y secret: " + secrets.token_urlsafe(36), file=sys.stderr)


class _BotMask:
    """Lớp WSGI NGOÀI CÙNG: /<BOT_SLUG>/<op> -> /__bot/<op> (đánh dấu environ['sunviw.bot'], client không giả được vì header HTTP luôn mang tiền tố HTTP_);
    /__bot* gọi trực tiếp từ ngoài -> 404."""

    def __init__(self, inner):
        self.inner = inner
        self.pfx = ("/" + BOT_SLUG + "/") if BOT_SLUG else None

    def __call__(self, environ, start_response):
        p = environ.get("PATH_INFO", "")
        environ.pop("sunviw.bot", None)
        if self.pfx and p.startswith(self.pfx):
            op = p[len(self.pfx):]
            if re.fullmatch(r"[a-z_]{1,24}", op):
                environ["PATH_INFO"] = "/__bot/" + op
                environ["sunviw.bot"] = True
            else:
                environ["PATH_INFO"] = "/__nf__"
        elif p.lower().startswith("/__bot"):
            environ["PATH_INFO"] = "/__nf__"
        return self.inner(environ, start_response)


app.wsgi_app = _BotMask(app.wsgi_app)

# ─ lưu cấu hình bot (giá / link game / CSKH / box / broadcast) ─
_bc_lock = threading.RLock()
_bc_cache = {"sig": None, "d": None}
_bot_nonces = {}
_bot_nlock = threading.Lock()
_bot_seen = {"t": 0, "ip": ""}


def _bcfg_default():
    return {"v": 1, "games": {}, "cfg": {}, "bc": []}


def _bcfg_load():
    """Cấu hình bot (cache theo mtime / size / inode). Chỉ ĐỌC — muốn sửa dùng _bcfg_update. File hỏng -> giữ bản hợp lệ gần nhất."""
    with _bc_lock:
        try:
            stt = os.stat(BOT_CFG_PATH)
            sig = (stt.st_mtime_ns, stt.st_size, stt.st_ino)
        except OSError:
            return _bc_cache["d"] or _bcfg_default()
        if _bc_cache["sig"] == sig and _bc_cache["d"] is not None:
            return _bc_cache["d"]
        try:
            with open(BOT_CFG_PATH, "r", encoding="utf-8") as f:
                d = json.load(f)
            if not isinstance(d, dict):
                raise ValueError("bot cfg")
            for k in ("games", "cfg"):
                if not isinstance(d.get(k), dict):
                    d[k] = {}
            if not isinstance(d.get("bc"), list):
                d["bc"] = []
        except Exception:  # noqa: BLE001
            d = _bc_cache["d"] or _bcfg_default()
        _bc_cache.update(sig=sig, d=d)
        return d


def _bcfg_update(fn):
    """Đọc-sửa-ghi nguyên tử: fn(d) sửa bản sao, rồi ghi file tạm + đổi tên. Ném OSError nếu không ghi được."""
    with _bc_lock:
        d = json.loads(json.dumps(_bcfg_load()))
        res = fn(d)
        tmp = BOT_CFG_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        os.replace(tmp, BOT_CFG_PATH)
        _bc_cache.update(sig=None, d=None)
        return res


# ─ MÃ TIN NHẮN (chat_id, message_id) của từng broadcast — để XÓA lại ở tất cả khách (file riêng vì có thể hàng chục nghìn dòng) ─
_bcm_lock = threading.RLock()


def _bcm_read():
    try:
        with open(BOT_BC_MSGS_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _bcm_write(d):
    tmp = BOT_BC_MSGS_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, separators=(",", ":"))
    os.replace(tmp, BOT_BC_MSGS_PATH)


def _bcm_parse(raw):
    """[[chat_id, message_id], ...] (hoặc [{"c":..,"m":..}]) -> list cặp int hợp lệ; cặp sai bị bỏ."""
    out = []
    if not isinstance(raw, list):
        return out
    for x in raw:
        try:
            if isinstance(x, dict):
                c, m = x.get("c", x.get("chat_id")), x.get("m", x.get("message_id"))
            else:
                c, m = x[0], x[1]
            c, m = int(c), int(m)
        except (TypeError, ValueError, IndexError, KeyError):
            continue
        if c and m > 0:
            out.append([c, m])
    return out


def _bcm_add(bid, raw):
    """Thêm mã tin vào broadcast bid (loại trùng) -> tổng số tin đang lưu. Ném OSError nếu không ghi được."""
    add = _bcm_parse(raw)
    with _bcm_lock:
        d = _bcm_read()
        cur = d.get(bid) if isinstance(d.get(bid), list) else []
        if not add:
            return len(cur)
        seen = {(c, m) for c, m in cur}
        for c, m in add:
            if (c, m) not in seen and len(cur) < BOT_BC_MSGS_MAX:
                cur.append([c, m])
                seen.add((c, m))
        d[bid] = cur
        _bcm_write(d)
        return len(cur)


def _bcm_get(bid):
    with _bcm_lock:
        v = _bcm_read().get(bid)
    return v if isinstance(v, list) else []


def _bcm_drop(bid):
    """Bỏ mã tin của broadcast đã xóa xong (giải phóng chỗ)."""
    try:
        with _bcm_lock:
            d = _bcm_read()
            if bid in d:
                del d[bid]
                _bcm_write(d)
    except OSError:
        pass


def _bcm_prune(keep_ids):
    """Chỉ giữ mã tin của các broadcast còn trong lịch sử (BOT_BC_KEEP)."""
    keep = set(keep_ids)
    try:
        with _bcm_lock:
            d = _bcm_read()
            if any(k not in keep for k in d):
                _bcm_write({k: v for k, v in d.items() if k in keep})
    except OSError:
        pass


# ─ kiểm tra giá trị cấu hình (mọi thứ vào từ panel / bot đều đi qua đây) ─
BOT_CFG_SPEC = {                  # trường: (kiểu, CHỈ ADMIN CHÍNH sửa được)
    "bot_name": ("text40", False), "cskh_username": ("uname", False), "cskh_id": ("digits", False),
    "min_deposit": ("money", False), "max_deposit": ("money", False), "bot_max_dev": ("devs", False),
    "feedback_chat": ("chat", False), "feedback_thread": ("thread", False), "feedback_mask": ("bool", False),
    "notify_chat": ("chat", False), "notify_thread": ("thread", False),
    "admin_ids": ("ids", True), "bank_name": ("text40", True), "bank_code": ("bankcode", True),
    "bank_account": ("bankacc", True), "bank_owner": ("text60", True), "use_dynamic_qr": ("bool", True),
}
_BOT_NO_VALUE = object()


def _line_clean(s, n):
    s = _nt_clean_text(s) if isinstance(s, str) else ""
    return re.sub(r"\s+", " ", s).strip()[:n]


def _bcfg_clean(field, v):
    """-> giá trị hợp lệ, '' (xoá = bot dùng config.env) hoặc _BOT_NO_VALUE nếu sai."""
    kind = BOT_CFG_SPEC[field][0]
    if kind == "bool":
        if isinstance(v, bool):
            return v
        t = str(v).strip().lower()
        return True if t in ("1", "true", "on") else (False if t in ("0", "false", "off", "") else _BOT_NO_VALUE)
    if kind in ("money", "devs"):
        if v is None or (isinstance(v, str) and not v.strip()):
            return ""                                   # ô trống = xoá (bot dùng config.env)
        if isinstance(v, bool):
            return _BOT_NO_VALUE
        try:
            n = int(str(v).strip())
        except ValueError:
            return _BOT_NO_VALUE
        if kind == "money":
            return n if 1000 <= n <= 10**10 else _BOT_NO_VALUE
        return n if n in KEY_DEV_OPTIONS else _BOT_NO_VALUE
    if kind == "ids":
        parts = v if isinstance(v, (list, tuple)) else re.split(r"[,;\s]+", str(v or ""))
        out = []
        for x in parts:
            x = str(x).strip()
            if not x:
                continue
            n = _clean_tg(x)
            if n is None:
                return _BOT_NO_VALUE
            if n not in out:
                out.append(n)
        return out[:10]
    s = str(v if v is not None else "").strip()
    if s == "":
        return ""
    if kind == "text40":
        return _line_clean(s, 40)
    if kind == "text60":
        return _line_clean(s, 60)
    if kind == "uname":
        s = s.lstrip("@")
        return s if re.fullmatch(r"[A-Za-z0-9_]{5,32}", s) else _BOT_NO_VALUE
    if kind == "digits":
        return s if re.fullmatch(r"[0-9]{5,15}", s) else _BOT_NO_VALUE
    if kind == "bankcode":
        return s.upper() if re.fullmatch(r"[A-Za-z0-9]{2,12}", s) else _BOT_NO_VALUE
    if kind == "bankacc":
        return s if re.fullmatch(r"[0-9A-Za-z]{4,24}", s) else _BOT_NO_VALUE
    if kind == "chat":
        return s if (re.fullmatch(r"@[A-Za-z0-9_]{5,32}", s) or re.fullmatch(r"-?[0-9]{5,20}", s)) else _BOT_NO_VALUE
    if kind == "thread":
        return s if re.fullmatch(r"[0-9]{1,12}", s) else _BOT_NO_VALUE
    return _BOT_NO_VALUE


def _clean_url(u):
    """Link game: chỉ http(s), không khoảng trắng / ký tự lạ, tối đa 300 ký tự. '' = xoá. Sai -> None."""
    u = str(u or "").strip()
    if not u:
        return ""
    if len(u) > 300 or not re.fullmatch(r"https?://[^\s<>\"'`\\]+", u, re.I):
        return None
    p = urllib.parse.urlsplit(u)
    return u if p.scheme.lower() in ("http", "https") and p.netloc and "@" not in p.netloc else None


# ─ trạng thái game / giá ─
def _bot_game_tables(g):
    if g == "autolc":                                   # auto cược LC: công tắc riêng "autolc" + CẢ 2 bàn LC (1 trong 3 OFF là ngừng bán)
        return OFFSRV_GAME_TABLES["lc79"] + OFFSRV_GAME_TABLES["autolc"]
    return OFFSRV_GAME_TABLES.get(g, ())


def _bot_price(games_cfg, g, days):
    """Giá gốc (VNĐ) của gói `days` ngày game `g`: panel đã chỉnh thì lấy giá đó, chưa thì KEY_PRICE mặc định. 0 = không bán gói này."""
    pr = (games_cfg.get(g) or {}).get("prices") or {}
    v = pr.get(str(days))
    if v is None:
        v = KEY_PRICE.get(days, 0)
    try:
        return max(0, int(v))
    except (TypeError, ValueError):
        return 0


def _bot_games_view(bd=None):
    """Danh sách game cho bot: online = đang bán + KHÔNG bàn nào của game bị OFF SERVER + có ít nhất 1 gói có giá."""
    bd = bd or _bcfg_load()
    cg = bd.get("games") or {}
    out = []
    for g in BOT_GAMES:
        gc = cg.get(g) or {}
        sell = gc.get("sell", True) is not False
        offs = [OFFSRV_LABEL[t] for t in _bot_game_tables(g) if offsrv_table_off(t)]
        pk = [{"days": dd, "price": p} for dd in KEY_DAYS for p in (_bot_price(cg, g, dd),) if p > 0]
        out.append({"code": g, "name": (gc.get("name") or KEY_GAME_LABEL[g])[:30], "sell": sell, "off_tables": offs,
                    "online": bool(sell and not offs and pk), "link": gc.get("url") or "", "packages": pk})
    return out


def _bot_main_ids(bd=None):
    return list(((bd or _bcfg_load()).get("cfg") or {}).get("admin_ids") or [])


def _clean_tg(v):
    s = str(v if v is not None else "").strip()
    if not re.fullmatch(r"[0-9]{5,15}", s):
        return None
    n = int(s)
    return n if 0 < n < 2 ** 52 else None


def _tg_taken(d, tg, exclude_key=None):
    """Chat ID này đã gắn với admin phụ khác / trùng admin chính chưa."""
    if tg in _bot_main_ids():
        return True
    return any(r.get("type") == "sub" and k != exclude_key and r.get("tg") == tg for k, r in d["keys"].items())


def _bot_subs(d, now):
    out = []
    for k, r in d["keys"].items():
        if r.get("type") == "sub" and r.get("owner") and r.get("tg") and not _is_expired(r, now):
            out.append({"tg": int(r["tg"]), "name": str(r["owner"]), "perms": _sub_perms(r)})
    return out


# ─ xác thực request của bot ─
def _bot_deny(why):
    ip = client_ip()
    _pg_strike(ip, 4)                                   # sai chữ ký / đường -> cộng điểm khoá IP (cùng cơ chế chống dò quét)
    if _rate_ok(f"botaudit:{ip}", 5):
        _audit("bot_deny", why=why)
    abort(404)


def _bot_auth(op):
    """Hợp lệ -> True. MỌI lỗi (chưa bật, sai đường, sai IP, sai định dạng, lệch giờ, sai chữ ký, lặp nonce) -> 404 y hệt đường không tồn tại."""
    if not BOT_ENABLED or not request.environ.get("sunviw.bot"):
        abort(404)
    ip = client_ip()
    if BOT_IPS and ip not in BOT_IPS:
        _bot_deny("ip")
    ts = request.headers.get("X-B-Ts", "")
    nonce = request.headers.get("X-B-Nonce", "")
    sig = request.headers.get("X-B-Sig", "")
    if not (ts.isdigit() and len(ts) <= 12 and re.fullmatch(r"[A-Za-z0-9_-]{16,64}", nonce) and re.fullmatch(r"[0-9a-f]{64}", sig)):
        _bot_deny("fmt")
    now = time.time()
    if abs(now - int(ts)) > BOT_SKEW:
        _bot_deny("skew")
    msg = "\n".join((request.method, op, ts, nonce, hashlib.sha256(request.get_data(cache=True)).hexdigest()))
    if not hmac.compare_digest(hmac.new(BOT_SECRET.encode("utf-8"), msg.encode("utf-8"), hashlib.sha256).hexdigest(), sig):
        _bot_deny("sig")
    with _bot_nlock:
        if len(_bot_nonces) > 5000:
            for k in [k for k, e in _bot_nonces.items() if e < now]:
                del _bot_nonces[k]
        if nonce in _bot_nonces:
            _bot_deny("replay")
        _bot_nonces[nonce] = now + 2 * BOT_SKEW + 30
    flask_g._bot_nonce = nonce
    _bot_seen["t"], _bot_seen["ip"] = int(now), ip
    return True


def _bot_json(obj, status=200):
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    r = Response(body, status=status, content_type="application/json; charset=utf-8")
    n = getattr(flask_g, "_bot_nonce", "")
    r.headers["X-B-Rsig"] = hmac.new(BOT_SECRET.encode("utf-8"), ("R\n" + n + "\n" + hashlib.sha256(body).hexdigest()).encode("utf-8"), hashlib.sha256).hexdigest()
    return r


# ─ sổ doanh thu Tele (nằm trong file key -> nguyên tử với việc tạo key) ─
def _bot_ledger_add(d, now, game, paid, src, ref, tg, days, key, hours=0):
    b = d.get("bot")
    if not isinstance(b, dict):
        b = d["bot"] = {}
    dd = b.setdefault("days", {})
    day = time.strftime("%Y%m%d", time.gmtime(now + VN_UTC_OFFSET))
    e = dd.setdefault(day, {}).setdefault(game, {"t": 0, "n": 0, "g": 0})
    if src == "buy":
        e["t"] += int(paid)
        e["n"] += 1
    else:
        e["g"] += 1
    cut = time.strftime("%Y%m%d", time.gmtime(now + VN_UTC_OFFSET - REV_KEEP_SEC))
    for x in [x for x in dd if x < cut]:
        del dd[x]
    rc = b.setdefault("recent", [])
    rc.insert(0, {"t": now, "ref": ref, "tg": tg, "g": game, "d": days, "p": int(paid), "s": src, "k": key, **({"h": int(hours)} if hours else {})})
    del rc[BOT_RECENT_MAX:]


def _bot_buy_resp(rec, key, game, bd, dup):
    gv = next(g for g in _bot_games_view(bd) if g["code"] == game)
    return {"ok": True, "key": key, "game": game, "game_name": gv["name"], "days": int(rec.get("days") or 0), "hours": int(rec.get("secs") or 0) // 3600, "link": gv["link"],
            "price": int(rec.get("bp") or 0), "dup": dup, "from_use": bool(KEY_START_ON_ACTIVATE)}


# ─ các thao tác bot gọi (mọi thứ khác = 404) ─
def _bot_op_catalog(b):
    bd = _bcfg_load()
    now = int(time.time())
    with _kv_lock:
        d = _kv_load()
    cfg = {k: v for k, v in (bd.get("cfg") or {}).items() if k in BOT_CFG_SPEC}
    queued = [{"id": x["id"], "text": x["text"], "by": x.get("by", "")} for x in bd.get("bc", []) if x.get("st") == "queued"][:3]
    bcdel = [{"id": x["id"]} for x in bd.get("bc", []) if x.get("id") and _bc_del_due(x, now)][:3]          # broadcast admin vừa bấm XÓA -> bot lấy bc_delclaim rồi deleteMessage
    return {"ok": True, "ts": now, "games": _bot_games_view(bd), "cfg": cfg,
            "admins": {"main": _bot_main_ids(bd), "subs": _bot_subs(d, now)}, "bc": queued, "bcdel": bcdel,
            "perms": {"ids": list(PERM_IDS), "default": list(PERM_DEFAULT)}}


def _bot_op_seed(b):
    """Bot gửi cấu hình đang dùng (config.env) lần đầu: CHỈ điền trường CHƯA có trong panel (không ghi đè)."""
    src = b.get("cfg") if isinstance(b.get("cfg"), dict) else {}
    added = []

    def fn(d):
        for f in BOT_CFG_SPEC:
            if f in d["cfg"] or f not in src:
                continue
            v = _bcfg_clean(f, src[f])
            if v is _BOT_NO_VALUE or v in ("", []):
                continue
            d["cfg"][f] = v
            added.append(f)

    try:
        _bcfg_update(fn)
    except OSError:
        return {"ok": False, "code": "save"}
    return {"ok": True, "added": added}


def _bot_op_buy(b):
    ref = str(b.get("ref") or "")
    game = str(b.get("game") or "").lower()
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,64}", ref):
        return {"ok": False, "code": "bad_ref"}
    if game not in BOT_GAMES:
        return {"ok": False, "code": "bad_game"}
    try:
        days, base, paid, tg = int(b.get("days")), int(b.get("base") or 0), int(b.get("paid") or 0), int(b.get("tg"))
    except (TypeError, ValueError):
        return {"ok": False, "code": "bad_args"}
    src = "gift" if b.get("src") == "gift" else "buy"
    hours = 0
    if b.get("hours") not in (None, "", 0, "0"):             # key tặng theo GIỜ (gifcode) — chỉ src=gift, 1..BOT_GIFT_HOURS_MAX giờ
        try:
            hours = int(b.get("hours"))
        except (TypeError, ValueError):
            return {"ok": False, "code": "bad_args"}
        if src != "gift" or days != 0 or not 1 <= hours <= BOT_GIFT_HOURS_MAX:
            return {"ok": False, "code": "bad_args"}
    if (days not in KEY_DAYS and not hours) or tg <= 0 or paid < 0 or base < 0 or paid > 10**9:
        return {"ok": False, "code": "bad_args"}
    bd = _bcfg_load()
    now = int(time.time())
    with _kv_lock:
        d = _kv_load()
        for k, r in d["keys"].items():                       # ĐÃ cấp cho ref này rồi -> trả đúng key đó (idempotent)
            if r.get("bref") == ref:
                if _key_game(r) != game or int(r.get("days") or 0) != days or int(r.get("secs") or 0) != hours * 3600:
                    return {"ok": False, "code": "ref_conflict"}
                return _bot_buy_resp(r, k, game, bd, True)
        gv = next(g for g in _bot_games_view(bd) if g["code"] == game)
        if not gv["sell"] or gv["off_tables"]:
            return {"ok": False, "code": "game_off"}
        price = _bot_price(bd["games"], game, days) if not hours else 0     # key tặng theo giờ không có giá gói
        if price <= 0 and not hours:
            return {"ok": False, "code": "no_package"}
        if src == "buy" and (base != price or paid > price):
            return {"ok": False, "code": "price_changed", "price": price}
        if src == "gift":
            paid = 0
        if len(d["keys"]) >= KEY_MAX_TOTAL:                  # đầy -> tự dọn key đã hết hạn
            for k in [k for k, r in d["keys"].items() if _is_expired(r, now)]:
                del d["keys"][k]
        if len(d["keys"]) >= KEY_MAX_TOTAL:
            return {"ok": False, "code": "full"}
        mdev = (bd.get("cfg") or {}).get("bot_max_dev")
        k = _new_key(KEY_PREFIX[game], d["keys"])
        rec = {"type": "user", "by": "bot", "by_name": "Telegram Bot", "created": now,
               "exp": (0 if KEY_START_ON_ACTIVATE else now + (hours * 3600 if hours else days * 86400)), "days": days, "note": f"tg:{tg}", "owner": None,
               "max_dev": mdev if mdev in KEY_DEV_OPTIONS else KEY_DEV_DEFAULT, "devs": {}, "game": game,
               "bref": ref, "btg": tg, "bp": paid, "bsrc": src}
        if hours:
            rec["secs"] = hours * 3600                       # key tặng theo giờ: thời lượng thật nằm ở "secs" (days = 0)
        if KEY_START_ON_ACTIVATE:
            rec["act"] = 0
        d["keys"][k] = rec
        _bot_ledger_add(d, now, game, paid, src, ref, tg, days, k, hours)
        try:
            _kv_save(d)
        except OSError:
            return {"ok": False, "code": "save"}
        return _bot_buy_resp(rec, k, game, bd, False)


def _bot_op_mykeys(b):
    """Bot hỏi hạn các key khách đã mua (nút "Game đã mua key"). CHỈ trả key do bot cấp đúng cho khách `tg`;
    key đã bị xóa khỏi kho thì không có trong kết quả. a = đã kích hoạt, e = hạn (giây epoch, 0 nếu chưa kích hoạt),
    l = số giây còn lại (chưa kích hoạt = trọn gói), x = 1 nếu đã hết hạn."""
    try:
        tg = int(b.get("tg"))
    except (TypeError, ValueError):
        return {"ok": False, "code": "bad_args"}
    ks = b.get("keys")
    if tg <= 0 or not isinstance(ks, list):
        return {"ok": False, "code": "bad_args"}
    now = int(time.time())
    out = {}
    with _kv_lock:
        d = _kv_load()
        for k in ks[:200]:
            r = d["keys"].get(k) if isinstance(k, str) else None
            if not isinstance(r, dict):
                continue
            try:
                owner = int(r.get("btg") or 0)
            except (TypeError, ValueError):
                owner = 0
            if owner != tg and r.get("note") != f"tg:{tg}":
                continue
            act = _activated(r)
            out[k] = {"g": _key_game(r), "d": int(r.get("days") or 0), "s": _pkg_secs(r, 0), "a": 1 if act else 0,
                      "e": int(r.get("exp") or 0) if act else 0, "l": _left_sec(r, now), "x": 1 if _is_expired(r, now) else 0}
    return {"ok": True, "now": now, "keys": out}


def _bot_key_lookup(d, key):
    """Key NGƯỜI DÙNG (không phải key admin phụ) -> (key_chuẩn, rec) hoặc (None, None). Key admin phụ KHÔNG bao giờ reset được qua bot."""
    k = _norm_key(key)
    r = d["keys"].get(k) if len(k) >= 8 else None
    if not isinstance(r, dict) or r.get("type") != "user":
        return None, None
    return k, r


def _bot_key_state(r, now):
    """Trạng thái reset của 1 key -> (được_reset?, mã lý do, số giây phải đợi)."""
    devs = r.get("devs") if isinstance(r.get("devs"), dict) else {}
    if _is_expired(r, now):
        return False, "expired", 0
    if not devs:
        return False, "no_device", 0
    done = max(0, int(r.get("rst") or 0))
    if BOT_RESET_MAX and done >= BOT_RESET_MAX:
        return False, "limit", 0
    wait = int(r.get("rst_at") or 0) + BOT_RESET_COOLDOWN - now
    if BOT_RESET_COOLDOWN and wait > 0:
        return False, "cooldown", wait
    return True, "", 0


def _bot_op_keycheck(b):
    """Khách dán key trong bot (mục Reset thiết bị): key có trong database không + trạng thái. KHÔNG sửa gì."""
    try:
        tg = int(b.get("tg"))
    except (TypeError, ValueError):
        return {"ok": False, "code": "bad_args"}
    if tg <= 0:
        return {"ok": False, "code": "bad_args"}
    now = int(time.time())
    with _kv_lock:
        d = _kv_load()
        k, r = _bot_key_lookup(d, b.get("key"))
        if not r:
            return {"ok": False, "code": "not_found"}
        can, why, wait = _bot_key_state(r, now)
        devs = r.get("devs") if isinstance(r.get("devs"), dict) else {}
        act = _activated(r)
        gv = next((g for g in _bot_games_view() if g["code"] == _key_game(r)), None)
        return {"ok": True, "game": _key_game(r), "game_name": (gv or {}).get("name") or _key_game(r), "days": int(r.get("days") or 0),
                "hours": int(r.get("secs") or 0) // 3600, "a": 1 if act else 0, "l": _left_sec(r, now), "x": 1 if _is_expired(r, now) else 0,
                "n": len(devs), "m": _max_dev(r), "rc": max(0, int(r.get("rst") or 0)), "rmax": BOT_RESET_MAX,
                "can": bool(can), "why": why, "wait": max(0, int(wait))}


def _bot_op_keyreset(b):
    """Khách xác nhận reset thiết bị: gỡ TOÀN BỘ thiết bị đã gắn của key (máy nào dùng key trước sẽ được gắn lại). Giới hạn số lần + giãn cách."""
    try:
        tg = int(b.get("tg"))
    except (TypeError, ValueError):
        return {"ok": False, "code": "bad_args"}
    if tg <= 0:
        return {"ok": False, "code": "bad_args"}
    now = int(time.time())
    with _kv_lock:
        d = _kv_load()
        k, r = _bot_key_lookup(d, b.get("key"))
        if not r:
            return {"ok": False, "code": "not_found"}
        can, why, wait = _bot_key_state(r, now)
        if not can:
            return {"ok": False, "code": why, "wait": max(0, int(wait))}
        devs = r.get("devs") if isinstance(r.get("devs"), dict) else {}
        n = len(devs)
        r["devs"] = {}
        r.pop("ip", None)
        r.pop("ip_at", None)
        r["dev_reset"] = now
        r["rst"] = max(0, int(r.get("rst") or 0)) + 1
        r["rst_at"] = now
        r["rst_tg"] = tg
        try:
            _kv_save(d)
        except OSError:
            return {"ok": False, "code": "save"}
        left = max(0, BOT_RESET_MAX - r["rst"]) if BOT_RESET_MAX else -1
    _audit("bot_keyreset", by=f"tg:{tg}", key=k[:6] + "…", removed=n)
    return {"ok": True, "removed": n, "left": left}


def _bc_new(text, by, src, st="queued", sent=0, failed=0, msgs=None):
    it = {"id": secrets.token_hex(6), "text": text, "by": str(by or "")[:40], "src": src, "at": int(time.time()), "st": st, "sent": int(sent), "failed": int(failed)}
    if msgs:                                              # broadcast gửi từ trong bot: bot báo luôn mã tin -> xóa được từ panel
        try:
            n = _bcm_add(it["id"], msgs)
            if n:
                it["nm"] = n
        except OSError:
            pass                                          # không ghi được mã tin: vẫn ghi lịch sử, chỉ là không xóa được

    keep = []

    def fn(d):
        d["bc"].insert(0, it)
        del d["bc"][BOT_BC_KEEP:]
        keep.extend(x.get("id") for x in d["bc"])

    _bcfg_update(fn)
    _bcm_prune(keep)                                      # bản ghi bị đẩy khỏi lịch sử -> bỏ mã tin của nó
    return it


def _bc_clean(t):
    t = _nt_clean_text(t)
    return t if 1 <= len(t) <= BOT_BC_MAX_TEXT else ""


def _bot_op_bc_claim(b):
    bid = str(b.get("id") or "")
    res = {"ok": False, "code": "not_queued"}

    def fn(d):
        for x in d["bc"]:
            if x.get("id") == bid and x.get("st") == "queued":
                x["st"], x["claimed"] = "sending", int(time.time())
                res.update(ok=True, text=x["text"])
                res.pop("code", None)

    try:
        _bcfg_update(fn)
    except OSError:
        return {"ok": False, "code": "save"}
    return res


def _bot_op_bc_done(b):
    bid = str(b.get("id") or "")
    try:
        sent, failed = max(0, int(b.get("sent") or 0)), max(0, int(b.get("failed") or 0))
    except (TypeError, ValueError):
        return {"ok": False, "code": "bad_args"}

    raw, nm = b.get("msgs"), None
    if raw is not None and (not isinstance(raw, list) or len(raw) > BOT_BC_MSGS_CHUNK):
        return {"ok": False, "code": "bad_args"}
    if raw:                                               # (tuỳ chọn) lô mã tin cuối cùng đi kèm bc_done
        try:
            nm = _bcm_add(bid, raw)
        except OSError:
            return {"ok": False, "code": "save"}

    def fn(d):
        for x in d["bc"]:
            if x.get("id") == bid and x.get("st") in ("sending", "queued"):
                x["st"], x["sent"], x["failed"], x["done"] = "done", sent, failed, int(time.time())
                if nm:
                    x["nm"] = nm

    try:
        _bcfg_update(fn)
    except OSError:
        return {"ok": False, "code": "save"}
    return {"ok": True}


def _bot_op_bc_log(b):
    """Admin gửi broadcast NGAY TRONG bot -> ghi lịch sử để panel xem."""
    text = _bc_clean(b.get("text"))
    if not text:
        return {"ok": False, "code": "bad_args"}
    try:
        sent, failed = max(0, int(b.get("sent") or 0)), max(0, int(b.get("failed") or 0))
    except (TypeError, ValueError):
        return {"ok": False, "code": "bad_args"}
    try:
        raw = b.get("msgs")
        if raw is not None and (not isinstance(raw, list) or len(raw) > BOT_BC_MSGS_CHUNK):
            return {"ok": False, "code": "bad_args"}
        it = _bc_new(text, _line_clean(b.get("by"), 40) or "bot", "bot", "done", sent, failed, raw or None)
    except OSError:
        return {"ok": False, "code": "save"}
    return {"ok": True, "id": it["id"]}                   # bot dùng id này để báo tiếp mã tin (op bc_msgs) và báo xóa xong (bc_deldone)


def _bc_set_nm(bid, n):
    def fn(d):
        for x in d["bc"]:
            if x.get("id") == bid:
                x["nm"] = int(n)

    _bcfg_update(fn)


def _bot_op_bc_msgs(b):
    """Bot báo MÃ TIN (chat_id, message_id) đã gửi của 1 broadcast: {"id": "...", "msgs": [[chat_id, message_id], ...]} (≤ BOT_BC_MSGS_CHUNK cặp / lần, gọi nhiều lần được)."""
    bid = str(b.get("id") or "")
    raw = b.get("msgs")
    if not isinstance(raw, list) or not raw or len(raw) > BOT_BC_MSGS_CHUNK:
        return {"ok": False, "code": "bad_args"}
    if not any(x.get("id") == bid and x.get("st") in ("queued", "sending", "done") for x in _bcfg_load().get("bc", [])):
        return {"ok": False, "code": "not_found"}
    try:
        n = _bcm_add(bid, raw)
        _bc_set_nm(bid, n)
    except OSError:
        return {"ok": False, "code": "save"}
    return {"ok": True, "n": n}


def _bc_del_due(x, now):
    """Broadcast đang CHỜ bot xóa (delq) hoặc bot nhận xóa rồi im quá lâu (deling quá BOT_BC_STALE -> cho bot làm lại)."""
    st = x.get("st")
    return st == "delq" or (st == "deling" and now - int(x.get("dclaimed") or 0) > BOT_BC_STALE)


def _bot_op_bc_delclaim(b):
    """Bot nhận việc XÓA broadcast {"id": "..."} -> {"ok": true, "msgs": [[chat_id, message_id], ...]} để gọi deleteMessage từng tin."""
    bid = str(b.get("id") or "")
    now = int(time.time())
    res = {"ok": False, "code": "not_queued"}

    def fn(d):
        for x in d["bc"]:
            if x.get("id") == bid and _bc_del_due(x, now):
                x["st"], x["dclaimed"] = "deling", now
                res.update(ok=True)
                res.pop("code", None)

    try:
        _bcfg_update(fn)
    except OSError:
        return {"ok": False, "code": "save"}
    if res.get("ok"):
        res["msgs"] = _bcm_get(bid)
    return res


def _bot_op_bc_deldone(b):
    """Bot báo xóa xong {"id": "...", "deleted": N, "failed": M, "by": "..."} -> panel hiện 'Đã xóa'.
    Có 2 đường: (1) lệnh từ panel (delq / deling) · (2) admin bấm xóa ngay trong bot (thông báo đang 'done', "by" = người xóa)."""
    bid = str(b.get("id") or "")
    try:
        deleted, failed = max(0, int(b.get("deleted") or 0)), max(0, int(b.get("failed") or 0))
    except (TypeError, ValueError):
        return {"ok": False, "code": "bad_args"}
    hit = []

    def fn(d):
        for x in d["bc"]:
            if x.get("id") == bid and x.get("st") in ("deling", "delq", "done"):
                if x.get("st") == "done":                     # xóa từ trong bot -> ghi lại ai xóa
                    x["dby"] = _line_clean(b.get("by"), 40) or "bot"
                x["st"], x["deleted"], x["dfailed"], x["ddone"] = "deleted", deleted, failed, int(time.time())
                hit.append(1)

    try:
        _bcfg_update(fn)
    except OSError:
        return {"ok": False, "code": "save"}
    if not hit:
        return {"ok": False, "code": "not_deleting"}
    _bcm_drop(bid)
    return {"ok": True}


_BOT_OPS = {"catalog": _bot_op_catalog, "seed": _bot_op_seed, "buy": _bot_op_buy, "mykeys": _bot_op_mykeys,
            "keycheck": _bot_op_keycheck, "keyreset": _bot_op_keyreset,
            "bc_claim": _bot_op_bc_claim, "bc_done": _bot_op_bc_done, "bc_log": _bot_op_bc_log,
            "bc_msgs": _bot_op_bc_msgs, "bc_delclaim": _bot_op_bc_delclaim, "bc_deldone": _bot_op_bc_deldone}


@app.route("/__bot/<op>", methods=["GET", "POST"])
def bot_dispatch(op):
    _bot_auth(op)                                         # xác thực TRƯỚC khi xét op có tồn tại hay không -> không lộ gì
    fn = _BOT_OPS.get(op)
    if fn is None:
        abort(404)
    if not _rate_ok("bot:all", 1200):
        return _bot_json({"ok": False, "code": "rate"}, 429)
    b = request.get_json(silent=True) if request.method == "POST" else {}
    if not isinstance(b, dict):
        b = {}
    try:
        return _bot_json(fn(b))
    except HTTPException_:
        raise
    except Exception as e:  # noqa: BLE001
        _err500(e, "bot:" + op)
        return _bot_json({"ok": False, "code": "server"}, 500)


# ─ PANEL: cấu hình bot (quyền botcfg) ─
def _bot_seen_view():
    t = _bot_seen["t"]
    return {"t": t or None, "ip": _bot_seen["ip"] if t else ""}


def _bot_admin_view(s):
    bd = _bcfg_load()
    cg, cfg = bd.get("games") or {}, bd.get("cfg") or {}
    games = []
    for gv in _bot_games_view(bd):
        g = gv["code"]
        gc = cg.get(g) or {}
        games.append({"code": g, "label": KEY_GAME_LABEL[g], "name": gc.get("name") or "", "sell": gv["sell"], "url": gc.get("url") or "",
                      "prices": {str(dd): _bot_price(cg, g, dd) for dd in KEY_DAYS}, "tables": [OFFSRV_LABEL[t] for t in _bot_game_tables(g)],
                      "off_tables": gv["off_tables"], "online": gv["online"]})
    main = s["r"] == "main"
    fields = {}
    for f, (kind, only_main) in BOT_CFG_SPEC.items():
        if only_main and not main and f != "admin_ids":
            fields[f] = {"v": None, "lock": True}             # admin phụ KHÔNG thấy thông tin ngân hàng / cờ QR
        else:
            fields[f] = {"v": cfg.get(f, [] if kind == "ids" else ("" if kind != "bool" else None)), "lock": only_main and not main}
    return {"ok": True, "bot_api": BOT_ENABLED, "ip_limit": bool(BOT_IPS), "seen": _bot_seen_view(), "days": list(KEY_DAYS), "games": games, "cfg": fields,
            "default_prices": {str(k): v for k, v in sorted(KEY_PRICE.items())}, "dev_options": list(KEY_DEV_OPTIONS)}


@app.route("/api/admin/bot")
def api_admin_bot():
    s, err = _need_perm("botcfg")
    if err:
        return err
    return _json(_bot_admin_view(s))


@app.route("/api/admin/bot/game", methods=["POST"])
def api_admin_bot_game():
    """Sửa 1 game: {"game": "sun", "sell": true|false, "name": "...", "url": "https://...", "prices": {"1": 10000, "3": 25000, ...}} (giá 0 = không bán gói đó)."""
    s, err = _need_perm("botcfg")
    if err:
        return err
    b = request.get_json(silent=True) or {}
    g = str(b.get("game") or "").lower()
    if g not in BOT_GAMES:
        return _json({"ok": False, "loi": "game khong hop le"}, 400)
    upd = {}
    if "sell" in b:
        if not isinstance(b["sell"], bool):
            return _json({"ok": False, "loi": "sell phai la true/false"}, 400)
        upd["sell"] = b["sell"]
    if "name" in b:
        nm = _line_clean(b.get("name"), 30)
        upd["name"] = nm
    if "url" in b:
        u = _clean_url(b.get("url"))
        if u is None:
            return _json({"ok": False, "loi": "link game phai la http(s)://... (toi da 300 ky tu, khong khoang trang)"}, 400)
        upd["url"] = u
    if "prices" in b:
        pr = b.get("prices")
        if not isinstance(pr, dict):
            return _json({"ok": False, "loi": "prices phai la object {ngay: gia}"}, 400)
        clean = {}
        for k, v in pr.items():
            try:
                dd = int(k)
                if isinstance(v, bool) or v is None or str(v).strip() == "":
                    raise ValueError
                p = int(str(v).strip())
            except (TypeError, ValueError):
                return _json({"ok": False, "loi": "gia khong hop le"}, 400)
            if dd not in KEY_DAYS or not 0 <= p <= 100_000_000:
                return _json({"ok": False, "loi": f"gia goi {k} ngay phai tu 0 toi 100.000.000"}, 400)
            clean[str(dd)] = p
        upd["prices"] = clean

    def fn(d):
        gc = d["games"].setdefault(g, {})
        for k, v in upd.items():
            if k == "prices":
                gc.setdefault("prices", {}).update(v)
            elif k == "name" and v == "":
                gc.pop("name", None)
            elif k == "url" and v == "":
                gc.pop("url", None)
            else:
                gc[k] = v

    try:
        _bcfg_update(fn)
    except OSError as e:
        return _json({"ok": False, "loi": f"khong ghi duoc file cau hinh bot: {e}"}, 500)
    _audit("bot_game_set", by=s["n"], game=g, f=sorted(upd))
    return _json(_bot_admin_view(s))


@app.route("/api/admin/bot/cfg", methods=["POST"])
def api_admin_bot_cfg():
    """Sửa cấu hình bot: {"cfg": {"cskh_username": "...", ...}}. Trường nhạy cảm (admin_ids · ngân hàng · QR) CHỈ admin chính. Giá trị rỗng = xoá (bot dùng config.env)."""
    s, err = _need_perm("botcfg")
    if err:
        return err
    b = request.get_json(silent=True) or {}
    cf = b.get("cfg")
    if not isinstance(cf, dict) or not cf:
        return _json({"ok": False, "loi": "thieu cfg"}, 400)
    upd = {}
    for f, v in cf.items():
        if f not in BOT_CFG_SPEC:
            return _json({"ok": False, "loi": f"truong khong hop le: {str(f)[:30]}"}, 400)
        if BOT_CFG_SPEC[f][1] and s["r"] != "main":
            _audit("perm_denied", role=s["r"], perm="botcfg_sensitive", f=f)
            return _json({"ok": False, "loi": "truong nay chi admin chinh sua duoc"}, 403)
        c = _bcfg_clean(f, v)
        if c is _BOT_NO_VALUE:
            return _json({"ok": False, "loi": f"gia tri khong hop le: {f}"}, 400)
        upd[f] = c
    cur = _bcfg_load()["cfg"]
    mn = upd.get("min_deposit", cur.get("min_deposit"))
    mx = upd.get("max_deposit", cur.get("max_deposit"))
    if isinstance(mn, int) and isinstance(mx, int) and mn > mx:
        return _json({"ok": False, "loi": "nap toi thieu phai <= nap toi da"}, 400)
    if "admin_ids" in upd:
        with _kv_lock:
            dk = _kv_load()
        if any(_tg_taken_sub(dk, t) for t in upd["admin_ids"]):
            return _json({"ok": False, "loi": "Chat ID admin chinh trung voi 1 admin phu"}, 400)

    def fn(d):
        for f, v in upd.items():
            if v in ("", []) and BOT_CFG_SPEC[f][0] != "bool":
                d["cfg"].pop(f, None)
            else:
                d["cfg"][f] = v

    try:
        _bcfg_update(fn)
    except OSError as e:
        return _json({"ok": False, "loi": f"khong ghi duoc file cau hinh bot: {e}"}, 500)
    _audit("bot_cfg_set", by=s["n"], f=sorted(upd))
    return _json(_bot_admin_view(s))


def _tg_taken_sub(d, tg):
    return any(r.get("type") == "sub" and r.get("tg") == tg for r in d["keys"].values())


# ─ PANEL: broadcast tới toàn bot (quyền broadcast) — bot nhận việc ở lần đồng bộ kế tiếp rồi gửi ─
def _bc_view():
    bd = _bcfg_load()
    now = int(time.time())
    items = []
    for x in bd.get("bc", []):
        st = x.get("st")
        if st == "sending" and now - int(x.get("claimed") or 0) > BOT_BC_STALE:
            st = "stale"
        elif st == "deling" and now - int(x.get("dclaimed") or 0) > BOT_BC_STALE:
            st = "dstale"                                 # bot nhận xóa mà im quá lâu -> hiện gián đoạn (bot online lại sẽ tự làm tiếp)
        nm = int(x.get("nm") or 0)
        items.append({"id": x.get("id"), "text": x.get("text", ""), "by": x.get("by", ""), "src": x.get("src", ""), "at": x.get("at"),
                      "st": st, "sent": x.get("sent", 0), "failed": x.get("failed", 0),
                      "nm": nm, "can_del": st == "done" and nm > 0, "deleted": x.get("deleted", 0), "dfailed": x.get("dfailed", 0), "dby": x.get("dby", "")})
    return {"ok": True, "items": items, "max": BOT_BC_MAX_TEXT, "bot_api": BOT_ENABLED, "seen": _bot_seen_view()}


@app.route("/api/admin/broadcast")
def api_admin_broadcast():
    s, err = _need_perm("broadcast")
    if err:
        return err
    return _json(_bc_view())


@app.route("/api/admin/broadcast/send", methods=["POST"])
def api_admin_broadcast_send():
    s, err = _need_perm("broadcast")
    if err:
        return err
    if not BOT_ENABLED:
        return _json({"ok": False, "loi": "chua bat bot API (SUNVIW_BOT_SECRET)"}, 400)
    if not _rate_ok(f"bcsend:{s['n']}", 3):
        return _too_many("gui thong bao qua nhanh, doi it giay", 20)
    text = _bc_clean((request.get_json(silent=True) or {}).get("text"))
    if not text:
        return _json({"ok": False, "loi": f"noi dung 1-{BOT_BC_MAX_TEXT} ky tu"}, 400)
    if sum(1 for x in _bcfg_load().get("bc", []) if x.get("st") in ("queued", "sending")) >= 5:
        return _json({"ok": False, "loi": "dang co qua nhieu thong bao cho gui, doi bot gui xong"}, 429)
    try:
        it = _bc_new(text, s["n"], "panel")
    except OSError as e:
        return _json({"ok": False, "loi": f"khong ghi duoc: {e}"}, 500)
    _audit("broadcast_queue", by=s["n"], n=len(text))
    return _json(dict(_bc_view(), queued=it["id"]))


@app.route("/api/admin/broadcast/cancel", methods=["POST"])
def api_admin_broadcast_cancel():
    s, err = _need_perm("broadcast")
    if err:
        return err
    bid = str((request.get_json(silent=True) or {}).get("id") or "")
    hit = []

    def fn(d):
        for x in d["bc"]:
            if x.get("id") == bid and x.get("st") == "queued":
                x["st"] = "cancel"
                hit.append(1)
            elif x.get("id") == bid and x.get("st") == "delq":      # bấm nhầm Xóa tin, bot CHƯA nhận -> trả về "đã gửi"
                x["st"] = "done"
                hit.append(1)

    try:
        _bcfg_update(fn)
    except OSError as e:
        return _json({"ok": False, "loi": f"khong ghi duoc: {e}"}, 500)
    if not hit:
        return _json({"ok": False, "loi": "chi huy duoc thong bao dang cho gui"}, 404)
    _audit("broadcast_cancel", by=s["n"])
    return _json(_bc_view())


@app.route("/api/admin/broadcast/delete", methods=["POST"])
def api_admin_broadcast_delete():
    """XÓA thông báo ĐÃ GỬI ở MỌI khách: {"id": "..."} — cần quyền bcdel. Server chỉ đặt lệnh (delq) — bot nhận ở lần đồng bộ kế tiếp rồi tự deleteMessage từng khung chat."""
    s, err = _need_perm("bcdel")
    if err:
        return err
    if not BOT_ENABLED:
        return _json({"ok": False, "loi": "chua bat bot API (SUNVIW_BOT_SECRET)"}, 400)
    if not _rate_ok(f"bcdel:{s['n']}", 6):
        return _too_many("xoa thong bao qua nhanh, doi it giay", 20)
    bid = str((request.get_json(silent=True) or {}).get("id") or "")
    res = {"code": "none"}

    def fn(d):
        for x in d["bc"]:
            if x.get("id") == bid:
                if x.get("st") != "done":
                    res["code"] = "state"
                elif not int(x.get("nm") or 0):
                    res["code"] = "nomsg"
                else:
                    x["st"], x["dat"], x["dby"] = "delq", int(time.time()), str(s["n"])[:40]
                    x.pop("dclaimed", None)
                    res["code"] = "ok"
                return

    try:
        _bcfg_update(fn)
    except OSError as e:
        return _json({"ok": False, "loi": f"khong ghi duoc: {e}"}, 500)
    code = res["code"]
    if code == "none":
        return _json({"ok": False, "loi": "khong tim thay thong bao (co the da bi day khoi lich su)"}, 404)
    if code == "state":
        return _json({"ok": False, "loi": "chi xoa duoc thong bao da gui xong"}, 409)
    if code == "nomsg":
        return _json({"ok": False, "loi": "thong bao nay khong co ma tin nhan (gui truoc khi cap nhat hoac bot chua bao message_id) — khong the xoa tu dong"}, 409)
    _audit("broadcast_delete", by=s["n"], id=bid)
    return _json(_bc_view())


@app.route("/api/admin/keys/perms", methods=["POST"])
def api_admin_keys_perms():
    """CHỈ ADMIN CHÍNH: đặt quyền + Chat ID Telegram cho 1 key admin phụ: {"key": "...", "perms": ["deposit", ...], "tg": 123456789 | null}."""
    s, err = _need_admin()
    if err:
        return err
    if s["r"] != "main":
        _audit("perm_denied", role=s["r"], perm="grant")
        return _json({"ok": False, "loi": "chi admin chinh moi phan quyen duoc"}, 403)
    b = request.get_json(silent=True) or {}
    k = _norm_key(b.get("key"))
    perms = b.get("perms")
    if not isinstance(perms, list) or any(not isinstance(x, str) or x not in PERM_IDS for x in perms):
        return _json({"ok": False, "loi": "danh sach quyen khong hop le"}, 400)
    with _kv_lock:
        d = _kv_load()
        rec = d["keys"].get(k)
        if not rec or rec.get("type") != "sub":
            return _json({"ok": False, "loi": "khong thay key admin phu"}, 404)
        rec["perms"] = [x for x in PERM_IDS if x in perms]
        if "tg" in b:
            if b["tg"] in (None, "", 0):
                rec.pop("tg", None)
            else:
                tg = _clean_tg(b["tg"])
                if tg is None:
                    return _json({"ok": False, "loi": "Chat ID khong hop le (5-15 chu so)"}, 400)
                if _tg_taken(d, tg, k):
                    return _json({"ok": False, "loi": "Chat ID nay da gan voi admin phu khac / trung admin chinh"}, 400)
                rec["tg"] = tg
        try:
            _kv_save(d)
        except OSError as e:
            return _json({"ok": False, "loi": f"khong ghi duoc file key: {e}"}, 500)
        out = {"perms": _sub_perms(rec), "tg": rec.get("tg")}
    _audit("perm_set", by=s["n"], target=k[:8], perms=out["perms"])
    return _json(dict(out, ok=True))


# ─ DUYỆT THIẾT BỊ VÀO PANEL /api/html — quyền devices (xem khối "DUYỆT THIẾT BỊ VÀO PANEL" ở trên) ─
def _need_main():
    s, err = _need_admin()
    if err:
        return None, err
    if s["r"] != "main":
        return None, _json({"ok": False, "loi": "chi admin chinh moi duyet duoc thiet bi vao panel"}, 403)
    return s, None


@app.route("/api/admin/panel")
def api_admin_panel():
    """Danh sách thiết bị đã xin vào panel: chờ duyệt (lên đầu) · đã duyệt · từ chối."""
    s, err = _need_perm("devices")
    if err:
        return err
    with _pv_lock:
        _d = _pv_load()
        devs, bans = _d["devs"], _d.get("bans") or {}
        rows = [{"hw": h, "trang_thai": v.get("st"), "lan_dau": v.get("first"), "gan_nhat": v.get("last"), "ip": v.get("ip"), "ua": v.get("ua", ""),
                 "duyet_luc": v.get("dec_at"), "duyet_boi": v.get("dec_by"),
                 "ip_chan": [i for i, b in (bans or {}).items() if b.get("hw") == h]} for h, v in devs.items()]
    order = {"pending": 0, "approved": 1, "denied": 2, "banned": 3}
    rows.sort(key=lambda r: (order.get(r["trang_thai"], 9), -(r["gan_nhat"] or 0)))
    return _json({"ok": True, "devices": rows})


def _panel_admin_act(act):
    """approve / deny / remove cho 1 thiết bị {"hwid": "..."} hoặc nhiều {"hwids": [...]}. remove = xóa khỏi danh sách (đang được duyệt thì mất quyền ngay, phải xin lại)."""
    s, err = _need_perm("devices")
    if err:
        return err
    b = request.get_json(silent=True) or {}
    lst = b.get("hwids") if isinstance(b.get("hwids"), list) else [b.get("hwid")]
    want = list(dict.fromkeys(x for x in (_norm_hwid(v) for v in lst[:500]) if x))
    if not want:
        return _json({"ok": False, "loi": "hwid khong hop le"}, 400)
    now = int(time.time())
    done = 0
    ipn = 0
    with _pv_lock:
        d = _pv_load()
        devs = d["devs"]
        for h in want:
            rec = devs.get(h)
            if not rec:
                continue
            if act in ("remove", "unban"):
                bans = d.get("bans")
                if isinstance(bans, dict):                      # gỡ luôn IP đã bị ban cùng thiết bị này
                    for i in [i for i, b in bans.items() if b.get("hw") == h or i == rec.get("ip")]:
                        del bans[i]
                        ipn += 1
                del devs[h]
            elif act == "ban":
                rec["st"] = "banned"
                rec["dec_at"], rec["dec_by"] = now, s["n"]
                ip = str(rec.get("ip") or "")
                if ip and ip != "unknown":                      # không ban IP "unknown" (sẽ chặn nhầm tất cả)
                    d.setdefault("bans", {})[ip] = {"at": now, "by": s["n"], "hw": h}
                    ipn += 1
            else:
                rec["st"] = "approved" if act == "approve" else "denied"
                rec["dec_at"], rec["dec_by"] = now, s["n"]
            done += 1
        if not done:
            return _json({"ok": False, "loi": "khong thay thiet bi"}, 404)
        if not _pv_save(d):
            return _json({"ok": False, "loi": "khong ghi duoc file thiet bi panel"}, 500)
    return _json({"ok": True, "da_xu_ly": done, "ip_da_xu_ly": ipn})


@app.route("/api/admin/panel/approve", methods=["POST"])
def api_admin_panel_approve():
    return _panel_admin_act("approve")


@app.route("/api/admin/panel/deny", methods=["POST"])
def api_admin_panel_deny():
    return _panel_admin_act("deny")


@app.route("/api/admin/panel/remove", methods=["POST"])
def api_admin_panel_remove():
    return _panel_admin_act("remove")


@app.route("/api/admin/panel/ban", methods=["POST"])
def api_admin_panel_ban():
    return _panel_admin_act("ban")


@app.route("/api/admin/panel/unban", methods=["POST"])
def api_admin_panel_unban():
    return _panel_admin_act("unban")


ADMIN_HTML = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#2540ff">
<title>SUNVIW Console</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#eceff6;--pn:#fff;--pn2:#f4f6fb;--ink:#10121c;--mu:#626b82;--ln:#dde1ec;--ac:#2540ff;--ac2:#e5e9ff;--on:#fff;--ok:#0c9a6b;--wa:#c97a00;--no:#dc3550;color-scheme:light}
:root[data-t=d]{--bg:#0c0e16;--pn:#151824;--pn2:#1c2030;--ink:#eef0fa;--mu:#8f97b3;--ln:#272c42;--ac:#8d9cff;--ac2:#222850;--on:#0c0e16;--ok:#3ccf9c;--wa:#f0a63a;--no:#ff6a80;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14.5px/1.5 "Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
button,input,select{font:inherit;color:inherit}button{cursor:pointer}:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
.mono{font-family:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace}.mu{color:var(--mu)}.s{font-size:12.5px}b{font-weight:600}
svg{vertical-align:middle;flex:none}
/* khung */
#sh{display:grid;grid-template-columns:208px minmax(0,1fr);min-height:100vh}
nav{position:sticky;top:0;height:100vh;padding:18px 12px;background:var(--pn);border-right:1px solid var(--ln);display:flex;flex-direction:column;gap:4px}
.lg{display:flex;align-items:center;gap:10px;padding:2px 8px 16px;font-weight:800;font-size:17px;letter-spacing:-.01em}
.lg i{width:30px;height:30px;border-radius:9px;background:var(--ac);color:var(--on);display:grid;place-items:center;font-style:normal}
nav button.n{display:flex;align-items:center;gap:10px;height:42px;padding:0 12px;border:0;border-radius:11px;background:none;color:var(--mu);text-align:left;font-weight:500}
nav button.n:hover{background:var(--pn2);color:var(--ink)}nav button.n.on{background:var(--ac2);color:var(--ac);font-weight:600}
nav .bg{margin-left:auto;min-width:20px;height:20px;padding:0 6px;border-radius:99px;background:var(--no);color:#fff;font-size:11.5px;font-weight:700;display:grid;place-items:center}
nav .sp{flex:1}
main{padding:0 22px 90px;min-width:0}
.tp{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:10px;padding:14px 0;background:var(--bg)}
.tp h1{margin:0;font-size:21px;font-weight:800;letter-spacing:-.02em;flex:1}
.ch{display:inline-flex;align-items:center;height:32px;padding:0 12px;border-radius:99px;background:var(--pn);border:1px solid var(--ln);font-size:12.5px;font-weight:600}
.ib,.gh{display:inline-flex;align-items:center;gap:6px;height:36px;padding:0 12px;border-radius:10px;border:1px solid var(--ln);background:var(--pn);transition:border-color .12s}
.ib{width:36px;padding:0;justify-content:center}.gh:hover,.ib:hover{border-color:var(--mu)}.gh.dg{color:var(--no)}.gh.dg:hover{border-color:var(--no)}
.pr{display:inline-flex;align-items:center;gap:6px;height:36px;padding:0 16px;border-radius:10px;border:0;background:var(--ac);color:var(--on);font-weight:600}
.pr:hover{filter:brightness(1.1)}.pr:disabled{opacity:.55}.pr.sm{height:30px;padding:0 11px;font-size:13px}
.sw{position:relative;width:46px;height:26px;border-radius:99px;border:0;background:var(--ln);padding:0;transition:background .15s}
.sw::after{content:"";position:absolute;top:3px;left:3px;width:20px;height:20px;border-radius:50%;background:#fff;transition:transform .15s}.sw.on{background:var(--no)}.sw.on::after{transform:translateX(20px)}
.osd{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--ok);flex:none}.osd.off{background:var(--no)}.osd.part{background:var(--wa)}
.cd{background:var(--pn);border:1px solid var(--ln);border-radius:16px;padding:18px;margin-bottom:14px}
.cd h2{margin:0 0 12px;font-size:15.5px;font-weight:800}.hd{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px}.hd h2{margin:0;flex:1}
.gd{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:14px}
.st{background:var(--pn);border:1px solid var(--ln);border-radius:14px;padding:14px 16px}.st b{display:block;font-size:28px;line-height:1.15;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums}.st span{color:var(--mu);font-size:12.5px}
.okc{color:var(--ok)}.noc{color:var(--no)}
.bd{display:inline-flex;align-items:center;gap:5px;height:21px;padding:0 8px;border-radius:99px;font-size:11.5px;font-weight:600;background:var(--pn2);color:var(--mu);white-space:nowrap}
.bd.ok{background:color-mix(in srgb,var(--ok) 16%,transparent);color:var(--ok)}.bd.soon,.bd.wait{background:color-mix(in srgb,var(--wa) 18%,transparent);color:var(--wa)}.bd.ex{background:color-mix(in srgb,var(--no) 16%,transparent);color:var(--no)}
.g::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--gc,var(--mu))}.g-sun{--gc:#e0a100}.g-hit{--gc:#1f9bd1}.g-lc79{--gc:#d6458f}.g-betvip{--gc:#e2552b}.g-max789{--gc:#f08a24}.g-autolc{--gc:#8a5cf5}
/* danh sách key */
.tb{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}.in{height:38px;padding:0 12px;border-radius:10px;border:1px solid var(--ln);background:var(--pn);min-width:0}.in:focus{outline:0;border-color:var(--ac)}.tb .in.q{flex:1 1 220px}
.cp{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}.cp button{height:32px;padding:0 12px;border-radius:99px;border:1px solid var(--ln);background:var(--pn);color:var(--mu);font-size:13px}.cp button.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.sb{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:9px 12px;margin-bottom:8px;border-radius:12px;background:var(--ac2);color:var(--ac)}.sb .sp{flex:1}
.rw{display:grid;grid-template-columns:22px minmax(0,1.6fr) minmax(0,1.2fr) minmax(0,.8fr) auto;gap:6px 16px;align-items:center;padding:12px 8px;border-top:1px solid var(--ln);border-radius:0}
.rw.fl{animation:fl 1.4s ease-out}@keyframes fl{0%{background:color-mix(in srgb,var(--ok) 28%,transparent)}100%{background:transparent}}
.rw input[type=checkbox]{width:17px;height:17px;accent-color:var(--ac);margin:0}
.kc{display:flex;align-items:center;gap:7px;flex-wrap:wrap}.kc .mono{font-size:13px;font-weight:700;letter-spacing:.02em;word-break:break-all}
.ga{height:6px;border-radius:6px;background:var(--pn2);overflow:hidden;margin-bottom:4px}.ga i{display:block;height:100%;border-radius:6px;background:var(--ok);transition:width .5s}.ga i.soon{background:var(--wa)}.ga i.ex{background:var(--no)}
.ra{display:flex;gap:6px;justify-content:flex-end}.em{padding:36px 0;text-align:center;color:var(--mu)}
.pl{display:flex;flex-wrap:wrap;gap:8px}.pl button{height:38px;padding:0 15px;border-radius:11px;border:1px solid var(--ln);background:var(--pn2);color:var(--mu)}.pl button.on{background:var(--ac);color:var(--on);border-color:var(--ac);font-weight:600}
.lb{margin:16px 0 7px;font-weight:600;font-size:13px}.nk{margin-top:14px;padding:6px 12px;border-radius:12px;border:1.5px dashed var(--ok)}.nk div{display:flex;align-items:center;gap:10px;justify-content:space-between;padding:7px 0}
.dr{display:flex;align-items:center;gap:8px 14px;flex-wrap:wrap;padding:8px 10px;margin-top:6px;border-radius:10px;background:var(--pn2)}.dr .mu{flex:1 1 200px}
dialog{border:1px solid var(--ln);border-radius:18px;background:var(--pn);color:var(--ink);padding:0;width:min(560px,94vw);max-height:90vh}dialog::backdrop{background:rgba(5,8,20,.6)}
.di{padding:20px;max-height:88vh;overflow:auto}.di h3{margin:0;font-size:17px;font-weight:800}.di h4{margin:16px 0 8px;font-size:13px;color:var(--mu);font-weight:600}.da{display:flex;gap:8px;justify-content:flex-end;margin-top:16px}
.tw{overflow-x:auto;border:1px solid var(--ln);border-radius:12px}table{width:100%;border-collapse:collapse;min-width:620px}th{text-align:left;font-size:12px;color:var(--mu);font-weight:600;padding:9px 12px;border-bottom:1px solid var(--ln)}td{padding:10px 12px;border-bottom:1px solid var(--ln)}tr[data-id]{cursor:pointer}tr[data-id]:hover{background:var(--pn2)}td.r,th.r{text-align:right}
.lo{max-width:420px;margin:12vh auto 0;padding:0 16px}.lo h1{font-size:28px;margin:18px 0 6px;letter-spacing:-.02em}.lo .in{width:100%;height:52px;font-size:16px;margin-top:12px}.lo .pr{width:100%;height:50px;margin-top:12px;justify-content:center;font-size:16px}
.rs{margin-top:14px;padding:12px 14px;border-radius:12px;border:1px solid var(--ln);background:var(--pn)}.rs.bad{border-color:var(--no)}.rs.good{border-color:var(--ok)}.rs.warn{border-color:var(--wa)}
#ts{position:fixed;left:0;right:0;bottom:84px;display:flex;flex-direction:column;align-items:center;gap:8px;pointer-events:none;z-index:20}#ts div{background:var(--ink);color:var(--bg);border-radius:11px;padding:9px 16px;font-size:13.5px;animation:up .18s ease-out}#ts div.e{background:var(--no);color:#fff}@keyframes up{from{opacity:0;transform:translateY(6px)}}
@media(max-width:860px){#sh{grid-template-columns:1fr}nav{position:fixed;top:auto;bottom:0;left:0;right:0;z-index:8;height:auto;flex-direction:row;padding:6px 6px calc(6px + env(safe-area-inset-bottom));border:0;border-top:1px solid var(--ln);justify-content:space-around;gap:0}
nav .lg,nav .sp{display:none}nav button.n{flex-direction:column;gap:1px;height:50px;padding:0 4px;font-size:10.5px;flex:1;min-width:0;justify-content:center;position:relative}nav button.n>span:not(.bg){max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}nav .bg{position:absolute;top:2px;right:18%;margin:0}
main{padding:0 14px 90px}.rw{grid-template-columns:22px minmax(0,1fr) auto}.rw>:nth-child(3),.rw>:nth-child(4){grid-column:2/-1}}
/* thông báo tới tool */
textarea.in{font:inherit;color:inherit}
.ntv{position:relative;display:block;max-width:100%;padding:0;overflow:hidden;border:1.5px dashed var(--ln);border-radius:14px;background:linear-gradient(135deg,#131a30,#0b0f1c);color:#fff;text-align:left;transition:border-color .12s}
.ntv:hover{border-color:var(--ac)}
.ntvt{position:absolute;left:0;top:0;width:max-content;max-width:90%;text-align:center;white-space:pre-wrap;overflow-wrap:anywhere;font-weight:700;line-height:1.25;text-shadow:0 0 3px #000,0 0 6px rgba(0,0,0,.8);pointer-events:none}
.ntvt.ph,.ntd.ph{opacity:.55}
#ntp{position:fixed;inset:0;z-index:1000;background:#05070f;overscroll-behavior:contain;user-select:none;-webkit-user-select:none}
.ntm{position:absolute;inset:0;overflow:hidden;background:repeating-linear-gradient(135deg,rgba(255,255,255,.025) 0 14px,transparent 14px 28px),linear-gradient(160deg,#10172c,#070a14)}
.ntm-g{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);color:rgba(255,255,255,.12);font-size:min(9vw,64px);font-weight:800;letter-spacing:.04em;white-space:nowrap}
.ntm-tb,.ntm-rb{position:absolute;display:grid;place-items:center;border:1.5px dashed rgba(255,255,255,.28);border-radius:12px;background:rgba(255,255,255,.04);color:rgba(255,255,255,.4);font-size:12px}
.ntm-tb{right:10px;top:10px;width:150px;height:78px}
.ntm-rb{right:12px;bottom:12px;width:min(310px,45vw);height:min(170px,26vw)}
.ntm-l{position:absolute;background:rgba(255,255,255,.08)}
.ntd{position:absolute;width:max-content;max-width:90vw;padding:4px 8px;text-align:center;white-space:pre-wrap;overflow-wrap:anywhere;color:#fff;font-weight:700;line-height:1.25;text-shadow:0 0 3px #000,0 0 8px rgba(0,0,0,.85),0 2px 10px rgba(0,0,0,.7);cursor:grab;touch-action:none;outline:2px dashed rgba(141,156,255,.9);outline-offset:2px;border-radius:6px;z-index:2}
.ntd.dg{cursor:grabbing;outline-color:#fff}
.ntk{position:fixed;left:50%;bottom:max(16px,env(safe-area-inset-bottom));transform:translateX(-50%);z-index:5;width:min(460px,94vw);padding:10px 14px;background:var(--pn);color:var(--ink);border:1px solid var(--ln);border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.5)}
.ntk-h{display:flex;align-items:center;gap:8px;justify-content:space-between}
.ntk-r{display:flex;align-items:center;gap:10px;margin:10px 0 4px}.ntk-r input{flex:1;accent-color:var(--ac)}.ntk-r b{min-width:46px;text-align:right}
.ntk-a{display:flex;gap:8px;justify-content:flex-end;margin-top:10px}
.ntk.min .ntk-b{display:none}.ntk.min{width:auto}
.ntk{transition:opacity .15s}.ntk.fade{opacity:.18;pointer-events:none}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
.cxb{display:inline-flex;align-items:center;justify-content:center;height:32px;min-width:44px;padding:0 13px;border-radius:99px;border:1px solid var(--ln);background:var(--pn);font-size:13px;font-weight:500}
.cxb:hover{border-color:var(--mu)}.cxb.on{background:var(--ac2);color:var(--ac);border-color:var(--ac);font-weight:700}
.cxa{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:6px 12px;align-items:center;padding:10px 4px;border-top:1px solid var(--ln)}.cxa:first-child{border-top:0}
.cxh{max-height:520px;overflow:auto;border-radius:12px}
.cxr{display:grid;grid-template-columns:84px minmax(0,1fr);gap:2px 10px;padding:8px 6px;border-top:1px solid var(--ln)}.cxr:first-child{border-top:0}
.cxr .tm{color:var(--mu);font-size:12px;font-variant-numeric:tabular-nums;padding-top:2px}.cxr .tx{white-space:pre-wrap;word-break:break-word}
.cxr.me{background:color-mix(in srgb,var(--ac) 7%,transparent);border-radius:8px}
</style></head><body>
<div id="app"></div><dialog id="dg"></dialog><div id="ts"></div>
<script>
/*__HWID_JS__*/
const $=s=>document.querySelector(s),esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=t=>t?new Date(t*1000).toLocaleString('vi-VN'):'—',now=()=>Date.now()/1000,SOON=3*3600;
const left=s=>{if(s<=0)return'đã hết hạn';const d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);return'còn '+(d?d+' ngày '+h+' giờ':h?h+' giờ '+m+' phút':m+' phút')};
const ago=t=>{const s=Math.max(0,now()-t|0);return s<60?'vừa xong':s<3600?(s/60|0)+' phút trước':s<86400?(s/3600|0)+' giờ trước':(s/86400|0)+' ngày trước'};
const shw=h=>String(h).length>14?h.slice(0,8)+'…'+h.slice(-4):h,vnd=n=>Number(n||0).toLocaleString('vi-VN')+' đ',fN=n=>Number(n||0).toLocaleString('vi-VN'),fNet=n=>(n>=0?'+':'')+fN(n);
const GL={sun:'Sun',hit:'Hit',lc79:'LC79',betvip:'BetVip',max789:'Max789',autolc:'Auto cược LC',gb68:'68GB',all:'Mọi game'},DL={1:'1 ngày',2:'2 ngày',3:'3 ngày',7:'1 tuần',14:'2 tuần',30:'1 tháng',60:'2 tháng',90:'3 tháng',180:'6 tháng',365:'1 năm'};
const ic=p=>`<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`;
const I={home:ic('<path d="M3 11 12 3l9 8M5 10v10h14V10"/>'),key:ic('<circle cx="8" cy="15" r="4"/><path d="M10.8 12.2 20 3m-4 4 3 3"/>'),plus:ic('<path d="M12 5v14M5 12h14"/>'),dev:ic('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>'),bet:ic('<path d="M3 17l6-6 4 4 8-8M14 7h7v7"/>'),rev:ic('<path d="M12 2v20M17 6H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>'),
 cp:ic('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>'),del:ic('<path d="M4 7h16M10 11v6m4-6v6M6 7l1 13h10l1-13M9 7V4h6v3"/>'),rf:ic('<path d="M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7"/>'),out:ic('<path d="M10 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h4M16 8l4 4-4 4M20 12H9"/>'),mo:ic('<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>'),th:ic('<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>'),clk:ic('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>')};
I.bell=ic('<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>');
I.pwr=ic('<path d="M12 3v9"/><path d="M6.4 6.4a8 8 0 1 0 11.2 0"/>');
I.bot=ic('<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V4M9 14h.01M15 14h.01"/>');
I.mega=ic('<path d="M3 11v2a1 1 0 0 0 1 1h2l5 4V6L6 10H4a1 1 0 0 0-1 1zM15 9a4 4 0 0 1 0 6"/>');
I.chat=ic('<path d="M21 12a8 8 0 0 1-11.6 7.1L3 21l1.9-5.4A8 8 0 1 1 21 12z"/>');
let S=null;try{S=JSON.parse(sessionStorage.getItem('as')||'null')}catch(e){}
let V='ov',KEYS=[],DAYS=[1,3,7,30,60,90],DEVO=[1,2,3,5,10,20,50],GAMES=[{id:'sun'},{id:'hit'},{id:'lc79'},{id:'betvip'},{id:'max789'},{id:'autolc'}],NEW=[],FL=new Set(),SEL=new Set(),F={t:'all',s:'new',q:''},CF={type:'user',game:'sun',days:30,dev:1,n:1,ba:0,bu:'hour'},PV=[],PF='pending',OS=null,RV=null,AC=null,ACF='all',busy=false,need=false,needTg=false,lastT=0,BT=null,BC=null,PC=[],NT=null,ND={all:false,games:[],text:'',x:50,y:20,size:28,dur:300,cn:5,cu:'m',pos:false,bad:false};
const isM=()=>S&&S.role==='main',can=p=>!!S&&(S.role==='main'||(S.perms||[]).includes(p)),sleep=ms=>new Promise(r=>setTimeout(r,ms));
function toast(m,bad){const e=document.createElement('div');if(bad)e.className='e';e.textContent=m;$('#ts').appendChild(e);setTimeout(()=>e.remove(),2600)}
function ask(msg,ok){return new Promise(r=>{const d=$('#dg');d.innerHTML=`<div class="di"><p style="margin:0">${esc(msg)}</p><div class="da"><button class="gh" data-x="no">Hủy</button><button class="pr" data-x="ok">${esc(ok||'Xác nhận')}</button></div></div>`;d.onclose=null;d.dataset.ask=1;d.dataset.k='';d._r=r;d.showModal()})}
$('#dg').addEventListener('click',e=>{const d=$('#dg'),x=e.target.dataset&&e.target.dataset.x;if(d.dataset.ask&&x){d.dataset.ask='';d.close();d._r(x==='ok')}else if(e.target===d){const w=d.dataset.ask;d.close();if(w){d.dataset.ask='';d._r(false)}}});
const _hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join(''),_sha=async m=>_hex(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(m)));
async function _hmac(k,m){const e=new TextEncoder(),ck=await crypto.subtle.importKey('raw',e.encode(k),{name:'HMAC',hash:'SHA-256'},false,['sign']);return _hex(await crypto.subtle.sign('HMAC',ck,e.encode(m)))}
async function api(p,body){
  const s0=S,o={headers:Object.assign({'Content-Type':'application/json'},HWID_HDR)};
  if(s0)o.headers['X-Admin-Token']=s0.token;
  if(body!==undefined){o.method='POST';o.body=JSON.stringify(body)}
  if(s0&&s0.sk){try{const u=new URL(p,location.origin),ts=String(Math.floor(Date.now()/1000)),nn=_hex(crypto.getRandomValues(new Uint8Array(16)));o.headers['X-Ts']=ts;o.headers['X-Nonce']=nn;o.headers['X-Sig']=await _hmac(s0.sk,[(o.method||'GET'),u.pathname+u.search,ts,nn,await _sha(o.body||'')].join('\n'))}catch(e){return{ok:false,loi:'Trình duyệt không hỗ trợ ký request (cần HTTPS).'}}}
  let r,j={};try{r=await fetch(p.indexOf('/api/admin')===0?ADMX+p.slice(10):p,o);j=await r.json()}catch(e){j={ok:false,loi:'Không kết nối được server'}}
  if(r&&r.status===401&&S){S=null;sessionStorage.removeItem('as');login0('Phiên đã hết hạn hoặc thiết bị đã bị gỡ khỏi key — nhập key lại.')}
  return j}
/* ── đăng nhập ── */
function res(c,t,d){$('#res').innerHTML=t?`<div class="rs ${c}"><b>${esc(t)}</b>${d?`<div class="mu s">${esc(d)}</div>`:''}</div>`:''}
function login0(msg){need=false;needTg=false;$('#app').innerHTML=`<div class="lo"><div class="lg" style="padding:0"><i>${I.key}</i>SUNVIW Console</div><h1>Đăng nhập quản trị</h1><div class="mu">Một ô duy nhất — hệ thống tự nhận admin chính, admin phụ hay key không hợp lệ.</div>
<input class="in" id="k" type="password" autocomplete="off" spellcheck="false" placeholder="Dán key hoặc mật khẩu admin" autofocus>
<input class="in" id="un" maxlength="20" placeholder="Username cho key admin phụ mới (vd: Dark)" hidden><input class="in" id="tg" inputmode="numeric" maxlength="15" placeholder="Chat ID Telegram của bạn (gõ /id trong bot để lấy)" hidden><button class="pr" id="go">Vào console</button><div id="res"></div></div>`;if(msg)res('warn',msg)}
async function login(){
  if(busy)return;const k=$('#k').value.trim();if(!k)return res('bad','Chưa nhập key','Dán key vào ô rồi bấm Vào.');
  busy=true;const b=$('#go');b.disabled=true;const body={key:k};if(need)body.username=$('#un').value.trim();if(needTg)body.tg=$('#tg').value.trim();
  const j=await api('/api/admin/login',body);busy=false;b.disabled=false;
  if(j.ok){res('good',j.role==='main'?'Admin chính':'Admin phụ · '+j.name,j.role==='sub'?'Thiết bị gắn key: '+j.dev+'/'+j.max_dev:'');await sleep(400);S={token:j.token,sk:j.sk,role:j.role,name:j.name,perms:j.perms||[]};sessionStorage.setItem('as',JSON.stringify(S));return boot()}
  if(j.need_username||j.need_tg){need=!!j.need_username;needTg=!!j.need_tg;$('#un').hidden=!need;$('#tg').hidden=!needTg;(need?$('#un'):$('#tg')).focus();return res('warn',need?'Key admin phụ mới':'Cần Chat ID Telegram',j.loi)}
  if(j.dev_locked)return res('bad','Key đã đủ số thiết bị',j.loi);
  res(j.kind==='user'?'warn':'bad',{user:'Đây là key người dùng',none:'Không tìm thấy key',locked:'Tạm khóa do nhập sai nhiều lần'}[j.kind]||'Không vào được',j.loi||'')}
/* ── dữ liệu ── */
async function boot(){shell();await loadKeys();if(can('devices'))loadPv();if(can('offserver'))loadOs();if(can('revenue'))loadRv();if(can('autocuoc'))loadAc();if(can('notice'))loadNt();if(can('botcfg'))loadBt();if(can('broadcast'))loadBc()}
async function loadKeys(){const j=await api('/api/admin/keys');if(!S)return;if(j.ok){if(j.my_perms&&JSON.stringify(j.my_perms)!==JSON.stringify(S.perms||[])){S.perms=j.my_perms;try{sessionStorage.setItem('as',JSON.stringify(S))}catch(e){}shell()}PC=j.perm_catalog||PC;KEYS=j.keys;lastT=now();DAYS=j.ngay||DAYS;DEVO=j.so_tb||DEVO;GAMES=j.games||GAMES;const h=new Set(KEYS.map(r=>r.key));SEL=new Set([...SEL].filter(k=>h.has(k)))}paint()}
async function loadPv(){const j=await api('/api/admin/panel');if(S&&j.ok){PV=j.devices;paint()}}
async function loadOs(){const j=await api('/api/admin/offserver');if(S&&j.ok){OS=j;paint()}}
async function loadRv(){const j=await api('/api/admin/revenue');if(S&&j.ok){RV=j;RV._t=now();paint()}}
async function loadAc(){const j=await api('/api/admin/cuocstatus');if(S&&j.ok){AC=j;paint();const d=$('#dg');if(d.open&&d.querySelector('.acm')&&d.dataset.acid)openAc(d.dataset.acid,1)}}
/* ── helpers key ── */
const lf=r=>r.kich_hoat===false?r.con_lai:Math.max(0,r.het_han-now());
const stt=r=>r.kich_hoat===false?['wait','Chờ kích hoạt']:lf(r)<=0?['ex','Hết hạn']:lf(r)<SOON?['soon','Sắp hết']:['ok','Còn hạn'];
const gb=r=>r.loai==='user'?`<span class="bd g g-${esc(r.game)}">${esc(GL[r.game]||r.game)}</span>`:`<span class="bd">Admin phụ</span>`;
function vis(){const q=F.q.toLowerCase();let a=KEYS.filter(r=>{const s=stt(r)[0],t=F.t;
  const m=t==='all'||(t==='live'?s!=='ex':t==='soon'?s==='soon':t==='exp'?s==='ex':t==='wait'?s==='wait':t==='user'||t==='sub'?r.loai===t:r.loai==='user'&&(r.game===t||r.game==='all'));
  return m&&(!q||[r.key,r.nguoi_tao,r.ghi_chu,r.dung_boi,r.ip_cuoi].join(' ').toLowerCase().includes(q))});
  return a.sort(F.s==='soon'?(x,y)=>lf(x)-lf(y):F.s==='used'?(x,y)=>(y.dung_luc||0)-(x.dung_luc||0):(x,y)=>(y.tao_luc||0)-(x.tao_luc||0))}
function row(r){const[s,l]=stt(r),tot=(r.gio?r.gio*3600:(r.ngay||1)*86400)+(r.cong_gio||0),p=Math.min(100,lf(r)/tot*100);
 const tm=r.kich_hoat===false?`<div class="ga"><i style="width:100%"></i></div><span class="s mu">Gói ${r.gio?r.gio+' giờ':(DL[r.ngay]||r.ngay+' ngày')} · tính hạn từ lần dùng đầu</span>`:`<div class="ga"><i class="${s==='ok'?'':s}" style="width:${p}%"></i></div><span class="s" data-l="${r.het_han}">${esc(left(lf(r)))}</span> <span class="s mu">· ${esc(fmt(r.het_han))}</span>`;
 return `<div class="rw${FL.has(r.key)?' fl':''}"><input type="checkbox" data-sel="${esc(r.key)}"${SEL.has(r.key)?' checked':''} aria-label="Chọn key">
 <div><div class="kc"><span class="mono">${esc(r.key)}</span></div><div class="kc" style="margin-top:4px">${gb(r)}<span class="bd ${s}">${l}</span>${r.cong_gio?`<span class="bd ok">+${+(r.cong_gio/3600).toFixed(1)} giờ</span>`:''}</div></div>
 <div>${tm}</div><div class="s"><span class="bd">${r.so_dev}/${r.max_dev} máy</span><div class="mu">${r.dung_luc?esc(ago(r.dung_luc)):'chưa dùng'}</div></div>
 <div class="ra"><button class="pr sm" data-a="add" data-k="${esc(r.key)}" data-h="1" title="Cộng thêm 1 giờ">${I.clk} +1 giờ</button><button class="ib" data-a="open" data-k="${esc(r.key)}" aria-label="Chi tiết">${I.mo}</button></div></div>`}
function renderKeys(){const a=vis(),n=SEL.size,m=isM(),c=(f,t)=>`<button data-f="${f}" class="${F.t===f?'on':''}">${t}</button>`;
 const live=KEYS.filter(r=>stt(r)[0]!=='ex').length;
 return `<div class="tb"><input class="in q" id="fq" placeholder="Tìm key, ghi chú, người tạo…  ( / )" value="${esc(F.q)}"><select class="in" id="fs"><option value="new">Mới tạo trước</option><option value="soon"${F.s==='soon'?' selected':''}>Sắp hết hạn trước</option><option value="used"${F.s==='used'?' selected':''}>Dùng gần nhất</option></select><button class="gh" data-a="rf">${I.rf}</button><button class="gh" data-a="csv">Xuất CSV</button>${m?`<button class="gh dg" data-a="clean">${I.del} Dọn key hết hạn</button>`:''}</div>
 <div class="cp">${c('all','Tất cả '+KEYS.length)}${c('live','Còn hạn '+live)}${c('soon','Sắp hết (&lt;3 giờ)')}${c('exp','Hết hạn')}${c('wait','Chờ kích hoạt')}${GAMES.map(g=>c(g.id,esc(GL[g.id]||g.id))).join('')}${m?c('user','Key người dùng')+c('sub','Admin phụ'):''}</div>
 <div class="sb"><label><input type="checkbox" id="sa"${a.length&&a.every(r=>SEL.has(r.key))?' checked':''}> Chọn ${a.length} key đang hiện</label><span class="sp"></span>${n?`<b>${n} đã chọn</b><button class="pr sm" data-a="badd" data-h="1">${I.clk} +1 giờ</button><button class="gh" data-a="baddc">${I.clk} Cộng tùy chọn…</button><button class="gh" data-a="bcp">${I.cp}</button><button class="gh dg" data-a="bdel">${I.del} Xóa</button>`:'<span class="s">Tích chọn nhiều key để cộng giờ / xóa hàng loạt</span>'}</div>
 <div class="cd" style="padding:4px 10px">${a.length?a.map(row).join(''):`<div class="em">${KEYS.length?'Không có key khớp bộ lọc.':'Chưa có key. Sang tab Tạo key.'}</div>`}</div>`}
function openKey(k){const r=KEYS.find(x=>x.key===k);if(!r)return;const d=$('#dg'),[s,l]=stt(r);d.dataset.ask='';d.dataset.k=k;
 d.innerHTML=`<div class="di"><div class="hd"><h3 class="mono" style="word-break:break-all">${esc(r.key)}</h3><button class="ib" data-x="c">✕</button></div><div class="kc">${gb(r)}<span class="bd ${s}">${l}</span><span class="bd">${r.so_dev}/${r.max_dev} máy</span></div>
 <p class="s" style="margin:10px 0 0">${r.kich_hoat===false?'Chưa kích hoạt — hạn '+(r.gio?r.gio+' giờ':(DL[r.ngay]||r.ngay+' ngày'))+' tính từ lần dùng đầu.':'<b>'+esc(left(lf(r)))+'</b> · hết hạn '+esc(fmt(r.het_han))}${r.cong_gio?`<br><span class="okc">Đã cộng tổng ${+(r.cong_gio/3600).toFixed(1)} giờ.</span>`:''}</p>
 <p class="s mu" style="margin:4px 0 0">${isM()&&r.nguoi_tao?'Tạo bởi '+esc(r.nguoi_tao)+' · ':''}tạo ${esc(fmt(r.tao_luc))}${r.dung_boi?' · dùng bởi '+esc(r.dung_boi)+(r.tg?' · Chat ID '+esc(r.tg):''):''}${r.ghi_chu?' · “'+esc(r.ghi_chu)+'”':''}</p>
 <h4>Cộng thời gian</h4><div class="pl">${[[1,'hour','giờ'],[6,'hour','giờ'],[1,'day','ngày'],[1,'week','tuần'],[1,'month','tháng']].map(q=>`<button data-a="add" data-k="${esc(r.key)}" data-h="${q[0]}" data-u="${q[1]}">+${q[0]} ${q[2]}</button>`).join('')}<button class="pr" data-a="addc" data-k="${esc(r.key)}">Tùy chọn…</button></div>
 <h4>Thiết bị đã gắn (${r.so_dev}/${r.max_dev})</h4>${(r.thiet_bi||[]).map(t=>`<div class="dr"><span class="mono s" title="${esc(t.hw)}">${esc(shw(t.hw))}</span><span class="mu s">IP ${esc(t.ip||'?')} · dùng ${esc(ago(t.gan_nhat))}</span><button class="gh dg" data-a="rd" data-k="${esc(r.key)}" data-w="${esc(t.hw)}">Gỡ</button></div>`).join('')||'<div class="s mu">Chưa có thiết bị.</div>'}
 ${isM()&&r.loai==='sub'?pmBox(r):''}<div class="da" style="justify-content:flex-start;flex-wrap:wrap"><button class="gh" data-a="cp" data-v="${esc(r.key)}">${I.cp} Sao chép</button>${r.so_dev?`<button class="gh" data-a="rs" data-k="${esc(r.key)}">Reset thiết bị</button>`:''}<button class="gh dg" data-a="del" data-k="${esc(r.key)}">${I.del} Xóa key</button></div></div>`;
 if(!d.open)d.showModal()}
/* ── view ── */
function vOv(){const live=KEYS.filter(r=>stt(r)[0]!=='ex').length,soon=KEYS.filter(r=>stt(r)[0]==='soon').sort((a,b)=>lf(a)-lf(b)),pend=PV.filter(x=>x.trang_thai==='pending').length,dv=KEYS.reduce((n,r)=>n+r.so_dev,0);
 const by=g=>KEYS.filter(r=>r.loai==='user'&&r.game===g).length;
 return `<div class="gd"><div class="st"><b>${live}</b><span>Key còn hạn / ${KEYS.length}</span></div><div class="st"><b class="${soon.length?'noc':''}">${soon.length}</b><span>Sắp hết hạn (&lt;3 giờ)</span></div><div class="st"><b>${dv}</b><span>Thiết bị đang gắn</span></div>${can('devices')?`<div class="st"><b class="${pend?'noc':''}">${pend}</b><span>Thiết bị chờ duyệt</span></div>`:''}</div>
 <div class="cd"><div class="hd"><h2>Cần gia hạn ngay</h2>${soon.length?`<button class="pr sm" data-a="allsoon">${I.clk} +1 giờ cho cả ${soon.length} key</button>`:''}</div>${soon.length?soon.slice(0,8).map(row).join(''):'<div class="em">Không có key nào sắp hết hạn.</div>'}</div>
 ${can('offserver')&&OS&&OS.any?`<div class="cd" style="border-color:var(--no)"><div class="hd"><h2><span class="osd off"></span> Đang OFF SERVER: ${OS.tables.filter(r=>r.off).map(r=>esc(r.ten)).join(' · ')}</h2><button class="gh" data-a="osgo">Quản lý</button></div><div class="s mu">Tool ngoài dùng các bàn này đang không lấy được dự đoán.</div></div>`:''}
 <div class="cd"><h2>Key theo game</h2><div class="pl">${GAMES.map(g=>`<span class="bd g g-${esc(g.id)}" style="height:30px;padding:0 12px;font-size:13px">${esc(GL[g.id]||g.id)} · ${by(g.id)}</span>`).join('')}</div></div>
 ${can('revenue')&&RV?`<div class="cd"><h2>Doanh thu bot Tele</h2><div class="gd" style="margin:0">${[['ngay','Hôm nay'],['tuan','Tuần này'],['thang','30 ngày']].map(([k,t])=>`<div class="st"><b style="font-size:21px">${vnd(RV.doanh_thu[k].tong)}</b><span>${t} · ${RV.doanh_thu[k].so_key} key</span></div>`).join('')}</div></div>`:''}`}
function vMk(){const m=isM(),pb=(id,arr,cur,lab)=>`<div class="pl" id="${id}">${arr.map(v=>`<button data-c="${id}" data-v="${esc(v)}" class="${v==cur?'on':''}">${esc(lab(v))}</button>`).join('')}</div>`;
 return `<div class="cd"><h2>Tạo key mới</h2>${m?`<div class="lb">Loại key</div>${pb('type',['user','sub'],CF.type,v=>v==='user'?'Key người dùng':'Key admin phụ')}`:''}
 ${CF.type==='user'?`<div class="lb">Game <span class="mu s">— mỗi key chỉ dùng cho 1 game</span></div>${pb('game',GAMES.map(g=>g.id),CF.game,v=>GL[v]||v)}`:''}
 <div class="lb">Thời hạn <span class="mu s">— tính từ lần dùng đầu tiên</span></div>${pb('days',DAYS,CF.days,v=>DL[v]||v+' ngày')}
 <div class="lb">Tặng thêm thời gian <span class="mu s">— cộng vào hạn khi key được kích hoạt</span></div><div class="tb" style="margin:0"><input class="in" id="cba" type="number" min="0" max="99999" value="${CF.ba}" style="width:110px"><select class="in" id="cbu">${Object.keys(UL).map(u=>`<option value="${u}"${CF.bu===u?' selected':''}>${UL[u]}</option>`).join('')}</select><span class="s mu" id="cbp" style="align-self:center">${CF.ba>0?'= '+norm(CF.ba*UN[CF.bu]):'Không tặng thêm'}</span></div>
 <div class="lb">Số thiết bị tối đa</div>${pb('dev',DEVO,CF.dev,v=>v+' máy')}
 <div class="tb" style="margin-top:16px"><div class="pl" style="align-items:center"><button class="ib" data-a="n" data-v="-1">−</button><b id="cn" style="min-width:28px;text-align:center">${CF.n}</b><button class="ib" data-a="n" data-v="1">+</button></div><input class="in q" id="cnote" maxlength="40" placeholder="Ghi chú (vd: khách A)"><button class="pr" data-a="mk">Tạo ${CF.n} key</button></div>
 ${NEW.length?`<div class="nk">${NEW.map(k=>`<div><span class="mono">${esc(k)}</span><button class="gh" data-a="cp" data-v="${esc(k)}">${I.cp}</button></div>`).join('')}<div><span class="mu">Cả ${NEW.length} key</span><button class="gh" data-a="cp" data-v="${esc(NEW.join('\n'))}">${I.cp} Sao chép hết</button></div></div>`:''}</div>`}
function pvRow(x){const st=x.trang_thai,bl={pending:'Chờ duyệt',approved:'Đã duyệt',denied:'Từ chối',banned:'Bị ban'}[st]||st,h=esc(x.hw),b=(a,t,c)=>`<button class="${c||'gh'}" data-a="${a}" data-w="${h}">${t}</button>`;
 const act=st==='banned'?b('pu','Bỏ ban'):(st!=='approved'?b('pa','Duyệt','pr sm'):'')+(st==='pending'?b('pd','Từ chối','gh dg'):b('pr','Gỡ quyền','gh dg'))+b('pb','Ban','gh dg');
 return `<div class="rw" style="grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) auto"><div><span class="mono s">${esc(shw(x.hw))}</span> <span class="bd ${st==='approved'?'ok':st==='pending'?'wait':'ex'}">${bl}</span><div class="s mu">${esc((x.ua||'').slice(0,40))} · IP ${esc(x.ip||'?')}</div></div><div class="s"><div>Gửi ${esc(fmt(x.lan_dau))}</div><div class="mu">Thấy ${esc(ago(x.gan_nhat))}</div></div><div class="ra">${act}</div></div>`}
function vPv(){const cnt=s=>PV.filter(x=>x.trang_thai===s).length,rows=PV.filter(x=>PF==='all'||x.trang_thai===PF),p=cnt('pending');
 return `<div class="cd"><div class="hd"><h2>Duyệt thiết bị vào panel HTML</h2>${p?`<button class="pr sm" data-a="pall">Duyệt cả ${p} máy chờ</button>`:''}<button class="gh" data-a="pvrf">${I.rf}</button></div><div class="cp">${['pending','approved','denied','banned','all'].map(f=>`<button data-pf="${f}" class="${PF===f?'on':''}">${{pending:'Chờ duyệt',approved:'Đã duyệt',denied:'Từ chối',banned:'Danh sách đen',all:'Tất cả'}[f]} ${f==='all'?PV.length:cnt(f)}</button>`).join('')}</div>${rows.length?rows.map(pvRow).join(''):'<div class="em">Không có thiết bị ở mục này.</div>'}</div>`}
const ACL={running:'Đang cược',paused:'Pause',hold:'Tạm dừng',ready:'Sẵn sàng',stopped:'Đã dừng',target:'Đạt mục tiêu số dư',floor:'Chạm sàn số dư',trail:'Chốt lời đuổi',tp:'Chốt lãi bàn',sl:'Cắt lỗ bàn',limit:'Hết giới hạn',nofund:'Hết số dư',wd_stop:'Đã rút',error:'Lỗi',restart:'Cần đăng nhập',expired:'Key hết hạn',none:'Chưa có phiên'};
const acOn=a=>{const o=(a.bans||[]).filter(b=>b.alive);return o.length?o.map(b=>`<span class="bd ok">${esc(b.short)}</span>`).join(' '):'<span class="mu s">Chưa bật bàn nào</span>'};
function vAc(){const all=(AC&&AC.accounts)||[],run=all.filter(s=>s.alive),rows=ACF==='run'?run:ACF==='stop'?all.filter(s=>!s.alive):all,tn=all.reduce((n,s)=>n+s.net,0);
 return `<div class="gd"><div class="st"><b>${all.length}</b><span>Tài khoản</span></div><div class="st"><b>${run.length}</b><span>Đang bật cược</span></div><div class="st"><b>${fN(all.reduce((n,s)=>n+s.balance,0))}</b><span>Tổng số dư</span></div><div class="st"><b class="${tn>=0?'okc':'noc'}">${fNet(tn)}</b><span>Tổng lãi / lỗ</span></div></div>
 <div class="cd"><div class="hd"><h2>Auto cược LC79</h2><button class="gh" data-a="acrf">${I.rf}</button></div><div class="cp">${[['all','Tất cả'],['run','Đang cược'],['stop','Đã dừng']].map(([f,t])=>`<button data-acf="${f}" class="${ACF===f?'on':''}">${t}</button>`).join('')}</div>
 ${rows.length?`<div class="tw"><table><thead><tr><th>Tài khoản</th><th>Bàn đang bật cược</th><th>Trạng thái</th><th class="r">Số dư</th><th class="r">Lãi / lỗ</th><th class="r">Thắng / thua</th></tr></thead><tbody>${rows.map(s=>`<tr data-id="${esc(s.id)}"><td><b>${esc(s.nick||s.username)}</b><div class="s mu">@${esc(s.username)}</div></td><td>${acOn(s)}</td><td><span class="bd ${s.alive?'ok':'ex'}">${esc(ACL[s.status]||s.status)}</span></td><td class="r">${fN(s.balance)}</td><td class="r ${s.net>=0?'okc':'noc'}"><b>${fNet(s.net)}</b></td><td class="r">${s.wins} / ${s.losses}</td></tr>`).join('')}</tbody></table></div>`:`<div class="em">${AC&&!AC.bat?'Auto cược đang tắt.':'Chưa có tài khoản nào.'}</div>`}</div>`}
function openAc(id,keep){const s=((AC&&AC.accounts)||[]).find(x=>x.id===id);if(!s)return;const d=$('#dg'),sc=keep?[d.scrollTop,(d.querySelector('.di')||{}).scrollTop||0]:null;d.dataset.ask='';d.dataset.k='';d.dataset.acid=id;
 const c=(v,l,k)=>`<div class="st"><b style="font-size:19px" class="${k||''}">${v}</b><span>${l}</span></div>`,bs=s.bans||[],
 tbRow=b=>`<div class="rw" style="grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr) minmax(0,1.4fr) auto"><div><b>${esc(b.ban)}</b></div><div><span class="bd ${b.alive?'ok':'ex'}">${esc(ACL[b.status]||b.status)}</span>${b.alive?` <span class="s mu">cược ${fN(b.current_bet)}</span>`:''}</div><div class="s">${b.co_phien?`<span class="${b.net>=0?'okc':'noc'}">${fNet(b.net)}</span> · ${b.wins} thắng / ${b.losses} thua`:'<span class="mu">Chưa có phiên</span>'}</div><div class="ra">${b.alive?`<button class="gh dg sm" data-a="acs" data-v="${esc(s.id)}" data-t="${esc(b.table)}">Dừng ${esc(b.short)}</button>`:''}</div></div>`,
 sec=b=>b.co_phien?`<h4>Chiến thuật · ${esc(b.ban)}</h4><div><b>${esc(b.ten)}</b></div><ul class="s" style="margin:6px 0;padding-left:18px">${(b.chien_thuat||[]).map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:'';
 d.innerHTML=`<div class="di acm"><div class="hd"><h3>${esc(s.nick||s.username)}</h3><span class="bd ${s.alive?'ok':'ex'}">${esc(ACL[s.status]||s.status)}</span><button class="ib" data-x="c">✕</button></div><div class="s mu">@${esc(s.username)} · key ${esc(acKey(s.owner))}</div>
 <div class="gd" style="margin-top:12px">${c(fN(s.balance),'Số dư')}${c(fNet(s.net),'Lãi / lỗ',s.net>=0?'okc':'noc')}${c(s.wins+' / '+s.losses,'Thắng / thua')}${c(fN(s.total_bet),'Tổng đã cược')}</div>
 <h4>Đang bật cược</h4><div style="margin:2px 0 8px">${acOn(s)}</div>${bs.map(tbRow).join('')}${s.muc_tieu?`<div class="s mu" style="margin-top:6px">${esc(s.muc_tieu)}</div>`:''}
 ${bs.map(sec).join('')}
 <div class="da" style="justify-content:flex-start">${s.alive?`<button class="gh dg" data-a="acs" data-v="${esc(s.id)}" data-t="all">Dừng tất cả bàn</button>`:''}<button class="gh dg" data-a="acx" data-v="${esc(s.id)}">Xóa tài khoản</button></div></div>`;
 if(!d.open)d.showModal();if(sc){d.scrollTop=sc[0];const i=d.querySelector('.di');if(i)i.scrollTop=sc[1]}}
function vRv(){if(!RV)return'<div class="em">Đang tải…</div>';const W=[['ngay','Hôm nay','từ 00:00 hôm nay · qua 00:00 là về 0'],['tuan','Tuần này','từ 00:00 thứ Hai · sang thứ Hai mới là về 0'],['thang','1 tháng','30 ngày gần nhất']];
 return `<div class="gd">${W.map(([k,t,sub])=>`<div class="st"><b style="font-size:23px">${vnd(RV.doanh_thu[k].tong)}</b><span>${t} · ${RV.doanh_thu[k].so_key} key<br>${sub}</span></div>`).join('')}</div>
 <div class="cd"><div class="hd"><h2>Theo game</h2><button class="gh" data-a="rvrf">${I.rf}</button></div>${W.map(([k,t])=>{const o=RV.doanh_thu[k];return `<p style="margin:6px 0"><b>${t}:</b> ${Object.keys(o.game).filter(g=>g!=='all'||o.game[g].so_key).map(g=>`<span class="bd g g-${esc(g)}">${esc(GL[g]||g)}</span> ${vnd(o.game[g].tien)} <span class="mu s">(${o.game[g].so_key} key)</span>`).join(' &nbsp; ')}</p>`}).join('')}<div class="s mu" style="margin-top:8px">Chỉ tính key khách <b>mua qua bot Telegram</b> (đúng số tiền khách trả sau ưu đãi). Key tạo ở panel và key tặng (gifcode) không tính vào doanh thu.</div></div>${vSales()}`}
/* ── thông báo tới tool (CHỈ admin chính; server kiểm lại mọi request) ── */
const NTP=[[30,'30 giây'],[60,'1 phút'],[300,'5 phút'],[900,'15 phút'],[3600,'1 giờ'],[21600,'6 giờ'],[86400,'1 ngày']],NTUN=[['s','giây',1],['m','phút',60],['h','giờ',3600],['d','ngày',86400]];
const ntFmt=s=>{s=Math.max(0,Math.round(s));const d=s/86400|0,h=s%86400/3600|0,m=s%3600/60|0,x=s%60,p=[];if(d)p.push(d+' ngày');if(h)p.push(h+' giờ');if(m)p.push(m+' phút');if(x||!p.length)p.push(x+' giây');return p.slice(0,2).join(' ')};
const ntCfg=()=>(NT&&NT.cfg)||{games:GAMES.map(g=>({id:g.id})),text_max:300,size:[12,96,28],dur:[5,2592000]};
const ntPosTxt=()=>'Vị trí: ngang '+Math.round(ND.x)+'% · dọc '+Math.round(ND.y)+'%'+(ND.pos?'':' (mặc định — bấm khung phía trên để chọn)');
async function loadNt(){const j=await api('/api/admin/notice');if(S&&j.ok){j.items.forEach(x=>x.xl=now()+x.con_lai);NT=j;paint()}}
function ntSyncCustom(){for(const u of [...NTUN].reverse()){if(ND.dur%u[2]===0){ND.cn=ND.dur/u[2];ND.cu=u[0];return}}}
function ntForm(){const c=ntCfg(),sel=ND.all?'TẤT CẢ game':ND.games.length?ND.games.map(g=>GL[g]||g).join(', '):'chưa chọn game';
  const pill=(on,a,v,t)=>`<button type="button" class="${on?'on':''}" data-a="${a}" data-v="${esc(v)}">${esc(t)}</button>`;
  return `<div class="cd"><h2>Gửi thông báo tới tool</h2>
  <div class="lb" style="margin-top:0">Game nhận thông báo <span class="mu s">— chỉ tool của game được chọn mới hiện</span></div>
  <div class="pl">${pill(ND.all,'ntg','all','Tất cả game')}${c.games.map(g=>pill(!ND.all&&ND.games.includes(g.id),'ntg',g.id,GL[g.id]||g.id)).join('')}</div>
  <div class="s mu" style="margin-top:6px">Sẽ gửi tới: <b>${esc(sel)}</b></div>
  <div class="lb">Nội dung</div>
  <textarea class="in" id="ntx" rows="3" maxlength="${c.text_max}" placeholder="Nhập nội dung thông báo…" style="width:100%;height:auto;padding:10px 12px;resize:vertical;line-height:1.45">${esc(ND.text)}</textarea>
  <div class="s mu" id="ntc" style="text-align:right">${ND.text.length}/${c.text_max}</div>
  <div class="lb">Vị trí hiện chữ &amp; cỡ chữ</div>
  <button class="ntv" id="ntv" type="button" data-a="ntpos" aria-label="Chọn vị trí hiện chữ"><span class="ntvt" id="ntvt"></span></button>
  <div class="tb" style="margin:10px 0 0;align-items:center"><button class="pr sm" type="button" data-a="ntpos">Chọn vị trí trên giao diện tool</button><span class="s mu" id="ntps">${esc(ntPosTxt())}</span></div>
  <div class="s mu" style="margin-top:4px">Bấm vào khung (hoặc nút) → hiện toàn giao diện tool → kéo chữ tới chỗ muốn. Khung này thu nhỏ đúng tỉ lệ màn hình.</div>
  <div class="tb" style="margin:10px 0 0;align-items:center"><span class="s">Cỡ chữ</span><input type="range" id="nts" min="${c.size[0]}" max="${c.size[1]}" step="1" value="${ND.size}" style="flex:1 1 180px;accent-color:var(--ac)"><b id="ntsv" style="min-width:48px">${ND.size}px</b></div>
  <div class="lb">Giữ thông báo trong <span class="mu s">— tính từ lúc bấm gửi</span></div>
  <div class="pl">${NTP.map(([v,t])=>pill(ND.dur===v,'ntd',v,t)).join('')}</div>
  <div class="tb" style="margin:10px 0 0;align-items:center"><span class="s">Hoặc tự nhập</span><input class="in" id="ntn" type="number" min="1" step="1" value="${ND.cn}" style="width:96px"><select class="in" id="ntu">${NTUN.map(u=>`<option value="${u[0]}"${ND.cu===u[0]?' selected':''}>${u[1]}</option>`).join('')}</select><span class="s mu" id="ntdp">= ${esc(ntFmt(ND.dur))}</span></div>
  <div class="da" style="justify-content:flex-start"><button class="pr" type="button" data-a="ntsend">${I.bell} Gửi thông báo</button></div></div>`}
function ntRow(x){const gs=x.games.map(g=>g==='all'?'<span class="bd ok">Tất cả game</span>':`<span class="bd g g-${esc(g)}">${esc(GL[g]||g)}</span>`).join(' ');
  return `<div class="rw" style="grid-template-columns:minmax(0,1fr) auto"><div><div class="kc">${gs}<span class="bd wait" data-nx="${x.xl}">còn ${esc(ntFmt(x.xl-now()))}</span></div><div style="margin:6px 0 2px;white-space:pre-wrap;overflow-wrap:anywhere">${esc(x.text)}</div><div class="s mu">Vị trí ${Math.round(x.x)}% / ${Math.round(x.y)}% · cỡ ${x.size}px · gửi ${esc(fmt(x.t))}</div></div><div class="ra"><button class="gh dg" type="button" data-a="ntdel" data-v="${esc(x.id)}">${I.del} Gỡ</button></div></div>`}
function ntListHtml(){if(!NT)return'<div class="cd"><div class="em">Đang tải…</div></div>';const a=NT.items;
  return `<div class="cd"><div class="hd"><h2>Đang hiển thị trên tool (${a.length})</h2>${a.length?`<button class="gh dg" type="button" data-a="ntclr">${I.del} Gỡ tất cả</button>`:''}<button class="gh" type="button" data-a="ntrf">${I.rf}</button></div>${a.length?a.map(ntRow).join(''):'<div class="em">Chưa có thông báo nào đang chạy.</div>'}</div>`}
function vNt(){return `<div id="ntf">${ntForm()}</div><div id="ntl">${ntListHtml()}</div>`}
function ntList(){const e=$('#ntl');if(e)e.innerHTML=ntListHtml()}
function ntFormPaint(){const f=$('#ntf');if(f){f.innerHTML=ntForm();ntPrev()}}
/* đặt TÂM phần tử tại (x%, y%) của khung nhìn, kẹp cho nằm trọn trong màn hình; trả về vị trí thực tế (%) — tool dùng đúng công thức này */
function ntPlace(el,x,y){el.style.left='0px';el.style.top='0px';const r=el.getBoundingClientRect(),W=innerWidth,H=innerHeight,hw=r.width/2+4,hh=r.height/2+4,
  cx=Math.min(Math.max(W*x/100,hw),Math.max(hw,W-hw)),cy=Math.min(Math.max(H*y/100,hh),Math.max(hh,H-hh));
  el.style.left=Math.round(cx-r.width/2)+'px';el.style.top=Math.round(cy-r.height/2)+'px';return{x:+(cx/W*100).toFixed(2),y:+(cy/H*100).toFixed(2)}}
function ntPrev(){const f=$('#ntv'),t=$('#ntvt');if(!f||!t)return;
  const asp=innerWidth/innerHeight,pw=Math.max(120,(f.parentElement.clientWidth||320)-36),w=Math.max(120,Math.min(pw,560,300*asp)),k=w/innerWidth;   // khung = màn hình admin thu nhỏ, giữ đúng tỉ lệ
  f.style.width=w.toFixed(1)+'px';f.style.height=(w/asp).toFixed(1)+'px';
  t.textContent=ND.text||'Nội dung thông báo';t.classList.toggle('ph',!ND.text);t.style.fontSize=Math.max(5,ND.size*k).toFixed(1)+'px';
  t.style.left='0px';t.style.top='0px';const r=t.getBoundingClientRect(),fw=f.clientWidth,fh=f.clientHeight,hw=r.width/2+2,hh=r.height/2+2,
  cx=Math.min(Math.max(fw*ND.x/100,hw),Math.max(hw,fw-hw)),cy=Math.min(Math.max(fh*ND.y/100,hh),Math.max(hh,fh-hh));
  t.style.left=(cx-r.width/2)+'px';t.style.top=(cy-r.height/2)+'px'}
function ntCustom(){const n=+($('#ntn')||{}).value,u=NTUN.find(x=>x[0]===($('#ntu')||{}).value)||NTUN[1],s=n*u[2],c=ntCfg().dur,e=$('#ntdp');ND.cn=n;ND.cu=u[0];
  if(!(Number.isInteger(n)&&n>0&&s>=c[0]&&s<=c[1])){ND.bad=true;if(e)e.innerHTML='<span class="noc">Từ '+ntFmt(c[0])+' đến '+ntFmt(c[1])+'</span>';return}
  ND.bad=false;ND.dur=s;if(e)e.textContent='= '+ntFmt(s);document.querySelectorAll('[data-a="ntd"]').forEach(b=>b.classList.toggle('on',+b.dataset.v===ND.dur))}
/* ── chọn vị trí: màn hình toàn tool, kéo chữ tới chỗ muốn ── */
let NTB=null;
function ntPickInfo(){const e=$('#ntpr');if(e)e.textContent='Ngang '+Math.round(ND.x)+'% · Dọc '+Math.round(ND.y)+'% · Cỡ chữ '+ND.size+'px'}
function ntPickPaint(){const d=$('#ntd');if(!d)return;d.textContent=ND.text||'Nội dung thông báo';d.classList.toggle('ph',!ND.text);d.style.fontSize=ND.size+'px';const p=ntPlace(d,ND.x,ND.y);ND.x=p.x;ND.y=p.y;ntPickInfo()}
function ntKey(e){if(e.key==='Escape'){e.preventDefault();e.stopPropagation();ntClose(true)}}
function ntClose(cancel){const o=$('#ntp');if(!o)return;if(cancel&&NTB){ND.x=NTB.x;ND.y=NTB.y;ND.size=NTB.size;ND.pos=NTB.pos}else ND.pos=true;
  o.remove();document.body.style.overflow='';removeEventListener('keydown',ntKey,true);removeEventListener('resize',ntPickPaint);ntFormPaint()}
function ntPick(){if($('#ntp'))return;NTB={x:ND.x,y:ND.y,size:ND.size,pos:ND.pos};const c=ntCfg(),o=document.createElement('div');o.id='ntp';
  o.innerHTML=`<div class="ntm"><div class="ntm-tb">Thanh công cụ của tool</div><div class="ntm-rb">Robot</div><div class="ntm-g">MÀN HÌNH GAME</div><i class="ntm-l" style="left:50%;top:0;bottom:0;width:1px"></i><i class="ntm-l" style="top:50%;left:0;right:0;height:1px"></i></div>
  <div class="ntd" id="ntd"></div>
  <div class="ntk" id="ntk"><div class="ntk-h"><b>Kéo chữ tới vị trí muốn hiện</b><button class="ib" type="button" data-a="ntcol" aria-label="Thu gọn / mở rộng">▾</button></div><div class="ntk-b">
  <div class="ntk-r"><span class="s">Cỡ chữ</span><input type="range" id="ntps2" min="${c.size[0]}" max="${c.size[1]}" step="1" value="${ND.size}"><b id="ntps2v">${ND.size}px</b></div>
  <div class="s mu" id="ntpr"></div>
  <div class="ntk-a"><button class="gh" type="button" data-a="ntmid">Về giữa</button><button class="gh" type="button" data-a="ntno">Hủy</button><button class="pr" type="button" data-a="ntok">Xong</button></div></div></div>`;
  document.body.appendChild(o);document.body.style.overflow='hidden';addEventListener('keydown',ntKey,true);addEventListener('resize',ntPickPaint);
  const d=$('#ntd');let g=null;ntPickPaint();
  d.addEventListener('pointerdown',e=>{e.preventDefault();d.setPointerCapture(e.pointerId);const r=d.getBoundingClientRect();g={dx:e.clientX-(r.left+r.width/2),dy:e.clientY-(r.top+r.height/2)};d.classList.add('dg');$('#ntk').classList.add('fade')});
  d.addEventListener('pointermove',e=>{if(!g)return;const p=ntPlace(d,(e.clientX-g.dx)/innerWidth*100,(e.clientY-g.dy)/innerHeight*100);ND.x=p.x;ND.y=p.y;ND.pos=true;ntPickInfo()});
  const up=()=>{g=null;d.classList.remove('dg');const k=$('#ntk');if(k)k.classList.remove('fade')};d.addEventListener('pointerup',up);d.addEventListener('pointercancel',up)}
async function ntAct(b){const d=b.dataset,a=d.a,v=d.v;
  if(a==='ntg'){if(v==='all'){ND.all=!ND.all;if(ND.all)ND.games=[]}else{ND.all=false;const i=ND.games.indexOf(v);i<0?ND.games.push(v):ND.games.splice(i,1)}return ntFormPaint()}
  if(a==='ntd'){ND.dur=+v;ND.bad=false;ntSyncCustom();return ntFormPaint()}
  if(a==='ntpos')return ntPick();
  if(a==='ntok')return ntClose(false);
  if(a==='ntno')return ntClose(true);
  if(a==='ntmid'){ND.x=50;ND.y=50;ND.pos=true;return ntPickPaint()}
  if(a==='ntcol'){const k=$('#ntk');if(k)k.classList.toggle('min');return}
  if(a==='ntrf'){await loadNt();return toast('Đã làm mới')}
  if(a==='ntdel'){if(!await ask('Gỡ thông báo này khỏi màn hình tool ngay?','Gỡ'))return;const j=await api('/api/admin/notice/delete',{id:v});if(j.ok){await loadNt();toast('Đã gỡ thông báo')}else toast(j.loi||'Lỗi',1);return}
  if(a==='ntclr'){if(!await ask('Gỡ TẤT CẢ thông báo đang chạy?','Gỡ hết'))return;const j=await api('/api/admin/notice/delete',{all:true});if(j.ok){await loadNt();toast('Đã gỡ '+j.da_go+' thông báo')}else toast(j.loi||'Lỗi',1);return}
  if(a==='ntsend'){const text=ND.text.trim();
    if(!text)return toast('Chưa nhập nội dung thông báo',1);
    if(!ND.all&&!ND.games.length)return toast('Chọn ít nhất 1 game (hoặc Tất cả game)',1);
    if(ND.bad)return toast('Thời gian giữ không hợp lệ',1);
    const gs=ND.all?['all']:ND.games.slice(),names=ND.all?'TẤT CẢ game':gs.map(g=>GL[g]||g).join(', ');
    if(!await ask('Gửi thông báo tới '+names+' và giữ trong '+ntFmt(ND.dur)+'?','Gửi ngay'))return;
    b.disabled=true;const j=await api('/api/admin/notice/send',{games:gs,text,x:ND.x,y:ND.y,size:ND.size,dur:ND.dur});if(b.isConnected)b.disabled=false;
    if(j.ok){ND.text='';toast('Đã gửi thông báo tới '+names);await loadNt();ntFormPaint()}else toast(j.loi||'Lỗi',1);return}}
addEventListener('resize',()=>ntPrev());
document.addEventListener('input',e=>{const t=e.target,id=t.id;
  if(id==='ntx'){ND.text=t.value;const c=$('#ntc');if(c)c.textContent=t.value.length+'/'+ntCfg().text_max;ntPrev()}
  else if(id==='nts'){ND.size=+t.value;$('#ntsv').textContent=ND.size+'px';$('#ntps').textContent=ntPosTxt();ntPrev()}
  else if(id==='ntps2'){ND.size=+t.value;$('#ntps2v').textContent=ND.size+'px';ntPickPaint()}
  else if(id==='ntn')ntCustom()});
document.addEventListener('change',e=>{if(e.target.id==='ntu')ntCustom()});
setInterval(()=>{if(!S||V!=='nt'||!NT)return;const n=now();let gone=false;document.querySelectorAll('[data-nx]').forEach(e=>{const r=+e.dataset.nx-n;if(r<=0)gone=true;else e.textContent='còn '+ntFmt(r)});if(gone){NT.items=NT.items.filter(x=>x.xl>n);ntList()}},1000);
/* ── Off server theo từng bàn / game ── */
function osRow(r){const al=r.key==='autolc';return `<div class="rw" style="grid-template-columns:minmax(0,1fr) auto;padding:12px 4px"><div><div class="kc"><b>${esc(r.ten)}</b><span class="bd ${r.off?'ex':'ok'}">${r.off?(al?'OFF — auto cược ngừng':'OFF — tool ngoài bị chặn'):'Online'}</span></div><div class="s mu" style="margin-top:3px">${r.off?(r.luc?'Tắt '+esc(ago(r.luc))+(r.boi?' · bởi '+esc(r.boi):''):'Tắt từ cấu hình khởi động'):(al?'Tool auto cược hoạt động bình thường':'Tool có key hợp lệ lấy dự đoán bình thường')}</div></div><button class="sw${r.off?' on':''}" type="button" data-a="ost" data-v="${esc(r.key)}" aria-pressed="${r.off}" aria-label="${esc((r.off?'Bật lại ':'Tắt ')+r.ten)}"></button></div>`}
function osGame(g){const rows=OS.tables.filter(r=>r.game===g.key);
  return `<div class="cd"><div class="hd"><h2><span class="bd g g-${esc(g.key)}" style="height:28px;padding:0 12px;font-size:14px">${esc(g.ten)}</span></h2><span class="s mu">${g.off?'Cả game đang OFF':g.mot_phan?'Một phần đang OFF':'Online'}</span><button class="gh${g.off?'':' dg'}" type="button" data-a="osg" data-v="${esc(g.key)}">${g.off?'Bật lại cả game':'Tắt cả game'}</button></div>${rows.map(osRow).join('')}</div>`}
function vOs(){if(!OS)return'<div class="cd"><div class="em">Đang tải…</div></div>';
  return `<div class="cd"><div class="hd"><h2>Off server theo từng bàn</h2><button class="gh dg" type="button" data-a="osall" data-v="1">Tắt tất cả</button><button class="gh" type="button" data-a="osall" data-v="0">Bật tất cả</button></div>
  <div class="s mu" style="line-height:1.6">Bàn nào OFF thì <b>chỉ tool dùng bàn đó</b> không lấy được dự đoán (nhận lỗi 503) — các bàn còn lại chạy bình thường. Server vẫn quét dữ liệu &amp; tính dự đoán; panel của thiết bị đã duyệt và admin chính vẫn xem được. <b>Auto cược LC</b> có công tắc riêng: OFF thì tool auto cược nhận lỗi 503, phiên đang chạy không đặt cược mới (ván đang mở vẫn được chấm) và bot ngừng bán key Auto LC; auto cược cũng tự ngừng đặt cược mới khi <b>LC · MD5</b> / <b>LC · Hũ</b> OFF.</div></div>${OS.games.map(osGame).join('')}`}
async function osSet(body,msg,okMsg){if(!await ask(msg,'Xác nhận'))return;const j=await api('/api/admin/offserver',body);if(j.ok){OS=j;paint();toast(okMsg)}else toast(j.loi||'Lỗi',1)}
const TABS=[['ov','Tổng quan','home'],['keys','Key','key'],['mk','Tạo key','plus'],['pv','Thiết bị','dev','devices'],['ac','Auto cược','bet','autocuoc'],['rv','Doanh thu','rev','revenue'],['nt','Thông báo tool','bell','notice'],['cx','Chat LC79','chat','chat'],['ag','Cổng admin','dev','main'],['os','Off server','pwr','offserver'],['bt','Bot Tele','bot','botcfg'],['bc','Broadcast','mega','broadcast']];
function shell(){const m=isM(),tabs=TABS.filter(t=>!t[3]||can(t[3]));if(!tabs.some(t=>t[0]===V))V='ov';
 $('#app').innerHTML=`<div id="sh"><nav><div class="lg"><i>${I.key}</i>SUNVIW</div>${tabs.map(t=>`<button class="n${V===t[0]?' on':''}" data-v="${t[0]}">${I[t[2]]}<span>${t[1]}</span>${t[0]==='pv'?'<span class="bg" id="pvb" hidden></span>':''}</button>`).join('')}<div class="sp"></div><button class="n" data-a="th">${I.th}<span>Giao diện</span></button><button class="n" data-a="out">${I.out}<span>Đăng xuất</span></button></nav>
 <main><div class="tp"><h1 id="ttl"></h1>${can('offserver')?`<button class="gh" id="osb" type="button" data-a="osgo" aria-label="Off server theo từng bàn"><i class="osd" id="osd"></i><span class="s" id="osl">Server</span></button>`:''}<span class="ch">${m?'Admin chính':'Admin phụ · '+esc(S.name)}</span></div><div id="vw"></div></main></div>`}
function paint(){if(!$('#vw'))return;const t=TABS.find(x=>x[0]===V);$('#ttl').textContent=t?t[1]:'';
 document.querySelectorAll('nav button.n[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v===V));
 const pend=PV.filter(x=>x.trang_thai==='pending').length,pb=$('#pvb');if(pb){pb.hidden=!pend;pb.textContent=pend}
 const od=$('#osd');if(od&&OS){od.className='osd'+(OS.off?' off':OS.any?' part':'');$('#osl').textContent=OS.off?'Off: tất cả bàn':OS.any?'Off '+OS.n_off+'/'+OS.tables.length+' bàn':'Server online'}
 const f=document.activeElement,keep=f&&f.id==='fq'?f.selectionStart:-1;
 if((V==='bt'||V==='bc'||V==='cx')&&$('#vw>.keep')&&$('#vw>.keep').dataset.v===V)return;
 if(V==='nt'&&$('#ntf')){ntList();return}
 $('#vw').innerHTML=({ov:vOv,keys:renderKeys,mk:vMk,pv:vPv,ac:vAc,rv:vRv,nt:vNt,cx:vCx,ag:vAg,os:vOs,bt:vBt,bc:vBc}[V]||vOv)();FL=new Set();if(V==='nt')ntPrev();if(V==='cx')cxMount();
 if(keep>=0){const q=$('#fq');if(q){q.focus();q.setSelectionRange(keep,keep)}}}
/* ── Cổng admin: duyệt thiết bị được mở trang admin (CHỈ admin chính) ── */
let AG=null,AGL=false;
async function loadAg(){AGL=true;const j=await api('/api/admin/gate/list');AGL=false;AG=(S&&j.ok)?j:{ok:false,devices:[],loi:j.loi};if(S)paint()}
const AGS={pending:['wait','Chờ duyệt'],approved:['ok','Đã duyệt'],denied:['ex','Từ chối']};
function vAg(){if(AG===null&&!AGL)loadAg();const l=(AG&&AG.devices)||[],p=l.filter(x=>x.st==='pending').length;
 return `<div class="cd"><div class="hd"><h2>Thiết bị được mở trang admin</h2>${p?`<button class="pr sm" data-a="adgall">Duyệt cả ${p} máy chờ</button>`:''}<button class="gh" data-a="adgrf">${I.rf}</button></div>
 <div class="s mu" style="margin-bottom:10px">Ai mở đường dẫn admin cũng chỉ thấy khung "Đang chờ admin duyệt". Máy được duyệt mới nhận giao diện admin (admin phụ cũng cần máy đã duyệt mới đăng nhập được bằng key). ${AG&&AG.enabled===false?'<b class="noc">Cổng đang TẮT (SUNVIW_ADMIN_GATE=0).</b>':''}</div>
 ${AG===null?'<div class="em">Đang tải…</div>':l.length?l.map(x=>`<div class="rw" style="grid-template-columns:minmax(0,1.5fr) minmax(0,1fr) auto"><div><b>${esc(shw(x.hw||x.id))}</b> <span class="bd ${(AGS[x.st]||['',''])[0]}">${esc((AGS[x.st]||['',x.st])[1])}</span><div class="s mu">${esc((x.ua||'').slice(0,70))}</div></div><div class="s mu">IP ${esc(x.ip||'?')}<br>${x.last?ago(x.last):''}${x.dec_by?' · '+esc(x.dec_by):''}</div><div class="ra">${x.st!=='approved'?`<button class="pr sm" data-a="adgok" data-v="${esc(x.id)}">Duyệt</button>`:''}${x.st==='pending'?`<button class="gh sm" data-a="adgno" data-v="${esc(x.id)}">Từ chối</button>`:''}<button class="gh dg sm" data-a="adgrm" data-v="${esc(x.id)}">Gỡ</button></div></div>`).join(''):'<div class="em">Chưa có thiết bị nào.</div>'}</div>`}
async function agAct(b){const a=b.dataset.a,v=b.dataset.v;
 if(a==='adgrf'){await loadAg();return toast('Đã làm mới')}
 let ids,act;
 if(a==='adgall'){ids=((AG&&AG.devices)||[]).filter(x=>x.st==='pending').map(x=>x.id);act='approve'}
 else{ids=[v];act=a==='adgok'?'approve':a==='adgno'?'deny':'remove';if(act==='remove'&&!await ask('Gỡ thiết bị này? Máy đó phải xin duyệt lại mới mở được trang admin.','Gỡ'))return}
 const j=await api('/api/admin/gate/act',{ids,act});if(j.ok){await loadAg();toast('Đã xử lý '+j.n+' thiết bị')}else toast(j.loi||'Lỗi',1)}
/* ── Chat LC79 tự động (quyền chat) · nhiều tài khoản · tự động theo delay · lịch sử 500 tin ── */
let CX=null,CXH=[],CXV=-1,CXF={who:'all'},CXFILL=false,CXOFF=0,CXLOAD=false;
const cxHm=m=>String(Math.floor((m||0)/60)).padStart(2,'0')+':'+String((m||0)%60).padStart(2,'0');
const CXP=[1,2,3,5,10,20,30,60,300,600,1800,3600],cxSh=s=>s<60?s+'s':s<3600?(s/60)+'p':(s/3600)+'h';
const CXS={online:['ok','Online'],connecting:['wait','Đang nối'],login:['wait','Đăng nhập'],error:['ex','Lỗi'],off:['','Tắt'],nopw:['ex','Thiếu mật khẩu']};
function vCx(){return `<div class="keep" data-v="cx">
 <div class="cd"><div class="hd"><h2>Tài khoản chat</h2><span id="cxst" class="s mu"></span><button class="gh" data-a="cxrf" aria-label="Làm mới">${I.rf}</button></div>
  <div id="cxacc" style="max-height:440px;overflow-y:auto"><div class="em">Đang tải…</div></div>
  <div class="tb" style="margin:12px 0 0"><input class="in" id="cxu" maxlength="32" placeholder="Tài khoản LC79" autocomplete="off" spellcheck="false"><input class="in" id="cxp" type="password" maxlength="64" placeholder="Mật khẩu" autocomplete="new-password"><button class="pr" data-a="cxadd">${I.plus} Thêm tk</button></div>
  <div class="s mu" style="margin-top:6px">Tích ô bên trái tk để bật / tắt tk đó (tk bật sẽ giữ kết nối chat, tự chat và ghi lịch sử). Thêm nhiều tk để cùng nhắn.</div></div>
 <div class="cd"><div class="hd"><h2>Gửi ngay</h2><select class="in" id="cxfrom"></select></div>
  <div class="tb"><input class="in" id="cxq" maxlength="300" placeholder="Gõ nội dung rồi Enter để chat…" style="flex:1;min-width:200px" autocomplete="off"><button class="pr" data-a="cxsend">Gửi</button></div>
  <div class="s mu">Biến: <span class="mono">{gio}</span> <span class="mono">{ngay}</span> <span class="mono">{tk}</span> <span class="mono">{stt}</span> <span class="mono">{so:10-99}</span> (số ngẫu nhiên) · xoay chữ: <span class="mono">{chào|hello|hi}</span> (mỗi lần gửi chọn ngẫu nhiên 1 từ → các tin không bị trùng y hệt).</div></div>
 <div class="cd"><div class="hd"><h2>Chat tự động</h2><span id="cxauto"></span></div>
  <textarea class="in" id="cxm" rows="5" style="width:100%;height:auto;padding:10px 12px;resize:vertical" placeholder="Soạn nội dung — mỗi dòng là 1 tin nhắn…"></textarea>
  <div class="s mu" style="margin:10px 0 6px">Delay giữa các lượt chat</div>
  <div class="cp" id="cxpre">${CXP.map(s=>`<button class="cxb" data-a="cxd" data-v="${s}">${cxSh(s)}</button>`).join('')}</div>
  <div class="tb"><input class="in" id="cxdv" type="number" min="1" step="any" style="width:110px" aria-label="Delay tùy chọn"><select class="in" id="cxdu"><option value="1">giây</option><option value="60">phút</option><option value="3600">giờ</option></select><span class="s mu" style="align-self:center">hoặc tự nhập delay tùy ý (từ 1 giây)</span></div>
  <div id="cxwarn" class="s mu" style="margin:-2px 0 6px" hidden></div>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-top:6px">
   <label class="s"><span class="mu">Khi có nhiều tài khoản</span><select class="in" id="cxmode" style="${IW}"><option value="all">Mọi tk cùng chat mỗi lượt</option><option value="rotate">Mỗi lượt 1 tk (xoay vòng)</option></select></label>
   <label class="s"><span class="mu">Thứ tự tin</span><select class="in" id="cxord" style="${IW}"><option value="seq">Theo thứ tự (lặp lại)</option><option value="rand">Ngẫu nhiên (không lặp tin vừa gửi)</option></select></label>
   <label class="s"><span class="mu">Delay ngẫu nhiên tới … giây (0 = cố định)</span><input class="in" id="cxdm" type="number" min="0" max="86400" style="${IW}"></label>
   <label class="s"><span class="mu">Tự tắt sau N tin (0 = không)</span><input class="in" id="cxsn" type="number" min="0" max="100000" style="${IW}"></label>
   <label class="s"><span class="mu">Tự tắt sau N phút (0 = không)</span><input class="in" id="cxsm" type="number" min="0" max="10080" style="${IW}"></label></div>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-top:10px">
   <label class="s" style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="cxwin"> Chỉ chat trong khung giờ (giờ VN)</label>
   <label class="s"><span class="mu">Từ giờ</span><input class="in" id="cxwf" type="time" style="${IW}"></label>
   <label class="s"><span class="mu">Đến giờ</span><input class="in" id="cxwt" type="time" style="${IW}"></label>
   <label class="s"><span class="mu">Tối đa N tin / giờ (0 = không giới hạn)</span><input class="in" id="cxmh" type="number" min="0" max="3600" style="${IW}"></label></div>
  <div class="tb" style="margin-top:10px"><select class="in" id="cxpset" style="min-width:200px"></select><button class="gh" data-a="cxpl">Nạp bộ này</button><button class="gh" data-a="cxps">Lưu nội dung đang soạn thành bộ…</button><button class="gh dg" data-a="cxpd">Xóa bộ</button></div>
  <div style="display:flex;gap:18px;flex-wrap:wrap;margin-top:10px"><label class="s" style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="cxdiff"> Mỗi tk một tin khác nhau (khi cùng chat)</label><label class="s" style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="cxconn"> Giữ kết nối chat (để ghi lịch sử người khác chat)</label></div>
  <div class="da" style="justify-content:space-between"><span class="s mu">Đã bật thì chạy liên tục (kể cả khi server khởi động lại) cho tới khi bạn bấm tắt.</span><span style="display:flex;gap:8px"><button class="gh" data-a="cxsave">Lưu cấu hình</button><button class="pr" id="cxtog" data-a="cxtog">▶ BẬT tự động</button></span></div></div>
 <div class="cd"><div class="hd"><h2>Lịch sử chat</h2><span class="s mu" id="cxhn"></span><button class="gh" data-a="cxcsv">Xuất CSV</button><button class="gh dg" data-a="cxclr" id="cxclr" hidden>Xóa lịch sử</button></div>
  <div class="tb"><div class="cp" style="margin:0">${[['all','Tất cả'],['me','Của tôi'],['in','Người khác']].map(x=>`<button class="cxb${CXF.who===x[0]?' on':''}" data-a="cxw" data-v="${x[0]}">${x[1]}</button>`).join('')}</div><input class="in" id="cxfq" placeholder="Tìm trong lịch sử…" style="flex:1;min-width:160px" autocomplete="off"></div>
  <div id="cxstat" class="s mu" style="margin-bottom:8px"></div>
  <div id="cxhist" class="cxh"></div></div>
 <details class="cd" id="cxdbgw" hidden><summary><b>Gỡ lỗi (chỉ admin chính)</b> <span class="s mu">— sự kiện thô server gửi + nhật ký kết nối</span></summary><div id="cxdbg" class="s mono" style="margin-top:10px;word-break:break-all"></div></details></div>`}
function cxDyn(){if(!CX||V!=='cx'||!$('#cxacc'))return;
 const ac=CX.accs.filter(a=>a.on),on=ac.filter(a=>a.status==='online').length;
 $('#cxst').textContent=on+'/'+ac.length+' tk online · '+CX.accs.length+'/'+(CX.lim.acc||50)+' tk · phòng '+CX.room;cxHi();
 $('#cxacc').innerHTML=CX.accs.map(a=>{const s=CXS[a.status]||['',a.status];return `<div class="cxa"><input type="checkbox" data-cxon="${esc(a.id)}"${a.on?' checked':''} aria-label="Bật tài khoản"><div><div class="kc"><b>${esc(a.user)}</b>${a.nick&&a.nick!==a.user?`<span class="s mu">(${esc(a.nick)})</span>`:''}<span class="bd ${s[0]}">${s[1]}</span>${a.def?'<span class="bd">Mặc định</span>':''}</div><div class="s mu">Đã gửi ${a.sent}${a.fail?' · lỗi '+a.fail:''}${a.last?' · '+esc(ago(a.last)):''}${a.err?' · <span class="noc">'+esc(a.err)+'</span>':''}</div></div><div style="display:flex;gap:6px"><button class="gh" data-a="cxrc" data-v="${esc(a.id)}" title="Kết nối lại">${I.rf}</button>${a.def?'':`<button class="gh dg" data-a="cxdel" data-v="${esc(a.id)}" title="Xóa">${I.del}</button>`}</div></div>`}).join('')||'<div class="em">Chưa có tài khoản.</div>';
 const fs=$('#cxfrom'),cv=fs.value;fs.innerHTML='<option value="all">Từ tất cả tk đang bật</option>'+ac.map(a=>`<option value="${esc(a.id)}">${esc(a.user)}</option>`).join('');if([...fs.options].some(o=>o.value===cv))fs.value=cv;
 const ps=$('#cxpset');if(ps){const pv=ps.value,pl=(CX.cfg.presets||[]);ps.innerHTML='<option value="">— Bộ nội dung đã lưu ('+pl.length+') —</option>'+pl.map((p,i)=>`<option value="${i}">${esc(p.n)} (${p.m.length} tin)</option>`).join('');if([...ps.options].some(o=>o.value===pv))ps.value=pv}
 const au=CX.auto;$('#cxauto').innerHTML=au.on?`<span class="bd ok">ĐANG TỰ ĐỘNG</span> <span class="s mu">đã gửi ${au.run_sent} tin · lượt kế sau <b id="cxcd">…</b>${au.wait?` · <span class="noc">${esc(au.wait)}</span>`:''}</span>`:`<span class="bd">Đang tắt</span>${au.why?` <span class="s mu">(${esc(au.why)})</span>`:''}`;
 const tg=$('#cxtog');tg.textContent=au.on?'⏹ TẮT tự động':'▶ BẬT tự động';tg.style.background=au.on?'var(--no)':'';
 const st=CX.stats;$('#cxstat').textContent='Tổng '+st.total+' tin · của tôi '+st.me+' · người khác '+st.in+' · 1 giờ qua '+st.hour+(st.top.length?' · hay chat nhất: '+st.top.map(x=>x[0]+' ('+x[1]+')').join(', '):'');
 $('#cxclr').hidden=!isM();const dw=$('#cxdbgw');dw.hidden=!(isM()&&CX.debug);
 if(CX.debug){const d=CX.debug,tm=t=>new Date(t*1000).toLocaleTimeString('vi-VN',{hour12:false});$('#cxdbg').innerHTML='<b>Nhật ký</b><br>'+(d.logs.slice().reverse().map(x=>esc(tm(x.t))+' '+esc(x.m)).join('<br>')||'—')+'<br><br><b>Sự kiện thô gần nhất</b><br>'+(d.raw.slice().reverse().map(x=>esc(tm(x.t))+' ['+esc(x.acc)+'] <b>'+esc(x.ev)+'</b> '+esc(x.body)).join('<br>')||'—')}}
function cxSetDelay(s){const u=s>=3600&&s%3600===0?3600:s>=60&&s%60===0?60:1;$('#cxdv').value=s/u;$('#cxdu').value=u;cxHi()}
const cxDel=()=>Math.round((+$('#cxdv').value||0)*(+$('#cxdu').value||1));
function cxHi(){const s=cxDel(),dm=$('#cxdm'),m=dm?+dm.value||0:0;document.querySelectorAll('#cxpre [data-a=cxd]').forEach(b=>b.classList.toggle('on',+b.dataset.v===s));
 const w=$('#cxwarn');if(!w)return;if(s<1){w.hidden=true;return}
 const av=m>s?(s+m)/2:s,rs=CX&&CX.lim&&CX.lim.rej_stop,n=CX?CX.accs.filter(a=>a.on&&a.status==='online').length:0,all=!$('#cxmode')||$('#cxmode').value!=='rotate',tot=n>1?(all?n:1)*Math.round(3600/av):0;
 w.hidden=false;w.className='s mu';
 w.textContent=(s<3?'Delay '+s+' giây là mức nhanh — nếu LC79 từ chối tin liên tiếp, hệ thống tự tắt chat tự động. ':'')+(m>s?'Random '+s+'–'+m+'s · ':'')+'≈ '+Math.round(3600/av)+' tin/giờ mỗi tk'+(tot?' · ≈ '+tot+' tin/giờ ('+(all?n+' tk gửi cùng lượt':'xoay vòng '+n+' tk')+')':'')+(rs?' · tự tắt nếu server từ chối liên tiếp (tối thiểu '+rs+' tin)':'')+'.'}
function cxFill(){if(!CX||!$('#cxm'))return;const c=CX.cfg;$('#cxm').value=c.msgs.join('\n');$('#cxdm').value=c.delay_max||0;cxSetDelay(c.delay);$('#cxmode').value=c.mode;$('#cxord').value=c.order;$('#cxdiff').checked=!!c.diff;$('#cxsn').value=c.stop_n||0;$('#cxsm').value=c.stop_min||0;$('#cxconn').checked=!!c.conn;$('#cxwin').checked=!!c.win_on;$('#cxwf').value=cxHm(c.win_from);$('#cxwt').value=cxHm(c.win_to);$('#cxmh').value=c.max_hour||0;CXFILL=true}
const cxBody=()=>({msgs:$('#cxm').value.split('\n').map(x=>x.trim()).filter(Boolean),delay:cxDel(),delay_max:+$('#cxdm').value||0,mode:$('#cxmode').value,order:$('#cxord').value,diff:$('#cxdiff').checked,stop_n:+$('#cxsn').value||0,stop_min:+$('#cxsm').value||0,conn:$('#cxconn').checked,win_on:$('#cxwin').checked,win_from:$('#cxwf').value||'00:00',win_to:$('#cxwt').value||'23:59',max_hour:+$('#cxmh').value||0});
function cxHist(){const el=$('#cxhist');if(!el)return;const ql=(($('#cxfq')||{}).value||'').toLowerCase(),a=cxVis();
 $('#cxhn').textContent=a.length+'/'+CXH.length+' tin (giữ tối đa '+(CX?CX.lim.hist:500)+')';const td=new Date().toDateString();
 el.innerHTML=a.length?a.map(h=>{const d=new Date(h.t*1000),tm=d.toDateString()===td?d.toLocaleTimeString('vi-VN',{hour12:false}):d.toLocaleString('vi-VN',{hour12:false,day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
  return `<div class="cxr ${h.src}"><span class="tm">${esc(tm)}</span><div><b>${esc(h.nick)}</b>${h.src==='me'?` <span class="bd ${h.ok?'ok':'ex'}">${h.ok?'tôi':'gửi lỗi'}</span>`:''}${CX&&h.room&&h.room!==CX.room?` <span class="bd">${esc(h.room)}</span>`:''}<div class="tx">${esc(h.text)}</div></div></div>`}).join(''):'<div class="em">Chưa có tin nào.</div>'}
function cxVis(){const ql=(($('#cxfq')||{}).value||'').toLowerCase();return CXH.filter(h=>(CXF.who==='all'||h.src===CXF.who)&&(!ql||(h.nick+' '+h.text).toLowerCase().includes(ql)))}
async function loadCxH(){const j=await api('/api/admin/chat/history?ver='+CXV);if(S&&j.ok&&!j.same){CXV=j.ver;CXH=j.items;cxHist()}}
async function loadCx(){if(CXLOAD)return;CXLOAD=true;try{const j=await api('/api/admin/chat');if(!S)return;if(!j.ok){const e=$('#cxacc');if(e&&V==='cx')e.innerHTML=`<div class="em">${esc(j.loi||'Lỗi')}</div>`;return}
  CX=j;CXOFF=j.now-Date.now()/1000;if(V==='cx'&&$('#cxacc')){if(!CXFILL)cxFill();cxDyn()}await loadCxH()}finally{CXLOAD=false}}
function cxMount(){CXFILL=false;CXV=-1;if(CX){cxFill();cxDyn();cxHist()}loadCx()}
async function cxAct(b){const a=b.dataset.a,v=b.dataset.v;
 if(a==='cxrf'){await loadCx();return toast('Đã làm mới')}
 if(a==='cxd'){cxSetDelay(+v);return}
 if(a==='cxpl'){const i=$('#cxpset').value,p=i===''?null:(CX.cfg.presets||[])[+i];if(!p)return toast('Chọn 1 bộ nội dung',1);$('#cxm').value=p.m.join('\n');return toast('Đã nạp "'+p.n+'" — bấm Lưu cấu hình để áp dụng')}
 if(a==='cxps'){const m=$('#cxm').value.split('\n').map(x=>x.trim()).filter(Boolean);if(!m.length)return toast('Chưa có nội dung để lưu',1);const nm=(prompt('Tên bộ nội dung:')||'').trim();if(!nm)return;b.disabled=true;const j=await api('/api/admin/chat/preset',{act:'save',name:nm,msgs:m});b.disabled=false;if(j.ok){CX=j;cxDyn();toast('Đã lưu bộ "'+nm+'"')}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxpd'){const i=$('#cxpset').value,p=i===''?null:(CX.cfg.presets||[])[+i];if(!p)return toast('Chọn 1 bộ để xóa',1);if(!await ask('Xóa bộ nội dung "'+p.n+'"?','Xóa'))return;const j=await api('/api/admin/chat/preset',{act:'delete',name:p.n});if(j.ok){CX=j;cxDyn();toast('Đã xóa')}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxw'){CXF.who=v;document.querySelectorAll('[data-a=cxw]').forEach(x=>x.classList.toggle('on',x.dataset.v===v));cxHist();return}
 if(a==='cxadd'){const u=$('#cxu').value.trim(),p=$('#cxp').value;if(!u||!p)return toast('Nhập tài khoản và mật khẩu',1);b.disabled=true;const j=await api('/api/admin/chat/acc/add',{user:u,pass:p});b.disabled=false;
  if(j.ok){$('#cxu').value='';$('#cxp').value='';CX=j;cxDyn();toast('Đã thêm '+u+(j.luu?'':' — chưa mã hóa / lưu được (thiếu thư viện cryptography hoặc không ghi được file khóa) nên tk này chỉ lưu trong RAM, restart sẽ mất'),!j.luu)}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxdel'){const x=CX&&CX.accs.find(z=>z.id===v);if(!await ask('Xóa tài khoản '+(x?x.user:'')+' khỏi danh sách chat?','Xóa'))return;const j=await api('/api/admin/chat/acc/delete',{id:v});if(j.ok){CX=j;cxDyn();toast('Đã xóa')}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxrc'){const j=await api('/api/admin/chat/acc/reconnect',{id:v});if(j.ok){CX=j;cxDyn();toast('Đang kết nối lại')}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxsend'){const t=$('#cxq').value.trim();if(!t)return toast('Chưa nhập nội dung',1);b.disabled=true;const j=await api('/api/admin/chat/send',{text:t,from:$('#cxfrom').value});b.disabled=false;
  if(j.ok){$('#cxq').value='';CX=Object.assign(CX||{},j);cxDyn();toast('Đã gửi '+j.sent+' tin'+(j.fail?' · lỗi '+j.fail:''),!j.sent);loadCxH()}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxsave'){b.disabled=true;const j=await api('/api/admin/chat/cfg',cxBody());b.disabled=false;if(j.ok){CX=j;cxFill();cxDyn();toast('Đã lưu cấu hình')}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxtog'){const on=!(CX&&CX.auto.on);b.disabled=true;
  if(on){const s=await api('/api/admin/chat/cfg',cxBody());if(!s.ok){b.disabled=false;return toast(s.loi||'Lỗi',1)}}
  const j=await api('/api/admin/chat/auto',{on});b.disabled=false;if(j.ok){CX=j;if(on)cxFill();cxDyn();toast(on?'Đã BẬT chat tự động':'Đã TẮT chat tự động')}else toast(j.loi||'Lỗi',1);return}
 if(a==='cxcsv'){const rows=[['thoi_gian','nguon','nick','noi_dung']].concat(cxVis().map(h=>[new Date(h.t*1000).toISOString(),h.src==='me'?'toi':'nguoi_khac',h.nick,h.text]));
  const u=URL.createObjectURL(new Blob(['\ufeff'+rows.map(x=>x.map(c=>'"'+String(c).replace(/"/g,'""')+'"').join(',')).join('\n')],{type:'text/csv'})),l=document.createElement('a');l.href=u;l.download='lich-su-chat-lc79.csv';l.click();setTimeout(()=>URL.revokeObjectURL(u),2000);return}
 if(a==='cxclr'){if(!await ask('Xóa toàn bộ lịch sử chat đã lưu?','Xóa hết'))return;const j=await api('/api/admin/chat/history/clear',{});if(j.ok){CX=j;CXV=-1;await loadCxH();cxDyn();toast('Đã xóa lịch sử')}else toast(j.loi||'Lỗi',1)}}
document.addEventListener('change',async e=>{const t=e.target;if(t.id==='cxdu'){cxHi();return}
 if(t.dataset&&t.dataset.cxon){const j=await api('/api/admin/chat/acc/toggle',{id:t.dataset.cxon,on:t.checked});if(j.ok){CX=j;cxDyn()}else{toast(j.loi||'Lỗi',1);t.checked=!t.checked}}});
document.addEventListener('input',e=>{if(e.target.id==='cxfq')cxHist();if(e.target.id==='cxdv'||e.target.id==='cxdm')cxHi()});
document.addEventListener('keydown',e=>{if(e.key!=='Enter'||e.shiftKey)return;const id=e.target.id;if(id==='cxq'||id==='cxp'){e.preventDefault();const b=document.querySelector(id==='cxq'?'[data-a=cxsend]':'[data-a=cxadd]');if(b&&!b.disabled)b.click()}});
setInterval(()=>{const e=$('#cxcd');if(e&&CX&&CX.auto.on){const s=Math.max(0,Math.ceil(CX.auto.next-(Date.now()/1000+CXOFF)));e.textContent=s>=60?Math.floor(s/60)+'p '+(s%60)+'s':s+'s'}},1000);
setInterval(()=>{if(S&&V==='cx'&&$('#cxacc')&&!document.hidden&&can('chat'))loadCx()},3000);
/* ── Bot Telegram: giá / link game / cấu hình (quyền botcfg) · Broadcast (quyền broadcast) · phân quyền admin phụ (chỉ admin chính) ── */
let BCD='';
const DLB={1:'1 ngày',3:'3 ngày',7:'1 tuần',30:'1 tháng',60:'2 tháng',90:'3 tháng'};
async function loadBt(){if(!can('botcfg'))return;const j=await api('/api/admin/bot');if(S&&j.ok){BT=j;btShow()}}
async function loadBc(){if(!can('broadcast'))return;const j=await api('/api/admin/broadcast');if(S&&j.ok){BC=j;btShow()}}
function btShow(){if(V==='bt')$('#vw').innerHTML=vBt();else if(V==='bc')$('#vw').innerHTML=vBc()}
const IW='width:100%;margin-top:3px';
function btField(f,label,ph){const x=BT.cfg[f];if(!x)return'';const v=x.v==null?'':(Array.isArray(x.v)?x.v.join(', '):x.v);return `<label class="s" style="display:block"><span class="mu">${label}${x.lock?' 🔒 chỉ admin chính':''}</span><input class="in" style="${IW}" data-bf="${f}" value="${esc(v)}" placeholder="${esc(ph||'')}"${x.lock?' disabled':''}></label>`}
function btBool(f,label){const x=BT.cfg[f];if(!x)return'';return `<label class="s" style="display:flex;gap:8px;align-items:center"><input type="checkbox" data-bf="${f}"${x.v?' checked':''}${x.lock?' disabled':''}> ${label}${x.lock?' 🔒':''}</label>`}
function btGame(g){const o=g.online,why=o?'Đang bán':!g.sell?'Đã tắt bán':g.off_tables.length?'OFF: '+g.off_tables.join(', '):'Chưa có gói nào';
 return `<div class="cd" data-g="${esc(g.code)}"><div class="hd"><h2><span class="bd g g-${esc(g.code)}" style="height:28px;padding:0 12px;font-size:14px">${esc(g.label)}</span></h2><span class="bd ${o?'ok':'ex'}">${esc(why)}</span></div>
 <div class="s mu" style="margin-bottom:8px">Trạng thái do các bàn quyết định: ${g.tables.map(esc).join(' · ')}. Chỉ cần <b>1 bàn OFF</b> là game tự biến mất khỏi mục Mua Key của bot, bật lại là hiện lại.</div>
 <label class="s" style="display:flex;gap:8px;align-items:center;margin-bottom:8px"><input type="checkbox" data-bg="sell"${g.sell?' checked':''}> Bán game này trên bot</label>
 <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px"><label class="s"><span class="mu">Tên hiển thị trong bot</span><input class="in" style="${IW}" data-bg="name" maxlength="30" value="${esc(g.name)}" placeholder="${esc(g.label)}"></label>
 <label class="s"><span class="mu">Link game (hiện sau khi mua key + dưới feedback)</span><input class="in" style="${IW}" data-bg="url" maxlength="300" value="${esc(g.url)}" placeholder="https://..."></label></div>
 <div class="s mu" style="margin:10px 0 4px">Giá gốc (đ) — <b>0 = không bán gói đó</b></div>
 <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px">${BT.days.map(d=>`<label class="s"><span class="mu">${DLB[d]||d+' ngày'}</span><input class="in" style="${IW}" type="number" min="0" max="100000000" step="1000" data-bp="${d}" value="${g.prices[d]}"></label>`).join('')}</div>
 <div class="da" style="justify-content:flex-start"><button class="pr" data-a="tbsg" data-v="${esc(g.code)}">Lưu ${esc(g.label)}</button></div></div>`}
function vBt(){if(!BT)return'<div class="keep" data-v="bt"><div class="em">Đang tải…</div></div>';
 const seen=BT.seen&&BT.seen.t,st=!BT.bot_api?'<span class="bd ex">Chưa bật — đặt SUNVIW_BOT_SECRET</span>':seen&&now()-seen<120?`<span class="bd ok">Bot đang kết nối · ${esc(ago(seen))}</span>`:`<span class="bd wait">${seen?'Bot im lặng '+esc(ago(seen)):'Chưa thấy bot kết nối'}</span>`;
 const dv=BT.cfg.bot_max_dev&&BT.cfg.bot_max_dev.v;
 return `<div class="keep" data-v="bt"><div class="cd"><div class="hd"><h2>Bot Telegram</h2>${st}<button class="gh" data-a="tbrf">${I.rf}</button></div><div class="s mu" style="line-height:1.6">Giá, link game và cấu hình ở đây được bot tự đồng bộ sau vài giây. Key bot bán do chính hệ thống này sinh; <b>chỉ doanh thu bán qua bot được tính</b>. Khóa bí mật bot API đặt ở biến môi trường (không nằm ở panel).</div></div>
 ${BT.games.map(btGame).join('')}
 <div class="cd"><div class="hd"><h2>Cấu hình bot</h2></div><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px">${btField('bot_name','Tên bot hiển thị')}${btField('admin_ids','Chat ID admin chính (ID đầu = admin chính; nhiều ID cách nhau dấu phẩy)','8764934889')}${btField('cskh_username','CSKH @username','ten_cskh')}${btField('cskh_id','CSKH Chat ID (nếu không có username)')}${btField('min_deposit','Nạp tối thiểu (đ)','10000')}${btField('max_deposit','Nạp tối đa (đ)','50000000')}${btField('feedback_chat','Box feedback (ID -100… hoặc @kênh)')}${btField('feedback_thread','Box feedback · ID chủ đề (nếu bật Topics)')}${btField('notify_chat','Box thông báo nạp / mua (trống = dùng box feedback)')}${btField('notify_thread','Box thông báo · ID chủ đề')}${btField('bank_name','Ngân hàng')}${btField('bank_code','Mã ngân hàng (vd MB)')}${btField('bank_account','Số tài khoản')}${btField('bank_owner','Chủ tài khoản')}
 <label class="s"><span class="mu">Số thiết bị cho mỗi key bán ra</span><select class="in" style="${IW}" data-bf="bot_max_dev">${BT.dev_options.map(n=>`<option value="${n}"${+(dv||1)===n?' selected':''}>${n} thiết bị</option>`).join('')}</select></label></div>
 <div style="display:flex;gap:18px;flex-wrap:wrap;margin-top:10px">${btBool('feedback_mask','Ẩn tên khách khi đăng feedback (D***)')}</div>
 <div class="s mu" style="margin-top:8px">Để trống 1 ô = bot dùng giá trị trong config.env của nó. Thông tin ngân hàng + admin chính chỉ admin chính sửa được.</div>
 <div class="da" style="justify-content:flex-start"><button class="pr" data-a="tbsc">Lưu cấu hình</button></div></div></div>`}
async function btAct(b){const a=b.dataset.a,v=b.dataset.v;
 if(a==='tbrf'){await loadBt();return toast('Đã làm mới')}
 if(a==='tbsg'){const c=document.querySelector('[data-g="'+v+'"]');if(!c)return;const prices={};c.querySelectorAll('[data-bp]').forEach(i=>{prices[i.dataset.bp]=i.value});
  const body={game:v,sell:c.querySelector('[data-bg="sell"]').checked,name:c.querySelector('[data-bg="name"]').value.trim(),url:c.querySelector('[data-bg="url"]').value.trim(),prices};
  b.disabled=true;const j=await api('/api/admin/bot/game',body);b.disabled=false;if(j.ok){BT=j;btShow();toast('Đã lưu '+v)}else toast(j.loi||'Lỗi',1);return}
 if(a==='tbsc'){const cfg={};document.querySelectorAll('#vw [data-bf]').forEach(i=>{if(i.disabled)return;cfg[i.dataset.bf]=i.type==='checkbox'?i.checked:i.value.trim()});
  b.disabled=true;const j=await api('/api/admin/bot/cfg',{cfg});b.disabled=false;if(j.ok){BT=j;btShow();toast('Đã lưu cấu hình bot')}else toast(j.loi||'Lỗi',1)}}
const BST={queued:['wait','Đang chờ bot'],sending:['soon','Đang gửi'],done:['ok','Đã gửi'],cancel:['ex','Đã hủy'],stale:['ex','Gián đoạn'],delq:['wait','Chờ bot xóa'],deling:['soon','Đang xóa'],deleted:['ex','Đã xóa'],dstale:['ex','Gián đoạn xóa']};
function vBc(){if(!BC)return'<div class="keep" data-v="bc"><div class="em">Đang tải…</div></div>';
 const seen=BC.seen&&BC.seen.t,live=seen&&now()-seen<120;
 return `<div class="keep" data-v="bc"><div class="cd"><div class="hd"><h2>Thông báo tới toàn bot</h2>${!BC.bot_api?'<span class="bd ex">Bot API chưa bật</span>':live?'<span class="bd ok">Bot đang kết nối</span>':'<span class="bd wait">Bot chưa kết nối — tin sẽ gửi khi bot online</span>'}</div>
 <div class="s mu" style="line-height:1.6">Gửi 1 tin nhắn tới <b>mọi khách đã từng /start bot</b>. Bot nhận và gửi trong vài giây (có giãn tốc độ để Telegram không chặn). Chỉ nhận chữ thuần — mã HTML không chạy được.</div>
 <textarea class="in" id="bcx" maxlength="${BC.max}" rows="6" style="width:100%;margin-top:10px;resize:vertical" placeholder="Nội dung thông báo…">${esc(BCD)}</textarea>
 <div class="da" style="justify-content:space-between"><span class="s mu" id="bcc">${BCD.length}/${BC.max}</span><button class="pr" data-a="brsend">Gửi tới toàn bot</button></div></div>
 <div class="cd"><div class="hd"><h2>Lịch sử</h2><button class="gh" data-a="brrf">${I.rf}</button></div>${BC.items.length?BC.items.map(x=>{const s=BST[x.st]||['','?'];return `<div class="rw" style="grid-template-columns:minmax(0,1fr) auto;padding:10px 4px"><div><div class="kc"><span class="bd ${s[0]}">${s[1]}</span><span class="s mu">${esc(fmt(x.at))} · ${esc(x.by||'?')}${x.src==='bot'?' · gửi từ bot':''}</span>${x.st==='done'?`<span class="s">✅ ${x.sent}${x.failed?' · ❌ '+x.failed:''}</span>`:''}${x.st==='done'&&!x.nm?'<span class="s mu">không xóa được (bot chưa gửi mã tin)</span>':''}${x.st==='deleted'?`<span class="s">🗑 ${x.deleted}${x.dfailed?' · ❌ '+x.dfailed:''}</span>`:''}</div><div class="s" style="margin-top:4px;white-space:pre-wrap;word-break:break-word">${esc(x.text.length>220?x.text.slice(0,220)+'…':x.text)}</div></div>${x.st==='queued'?`<button class="gh dg" data-a="brx" data-v="${esc(x.id)}">Hủy</button>`:x.st==='delq'?`<button class="gh" data-a="brx" data-v="${esc(x.id)}">Hủy xóa</button>`:x.can_del&&can('bcdel')?`<button class="gh dg" data-a="brdel" data-v="${esc(x.id)}">Xóa tin</button>`:''}</div>`}).join(''):'<div class="em">Chưa gửi thông báo nào.</div>'}</div></div>`}
async function brAct(b){const a=b.dataset.a;
 if(a==='brrf'){await loadBc();return toast('Đã làm mới')}
 if(a==='brx'){const j=await api('/api/admin/broadcast/cancel',{id:b.dataset.v});if(j.ok){BC=j;btShow();toast('Đã hủy')}else toast(j.loi||'Lỗi',1);return}
 if(a==='brdel'){if(!await ask('Xóa thông báo này khỏi TẤT CẢ khách của bot? Bot sẽ tự xóa tin trong từng khung chat, không hoàn tác được.','Xóa hết'))return;b.disabled=true;const j=await api('/api/admin/broadcast/delete',{id:b.dataset.v});b.disabled=false;if(j.ok){BC=j;btShow();toast('Đã xếp hàng xóa — bot sẽ xóa trong vài giây')}else toast(j.loi||'Lỗi',1);return}
 if(a==='brsend'){const t=($('#bcx')||{}).value||'';if(!t.trim())return toast('Chưa nhập nội dung',1);if(!await ask('Gửi thông báo này tới TOÀN BỘ khách của bot?','Gửi ngay'))return;b.disabled=true;const j=await api('/api/admin/broadcast/send',{text:t});b.disabled=false;if(j.ok){BCD='';BC=j;btShow();toast('Đã xếp hàng — bot sẽ gửi trong vài giây')}else toast(j.loi||'Lỗi',1)}}
document.addEventListener('input',e=>{if(e.target.id==='bcx'){BCD=e.target.value;const c=$('#bcc');if(c)c.textContent=BCD.length+'/'+((BC&&BC.max)||3500)}});
function pmBox(r){const cur=new Set(r.perms||[]);return `<h4>Quyền admin phụ${r.dung_boi?' · '+esc(r.dung_boi):''}</h4><div class="s mu" style="line-height:1.5">Tích quyền nào thì admin phụ này dùng được quyền đó ở <b>panel</b> và <b>bot</b> (áp dụng ngay, không cần đăng nhập lại). Mặc định: duyệt nạp · duyệt feedback · broadcast.</div><div id="pml" style="margin:8px 0">${PC.map(p=>`<label class="s" style="display:flex;gap:8px;align-items:flex-start;margin:6px 0"><input type="checkbox" data-pm="${esc(p.id)}"${cur.has(p.id)?' checked':''}><span>${esc(p.ten)} <span class="mu">· ${esc(p.noi)}${p.mac_dinh?' · mặc định':''}</span></span></label>`).join('')}</div><div class="tb"><input class="in" id="pmtg" inputmode="numeric" maxlength="15" placeholder="Chat ID Telegram" value="${esc(r.tg||'')}"><button class="pr" data-a="pms" data-k="${esc(r.key)}">Lưu quyền</button></div>`}
async function pmAct(b){const k=b.dataset.k,perms=[...document.querySelectorAll('#dg [data-pm]')].filter(i=>i.checked).map(i=>i.dataset.pm),tg=(($('#pmtg')||{}).value||'').trim();
 b.disabled=true;const j=await api('/api/admin/keys/perms',{key:k,perms,tg:tg||null});b.disabled=false;
 if(j.ok){const r=KEYS.find(x=>x.key===k);if(r){r.perms=j.perms;r.tg=j.tg}toast('Đã lưu quyền');openKey(k)}else toast(j.loi||'Lỗi',1)}
function vSales(){const a=(RV&&RV.gan_day)||[];return `<div class="cd"><div class="hd"><h2>Giao dịch bot gần đây</h2></div>${a.length?a.map(x=>`<div class="rw" style="grid-template-columns:minmax(0,1fr) auto;padding:8px 4px"><div><span class="bd g g-${esc(x.g)}">${esc(GL[x.g]||x.g)}</span> <span class="s">${esc(x.h?x.h+' giờ':(DL[x.d]||x.d+' ngày'))}</span> <span class="s mu">· ${esc(fmt(x.t))} · Telegram ${esc(x.tg)}</span><div class="mono s mu" style="word-break:break-all">${esc(x.k)}</div></div><b class="${x.s==='gift'?'mu':''}">${x.s==='gift'?'tặng':vnd(x.p)}</b></div>`).join(''):'<div class="em">Chưa có giao dịch.</div>'}</div>`}
/* ── thao tác ── */
const UN={hour:3600,day:86400,week:604800,month:2592000},UL={hour:'giờ',day:'ngày',week:'tuần',month:'tháng'},acKey=k=>k?(k.length>16?k.slice(0,7)+'…'+k.slice(-4):k):'—';
let ADDK=[];
const norm=s=>{const p=[];for(const[u,n]of[['month',2592000],['week',604800],['day',86400],['hour',3600]]){const q=Math.floor(s/n);if(q){p.push(q+' '+UL[u]);s-=q*n}}return p.join(' ')||'0'};
function prev(){const el=$('#ap'),a=+($('#aq')||{}).value,u=($('#au')||{}).value;if(!el)return;const s=a*UN[u];
 if(!(Number.isInteger(a)&&a>0&&a<=99999&&s<=31536000)){el.innerHTML='<span class="noc">Nhập số nguyên dương, tối đa 365 ngày mỗi lần.</span>';return}
 const t=norm(s),o=a+' '+UL[u];el.innerHTML='Quy đổi: <b>'+(t===o?o:o+' = '+t)+'</b>';
 if(ADDK.length===1){const r=KEYS.find(x=>x.key===ADDK[0]);if(r&&r.kich_hoat!==false)el.innerHTML+='<br>Hạn mới: <b>'+esc(fmt(Math.max(r.het_han,now())+s))+'</b>'}}
function openAdd(keys){ADDK=keys;const d=$('#dg');d.dataset.ask='';d.dataset.k='';
 d.innerHTML=`<div class="di"><div class="hd"><h3>Cộng thời gian</h3><button class="ib" data-x="c">✕</button></div><div class="s mu">${keys.length===1?'Key '+esc(keys[0]):keys.length+' key đã chọn'}</div>
 <div class="tb" style="margin-top:12px"><input class="in" id="aq" type="number" min="1" max="99999" value="1" style="width:120px"><select class="in" id="au">${Object.keys(UL).map(u=>`<option value="${u}">${UL[u]}</option>`).join('')}</select></div><div class="s" id="ap" style="min-height:42px"></div>
 <div class="da"><button class="gh" data-x="c">Hủy</button><button class="pr" data-a="addgo">Cộng thời gian</button></div></div>`;if(!d.open)d.showModal();prev()}
function cbPrev(){const a=+($('#cba')||{}).value||0,u=$('#cbu').value;CF.ba=a;CF.bu=u;const e=$('#cbp');if(e)e.textContent=a>0?'= '+norm(a*UN[u]):'Không tặng thêm'}
async function addT(keys,amount,unit){const j=await api('/api/admin/keys/add-time',{keys,amount,unit});
 if(j.ok){for(const k in j.ket_qua){const r=KEYS.find(x=>x.key===k);if(r)Object.assign(r,j.ket_qua[k])}FL=new Set(Object.keys(j.ket_qua));paint();toast('Đã cộng '+norm(j.giay)+' cho '+j.da_cong+' key'+(j.bo_qua?' (bỏ qua '+j.bo_qua+')':''));return true}toast(j.loi||'Lỗi',1);return false}
async function act(b){const d=b.dataset,a=d.a,k=d.k,w=d.w,v=d.v,tb=d.t;
  if(a&&a.slice(0,2)==='nt')return ntAct(b);if(a&&a.slice(0,2)==='cx')return cxAct(b);if(a&&a.slice(0,3)==='adg')return agAct(b);
  if(a&&a.slice(0,2)==='tb')return btAct(b);if(a&&a.slice(0,2)==='br')return brAct(b);if(a==='pms')return pmAct(b);
 if(a==='add'){const ok=await addT([k],+d.h,d.u||'hour'),dl=$('#dg');if(ok&&dl.open&&dl.dataset.k===k)openKey(k);return}
 if(a==='badd')return addT([...SEL],1,'hour');
 if(a==='addc')return openAdd([k]);if(a==='baddc')return openAdd([...SEL]);
 if(a==='addgo'){const ok=await addT(ADDK,+$('#aq').value,$('#au').value);if(ok){if(ADDK.length===1)openKey(ADDK[0]);else $('#dg').close()}return}
 if(a==='allsoon')return addT(KEYS.filter(r=>stt(r)[0]==='soon').map(r=>r.key),1,'hour');
 if(a==='open')return openKey(k);
 if(a==='cp'){try{await navigator.clipboard.writeText(v);toast('Đã sao chép')}catch(e){prompt('Sao chép:',v)}return}
 if(a==='bcp'){try{await navigator.clipboard.writeText([...SEL].join('\n'));toast('Đã sao chép '+SEL.size+' key')}catch(e){}return}
 if(a==='rf'){await loadKeys();return toast('Đã làm mới')}
 if(a==='csv'){const rows=[['key','loai','game','trang_thai','het_han','so_thiet_bi','ghi_chu']].concat(vis().map(r=>[r.key,r.loai,r.game||'',stt(r)[1],r.het_han?new Date(r.het_han*1000).toISOString():'',r.so_dev+'/'+r.max_dev,r.ghi_chu||'']));const u=URL.createObjectURL(new Blob(['\ufeff'+rows.map(x=>x.map(c=>'"'+String(c).replace(/"/g,'""')+'"').join(',')).join('\n')],{type:'text/csv'})),l=document.createElement('a');l.href=u;l.download='keys.csv';l.click();return}
 if(a==='n'){CF.n=Math.max(1,Math.min(20,CF.n+(+v)));paint();return}
 if(a==='mk'){const j=await api('/api/admin/keys/create',{type:isM()?CF.type:'user',game:CF.game,days:CF.days,count:CF.n,max_dev:CF.dev,bonus_amount:CF.ba,bonus_unit:CF.bu,note:($('#cnote')||{}).value||''});if(j.ok){NEW=j.keys;await loadKeys();toast('Đã tạo '+j.keys.length+' key')}else toast(j.loi||'Lỗi',1);return}
 if(a==='del'){if(!await ask('Xóa key '+k+'? Người đang dùng sẽ bị đăng xuất ngay.','Xóa key'))return;const j=await api('/api/admin/keys/delete',{key:k});if(j.ok){$('#dg').close();NEW=NEW.filter(x=>x!==k);await loadKeys();toast('Đã xóa key')}else toast(j.loi||'Lỗi',1);return}
 if(a==='bdel'){const ks=[...SEL];if(!await ask('Xóa '+ks.length+' key đã chọn?','Xóa '+ks.length+' key'))return;const j=await api('/api/admin/keys/delete',{keys:ks});if(j.ok){SEL.clear();await loadKeys();toast('Đã xóa '+j.da_xoa+' key')}else toast(j.loi||'Lỗi',1);return}
 if(a==='clean'){if(!await ask('Xóa toàn bộ key đã hết hạn?','Xóa hết'))return;const j=await api('/api/admin/keys/delete',{expired:true});if(j.ok){await loadKeys();toast('Đã xóa '+j.da_xoa+' key')}else toast(j.loi||'Lỗi',1);return}
 if(a==='rs'||a==='rd'){if(!await ask(a==='rs'?'Reset toàn bộ thiết bị của key này?':'Gỡ thiết bị '+shw(w)+' khỏi key?','Gỡ'))return;const j=await api('/api/admin/keys/reset-dev',a==='rs'?{key:k}:{key:k,hwid:w});if(j.ok){await loadKeys();openKey(k);toast('Đã gỡ '+j.da_go+' thiết bị')}else toast(j.loi||'Lỗi',1);return}
 if(a==='pvrf'){await loadPv();return toast('Đã làm mới')}
 if(a==='pall'){const hs=PV.filter(x=>x.trang_thai==='pending').map(x=>x.hw);const j=await api('/api/admin/panel/approve',{hwids:hs});if(j.ok){await loadPv();toast('Đã duyệt '+j.da_xu_ly+' thiết bị')}else toast(j.loi||'Lỗi',1);return}
 if(['pa','pd','pr','pb','pu'].includes(a)){const M={pa:['approve',''],pd:['deny','Từ chối thiết bị này?'],pr:['remove','Gỡ quyền / xóa thiết bị này?'],pb:['ban','Ban thiết bị VÀ IP của nó khỏi /api/html (báo 404)?'],pu:['unban','Bỏ ban thiết bị + IP? Máy phải xin duyệt lại.']}[a];if(M[1]&&!await ask(M[1],'Xác nhận'))return;const j=await api('/api/admin/panel/'+M[0],{hwid:w});if(j.ok){if(a==='pb')PF='banned';await loadPv();toast('Đã xử lý')}else toast(j.loi||'Lỗi',1);return}
 if(a==='osgo'){V='os';paint();scrollTo(0,0);return}
 if(a==='ost'||a==='osg'||a==='osall'){if(!OS)return;
  if(a==='ost'){const r=OS.tables.find(x=>x.key===v);if(!r)return;const w=!r.off;return osSet({tables:[v],off:w},w?(v==='autolc'?'TẮT server "'+r.ten+'"? Tool auto cược nhận lỗi 503, các phiên đang chạy không đặt cược mới (ván đang mở vẫn được chấm). Bật lại là tự chạy tiếp.':'TẮT server "'+r.ten+'"? Chỉ tool dùng bàn này không lấy được dự đoán; panel đã duyệt vẫn xem được.'):'BẬT lại server "'+r.ten+'"? Tool có key sẽ lấy dự đoán bình thường.',w?'Đã TẮT '+r.ten:'Đã BẬT '+r.ten)}
  if(a==='osg'){const g=OS.games.find(x=>x.key===v);if(!g)return;const w=!g.off;return osSet({games:[v],off:w},w?'TẮT cả game '+g.ten+' (mọi bàn của game)? Chỉ tool của game này bị chặn.':'BẬT lại cả game '+g.ten+'?',w?'Đã TẮT '+g.ten:'Đã BẬT '+g.ten)}
  const w=v==='1';return osSet({all:true,off:w},w?'TẮT TẤT CẢ các bàn? Mọi tool ngoài sẽ không lấy được dự đoán.':'BẬT lại TẤT CẢ các bàn?',w?'Đã TẮT tất cả':'Đã BẬT tất cả')}
 if(a==='rvrf'){await loadRv();return toast('Đã làm mới')}if(a==='acrf'){await loadAc();return toast('Đã làm mới')}
 if(a==='acs'||a==='acx'){const one=a==='acs'&&tb&&tb!=='all',nm=((((AC&&AC.accounts)||[]).find(x=>x.id===v)||{}).bans||[]).find(x=>x.table===tb);if(!await ask(a==='acx'?'Xóa tài khoản này khỏi danh sách (cả bàn MD5 + Hũ)?':one?'Dừng auto cược bàn '+((nm&&nm.ban)||'này')+' của tài khoản?':'Dừng auto cược TẤT CẢ các bàn của tài khoản này?','Xác nhận'))return;const j=await api('/api/admin/cuocstatus/action',{id:v,act:a==='acs'?'stop':'remove',table:a==='acs'?(tb||'all'):undefined});if(j.ok){await loadAc();if(a==='acs')openAc(v);toast('Xong')}else toast(j.loi||'Lỗi',1);return}
 if(a==='th'){const t=document.documentElement.dataset.t==='d'?'l':'d';document.documentElement.dataset.t=t;try{localStorage.setItem('th',t)}catch(e){}return}
 if(a==='out'){try{await api('/api/admin/logout',{})}catch(e){}S=null;sessionStorage.removeItem('as');NEW=[];NT=null;return login0()}}
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
 if(b.id==='go')return login();if(d.x==='c')return $('#dg').close();
 if(d.v&&b.classList.contains('n')){V=d.v;paint();scrollTo(0,0);if(V==='bt')loadBt();else if(V==='bc')loadBc();return}
 if(d.c){const m={type:'type',game:'game',days:'days',dev:'dev'}[d.c],val=isNaN(d.v)?d.v:+d.v;CF[m]=val;paint();return}
 if(d.f){F.t=d.f;paint();return}if(d.pf){PF=d.pf;paint();return}if(d.acf){ACF=d.acf;paint();return}
 if(d.a)act(b)});
document.addEventListener('click',e=>{const t=e.target.closest('tr[data-id]');if(t)openAc(t.dataset.id)});
document.addEventListener('input',e=>{if(e.target.id==='fq'){F.q=e.target.value;paint()}if(e.target.id==='aq')prev();if(e.target.id==='cba')cbPrev()});
document.addEventListener('change',e=>{const t=e.target;
 if(t.dataset&&t.dataset.sel){t.checked?SEL.add(t.dataset.sel):SEL.delete(t.dataset.sel);paint();return}
 if(t.id==='sa'){vis().forEach(r=>t.checked?SEL.add(r.key):SEL.delete(r.key));paint();return}
 if(t.id==='fs'){F.s=t.value;paint();return}
 if(t.id==='au')prev();if(t.id==='cbu')cbPrev()});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&['k','un','tg'].includes(e.target.id))login();if(e.key==='/'&&$('#fq')&&!/INPUT|SELECT/.test(document.activeElement.tagName)){e.preventDefault();$('#fq').focus()}});
try{document.documentElement.dataset.t=localStorage.getItem('th')||(matchMedia('(prefers-color-scheme:dark)').matches?'d':'l')}catch(e){}
setInterval(()=>{if(!S||!$('#vw'))return;document.querySelectorAll('[data-l]').forEach(e=>{e.textContent=left(Math.max(0,+e.dataset.l-now()))})},15000);
setInterval(()=>{if(S&&$('#vw')&&!document.hidden)loadKeys()},60000);
setInterval(()=>{if(S&&$('#vw')&&!document.hidden){if(can('devices'))loadPv();if(can('offserver'))loadOs();if(V==='ac'&&can('autocuoc'))loadAc();if(V==='nt'&&can('notice'))loadNt();if(V==='bc'&&can('broadcast')&&document.activeElement&&document.activeElement.id!=='bcx')loadBc();if(can('revenue')&&RV&&RV.doanh_thu&&now()>=RV.doanh_thu.ngay.den&&now()-(RV._t||0)>20)loadRv()}},6000);
if(S)boot();else login0();
</script></body></html>
"""
ADMIN_HTML = ADMIN_HTML.replace("/*__HWID_JS__*/", HWID_JS + "\nconst ADMX='/" + ADMIN_SLUG + "';")


@app.route("/api/ips")
def api_ips():
    """Danh sách IP đang dùng + đã từng dùng (tab IP của panel). Có SUNVIW_ADMIN_KEY thì cần header X-Admin-Key."""
    if IP_ADMIN_KEY:
        k = request.headers.get("X-Admin-Key", "")          # chỉ header (không để key trên URL -> khỏi lọt vào log / Referer)
        if not hmac.compare_digest(str(k).encode("utf-8"), IP_ADMIN_KEY.encode("utf-8")):
            return _json({"ok": False, "khoa": True, "loi": "can admin key (header X-Admin-Key)"}, 403)
    return _json(ip_snapshot(client_ip()))


@app.route("/api/ips/clear", methods=["POST"])
def api_ips_clear():
    """Xóa lịch sử IP đã lưu (mode='legacy' chỉ dọn bản ghi cũ chưa xác thực, mode='all' xóa hết). Chỉ panel đã duyệt / admin."""
    if IP_ADMIN_KEY:
        k = request.headers.get("X-Admin-Key", "")
        if not hmac.compare_digest(str(k).encode("utf-8"), IP_ADMIN_KEY.encode("utf-8")):
            return _json({"ok": False, "khoa": True, "loi": "can admin key (header X-Admin-Key)"}, 403)
    b = request.get_json(silent=True) or {}
    mode = "legacy" if str(b.get("mode") or "").lower() == "legacy" else "all"
    return _json(ip_clear(mode))


def _hist_n():
    """?hist=N -> trả thêm lich_su (N ván đúng/sai gần nhất, mới -> cũ). 0 / không truyền = không trả."""
    try:
        return max(0, min(int(request.args.get("hist", 0)), HIST_MAX if _is_panel() else min(HIST_MAX, TOOL_HIST_MAX)))
    except ValueError:
        return 0



# ───────────────────────── 16. PANEL: /api/html chỉ là VỎ; giao diện đầy đủ chỉ cho thiết bị ĐÃ DUYỆT ─────────────────────────
PANEL_SHELL = r'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#07080d">
<title>SUNVIW</title>
<style>
html{background:#07080d}body{margin:0;min-height:100vh;display:grid;place-items:center;color:#e8eaf3;font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.b{max-width:380px;text-align:center;padding:28px}.gi{font-size:34px;margin-bottom:8px}.mu{color:#8a90a8}.c{margin-top:16px;font-size:13px;color:#8a90a8}
.sp{width:30px;height:30px;border:3px solid #2a3050;border-top-color:#f2b33d;border-radius:50%;margin:0 auto 14px;animation:r 1s linear infinite}@keyframes r{to{transform:rotate(360deg)}}
</style></head><body><div class="b" id="b"><div class="sp"></div></div>
<script>
(function(){
/*__HWID_JS__*/
const B=document.getElementById('b');let done=false,busy=false,last='';
const M={pending:['<div class="sp"></div>','Đang chờ admin duyệt','Yêu cầu truy cập của thiết bị này đã được gửi tới admin. Trang tự mở ngay khi được duyệt.'],
 denied:['<div class="gi">⛔</div>','Thiết bị bị từ chối','Admin đã từ chối thiết bị này.'],
 limit:['<div class="gi">⚠️</div>','Quá nhiều yêu cầu chờ duyệt','Mạng này đã gửi quá nhiều yêu cầu. Hãy nhờ admin xử lý bớt rồi thử lại.'],
 error:['<div class="gi">⚠️</div>','Chưa kết nối được','Đang thử lại…']};
function view(st){const k=M[st]?st:'error';if(last===k)return;last=k;const t=M[k];B.innerHTML=t[0]+'<b>'+t[1]+'</b><p class="mu">'+t[2]+'</p><div class="c">Mã thiết bị: '+HWID.slice(0,8)+'…'+HWID.slice(-4)+'</div>'}
function fake404(){done=true;document.open();document.write('<!doctype html>\n<html lang=en>\n<title>404 Not Found</title>\n<h1>Not Found</h1>\n<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>\n');document.close()}
async function tick(){
  if(done||busy)return;busy=true;
  try{
    const r=await fetch('/api/panel/status',{cache:'no-store',headers:HWID_HDR,credentials:'same-origin'});
    if(r.status===404){fake404();return}
    const j=await r.json().catch(()=>({}));
    if(j.status==='approved'){done=true;location.replace('/api/html/ui');return}
    view(j.status);
  }catch(e){view('error')}finally{busy=false}
}
tick();setInterval(tick,3000);
})();
</script></body></html>
'''
PANEL_SHELL = PANEL_SHELL.replace("/*__HWID_JS__*/", HWID_JS)


@app.route("/api/html")
def api_html():
    """VỎ công khai: chỉ có khung chờ duyệt + mã thiết bị. KHÔNG chứa giao diện / cơ chế / nhãn của panel (trước đây ai mở URL cũng đọc được toàn bộ JS panel).
    Duyệt xong, vỏ tự chuyển sang /api/html/ui (giao diện đầy đủ — chỉ phát cho thiết bị đã duyệt)."""
    hw, alts, hfresh = req_hw_ids()
    if _panel_banned(hw, alts, hfresh, client_ip()):
        abort(404)                                      # IP / thiết bị bị ban -> 404 Not Found như web sập
    return Response(PANEL_SHELL, content_type="text/html; charset=utf-8")


@app.route("/api/html/ui")
def api_html_ui():
    """Giao diện panel ĐẦY ĐỦ. Chỉ thiết bị đã được admin duyệt (token cookie do server cấp) mới nhận; còn lại 404 như trang không tồn tại."""
    hw, alts, hfresh = req_hw_ids()
    ip = client_ip()
    if _panel_banned(hw, alts, hfresh, ip):
        abort(404)
    if not _rate_ok(f"ui:{hw}:{ip}", 30):
        return _too_many()
    if _panel_access(hw or "0" * 32, alts, hfresh, ip, request.headers.get("User-Agent", ""), create=False) != "approved":
        abort(404)
    page = PANEL_HTML.replace("__SHOW__", str(PANEL_DEFAULT_SHOW)).replace("__MAX__", str(HIST_MAX)).replace("/*__HWID_JS__*/", HWID_JS)
    return Response(page, content_type="text/html; charset=utf-8")


@app.route("/api/predictsun")
@app.route("/api/predict")                        # tên cũ, giữ để tool đang chạy không bị hỏng
def api_predict():
    g = _view_guard("sun")
    if g is not None:
        return g
    ensure_poller()
    with _state_lock:
        have = _state["result"] is not None
    if not have:                                  # request đầu tiên, poller chưa kịp quét xong
        try:
            refresh()
        except Exception as e:  # noqa: BLE001
            with _state_lock:
                _state["error"] = f"{type(e).__name__}: {e}"
    with _state_lock:
        res, err, upd = _state["result"], _state["error"], _state["updated"]
    if res is None:
        return _json({"ok": False, "loi": _pub_err(err, "chua co du lieu")}, 503)
    return _json(_predict_out(res, err, upd, "sun", "sun", SUN))


_TOOL_OUT_KEYS = ("ok", "phien", "du_doan", "do_tin_cay", "phien_truoc", "xuc_xac", "tong", "ket_qua_truoc", "tool_dung_sai_10_van", "stale", "cap_nhat", "game", "ban", "ten_ban")
if _env_bool("SUNVIW_TOOL_SHOW_WRN", False):         # mặc định ẨN so_van_wr (= cỡ cửa sổ WR, tham số thuật toán). Tool cũ cần trường này -> đặt =1
    _TOOL_OUT_KEYS = _TOOL_OUT_KEYS + ("so_van_wr",)
_TOOL_HIST_KEYS = ("phien", "du_doan", "ket_qua", "tong", "dung")


def _tool_view(out):
    """Danh sách trắng cho tool khách (key người dùng): chỉ phần đã công bố trong tài liệu API; mọi thứ nội bộ bị loại."""
    o = {k: out[k] for k in _TOOL_OUT_KEYS if k in out}
    if isinstance(o.get("do_tin_cay"), (int, float)):
        o["do_tin_cay"] = int(round(o["do_tin_cay"] / 5.0) * 5)      # làm tròn 5% -> không dùng để dò ngược WR từng logic
    if "lich_su" in out:
        o["lich_su"] = [{k: r.get(k) for k in _TOOL_HIST_KEYS} for r in out["lich_su"]]
    return o


def _predict_out(res, err, upd, game, hc_key, cfg, extra=None):
    """JSON dự đoán dùng chung cho SUN và các bàn HITCLUB (cùng cấu trúc). hc_key = khoá mốc xóa lịch sử · cfg = config của bàn đó."""
    out = dict(res["base"])
    out["game"] = game
    if extra:
        out.update(extra)
    out["stale"] = bool(err)
    if err:
        out["loi"] = err
    out["cap_nhat"] = upd
    if offsrv_table_off(hc_key):
        out["off_server"] = True                     # chỉ xuất hiện khi bàn này OFF SERVER (lúc đó chỉ panel / admin mới nhận được JSON này) -> panel hiện badge
    hist_rows, detail = res["hist"], res["detail"]
    hide = hist_hidden_upto(hc_key)               # đã bấm "Xóa lịch sử" -> chỉ ẩn khỏi phần hiển thị; WR / AF / vote logic vẫn đọc đủ dữ liệu cũ
    if hide:
        hist_rows = [r for r in hist_rows if r["phien"] > hide]
        out["tool_dung_sai_10_van"] = _acc_rows(hist_rows, cfg.EVAL_WINDOW)
        w = hist_rows[:cfg.WR_WINDOW]
        detail = dict(detail, tool_dung_sai_15_van={"dung": sum(1 for r in w if r["dung"]), "tong": len(w)})
    n = _hist_n()
    if n:
        out["lich_su"] = hist_rows[:n]
    if _is_panel():                              # panel đã duyệt / admin chính: đủ trường + ?detail=1
        if request.args.get("detail") in ("1", "true", "yes"):
            out["chi_tiet"] = detail
        return out
    return _tool_view(out)                       # tool khách: KHÔNG chi_tiet, KHÔNG trạng thái AF / bẻ / chế độ / WR từng logic / lỗi upstream


def _hit_predict(tb):
    """Handler chung của các bàn HITCLUB + LC (cùng cấu trúc JSON với /api/predictsun, thêm ban / ten_ban)."""
    g = _view_guard(tb.key)                       # lớp phòng thủ nằm TRONG view: key / đúng bàn / bàn không OFF (xem khối OFF SERVER)
    if g is not None:
        return g
    ensure_poller()
    if not tb.active:
        return _json({"ok": False, "game": tb.game, "ban": tb.key, "loi": _pub_err("ban dang tat (HITCLUB=0 / LC_ENABLED=0 / ENABLED=False)", "ban dang tat")}, 503)
    with tb.slock:
        have = tb.state["result"] is not None
    if not have:                                  # request đầu tiên, poller chưa kịp quét xong
        if tb.started:                            # poller đang chạy -> CHỜ nó (tối đa HIT_FIRST_WAIT giây, thấy kết quả HOẶC lỗi là trả ngay).
            t0 = time.time()                      # KHÔNG tự refresh() thêm: nguồn treo thì mỗi request sẽ xếp hàng chờ khóa rồi quét thêm 9s -> chồng chất, panel báo "phản hồi quá chậm" và poller bị đói khóa
            while time.time() - t0 < HIT_FIRST_WAIT:
                with tb.slock:
                    if tb.state["result"] is not None or tb.state["error"] is not None:
                        break
                time.sleep(0.2)
        else:                                     # poller chưa chạy (vd. chạy bằng WSGI không qua main) -> quét 1 lần tại chỗ như cũ
            try:
                tb.refresh()
            except Exception as e:  # noqa: BLE001
                with tb.slock:
                    tb.state["error"] = f"{type(e).__name__}: {e}"
    with tb.slock:
        res, err, upd = tb.state["result"], tb.state["error"], tb.state["updated"]
    if res is None:
        return _json({"ok": False, "game": tb.game, "ban": tb.key,
                      "loi": _pub_err(err or "dang cho phien dau tien tu API Hit (can it nhat 1 phien co ket qua)", "dang cho du lieu")}, 503)
    return _json(_predict_out(res, err, upd, tb.game, tb.key, tb.cfg, {"ban": tb.key, "ten_ban": tb.label}))


@app.route("/api/predicthittxthuong")
def api_predict_hit_thuong():
    """[HITCLUB · TX THƯỜNG] — config riêng HIT_TXTHUONG_CFG · data riêng hit15_txthuong.json."""
    return _hit_predict(HIT_TABLES["hittxthuong"])


@app.route("/api/predicthittxmd5")
def api_predict_hit_md5():
    """[HITCLUB · TX MD5] — config riêng HIT_TXMD5_CFG · data riêng hit15_txmd5.json."""
    return _hit_predict(HIT_TABLES["hittxmd5"])


@app.route("/api/predictlcmd5")
@app.route("/api/predicttele68txmd5")          # tên cũ (alias) — tool đang gọi tên cũ vẫn chạy
def api_predict_lc_md5():
    """[LC · MD5] — config riêng LC_MD5_CFG · data riêng tele68_txmd5.json · nguồn: list ~105 phiên, chỉ lưu thêm phiên chưa có."""
    return _hit_predict(HIT_TABLES["lcmd5"])


@app.route("/api/predictlchu")
def api_predict_lc_hu():
    """[LC · HŨ] — config riêng LC_HU_CFG · data riêng lc_hu.json · nguồn: https://wtx.tele68.com/v1/tx/sessions (cùng định dạng list với LC MD5)."""
    return _hit_predict(HIT_TABLES["lchu"])


@app.route("/api/predictbetvipmd5")
def api_predict_bv_md5():
    """[BETVIP · MD5] — config riêng BV_MD5_CFG · data riêng bv_md5.json · nguồn: list nhiều phiên (cùng định dạng LC), chỉ lưu thêm phiên chưa có. CHỈ key game BetVip / panel."""
    return _hit_predict(HIT_TABLES["betvipmd5"])


@app.route("/api/predictbetviphu")
def api_predict_bv_hu():
    """[BETVIP · HŨ] — config riêng BV_HU_CFG · data riêng bv_hu.json · nguồn: list nhiều phiên (cùng định dạng LC). CHỈ key game BetVip / panel."""
    return _hit_predict(HIT_TABLES["betviphu"])


@app.route("/api/predictmax789md5")
def api_predict_mx_md5():
    """[MAX789 · MD5] — config riêng MX_MD5_CFG · data riêng mx_md5.json · nguồn: list nhiều phiên (SessionId / FirstDice / SecondDice / ThirdDice), chỉ lưu thêm phiên chưa có. CHỈ key game Max789 / panel."""
    return _hit_predict(HIT_TABLES["max789md5"])


@app.route("/api/predictmax789hu")
def api_predict_mx_hu():
    """[MAX789 · HŨ] — config riêng MX_HU_CFG · data riêng mx_hu.json · nguồn: list nhiều phiên (cùng định dạng Max789 MD5). CHỈ key game Max789 / panel."""
    return _hit_predict(HIT_TABLES["max789hu"])


# ─ phạm vi lịch sử: tên game / tên bàn -> tập khoá bàn (dùng chung cho clear · regrade · wipe) ─
_HIST_GAME_SETS = {"hitclub": ("hittxthuong", "hittxmd5"), "lc": ("lcmd5", "lchu"), "lc79": ("lcmd5", "lchu"),
                   "tele68txmd5": ("lcmd5",), "tele68": ("lcmd5",), "betvip": ("betvipmd5", "betviphu"), "bv": ("betvipmd5", "betviphu"),
                   "max789": ("max789md5", "max789hu"), "mx": ("max789md5", "max789hu")}
_HIST_BAD_GAME = 'game phai la "sun", "hittxthuong", "hittxmd5", "hitclub", "lcmd5", "lchu", "betvip", "betvipmd5", "betviphu", "max789", "max789md5", "max789hu" hoac "all"'


def _hist_scope(g):
    """Tên game / bàn -> tập khoá bàn (set); None nếu tên không hợp lệ."""
    if g == "all":
        return {"sun"} | set(HIT_TABLES)
    if g in _HIST_GAME_SETS:
        return set(_HIST_GAME_SETS[g])
    if g == "sun" or g in HIT_TABLES:
        return {g}
    return None


@app.route("/api/history/clear", methods=["POST"])
def api_history_clear():
    """Xóa LỊCH SỬ DỰ ĐOÁN hiển thị: {"game": "sun" | "hittxthuong" | "hittxmd5" | "hitclub" (cả 2 bàn Hit) | "all"}. Chỉ đặt mốc ẩn (xem khối CONFIG XÓA LỊCH SỬ) —
    KHÔNG xóa dữ liệu nào khác và KHÔNG ảnh hưởng logic / WR / AF dự đoán. Trả {"ok":true,"da_xoa":{"sun":N,"hittxthuong":M}} (N, M = số ván vừa ẩn). Key chỉ xóa được game mà nó thuộc về."""
    if not HIST_CLEAR_ENABLED:
        return _json({"ok": False, "loi": "tinh nang xoa lich su dang tat (SUNVIW_HIST_CLEAR=0)"}, 403)
    ensure_poller()
    b = request.get_json(silent=True) or {}
    g = str(b.get("game") or "").strip().lower()
    want = _hist_scope(g)
    if want is None:
        return _json({"ok": False, "loi": _HIST_BAD_GAME}, 400)
    allow = _key_tables(getattr(flask_g, "key_game", "all"))      # key game Sun -> chỉ {"sun"} · key game Hit -> 2 bàn Hit · KEY_GATE_API tắt -> tất cả
    if not (want & allow):
        return _json({"ok": False, "sai_game": True, "loi": "key cua ban khong thuoc game nay, khong xoa duoc lich su game do"}, 403)
    want &= allow                                                 # "all" / "hitclub" với key 1 game -> chỉ xóa phần game của key
    done = {}
    if "sun" in want:
        with _state_lock:
            res = _state["result"]
        rows = res["hist"] if res else []                 # mới -> cũ: ván đầu = ván đã chấm mới nhất đang hiển thị
        hide = hist_hidden_upto("sun")
        shown = [r for r in rows if r["phien"] > hide]
        if shown:
            hist_clear("sun", shown[0]["phien"])
        done["sun"] = len(shown)
    for key, tb in HIT_TABLES.items():                    # 2 bàn HITCLUB: mỗi bàn một mốc riêng
        if key in want:
            with tb.slock:
                res = tb.state["result"]
            rows = res["hist"] if res else []
            hide = hist_hidden_upto(key)
            shown = [r for r in rows if r["phien"] > hide]
            if shown:
                hist_clear(key, shown[0]["phien"])
            done[key] = len(shown)
    return _json({"ok": True, "da_xoa": done})


@app.route("/api/history/regrade", methods=["POST"])
def api_history_regrade():
    """TÍNH LẠI đúng/sai của TOÀN BỘ ván đã lưu theo CONFIG HIỆN TẠI: {"game": "sun" | "hittxthuong" | "hittxmd5" | "hitclub" | "lcmd5" | "lchu" | "all"}.
    Dùng khi vừa đổi config (ngưỡng AF · bẻ final · WR...) rồi khởi động lại tool: lịch sử vẫn giữ, nhưng đúng/sai được chấm lại bằng config mới ngay,
    không phải đợi ván mới. Mặc định KHÔNG chạy lại 13 logic (dùng votes đã lưu) nên nhanh; riêng ván nào được tính bằng số ván data (DATA_WIN) khác hiện tại thì chạy lại 13 logic cho ván đó (vài giây tới vài chục giây tuỳ số ván). Không đụng mốc \"Xóa lịch sử\".
    Trả {"ok":true,"ket_qua":{"sun":{"so_van":N,"doi_du_doan":M,"truoc":{"dung","tong"},"sau":{"dung","tong"}}}}."""
    ensure_poller()
    b = request.get_json(silent=True) or {}
    g = str(b.get("game") or "").strip().lower()
    want = _hist_scope(g)
    if want is None:
        return _json({"ok": False, "loi": _HIST_BAD_GAME}, 400)
    allow = _key_tables(getattr(flask_g, "key_game", "all"))
    if not (want & allow):
        return _json({"ok": False, "sai_game": True, "loi": "key cua ban khong thuoc game nay"}, 403)
    want &= allow
    done = {}
    try:
        if "sun" in want:
            with _state_lock:
                have = _state["result"] is not None
            if not have:
                try:
                    refresh()
                except Exception:  # noqa: BLE001
                    pass
            done["sun"] = sun_regrade()
        for key, tb in HIT_TABLES.items():
            if key in want and tb.active:
                done[key] = tb.regrade()
    except Exception as e:  # noqa: BLE001
        return _err500(e, request.path)
    return _json({"ok": True, "ket_qua": done})


@app.route("/api/history/wipe", methods=["POST"])
def api_history_wipe():
    """XÓA SẠCH DATA của game: {"game": "sun" | "hittxthuong" | "hittxmd5" | "hitclub" | "lcmd5" | "lchu" | "all", "confirm": true}.
    Khác \"Xóa lịch sử\" (chỉ ẩn): lệnh này xóa thật lịch sử xúc xắc + ván đã chấm + mốc ẩn của game đó, rồi tool đếm lại từ đầu (WR / AF cũng bắt đầu lại).
    Bắt buộc \"confirm\": true. Không hoàn tác được."""
    if not HIST_CLEAR_ENABLED:
        return _json({"ok": False, "loi": "tinh nang xoa dang tat (SUNVIW_HIST_CLEAR=0)"}, 403)
    ensure_poller()
    b = request.get_json(silent=True) or {}
    if b.get("confirm") is not True:
        return _json({"ok": False, "loi": 'can {"confirm": true}'}, 400)
    g = str(b.get("game") or "").strip().lower()
    want = _hist_scope(g)
    if want is None:
        return _json({"ok": False, "loi": _HIST_BAD_GAME}, 400)
    allow = _key_tables(getattr(flask_g, "key_game", "all"))
    if not (want & allow):
        return _json({"ok": False, "sai_game": True, "loi": "key cua ban khong thuoc game nay"}, 403)
    want &= allow
    done = {}
    try:
        if "sun" in want:
            done["sun"] = sun_wipe()
        for key, tb in HIT_TABLES.items():
            if key in want:
                done[key] = tb.wipe()
    except Exception as e:  # noqa: BLE001
        return _err500(e, request.path)
    return _json({"ok": True, "da_xoa": done})


HEALTH_PUBLIC = _env_bool("SUNVIW_HEALTH_PUBLIC", True)   # 0 = /health cũng 404 (chỉ đặt 0 nếu nền tảng KHÔNG dùng healthcheck đường này)


@app.route("/health")
def health_public():
    """Công khai (healthcheck / uptime monitor): CHỈ báo sống. Không lộ logic, cấu hình, đường dẫn, upstream, dự đoán chờ."""
    if not HEALTH_PUBLIC:
        abort(404)
    ensure_poller()
    return _json({"ok": True})


def _scrub_pub(o):
    """Ẩn URL nguồn dữ liệu + đường dẫn file khỏi dữ liệu chẩn đoán trả ra (không lộ nơi lưu / nguồn kể cả với admin)."""
    if isinstance(o, dict):
        return {k: _scrub_pub(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_scrub_pub(v) for v in o]
    if isinstance(o, str):
        o = re.sub(r"https?://\S+", "[da an]", o)
        return o.replace(DATA_DIR, "<data>") if DATA_DIR else o
    return o


@app.route("/api/admin/health")
def health():
    """Health ĐẦY ĐỦ (bộ logic, ngưỡng AF, config bàn, nguồn SUN WebSocket, file) — CHỈ admin chính."""
    _s, _e = _need_main()
    if _e:
        return _e
    ensure_poller()
    with _state_lock:
        s = {k: _state[k] for k in ("latest", "error", "updated", "checked", "polls")}
    s.update(ok=s["error"] is None and s["latest"] is not None, nguon_sun=SUN_FEED.status(),
             poll_sec=POLL_SEC, wr_window=WR_WINDOW, be_final=FLIP_FINAL,
             wr_weights=wr_weights_full(), wr_flip=WR_FLIP_WEIGHT, wr_decay=WR_DECAY, wr_floor=WR_FLOOR, wr_newest=WR_WEIGHT_NEWEST,       # trọng số cũ nhất -> mới nhất
             hist_keep=HIST_KEEP, data_win=DATA_WIN, persist_keep=PERSIST_KEEP, bo_logic=SUN_NAMES,
             af=dict(bat=AF_ENABLED, chi_be_vao_nhom=AF_GROUP_FLIPPED_ONLY, can_da_so_nhom=AF_GROUP_NEED_MAJORITY, doi_che_do_de=AF_SWITCH, phieu_doi_che_do=AF_SWITCH_NEED, flip_low=AF_FLIP_LOW, flip_high=AF_FLIP_HIGH, min_games=AF_MIN_GAMES, mode_window=AF_MODE_WINDOW,
                     vung_be=dict(bat=AF_FLIP_BAND, thap=[AF_FLIP_LOW_MIN, AF_FLIP_LOW_MAX], cao=[AF_FLIP_HIGH_MIN, AF_FLIP_HIGH_MAX]),
                     mode_min=AF_MODE_MIN, mode_below=AF_MODE_BELOW, be_che_do=AF_MODE_FLIP, be_final_af=AF_FLIP_FINAL,
                     be_final_cao_thap=AF_FLIP_FINAL_CT, be_final_cao=AF_FLIP_FINAL_CAO, be_final_thap=AF_FLIP_FINAL_THAP, be_final_all=AF_FLIP_FINAL_ALL),
             xoa_lich_su=dict(bat=HIST_CLEAR_ENABLED, sun_an_den_phien=hist_hidden_upto("sun")),
             ips=ip_health(), panel_duyet=panel_health(), off_server={k: v["off"] for k, v in offsrv_state()["tables"].items()}, tu_kiem_tra_bao_mat=_SELFCHECK or "ok",
             luu_tru=dict(thu_muc=DATA_DIR, ben=DATA_PERSISTENT, tren_railway=ON_RAILWAY, file_key=KEYS_PATH, key_tinh_han_tu_kich_hoat=KEY_START_ON_ACTIVATE,
                          khoi_dong_dau=BOOT_INFO.get("first"), so_lan_khoi_dong=BOOT_INFO.get("count"),
                          canh_bao=(None if DATA_PERSISTENT else "Dang chay tren Railway nhung CHUA co Volume -> key / lich su game se MAT sau moi lan deploy. Gan Volume (mount path /data) cho service.")))
    s["hitclub"] = {"bat": HIT_ENABLED, "ban": {k: tb.health() for k, tb in HIT_TABLES.items() if tb.kgame == "hit"}}
    s["lc79"] = {"bat": LC_ENABLED, "ban": {k: tb.health() for k, tb in HIT_TABLES.items() if tb.kgame == "lc79"}}
    s["betvip"] = {"bat": BV_ENABLED, "ban": {k: tb.health() for k, tb in HIT_TABLES.items() if tb.kgame == "betvip"}}
    s["max789"] = {"bat": MX_ENABLED, "ban": {k: tb.health() for k, tb in HIT_TABLES.items() if tb.kgame == "max789"}}
    s["autobet"] = ab_health()
    return _json(_scrub_pub(s))


# ═══════════════════════════════════════════════════════════════════════════
#  🤖  AUTO CƯỢC + AUTO RÚT LC79  (tách từ bot_lc79_v25.py — bản WEB, không còn Telegram)
# ═══════════════════════════════════════════════════════════════════════════
#   Trang điều khiển:  GET /tool/autocuoc   (cùng cơ chế DUYỆT THIẾT BỊ như /api/html: máy lạ thấy bảng "đang chờ admin duyệt")
#   Nguồn dự đoán:    2 BÀN — LC MD5 (HIT_TABLES["lcmd5"], WS wss://wtxmd52.tele68.com/txmd5/ · namespace /txmd5) và LC HŨ (HIT_TABLES["lchu"], WS wss://wtx.tele68.com/tx/ · namespace /tx) — dùng ĐÚNG dự đoán final mà /api/predictlcmd5 · /api/predictlchu đang trả.
#   MỖI BÀN = 1 PHIÊN RIÊNG của tài khoản: luật cược riêng, sổ cược + WebSocket riêng, bật / tắt độc lập. Các mốc theo SỐ DƯ VÍ dùng CHUNG (ví chung 2 bàn):
#   dừng khi số dư đạt mục tiêu (+ tự rút: toàn bộ lãi / toàn bộ số dư / số cố định) · sàn số dư giữ vốn · chốt lời đuổi — chạm mốc nào cũng dừng cả 2 bàn. 1 lần đăng nhập = 1 tab tài khoản chứa đủ 2 bàn; MD5 và Hũ dùng chung 1 ví.
#                     Mỗi phiên mới có dự đoán (tb.pending) -> đặt cược tự động · khi API trả kết quả phiên đó -> chấm thắng/thua rồi tính tiền cược phiên kế.
#   Mỗi tài khoản LC79 = 1 phiên auto cược chạy luồng riêng (nhiều tài khoản chạy song song). Tất cả tính năng bật / tắt ngay trên trang, đổi khi đang chạy cũng được:
#     · Cược gốc: cố định hoặc % số dư ví (tự co giãn theo vốn)
#     · Khi THUA: giữ / về gốc / gấp thếp (hệ số tuỳ chỉnh) / GỠ LỖ (1 ván thắng bù hết lỗ chuỗi + lãi 1 ván gốc) / FIBONACCI · x2 một lần sau N thua · giảm cược sau N thua
#     · Khi THẮNG: giữ nguyên / reset về gốc / x2 sau N ván thắng liên tiếp (về gốc hoặc giữ x2 tới khi thua)
#     · Bảo vệ vốn: TRẦN CƯỢC (giữ ở trần / về gốc) · SỐ LẦN GẤP TỐI ĐA · pause khi thua N ván (theo dõi ảo, thắng M ván thì cược lại)
#     · Hướng cược: theo / ngược dự đoán / tự đảo chiều sau N thua · LỌC PHONG ĐỘ (dự đoán N ván gần nhất đúng < X% -> bỏ ván / cược ngược) · chỉ cược 1 cửa
#     · Dừng riêng bàn: chốt lãi · cắt lỗ · thua N ván thật liên tiếp · sau N ván · sau N phút
#     · Dừng chung: SỐ DƯ ĐẠT MỤC TIÊU (đối soát ví thật trước) + tự rút · SÀN SỐ DƯ · CHỐT LỜI ĐUỔI (JWT hết hạn tự đăng nhập lại 1 lần)
#   [v-ws2] Cược CHỈ qua WS (/txmd5 · /tx, luôn kèm token) · server xác nhận bằng ["bet-result", {postBalance}] (lỗi: out_of_time... -> huỷ cược khỏi sổ ngay) · chỉ cược khi ván dự đoán == ván WS đang mở
#   [v-ws2] Số dư: WS /minigame đẩy ["BALANCE_UPDATE", số_dư] (1 kết nối / tài khoản, 2 bàn dùng chung) -> đọc 1 lần sau khi cược + sau kết quả của BÀN NÀO cũng được; REST chỉ là dự phòng và 401 của REST KHÔNG còn bị coi là 'JWT hết hạn'
#                  Env: AUTOBET_MG_WS_URL (URL thật của dòng minigame/?EIO=4... trong DevTools) · AUTOBET_MG_WS=0 · AUTOBET_WS_MATCH=0 · AUTOBET_WS_BET_RESULT_EVENTS · AUTOBET_WS_BET_ERR_EVENTS
#   Biến môi trường:  AUTOBET=0 (tắt hẳn) · AUTOBET_PATH (file lưu phiên) · AUTOBET_SAVE_PW=1 (lưu mật khẩu LC79 vào file để tự chạy lại sau restart — MẶC ĐỊNH TẮT, mật khẩu chỉ nằm trong RAM)
#   ⚠ Auto cược chạy trong tiến trình server ⇒ chạy gunicorn với 1 WORKER (vd:  gunicorn sunviw_api:app --workers 1 --threads 8). Có khoá file chống 2 worker cùng đặt cược 1 ván.
import urllib.error  # noqa: E402
import urllib.parse  # noqa: E402

try:
    import fcntl  # noqa: E402
except ImportError:  # Windows
    fcntl = None

AB_ENABLED = _env_bool("AUTOBET", True)
AB_FEED_KEY = "lcmd5"            # bàn nguồn dự đoán
AB_MULTI = 1.98                        # hệ số nhân tiền thắng
AB_PATH = os.environ.get("AUTOBET_PATH", _data_path("autobet_sessions.json"))
AB_LOCK_PATH = AB_PATH + ".lock"
AB_SAVE_PW = _env_bool("AUTOBET_SAVE_PW", False)
AB_SETTLE = 2.5                         # giây tối thiểu sau 1 sự kiện (đặt cược / có kết quả / rút) mới tin số dư thật đọc được — nhà cái cần thời gian trừ / cộng tiền
AB_RECON_TRIES = 8                      # số lần đọc ví thật tối đa cho 1 lần ĐỐI SOÁT (cách nhau AB_RECON_GAP giây)
AB_RECON_GAP = 1.5
AB_RECON_MAX = _env_num("AUTOBET_RECON_MAX", 1.2, float)   # chênh lệch ví thật so với sổ cược chỉ được tính vào LÃI/LỖ khi <= hệ số này x tổng tiền cược các ván vừa chấm (lớn hơn = nạp / rút tay -> chỉ chỉnh số dư)
_ab_mult = {}                           # bàn -> hệ số thắng HỌC TỪ VÍ THẬT (mặc định AB_MULTI)
_ab_mult_obs = {}                       # bàn -> lần quan sát gần nhất (cần 2 lần liên tiếp khớp mới áp dụng)
_ab_recon_lk = threading.RLock()        # ví là CHUNG cho 2 bàn -> đối soát tuần tự
AB_SYNC_DELAY = 2.0                     # giây chờ sau khi CÓ KẾT QUẢ ván rồi mới quét số dư thật (chỉ quét theo sự kiện: sau khi đặt cược + sau kết quả, KHÔNG quét định kỳ)
AB_TICK = 1.5                          # giây giữa 2 lần kiểm tra phiên mới / kết quả
AB_SERIES_KEEP = 1500                  # số ván giữ cho biểu đồ
AB_LOG_KEEP = 80
AB_MAX_SESSIONS = 20
AB_KEY_RECHECK = 30                     # giây giữa 2 lần kiểm tra key chủ của phiên đang chạy (hết hạn -> tự dừng)
AB_BET_RETRY = 3                       # nhà cái từ chối rõ ràng (HTTP lỗi) thì thử lại tối đa N lần trong cùng phiên

AB_ORIGIN = os.environ.get("AUTOBET_ORIGIN", "https://play.lc79x.bet").strip().rstrip("/")   # web LC79 hiện tại (trước là tele68.com)
AB_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Origin": AB_ORIGIN,
    "Referer": AB_ORIGIN + "/",
}
AB_P = {"cp": "R", "cl": "R", "pf": "web"}

# ── Auto rút: hạn mức / mệnh giá (sửa cho khớp LC79) ──
_AB_AT_DEFAULT = ["ef1824c574ee1af6051d14ba998ceb9d", "4ae3141f18b0b121291eac1dddf10f44"]      # dự phòng — nên đặt AUTOBET_AT_TOKENS (cách nhau dấu phẩy) rồi xoá 2 giá trị này khỏi code
AB_AT_TOKENS = [t.strip() for t in os.environ.get("AUTOBET_AT_TOKENS", "").split(",") if t.strip()] or _AB_AT_DEFAULT
_ab_at = {"v": AB_AT_TOKENS[0]}
AB_MOMO_AMOUNTS = [100_000, 200_000, 300_000, 500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000]
AB_MOMO_MIN, AB_MOMO_MAX = 200_000, 10_000_000   # hạn mức MỖI LỆNH của LC79 (khớp lc79_rut_tien.py: 200.000 – 10.000.000). Trước đây để max 1.000.000 -> rút "toàn bộ số dư" > 1tr bị chặn
AB_BANK_AMOUNTS = list(AB_MOMO_AMOUNTS)   # chưa rõ mệnh giá ngân hàng thật của LC79 -> để giống Momo cho an toàn
AB_BANK_MIN, AB_BANK_MAX = 200_000, 10_000_000
AB_CASHOUT_URL = {"momo": "https://gameapi.tele68.com/v1/payment-app/cash-out/momo",     # ĐÚNG 2 endpoint web LC79 dùng (trước đây thử bừa 4 URL, Momo cũng bị gửi vào cash-out/bank)
                  "bank": "https://gameapi.tele68.com/v1/payment-app/cash-out/bank"}
AB_MIN_STAKE = _env_num("AUTOBET_MIN_STAKE", 1000, int)   # mức cược tối thiểu của LC79: đoạn «rút xong cược tiếp» coi số dư còn dưới mức này là đã hết
_ab_acc_at = {}                           # username (thường) -> accessToken RIÊNG của tài khoản đó (lấy lúc đăng nhập). Lệnh rút / lấy ví PHẢI dùng token này, không dùng token mặc định ở trên
AB_WD_COOLDOWN = 60                       # rút lỗi -> chờ N giây mới thử lại
AB_WD_MAX_FAILS = 3                       # lỗi liên tiếp N lần -> tự tắt auto rút


def _ab_req(method, url, params=None, jwt=None, body=None, timeout=12):
    """HTTP (urllib, không cần thư viện ngoài) -> (status, json|None, raw_text). Lỗi mạng / timeout thì ném exception."""
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    h = dict(AB_HEADERS)
    if jwt:
        h["Authorization"] = "Bearer " + jwt
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            st, raw = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        st = e.code
        try:
            raw = e.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            raw = ""
    try:
        js = json.loads(raw) if raw else None
    except ValueError:
        js = None
    return st, js, raw


def ab_login(username, password):
    """Đăng nhập LC79 -> (jwt, balance, nick, loi). jwt = None nếu thất bại."""
    pw_md5 = hashlib.md5(password.encode("utf-8")).hexdigest()
    access_token, nick = "", username
    try:                                                    # BƯỚC 1: lấy accessToken + nickName
        st, g, _ = _ab_req("GET", "https://apifo88daigia.tele68.com/api",
                           {"c": "3", "un": username, "pw": pw_md5, **AB_P, "at": ""}, timeout=12)
        if st == 200 and isinstance(g, dict):
            access_token = g.get("accessToken") or ""
            sk = g.get("sessionKey") or ""
            if sk:
                try:
                    dec = base64.b64decode(sk + "=" * (-len(sk) % 4)).decode("utf-8", errors="ignore")
                    m = re.search(r'"nicknam[eE]"\s*:\s*"([^"]+)"', dec, re.I)
                    if m:
                        nick = m.group(1)
                except Exception:  # noqa: BLE001
                    pass
            if nick == username:
                nick = g.get("nickName") or g.get("username") or username
    except Exception:  # noqa: BLE001
        pass
    if access_token:
        _ab_acc_at[_ab_ukey(username)] = access_token       # dùng cho lệnh rút + lấy ví (tham số `at` phải là token CỦA tài khoản này)
    full = {"username": username, "password": password, "nickName": nick,
            "accessToken": access_token, "isLogin": bool(access_token), "money": 0}
    bodies = ([{"nickName": nick, "accessToken": access_token}] if access_token else []) + [full]   # web LC79 hiện chỉ gửi nickName + accessToken
    d = None
    for body in bodies:                                     # BƯỚC 2: JWT (sống expiresIn = 28800s = 8 giờ)
        try:
            st, dd, _ = _ab_req("POST", "https://wlb.tele68.com/v1/lobby/auth/login", {**AB_P, "at": ""}, body=body, timeout=12)
        except Exception as e:  # noqa: BLE001
            return None, 0, nick, f"Không kết nối được LC79 ({type(e).__name__})"
        if st == 200 and isinstance(dd, dict) and dd.get("token"):
            d = dd
            break
    if d is None:
        return None, 0, nick, "Sai tên đăng nhập / mật khẩu (hoặc LC79 từ chối đăng nhập)"
    remote = d.get("remoteLoginResp") or {}
    money = int(remote.get("money") or 0)
    if money <= 0:                                          # login không còn trả số dư -> hỏi API số dư riêng
        real = ab_fetch_balance(d["token"])
        if real is not None:
            money = real
    return d["token"], money, remote.get("nickName", nick), ""


def _ab_jwt_claim(jwt, name):
    try:
        p = jwt.split(".")[1]
        v = int(json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4))).get(name) or 0)
    except Exception:  # noqa: BLE001
        return 0
    return v // 1000 if v > 10**11 else v                   # claim tính bằng mili-giây -> đổi ra giây


def _ab_jwt_exp(jwt):
    """Thời điểm (epoch) JWT hết hạn, đọc từ claim exp; không đọc được -> 0."""
    return _ab_jwt_claim(jwt, "exp")


def _ab_pick_money(d):
    """Tìm số dư trong JSON LC79 — chấp nhận cả số dư = 0 (trước đây `or` coi 0 là 'không có' -> báo nhầm JWT hết hạn)."""
    if not isinstance(d, dict):
        return None
    for o in (d, d.get("data"), d.get("remoteLoginResp"), d.get("user")):
        if isinstance(o, dict):
            for k in ("money", "balance", "gold", "coin"):
                v = o.get(k)
                if v is not None and not isinstance(v, bool):
                    try:
                        return int(float(v))
                    except (TypeError, ValueError):
                        pass
    return None


_ab_dead_jwt = set()          # token bị WS (/tx · /txmd5 · /minigame) từ chối rõ ràng (connect_error auth) — KHÔNG còn bị REST số dư đánh dấu bừa (REST 401 ≠ token chết -> gây vòng đăng nhập lại)
_ab_rest_deny = {}            # token -> lần cuối REST số dư trả 401/403 (chỉ để tham khảo / chẩn đoán)
_ab_login_locks = {}          # username -> Lock: 2 bàn không đăng nhập chồng nhau (đá token của nhau)


def ab_jwt_dead(jwt, margin=900):
    """True = token trống / WS từ chối rõ ràng / đã hết hạn / sắp hết hạn trong `margin` giây.
    Token sống ngắn (exp - iat nhỏ) thì margin tự co lại (tối đa 10% tuổi thọ) — không coi token VỪA cấp là 'sắp hết hạn' rồi đăng nhập lại liên tục."""
    if not jwt or jwt in _ab_dead_jwt:
        return True
    ex = _ab_jwt_exp(jwt)
    if not ex:
        return False
    left = ex - time.time()
    if left <= 0:
        return True
    if margin > 0:
        iat = _ab_jwt_claim(jwt, "iat")
        life = ex - iat if iat and ex > iat else 0
        if life:
            margin = min(margin, max(30, life * 0.1))
    return left < margin


def ab_fetch_balance(jwt):
    """Số dư thật từ server LC79 (0 là số dư hợp lệ). None = JWT hết hạn (401/403) hoặc không đọc được."""
    if not jwt:
        return None
    for url in ("https://wlb.tele68.com/v1/lobby/user/info", "https://wlb.tele68.com/v1/lobby/wallet/balance"):
        try:
            st, d, _ = _ab_req("GET", url, AB_P, jwt=jwt, timeout=10)
        except Exception:  # noqa: BLE001
            continue
        if st in (401, 403):
            if len(_ab_rest_deny) > 50:
                _ab_rest_deny.clear()
            _ab_rest_deny[jwt] = time.time()                # REST số dư từ chối ≠ token chết (WS vẫn dùng được): KHÔNG đánh dấu chết nữa — chỉ WS connect_error mới đánh dấu
            return None
        if st == 200:
            m = _ab_pick_money(d)
            if m is not None:
                return m
    return None


# ── Auto cược qua WebSocket Socket.IO (namespace /txmd5) — thay cho POST REST cũ ──
#   Nghe:  42/txmd5,["tick-update", {id, tick, subTick, state, data, timestamp}]
#          state == BETTING -> MỞ cược
#   Gửi:   CHỈ qua WS (không POST HTTP):  42/<ns>,<ackId>["bet", {"type": "XIU"|"TAI", "amount": 1000}]
#   Kết nối luôn kèm token (header Authorization + packet 40 {"token": "<jwt>"})
#   Env:   AUTOBET_WS_URL · AUTOBET_WS_NS · AUTOBET_WS_BET_STATES · AUTOBET_WS_AUTH · AUTOBET_WS_RESULT_STATES · AUTOBET_WS_RESULT_EVENTS
#   Lỗi WS (thiếu thư viện, sai URL, namespace từ chối, mất tick...) được ghi vào NHẬT KÝ phiên auto cược + trường "ws" trong JSON phiên.
#   Cần: pip install websocket-client
_AB_WS_URL_ENV = os.environ.get("AUTOBET_WS_URL", "").strip()
AB_WS_URLS = [_AB_WS_URL_ENV] if _AB_WS_URL_ENV else [         # URL WS thật copy từ DevTools (path là /txmd5/, KHÔNG phải /socket.io/); đặt AUTOBET_WS_URL để đổi. Các URL sau chỉ là dự phòng nếu URL đầu nối lỗi
    "wss://wtxmd52.tele68.com/txmd5/?EIO=4&transport=websocket",
    "wss://wtxmd52.tele68.com/txmd5/?EIO=4&transport=websocket&cp=R&cl=R&pf=web",
    "wss://wlb.tele68.com/socket.io/?EIO=4&transport=websocket&cp=R&cl=R&pf=web",
]
AB_WS_URL = AB_WS_URLS[0]
AB_WS_NS = os.environ.get("AUTOBET_WS_NS", "/txmd5")
AB_WS_BET_STATES = {x.strip().upper() for x in os.environ.get("AUTOBET_WS_BET_STATES", "BETTING").split(",") if x.strip()}

# ── 2 BÀN CƯỢC: MD5 (namespace /txmd5) + HŨ (namespace /tx) — mỗi bàn 1 phiên auto cược RIÊNG (WS riêng · config riêng · sổ cược riêng) ──
#   Bàn HŨ:  wss://wtx.tele68.com/tx/?EIO=4&transport=websocket   (copy từ DevTools)
#            nghe  42/tx,["tick-update", {id, tick, subTick, state: "BETTING", ...}]   · cược  42/tx,<ack>["bet", {"type": "TAI"|"XIU", "amount": 1000}]
#   Env bàn HŨ:  AUTOBET_HU_WS_URL · AUTOBET_HU_WS_NS (mặc định /tx)
_AB_HU_WS_URL_ENV = os.environ.get("AUTOBET_HU_WS_URL", "").strip()
AB_TABLES = {
    "lcmd5": {"label": "LC MD5", "short": "MD5", "ws_urls": AB_WS_URLS, "ns": AB_WS_NS},
    "lchu": {"label": "LC Hũ", "short": "HŨ",
             "ws_urls": [_AB_HU_WS_URL_ENV] if _AB_HU_WS_URL_ENV else [
                 "wss://wtx.tele68.com/tx/?EIO=4&transport=websocket",
                 "wss://wtx.tele68.com/tx/?EIO=4&transport=websocket&cp=R&cl=R&pf=web",
             ],
             "ns": os.environ.get("AUTOBET_HU_WS_NS", "/tx")},
}
AB_TABLE_KEYS = tuple(AB_TABLES)
AB_WS_RESULT_STATES = {x.strip().upper() for x in os.environ.get("AUTOBET_WS_RESULT_STATES", "RESULT").split(",") if x.strip()}
AB_WS_RESULT_EVENTS = {x.strip() for x in os.environ.get("AUTOBET_WS_RESULT_EVENTS", "session-result").split(",") if x.strip()}
AB_WS_STALE = 15.0          # quá N giây không nhận tick-update -> coi như mất đồng bộ
AB_WS_BET_RESULT_EVENTS = {x.strip() for x in os.environ.get("AUTOBET_WS_BET_RESULT_EVENTS", "bet-result").split(",") if x.strip()}   # server xác nhận cược: ["bet-result", {postBalance, amount, type}] (postBalance = số dư ví NGAY SAU khi trừ tiền cược)
AB_WS_BET_ERR_EVENTS = {x.strip() for x in os.environ.get("AUTOBET_WS_BET_ERR_EVENTS", "bet-error,error,bet-failed").split(",") if x.strip()}
AB_WS_MATCH = _env_bool("AUTOBET_WS_MATCH", True)   # chỉ cược khi ván dự đoán == ván WS đang mở (tránh cược nhầm ván khi API lịch sử trễ)
AB_WS_SETTLE = 0.8          # đã có WS đẩy số dư -> chỉ cần đợi ~0.8s sau sự kiện tiền là đọc được số dư thật (REST thì đợi AB_SETTLE)

# ── WS SỐ DƯ (namespace /minigame): server ĐẨY ["BALANCE_UPDATE", <số dư>] mỗi khi ví đổi (cược / thắng / nạp / rút) -> mỗi lần đẩy chính là số dư LÚC ĐÓ ──
#   1 kết nối / tài khoản, dùng chung cho cả 2 bàn (MD5 + Hũ chung 1 ví). Thay cho REST số dư (REST hay 401 -> vòng "JWT hết hạn" đăng nhập lại liên tục). WS chưa nối được thì tự dùng REST dự phòng.
#   Env: AUTOBET_MG_WS=0 (tắt) · AUTOBET_MG_WS_URL (copy từ DevTools: tab Network -> dòng minigame/?EIO=4... -> Headers -> Request URL) · AUTOBET_MG_WS_NS (mặc định /minigame)
AB_MG_ON = _env_bool("AUTOBET_MG_WS", True)
_AB_MG_URL_ENV = os.environ.get("AUTOBET_MG_WS_URL", "").strip()
AB_MG_WS_URLS = [_AB_MG_URL_ENV] if _AB_MG_URL_ENV else [          # chỉ là ĐOÁN theo mẫu wchat/wtx/wlb — nên đặt AUTOBET_MG_WS_URL bằng URL thật
    "wss://wminigame.tele68.com/minigame/?EIO=4&transport=websocket",
    "wss://wlb.tele68.com/minigame/?EIO=4&transport=websocket",
    "wss://wmg.tele68.com/minigame/?EIO=4&transport=websocket",
]
AB_MG_WS_NS = os.environ.get("AUTOBET_MG_WS_NS", "/minigame")
AB_MG_WS_EVENTS = {x.strip() for x in os.environ.get("AUTOBET_MG_WS_EVENTS", "BALANCE_UPDATE").split(",") if x.strip()}
AB_MG_STALE = 75.0          # quá N giây không nhận gì (server ping mỗi ~25s) -> coi WS số dư mất kết nối, dùng REST


def ab_mult(table):
    """Hệ số tiền thắng đang dùng cho bàn: giá trị đã HỌC từ ví thật, chưa có thì AB_MULTI."""
    return _ab_mult.get(table) or AB_MULTI


def _ab_url_host(u):
    try:
        return urllib.parse.urlsplit(u).netloc or u[:40]
    except Exception:  # noqa: BLE001
        return u[:40]


class AbWs:
    """Kết nối Socket.IO (Engine.IO v4) tới namespace của BÀN (/txmd5 cho MD5 · /tx cho HŨ) cho 1 phiên: NGHE tick-update (state) để biết lúc nào mở cược.
    Lỗi kết nối được ghi thẳng vào nhật ký phiên (không còn im lặng); nối lỗi thì tự thử URL kế tiếp / vào namespace không kèm token."""

    def __init__(self, sess):
        self.sess = sess
        self.t = AB_TABLES.get(getattr(sess, "table", "lcmd5")) or AB_TABLES["lcmd5"]   # cấu hình WS của bàn (url · namespace · url cược dự phòng)
        self.ns = self.t["ns"]
        self.ws = None
        self.stop_flag = False
        self.connected = False          # đã vào namespace
        self.state = ""
        self.round_id = 0
        self.tick = 0
        self.last_tick_t = 0.0
        self.bet_round = 0              # round id đã gửi cược (chặn cược đôi cùng 1 ván)
        self.thread = None
        self.last_err = ""
        self._tick_logged = False
        self._ack_id = 0                # số ack tăng dần cho event bet
        self._res_round = 0             # ván đã báo kết quả (mỗi ván gọi số dư 1 lần)
        self._ev_budget = 10            # số event KHÁC tick-update được ghi vào nhật ký (để thấy server phản hồi cược thế nào)
        self._url_i = 0                 # chỉ số URL đang thử
        self._t_conn = 0.0              # lúc mở kết nối gần nhất
        self._logged = {}               # chống spam nhật ký: nội dung -> lần ghi gần nhất
        self._closing = False           # đang CHỦ ĐỘNG đóng (restart / stop / watchdog): websocket-client khi đó hay ném AttributeError 'NoneType' ... 'sock' — vô hại, không báo là "WS lỗi"
        self._br_lk = threading.Lock()
        self._sent = None               # lệnh cược vừa gửi: {round, amount, type, t, entry, acked, failed, post}

    # ── tiện ích ──
    def _log_once(self, kind, msg, every=60.0):
        now = time.time()
        if now - self._logged.get(msg, 0.0) < every:
            return
        self._logged[msg] = now
        if len(self._logged) > 30:
            self._logged.clear()
        try:
            self.sess.log(kind, msg)
        except Exception:  # noqa: BLE001
            pass

    def healthy(self):
        """True = đang nhận tick-update đều (WS dùng được)."""
        return bool(self.connected and self.last_tick_t and time.time() - self.last_tick_t < AB_WS_STALE)

    def info(self):
        return {"ok": self.healthy(), "state": self.state or None, "err": self.last_err or None,
                "age": (round(time.time() - self.last_tick_t, 1) if self.last_tick_t else None),
                "fallback": False}

    def watchdog(self):
        """Session gọi mỗi nhịp: WS không khoẻ thì báo lý do vào nhật ký (tối đa 1 lần / 90s) và ép nối lại bằng URL / kiểu auth khác."""
        if self.stop_flag or self.healthy():
            return
        reason = self.last_err or ("đã nối nhưng chưa nhận tick-update" if self.connected else "chưa kết nối được")
        tail = "chỉ cược qua WS nên đang chờ nối lại"
        self._log_once("warn", f"WS chưa nghe được state ({reason}) — {tail}", every=90.0)
        if self._t_conn and time.time() - self._t_conn > 20 and self.ws is not None:   # nối >20s mà không có tick -> đóng để vòng lặp thử URL / auth kế
            self._kill()

    # ── vòng đời ──
    def start(self):
        if self.thread and self.thread.is_alive():
            return
        try:
            import websocket  # noqa: F401
        except ImportError:
            self.last_err = "thiếu thư viện websocket-client"
            tail = "sẽ KHÔNG cược được"
            self._log_once("warn", f"KHÔNG nghe được WS: server chưa cài thư viện websocket-client (pip install websocket-client rồi khởi động lại) — {tail}", every=3600.0)
            return
        self.stop_flag = False
        self.thread = threading.Thread(target=self._loop, daemon=True, name=f"abws-{self.sess.sid}")
        self.thread.start()

    def _kill(self):
        """Đóng kết nối hiện tại (gọi từ luồng khác). Đóng đúng lúc websocket-client đang dựng kết nối sẽ ném AttributeError ('NoneType' ... 'sock') —
        vô hại, nhưng trước đây bị ghi nhầm là 'WS lỗi' và làm WS chưa kịp nghe state."""
        self._closing = True
        ws = self.ws
        try:
            if ws is not None:
                ws.close()
        except Exception:  # noqa: BLE001
            pass

    def close(self):
        self.stop_flag = True
        self.connected = False
        self._kill()

    def restart(self):
        """Đổi JWT (đăng nhập lại) -> đóng để vòng lặp tự nối lại với token mới."""
        self._kill()

    # ── cược (CHỈ qua WebSocket, bắt buộc kết nối có token) ──
    def can_bet(self):
        return bool(self.healthy() and self.ws is not None and self.state in AB_WS_BET_STATES
                    and self.round_id and self.bet_round != self.round_id)

    def send_bet(self, side, amount):
        """Emit event "bet" qua WS. Trả (ok, status, raw); ok=False nghĩa là chưa gửi được."""
        if not self.can_bet():
            return False, 0, f"chưa mở cược (state={self.state or '?'})"
        rid = self.round_id
        self.bet_round = rid                     # khoá ván TRƯỚC khi gửi -> không cược đôi
        self._ack_id += 1
        pkt = "42" + self.ns + "," + str(self._ack_id) + json.dumps(["bet", {"type": side, "amount": int(amount)}], separators=(",", ":"))
        with self._br_lk:
            self._sent = {"round": rid, "amount": int(amount), "type": side, "t": time.time(), "entry": None, "acked": False, "failed": "", "post": None}
        try:
            self.ws.send(pkt)
        except Exception as e:  # noqa: BLE001 - chưa gửi được -> nối lại, thử lại trong cùng ván
            self.bet_round = 0
            with self._br_lk:
                self._sent = None
            self.restart()
            return False, 0, f"gửi WS lỗi ({type(e).__name__})"
        self._ev_budget = 6
        return True, 200, pkt

    # ── phản hồi của server cho lệnh cược (MD5 /txmd5 và HŨ /tx giống hệt nhau, chỉ khác namespace) ──
    def claim(self, entry):
        """Phiên đã ghi sổ cược xong -> gắn với lệnh vừa gửi (bet-result có thể đến TRƯỚC khi sổ được ghi)."""
        with self._br_lk:
            s = self._sent
            if s is None or s.get("entry") is not None:
                return
            s["entry"] = entry
            acked, failed, post = s.get("acked"), s.get("failed"), s.get("post")
        if failed:
            self.sess._bet_rejected(entry, failed)
        elif acked:
            self._confirm(entry, post)

    def _confirm(self, ent, post):
        if ent.get("conf"):
            return
        ent["conf"] = True                                  # server đã nhận cược: tiền thật sự rời ví
        txt = f" · ví sau cược {post:,}" if isinstance(post, int) else ""
        self.sess.log("info", f"Server xác nhận cược #{ent.get('phien')}{txt}")

    def _on_bet_result(self, d):
        """["bet-result", {postBalance, amount, type}] — postBalance = số dư ví ngay sau khi trừ tiền cược."""
        if not isinstance(d, dict):
            d = {}
        if "postBalance" not in d and (d.get("error") or d.get("message")):
            self._on_bet_failed(str(d.get("error") or d.get("message"))[:120])
            return
        try:
            post = int(float(d.get("postBalance"))) if d.get("postBalance") is not None else None
        except (TypeError, ValueError):
            post = None
        if post is not None:
            _ab_live_put(self.sess.username, post, "bet-result")   # số dư thật sau cược (không cần gọi REST)
        with self._br_lk:
            s = self._sent
            if s is None or s.get("acked"):
                return
            s["acked"], s["post"] = True, post
            ent = s.get("entry")
        if ent is not None:
            self._confirm(ent, post)

    @staticmethod
    def _ack_error(body):
        """Nội dung ack của event bet -> chuỗi lỗi ('' nếu không phải lỗi). Lỗi cũ của POST: {"message":"out_of_time","type":1}."""
        try:
            v = json.loads(body)
        except ValueError:
            return ""
        d = v[0] if isinstance(v, list) and v else v
        if not isinstance(d, dict) or "postBalance" in d:
            return ""
        for k in ("error", "err"):
            if d.get(k):
                return str(d[k])[:120]
        m = d.get("message") or d.get("msg")
        if m and str(m).strip().lower() not in ("ok", "success"):
            return str(m)[:120]
        if str(d.get("status") or "").lower() in ("error", "fail", "failed"):
            return json.dumps(d, ensure_ascii=False)[:120]
        return ""

    def _on_bet_failed(self, txt):
        """Server từ chối cược (out_of_time, không đủ tiền, ...) -> huỷ khỏi sổ NGAY (không đợi đối soát ví), ván này bỏ qua."""
        with self._br_lk:
            s = self._sent
            known = s is not None and not s.get("acked")
            ent = None
            if known:
                s["acked"], s["failed"] = True, txt
                ent = s.get("entry")
        low = txt.lower()
        if any(k in low for k in ("jwt", "token", "unauthor", "expired", "auth")):
            _ab_dead_jwt.add(self.sess.jwt)                 # token bị từ chối thật -> vòng nối lại sẽ đăng nhập lấy token mới
            self.restart()
        self.sess.log("warn", f"Server từ chối cược: {txt}")
        if ent is not None:
            self.sess._bet_rejected(ent, txt)

    def _on_result_signal(self):
        """WS báo có kết quả -> gọi số dư ngay (mỗi ván 1 lần, chỉ khi tài khoản có cược thật đang chờ)."""
        if self._res_round == self.round_id:
            return
        grp = [self.sess] + _ab_siblings(self.sess)
        if any(x.open and x.open.get("entry") is not None for x in grp):   # ví chung: 1 trong 2 bàn có cược thật đang chờ là gọi số dư luôn
            self._res_round = self.round_id
            self.sess._peek_balance(grp)
        self.sess.wake.set()

    # ── kết nối ──
    def _loop(self):
        import inspect
        import websocket
        kw = {}
        try:
            if "reconnect" in inspect.signature(websocket.WebSocketApp.run_forever).parameters:   # bản websocket-client cũ không có tham số này
                kw["reconnect"] = 0
        except Exception:  # noqa: BLE001
            pass
        fails = 0
        while not self.stop_flag and self.sess.alive:
            self.connected = False
            self._tick_logged = False
            if ab_jwt_dead(self.sess.jwt, margin=60):          # bắt buộc có token còn hạn mới nối
                self.sess._relogin()
                if ab_jwt_dead(self.sess.jwt, margin=0):
                    self.last_err = "chưa có token hợp lệ (đăng nhập lại thất bại)"
                    time.sleep(10)
                    continue
            url = self.t["ws_urls"][self._url_i % len(self.t["ws_urls"])]
            tick_before = self.last_tick_t
            self._t_conn = time.time()
            self._closing = False
            try:
                hdr = ["User-Agent: " + AB_HEADERS["User-Agent"]]            # KHÔNG đưa Origin vào header: websocket-client tự thêm Origin -> gửi trùng 2 Origin thì server trả 400 lúc bắt tay
                hdr.append("Authorization: Bearer " + self.sess.jwt)
                self._log_once("info", f"WS đang kết nối {_ab_url_host(url)} (kèm token)", every=300.0)
                self.ws = websocket.WebSocketApp(url, header=hdr, on_message=self._on_msg, on_error=self._on_err, on_close=self._on_close)
                self.ws.run_forever(ping_interval=0, origin=AB_ORIGIN, **kw)   # Origin truyền qua tham số origin (không trùng)
            except Exception as e:  # noqa: BLE001
                if not (self._closing or (isinstance(e, AttributeError) and "sock" in str(e))):   # đóng chủ động (restart / watchdog) -> không phải lỗi thật
                    self.last_err = f"{type(e).__name__}: {e}"[:120]
                    self._log_once("warn", f"WS lỗi: {self.last_err}")
            self.connected = False
            if self.stop_flag or not self.sess.alive:
                break
            if self.last_tick_t > tick_before:                             # lần nối này có nhận tick -> giữ nguyên URL / auth đang chạy tốt
                fails = 0
            else:                                                          # chưa nhận tick nào -> thử URL kế; hết vòng URL thì đổi kiểu auth
                fails += 1
                self._url_i += 1
            time.sleep(min(2.0 + fails, 10.0))                             # nối lại

    def _on_err(self, *a):
        e = a[-1] if a else ""
        if self._closing or (isinstance(e, AttributeError) and "sock" in str(e)):   # đóng chủ động -> bỏ qua
            return
        self.last_err = f"{type(e).__name__}: {e}"[:120] if isinstance(e, BaseException) else str(e)[:120]
        self._log_once("warn", f"WS lỗi: {self.last_err}")

    def _on_close(self, *a):
        self.connected = False
        extra = ""
        if len(a) >= 3 and (a[1] or a[2]):
            extra = f" (code={a[1]} {str(a[2] or '')[:60]})"
        if not self.stop_flag:
            self._log_once("info", f"WS đóng kết nối{extra} — tự nối lại", every=120.0)

    def _on_msg(self, *a):
        msg = a[-1] if a else None
        ws = a[0] if len(a) > 1 else self.ws
        if not isinstance(msg, str) or not msg:
            return
        t = msg[0]
        if t == "0":                                                        # Engine.IO open -> vào namespace, LUÔN kèm token
            auth = os.environ.get("AUTOBET_WS_AUTH")
            try:
                auth = json.loads(auth.replace("<jwt>", self.sess.jwt)) if auth else {"token": self.sess.jwt}
            except ValueError:
                auth = {"token": self.sess.jwt}
            ws.send("40" + self.ns + "," + json.dumps(auth, separators=(",", ":")))
        elif t == "2":                                                      # ping -> pong
            ws.send("3")
        elif msg.startswith("40"):                                          # đã vào namespace (hoặc namespace mặc định)
            if msg.startswith("40" + self.ns) or msg.startswith("40{") or msg == "40":
                self.connected = True
                self.last_err = ""
                self._log_once("info", f"WS đã vào namespace {self.ns}", every=600.0)
        elif msg.startswith("44"):                                          # connect_error -> đóng để thử lại (đổi kiểu auth)
            self.connected = False
            self.last_err = "namespace từ chối: " + msg[:100]
            self._log_once("warn", f"WS {self.last_err}")
            if any(k in msg.lower() for k in ("jwt", "token", "auth", "expired")):
                _ab_dead_jwt.add(self.sess.jwt)                            # vòng nối lại sẽ đăng nhập lấy token mới
            self._kill()
        elif msg.startswith("43"):                                          # ack của event ta gửi (bet): lỗi (out_of_time ...) -> huỷ cược ngay; không lỗi thì ghi nhật ký
            body = msg[2:]
            if body.startswith(self.ns + ","):
                body = body[len(self.ns) + 1:]
            body = body.lstrip("0123456789")
            err = self._ack_error(body)
            if err:
                self._on_bet_failed(err)
            else:
                self.sess.log("info", f"Server trả lời cược: {body[:150]}")
        elif msg.startswith("42"):
            body = msg[2:]
            if body.startswith(self.ns + ","):
                body = body[len(self.ns) + 1:]
            body = body.lstrip("0123456789")
            try:
                ev = json.loads(body)
            except ValueError:
                return
            if not (isinstance(ev, list) and ev):
                return
            if ev[0] == "tick-update" and len(ev) > 1 and isinstance(ev[1], dict):
                d = ev[1]
                self.state = str(d.get("state") or "").upper()
                self.round_id = int(d.get("id") or 0)
                self.tick = int(d.get("tick") or 0)
                self.last_tick_t = time.time()
                self.last_err = ""
                if not self._tick_logged:
                    self._tick_logged = True
                    self.sess.log("info", f"WS đã nhận tick-update (state={self.state}, ván {self.round_id}) — cược khi state = {'/'.join(sorted(AB_WS_BET_STATES))}")
                self.connected = True
                if self.state in AB_WS_RESULT_STATES:
                    self._on_result_signal()
                elif self.state in AB_WS_BET_STATES and self.bet_round != self.round_id:
                    self.sess.wake.set()                                   # mở cược -> đánh thức phiên cược ngay
            elif ev[0] in AB_WS_BET_RESULT_EVENTS:
                self._on_bet_result(ev[1] if len(ev) > 1 else {})
            elif ev[0] in AB_WS_RESULT_EVENTS:
                self._on_result_signal()
            elif ev[0] in AB_WS_BET_ERR_EVENTS and len(ev) > 1:
                self._on_bet_failed(str(ev[1])[:120])
            elif ev[0] != "tick-update" and self._ev_budget > 0:
                self._ev_budget -= 1
                self.sess.log("info", f"WS event {str(ev[0])[:30]}: {json.dumps(ev[1:], ensure_ascii=False)[:150]}")


# ── WS SỐ DƯ /minigame: 1 kết nối / tài khoản (MD5 + Hũ chung 1 ví) · server đẩy ["BALANCE_UPDATE", số_dư] mỗi khi ví đổi ──
_ab_live = {}                 # username(lower) -> {"bal": int, "t": epoch, "src": "ws" | "bet-result" | "rest"}  (số dư thật gần nhất)
_ab_bal_ws = {}               # username(lower) -> AbBalWs
_ab_bal_lk = threading.RLock()


def _ab_ukey(u):
    return (u or "").strip().lower()


def _ab_live_put(user, bal, src, seed=False):
    """Ghi số dư thật mới nhất của tài khoản. seed=True (đọc REST lúc mới nối) chỉ ghi nếu chưa có số dư nào được ĐẨY sau lúc nối."""
    try:
        v = int(float(bal))
    except (TypeError, ValueError):
        return False
    k = _ab_ukey(user)
    with _ab_bal_lk:
        if seed:
            lv, b = _ab_live.get(k), _ab_bal_ws.get(k)
            if lv and b is not None and lv["t"] >= b.conn_t:
                return False
        _ab_live[k] = {"bal": v, "t": time.time(), "src": src}
    return True


def _ab_live_get(user):
    """Số dư thật đang tin được: WS số dư đang khoẻ và giá trị có SAU lúc nối (nếu có đoạn mất kết nối thì giá trị cũ có thể đã lệch -> None -> dùng REST).
    postBalance của bet-result tin được ~20s kể cả khi WS số dư chưa nối."""
    k = _ab_ukey(user)
    lv = _ab_live.get(k)
    if not lv:
        return None
    b = _ab_bal_ws.get(k)
    if b is not None and b.healthy() and lv["t"] >= b.conn_t:
        return lv
    if lv["src"] == "bet-result" and time.time() - lv["t"] < 20.0:
        return lv
    return None


class AbBalWs:
    """Kết nối Socket.IO tới namespace /minigame: NGHE ["BALANCE_UPDATE", số_dư]. Mỗi lần đẩy = số dư ví lúc đó -> không phải gọi REST số dư
    (REST hay 401 -> trước đây bị coi là 'JWT hết hạn' rồi đăng nhập lại liên tục, làm WS cược bị đá ra). Kèm token (header + packet 40)."""

    def __init__(self, key):
        self.key = key
        self.sessions = []              # các phiên (2 bàn) của tài khoản — token lấy từ phiên còn sống
        self.ws = None
        self.thread = None
        self.stop_flag = False
        self.connected = False
        self.conn_t = 0.0               # lúc vào namespace gần nhất (số dư ghi trước đó coi như chưa chắc)
        self.last_rx = 0.0
        self.last_push_t = 0.0
        self.n_push = 0
        self.last_err = ""
        self._url_i = 0
        self._closing = False
        self._logged = {}

    def _alive(self):
        return [x for x in list(self.sessions) if x.alive]

    def _jwt(self):
        best, bx = "", -1
        for x in (self._alive() or list(self.sessions)):
            j = x.jwt or ""
            ex = _ab_jwt_exp(j) if j else 0
            if j and (ex > bx or not best):
                best, bx = j, ex
        return best

    def _log(self, kind, msg, every=300.0):
        now = time.time()
        if now - self._logged.get(msg, 0.0) < every:
            return
        self._logged[msg] = now
        if len(self._logged) > 20:
            self._logged.clear()
        for x in (self._alive() or list(self.sessions))[:1]:
            try:
                x.log(kind, msg)
            except Exception:  # noqa: BLE001
                pass

    def healthy(self):
        return bool(self.connected and self.last_rx and time.time() - self.last_rx < AB_MG_STALE)

    def info(self):
        lv = _ab_live.get(self.key)
        return {"ok": self.healthy(), "err": self.last_err or None, "bal": (lv or {}).get("bal"), "src": (lv or {}).get("src"),
                "age": (round(time.time() - lv["t"], 1) if lv else None), "pushes": self.n_push}

    def start(self):
        if not AB_MG_ON or (self.thread and self.thread.is_alive()):
            return
        try:
            import websocket  # noqa: F401
        except ImportError:
            self.last_err = "thiếu thư viện websocket-client"
            return
        self.stop_flag = False
        self.thread = threading.Thread(target=self._loop, daemon=True, name=f"abmg-{self.key}")
        self.thread.start()

    def _kill(self):
        self._closing = True
        ws = self.ws
        try:
            if ws is not None:
                ws.close()
        except Exception:  # noqa: BLE001
            pass

    def close(self):
        self.stop_flag = True
        self.connected = False
        self._kill()

    def restart(self):
        self._kill()

    def tick(self):
        """Phiên gọi mỗi nhịp: WS im lặng quá AB_MG_STALE -> đóng để nối lại."""
        if self.connected and self.last_rx and time.time() - self.last_rx > AB_MG_STALE:
            self._kill()

    def _loop(self):
        import inspect
        import websocket
        kw = {}
        try:
            if "reconnect" in inspect.signature(websocket.WebSocketApp.run_forever).parameters:
                kw["reconnect"] = 0
        except Exception:  # noqa: BLE001
            pass
        fails = 0
        while not self.stop_flag and self._alive():
            self.connected = False
            jwt = self._jwt()
            if ab_jwt_dead(jwt, margin=60):                        # bắt buộc có token còn hạn mới nối
                for x in self._alive()[:1]:
                    x._relogin()
                jwt = self._jwt()
                if ab_jwt_dead(jwt, margin=0):
                    self.last_err = "chưa có token hợp lệ"
                    time.sleep(10)
                    continue
            url = AB_MG_WS_URLS[self._url_i % len(AB_MG_WS_URLS)]
            conn_before = self.conn_t
            self._closing = False
            try:
                hdr = ["User-Agent: " + AB_HEADERS["User-Agent"], "Authorization: Bearer " + jwt]
                self._log("info", f"WS số dư đang kết nối {_ab_url_host(url)} (kèm token)")
                self.ws = websocket.WebSocketApp(url, header=hdr, on_message=self._on_msg, on_error=self._on_err, on_close=self._on_close)
                self.ws.run_forever(ping_interval=0, origin=AB_ORIGIN, **kw)
            except Exception as e:  # noqa: BLE001
                if not (self._closing or (isinstance(e, AttributeError) and "sock" in str(e))):
                    self.last_err = f"{type(e).__name__}: {e}"[:120]
            self.connected = False
            if self.stop_flag or not self._alive():
                break
            if self.conn_t > conn_before:                           # lần nối này vào được namespace -> giữ URL
                fails = 0
            else:
                fails += 1
                self._url_i += 1
                if fails in (3, 9) or (fails > 9 and fails % 30 == 0):
                    self._log("warn", f"WS số dư chưa nối được ({self.last_err or 'không rõ lý do'}) — đang dùng REST dự phòng. Nếu URL sai: copy Request URL của dòng minigame/?EIO=4… trong DevTools vào biến AUTOBET_MG_WS_URL", every=600.0)
            time.sleep(min(2.0 + fails, 15.0) if fails <= 9 else 60.0)

    def _on_err(self, *a):
        e = a[-1] if a else ""
        if self._closing or (isinstance(e, AttributeError) and "sock" in str(e)):
            return
        self.last_err = f"{type(e).__name__}: {e}"[:120] if isinstance(e, BaseException) else str(e)[:120]

    def _on_close(self, *a):
        self.connected = False

    def _seed(self, jwt):
        """Lúc mới nối chưa có số dư nào được đẩy -> đọc REST 1 lần làm mốc đầu (REST hỏng cũng không sao: chờ push đầu tiên)."""
        try:
            r = ab_fetch_balance(jwt)
        except Exception:  # noqa: BLE001
            r = None
        if r is not None:
            _ab_live_put(self.key, r, "rest", seed=True)

    def _on_msg(self, *a):
        msg = a[-1] if a else None
        ws = a[0] if len(a) > 1 else self.ws
        if not isinstance(msg, str) or not msg:
            return
        self.last_rx = time.time()
        t = msg[0]
        if t == "0":                                                        # Engine.IO open -> vào namespace, LUÔN kèm token
            ws.send("40" + AB_MG_WS_NS + "," + json.dumps({"token": self._jwt()}, separators=(",", ":")))
        elif t == "2":
            ws.send("3")
        elif msg.startswith("40"):
            if msg.startswith("40" + AB_MG_WS_NS) or msg.startswith("40{") or msg == "40":
                self.connected = True
                self.conn_t = time.time()
                self.last_err = ""
                self._log("info", f"WS số dư đã vào namespace {AB_MG_WS_NS} — số dư ví được server đẩy về mỗi lần thay đổi", every=900.0)
                threading.Thread(target=self._seed, args=(self._jwt(),), daemon=True, name=f"abmgseed-{self.key}").start()
        elif msg.startswith("44"):
            self.connected = False
            self.last_err = "namespace từ chối: " + msg[:100]
            self._log("warn", f"WS số dư {self.last_err}")
            if any(k in msg.lower() for k in ("jwt", "token", "auth", "expired")):
                _ab_dead_jwt.add(self._jwt())
            self._kill()
        elif msg.startswith("42"):
            body = msg[2:]
            if body.startswith(AB_MG_WS_NS + ","):
                body = body[len(AB_MG_WS_NS) + 1:]
            body = body.lstrip("0123456789")
            try:
                ev = json.loads(body)
            except ValueError:
                return
            if isinstance(ev, list) and len(ev) > 1 and ev[0] in AB_MG_WS_EVENTS:
                v = ev[1]
                if isinstance(v, dict):
                    v = _ab_pick_money(v)
                if v is not None and not isinstance(v, bool) and _ab_live_put(self.key, v, "ws"):
                    self.last_push_t = time.time()
                    self.n_push += 1


def _ab_bal_ensure(sess):
    """Đảm bảo tài khoản của phiên có WS số dư đang chạy (gọi lúc bấm chạy + mỗi nhịp)."""
    if not AB_MG_ON:
        return None
    k = _ab_ukey(sess.username)
    with _ab_bal_lk:
        b = _ab_bal_ws.get(k)
        if b is None:
            b = _ab_bal_ws[k] = AbBalWs(k)
        if sess not in b.sessions:
            b.sessions.append(sess)
    b.start()
    return b


def _ab_bal_tick(sess):
    b = _ab_bal_ensure(sess)                    # thread chết (lỗi bất ngờ) thì dựng lại
    if b is not None:
        b.tick()


def _ab_bal_release(sess):
    """Phiên dừng: hết phiên nào còn chạy của tài khoản thì đóng WS số dư."""
    k = _ab_ukey(sess.username)
    b = None
    with _ab_bal_lk:
        b = _ab_bal_ws.get(k)
        if b is None:
            return
        b.sessions = [x for x in b.sessions if x.alive]
        if b.sessions:
            return
        _ab_bal_ws.pop(k, None)
        _ab_live.pop(k, None)
    b.close()


def _ab_bal_restart(user):
    """Đổi token (đăng nhập lại) -> WS số dư nối lại với token mới."""
    b = _ab_bal_ws.get(_ab_ukey(user))
    if b is not None:
        b.restart()


def _ab_bal_info(user):
    b = _ab_bal_ws.get(_ab_ukey(user))
    return b.info() if b is not None else None


def _ab_wd_limits(kind):
    return (AB_BANK_AMOUNTS, AB_BANK_MIN, AB_BANK_MAX) if kind == "bank" else (AB_MOMO_AMOUNTS, AB_MOMO_MIN, AB_MOMO_MAX)


def _ab_wd_label(kind, code, number):
    return f"{(code or 'Ngân hàng').upper()} {number}" if kind == "bank" else f"Momo {number}"


def _ab_snap(amount, valid, mx):
    """Làm tròn xuống mệnh giá hợp lệ gần nhất (không vượt max)."""
    amount = min(amount, mx)
    ok = [v for v in valid if v <= amount]
    return max(ok) if ok else 0


def ab_wallets(jwt, wtype="bank", at=""):
    """STK / ví đã liên kết: GET payment-app/wallet-used?type=bank|momo -> list dict {type, wallet_number, wallet_name, id}.
    `at` = accessToken của CHÍNH tài khoản (ưu tiên); không có thì mới thử token mặc định."""
    if not jwt:
        return []
    cands = []
    for t in ([at] if at else []) + [_ab_at["v"]] + list(AB_AT_TOKENS):
        if t and t not in cands:
            cands.append(t)
    for t in cands:
        try:
            st, d, _ = _ab_req("GET", "https://gameapi.tele68.com/v1/payment-app/wallet-used", {**AB_P, "type": wtype, "at": t}, jwt=jwt, timeout=10)
        except Exception:  # noqa: BLE001
            continue
        if st != 200:
            continue
        if isinstance(d, dict):
            d = d.get("data") or []
        if isinstance(d, list):
            if t != at:
                _ab_at["v"] = t
            return [w for w in d if isinstance(w, dict)]
    return []


def _ab_wd_classify(st, resp):
    """Phân loại phản hồi lệnh rút: 'ok' | 'fail' | 'auth' | 'unknown'.
    LC79 báo lỗi nghiệp vụ bằng HTTP 200/201 + {"code": -1, "message": ...} nên KHÔNG tin mã HTTP."""
    if st in (401, 403):
        return "auth"
    if isinstance(resp, dict):
        c = resp.get("code")
        if c == 0 or resp.get("success") is True or resp.get("status") in ("success", "SUCCESS"):
            return "ok"
        if c is not None or resp.get("success") is False or resp.get("error"):
            return "fail"
    return "unknown"


def ab_withdraw(jwt, amount, kind, code, number, name="", at=""):
    """Gửi ĐÚNG 1 lệnh rút (kind = 'momo' | 'bank') — cùng cách với lc79_rut_tien.py (bản rút được).
      momo: POST cash-out/momo  {number, amount, otp:""}
      bank: POST cash-out/bank  {type: <mã NH>, number, name, amount, otp:""}
      query: cp/cl/pf + at = accessToken CỦA TÀI KHOẢN.
    KHÔNG tự gửi lại khi lỗi (tránh rút trùng). Trả (ok, message, info) — info["state"]:
      ok      LC79 nhận lệnh
      fail    LC79 từ chối (số dư / hạn mức / sai tài khoản nhận ...) — thử lại cũng vậy
      auth    JWT / accessToken bị từ chối — CHƯA rút, đăng nhập lại rồi gửi lại được
      net     mất kết nối khi gửi — KHÔNG rõ lệnh đã tới LC79 chưa (đối chiếu số dư, đừng gửi lại)
      unknown phản hồi không rõ ràng — như net"""
    kind = "bank" if kind == "bank" else "momo"
    _, mn, mx = _ab_wd_limits(kind)
    number = str(number or "").strip()
    amount = int(amount or 0)
    if not jwt or amount <= 0 or not number:
        return False, "Thiếu thông tin (token / số tiền / số tài khoản nhận)", {"state": "fail"}
    if amount < mn:
        return False, f"Số tiền tối thiểu mỗi lệnh: {mn:,}", {"state": "fail"}
    if amount > mx:
        return False, f"Số tiền tối đa mỗi lệnh: {mx:,}", {"state": "fail"}
    if not at:
        return False, "Thiếu accessToken của tài khoản (cần đăng nhập lại)", {"state": "auth"}
    if kind == "momo":
        body = {"number": number, "amount": amount, "otp": ""}
    else:
        bank = str(code or "").strip().upper()
        if not bank or bank == "MOMO":
            return False, "Thiếu mã ngân hàng (bấm «Lấy tài khoản đã liên kết từ LC79» để chọn)", {"state": "fail"}
        body = {"type": bank, "number": number, "name": str(name or ""), "amount": amount, "otp": ""}
    try:
        st, resp, raw = _ab_req("POST", AB_CASHOUT_URL[kind], {**AB_P, "at": at}, jwt=jwt, body=body, timeout=30)
    except Exception as e:  # noqa: BLE001
        return False, f"Mất kết nối khi gửi lệnh ({type(e).__name__})", {"state": "net"}
    msg = ""
    if isinstance(resp, dict):
        msg = str(resp.get("message") or resp.get("msg") or "")
    msg = msg or (raw or "")[:200]
    state = _ab_wd_classify(st, resp)
    info = {"state": state, "http": st, "resp": resp if isinstance(resp, dict) else {}}
    if state == "ok":
        return True, msg or "Đã gửi lệnh rút", info
    if state == "auth":
        return False, "JWT / accessToken hết hạn", info
    if state == "fail":
        return False, f"LC79 từ chối: {msg}", info
    return False, f"Phản hồi không rõ ràng (HTTP {st}: {msg[:120]})", info


# ── cấu hình mặc định + kiểm tra đầu vào ──
AB_CFG_DEFAULT = {
    # ── RIÊNG TỪNG BÀN ──
    "bet": 1000,                                       # cược gốc / ván (chế độ "fixed")
    "bet_mode": "fixed", "bet_pct": 1.0,               # "fixed" cược gốc cố định · "pct" cược gốc = bet_pct % số dư ví (tính lại mỗi lần về gốc, làm tròn xuống 1.000, tối thiểu 1.000)
    "loss_mode": "keep",                               # khi THUA: "keep" giữ · "reset" về gốc · "x2" gấp thếp (nhân loss_mult) · "recover" gỡ lỗ (đủ bù lỗ chuỗi + lãi 1 ván gốc) · "fibo" Fibonacci
    "loss_mult": 2.0,                                  # hệ số gấp khi loss_mode = "x2" (2 = x2 cổ điển; ~2.05 để bù hệ số trả 1.98)
    "loss_x2_on": False, "loss_x2_streak": 3,          # x2 MỘT LẦN sau N ván thua liên tiếp (thắng lại -> về gốc)
    "win_mode": "keep",                                # khi THẮNG: "keep" · "reset" · "x2" (x2 sau N ván thắng liên tiếp)
    "win_x2_streak": 1, "win_x2_keep": False,          # win_x2_keep: True = giữ x2 tới khi thua · False = thắng 1 ván x2 thì về gốc
    "max_bet": 0, "cap_act": "hold",                   # TRẦN CƯỢC (0 = không giới hạn): gấp chạm trần -> "hold" giữ ở trần · "reset" về cược gốc
    "max_steps": 0,                                    # tối đa N lần gấp liên tiếp (x2 / gỡ lỗ / Fibonacci); quá N vẫn thua -> chấp nhận lỗ, về gốc (0 = không giới hạn)
    "reduce_on": False, "reduce_streak": 3, "reduce_bet": 0,       # thua N ván liên tiếp -> giảm cược xuống reduce_bet
    "pause_on": False, "pause_streak": 5, "resume_wins": 2,        # thua N ván liên tiếp -> pause (theo dõi ảo) · thắng M ván liên tiếp -> cược lại
    "dir_mode": "follow", "flip_streak": 2,            # HƯỚNG CƯỢC: "follow" theo dự đoán · "reverse" luôn cược ngược · "flip" tự đảo chiều mỗi khi thua flip_streak ván liên tiếp
    "flip_back_on": False, "flip_rounds": 3,           # (chỉ khi "flip") ĐẢO SỐ VÁN N RỒI TỰ VỀ BÌNH THƯỜNG: thua đủ flip_streak ván -> cược NGƯỢC đúng flip_rounds ván rồi tự quay lại THEO dự đoán
    "side_only": "both",                               # chỉ cược 1 cửa: "both" · "TAI" · "XIU" (ván dự đoán cửa kia -> bỏ qua)
    "form_on": False, "form_n": 10, "form_min": 50, "form_act": "skip",   # LỌC PHONG ĐỘ: tỉ lệ đúng của dự đoán N ván gần nhất < form_min % -> "skip" bỏ ván · "reverse" cược ngược
    "tp_on": False, "tp": 0,                           # CHỐT LÃI BÀN: lãi của riêng bàn này ≥ tp -> dừng bàn
    "sl_on": False, "sl": 0,                           # CẮT LỖ BÀN: lỗ của riêng bàn này ≥ sl -> dừng bàn
    "sls_on": False, "sls_streak": 8,                  # thua N ván THẬT liên tiếp -> dừng hẳn bàn (khác pause: không tự chạy lại)
    "max_rounds": 0,                                   # dừng bàn sau N ván đặt thật kể từ lúc bấm chạy (0 = không giới hạn)
    "time_limit": 0,                                   # dừng bàn sau N phút kể từ lúc bấm chạy (0 = không giới hạn)
    # ── CHUNG CẢ TÀI KHOẢN (MD5 + Hũ dùng chung 1 ví) ──
    "goal_on": False, "goal_bal": 0,                   # DỪNG KHI SỐ DƯ VÍ ĐẠT goal_bal (đối soát ví thật trước khi dừng) -> dừng cả 2 bàn
    "goal_wd": False,                                  # True = đạt mục tiêu số dư -> dừng + tự rút
    "wd_continue": False,                              # True = RÚT XONG thì cược tiếp phần số dư còn lại; giai đoạn này bỏ mọi mốc dừng, CHỈ dừng khi số dư về 0
    "wd_amt_mode": "profit", "wd_amount": 0,           # số tiền rút: "profit" toàn bộ lãi tool tạo ra · "all" toàn bộ số dư · "fixed" đúng wd_amount
    "floor_on": False, "floor_bal": 0,                 # SÀN SỐ DƯ: ván kế mà thua sẽ làm số dư < floor_bal -> dừng cả 2 bàn (giữ lại vốn)
    "trail_on": False, "trail_drop": 0,                # CHỐT LỜI ĐUỔI: đã có lãi, số dư tụt ≥ trail_drop so với đỉnh cao nhất -> dừng cả 2 bàn
    "wd_on": False,                                    # (tự suy ra = goal_on and goal_wd — không chỉnh tay)
    "wd_kind": "momo", "wd_code": "MOMO", "wd_number": "", "wd_name": "",
}
AB_LEGACY_KEYS = ("target_on", "target", "target_wd")   # bản cũ: "dừng khi TỔNG LÃI đạt" — đã thay bằng "dừng khi SỐ DƯ đạt" (goal_*), khoá cũ bị bỏ khi nạp
AB_FIB = (1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987)


def _ab_int(v, lo=0, hi=10**12):
    try:
        if isinstance(v, str):
            v = v.strip().lower().replace(",", "").replace(" ", "")
            if v.endswith("m"):
                v = float(v[:-1]) * 1_000_000
            elif v.endswith("k"):
                v = float(v[:-1]) * 1_000
            else:
                v = float(v)
        n = int(v)
    except (TypeError, ValueError):
        raise ValueError("số không hợp lệ")
    return max(lo, min(hi, n))


def _ab_float(v, lo, hi):
    try:
        f = float(str(v).strip().replace(",", ".")) if isinstance(v, str) else float(v)
    except (TypeError, ValueError):
        raise ValueError("số không hợp lệ")
    if f != f:                                          # NaN
        raise ValueError("số không hợp lệ")
    return max(lo, min(hi, round(f, 3)))


_AB_BOOLS = ("loss_x2_on", "win_x2_keep", "reduce_on", "pause_on", "form_on", "tp_on", "sl_on", "sls_on",
             "goal_on", "goal_wd", "floor_on", "trail_on", "flip_back_on", "wd_continue")
_AB_INTS = (("bet", 1), ("loss_x2_streak", 1), ("win_x2_streak", 1), ("reduce_streak", 1), ("reduce_bet", 0),
            ("pause_streak", 1), ("resume_wins", 0), ("max_bet", 0), ("max_steps", 0), ("flip_streak", 1), ("flip_rounds", 1),
            ("form_n", 1), ("form_min", 0), ("tp", 0), ("sl", 0), ("sls_streak", 1), ("max_rounds", 0), ("time_limit", 0),
            ("goal_bal", 0), ("wd_amount", 0), ("floor_bal", 0), ("trail_drop", 0))
_AB_ENUMS = (("loss_mode", ("keep", "reset", "x2", "recover", "fibo")), ("win_mode", ("keep", "reset", "x2")),
             ("wd_kind", ("momo", "bank")), ("bet_mode", ("fixed", "pct")), ("cap_act", ("hold", "reset")),
             ("dir_mode", ("follow", "reverse", "flip")), ("side_only", ("both", "TAI", "XIU")), ("form_act", ("skip", "reverse")),
             ("wd_amt_mode", ("profit", "all", "fixed")))
_AB_LABEL = {"bet": "Cược gốc", "max_bet": "Trần cược", "max_steps": "Số lần gấp tối đa", "form_n": "Số ván xét phong độ",
             "form_min": "Tỉ lệ đúng tối thiểu", "tp": "Chốt lãi bàn", "sl": "Cắt lỗ bàn", "sls_streak": "Số ván thua để dừng",
             "max_rounds": "Số ván tối đa", "time_limit": "Số phút", "goal_bal": "Mục tiêu số dư", "floor_bal": "Sàn số dư",
             "trail_drop": "Mức tụt từ đỉnh", "wd_amount": "Số tiền rút", "reduce_bet": "Mức cược giảm", "flip_streak": "Số ván thua để đảo chiều", "flip_rounds": "Số ván đảo"}


def ab_clean_cfg(raw, old=None):
    """Gộp cấu hình gửi lên vào cấu hình cũ, ép kiểu + kiểm tra. Ném ValueError(thông báo tiếng Việt) nếu sai."""
    c = dict(AB_CFG_DEFAULT)
    c.update({k: v for k, v in (old or {}).items() if k in AB_CFG_DEFAULT})   # khoá mới chưa có -> mặc định · khoá cũ (target_*) -> bỏ
    r = raw if isinstance(raw, dict) else {}
    for k in _AB_BOOLS:
        if k in r:
            c[k] = bool(r[k])
    for k, lo in _AB_INTS:
        if k in r:
            if k != "bet" and r[k] in ("", None):
                c[k] = 0 if lo == 0 else c[k]
                continue
            try:
                c[k] = _ab_int(r[k], lo)
            except ValueError:
                raise ValueError(f"Ô «{_AB_LABEL.get(k, k)}» phải là số nguyên ≥ {lo}")
    for k, lo, hi in (("loss_mult", 1.1, 5.0), ("bet_pct", 0.1, 50.0)):
        if k in r:
            try:
                c[k] = _ab_float(r[k], lo, hi)
            except ValueError:
                raise ValueError("Hệ số gấp phải từ 1.1 đến 5" if k == "loss_mult" else "% số dư phải từ 0.1 đến 50")
    for k, allow in _AB_ENUMS:
        if k in r:
            if r[k] not in allow:
                raise ValueError(f"Giá trị «{k}» không hợp lệ")
            c[k] = r[k]
    for k, n in (("wd_code", 20), ("wd_number", 40), ("wd_name", 80)):
        if k in r:
            c[k] = str(r[k] or "").strip()[:n]
    c["form_min"] = min(c["form_min"], 100)
    c["form_n"] = min(c["form_n"], 100)
    if c["wd_kind"] == "momo":
        c["wd_code"] = "MOMO"
    if c["bet_mode"] == "fixed" and c["reduce_on"] and c["reduce_bet"] >= c["bet"]:
        raise ValueError("Mức cược giảm phải NHỎ HƠN cược gốc")
    if c["reduce_on"] and c["reduce_bet"] <= 0:
        raise ValueError("Nhập mức cược sau khi giảm")
    if c["max_bet"] and c["bet_mode"] == "fixed" and c["max_bet"] < c["bet"]:
        raise ValueError("Trần cược phải ≥ cược gốc (hoặc để 0 = không giới hạn)")
    if c["tp_on"] and c["tp"] <= 0:
        raise ValueError("Nhập mức chốt lãi của bàn lớn hơn 0")
    if c["sl_on"] and c["sl"] <= 0:
        raise ValueError("Nhập mức cắt lỗ của bàn lớn hơn 0")
    if c["goal_on"] and c["goal_bal"] <= 0:
        raise ValueError("Nhập mục tiêu số dư lớn hơn 0")
    if c["floor_on"] and c["floor_bal"] <= 0:
        raise ValueError("Nhập sàn số dư lớn hơn 0")
    if c["goal_on"] and c["floor_on"] and c["floor_bal"] >= c["goal_bal"]:
        raise ValueError("Sàn số dư phải NHỎ HƠN mục tiêu số dư")
    if c["trail_on"] and c["trail_drop"] <= 0:
        raise ValueError("Nhập mức tụt từ đỉnh lớn hơn 0")
    c["wd_on"] = bool(c["goal_on"] and c["goal_wd"])          # tự rút chỉ có nghĩa khi đang bật "Dừng khi số dư đạt"
    if c["wd_on"] and c["wd_amt_mode"] == "fixed" and c["wd_amount"] <= 0:
        raise ValueError("Nhập số tiền muốn rút")
    if c["wd_on"] and not c["wd_number"]:
        raise ValueError("Chọn nơi nhận tiền: nhập SĐT Momo / số tài khoản ngân hàng (hoặc bấm «Lấy từ LC79»)")
    return c


# ── CẤU HÌNH CHUNG CẢ TÀI KHOẢN ──
#   1 tài khoản = 1 tab, 2 bàn (MD5 + Hũ). Mỗi bàn có luật cược RIÊNG, còn các điều kiện theo SỐ DƯ VÍ (ví dùng chung 2 bàn) là CHUNG:
#   mục tiêu số dư (+ tự rút) · sàn số dư · chốt lời đuổi. Chạm 1 trong các mốc này -> dừng cả 2 bàn.
AB_SHARED_KEYS = ("goal_on", "goal_bal", "goal_wd", "wd_amt_mode", "wd_amount", "floor_on", "floor_bal", "trail_on", "trail_drop",
                  "wd_on", "wd_continue", "wd_kind", "wd_code", "wd_number", "wd_name")


def ab_split_cfg(raw):
    """Tách cấu hình gửi lên thành (phần RIÊNG của bàn, phần CHUNG của tài khoản)."""
    r = raw if isinstance(raw, dict) else {}
    return ({k: v for k, v in r.items() if k not in AB_SHARED_KEYS}, {k: v for k, v in r.items() if k in AB_SHARED_KEYS and k != "wd_on"})


def ab_prepare_cfg(s, raw):
    """Kiểm tra cấu hình mới (ném ValueError nếu sai) -> (cfg của bàn s, [(bàn còn lại, cfg đã gộp khoá chung)]). CHƯA áp dụng gì."""
    own, shared = ab_split_cfg(raw)
    mine = ab_clean_cfg({**own, **shared}, s.cfg)
    sh = {k: mine[k] for k in AB_SHARED_KEYS}
    others = []
    for x in _ab_siblings(s):
        try:
            nc = ab_clean_cfg(sh, x.cfg)
        except ValueError:                                  # cấu hình riêng cũ của bàn kia lệch -> chỉ chép khoá chung, không chặn
            nc = dict(x.cfg)
            nc.update(sh)
        others.append((x, nc))
    return mine, others


def _ab_unify_shared(s):
    """Đồng bộ khoá chung giữa 2 bàn của 1 tài khoản: lấy theo bàn đang chạy -> bàn đã bật mục tiêu số dư -> MD5."""
    grp = [s] + _ab_siblings(s)
    src = next((x for x in grp if x.alive), None) or next((x for x in grp if x.cfg.get("goal_on")), None) \
        or next((x for x in grp if x.table == "lcmd5"), s)
    for x in grp:
        if x is not src:
            x.cfg.update({k: src.cfg.get(k) for k in AB_SHARED_KEYS})


class AbLedger:
    """Số dư + lãi/lỗ theo ván (kèm chuỗi điểm cho biểu đồ)."""

    def __init__(self, start, nick):
        self.balance = start
        self.start_bal = start
        self.nick = nick
        self.rounds = 0
        self.w = self.l = 0
        self.withdrawn = 0
        self.staked = 0         # tổng tiền đã đặt cược (cộng dồn, không bị cắt như series)
        self.pnl = 0            # lãi/lỗ cộng dồn của CHÍNH bàn này (2 bàn MD5 + Hũ dùng chung 1 ví -> không suy lãi/lỗ từ số dư được)
        self.series = []        # mỗi ván đã chấm: {r, t, phien, side, res, amount, pnl, win, net, bal}
        self.t0 = time.time()

    def net(self):
        return self.pnl                                             # lãi/lỗ riêng của bàn này (rút tiền không làm tụt)

    def bet(self, side, amount, phien):
        self.balance -= amount
        self.staked += amount
        self.rounds += 1
        return {"r": self.rounds, "phien": phien, "side": side, "amount": amount, "res": None, "pnl": -amount, "win": None}

    def adjust(self, e, corr):
        """Chỉnh lãi/lỗ ván `e` đã chấm theo số tiền THẬT của ví (corr = thực tế - ước tính); các điểm biểu đồ sau đó dịch theo."""
        e["pnl"] += corr
        self.pnl += corr
        hit = False
        for pt in self.series:
            if pt.get("r") == e.get("r") and pt.get("phien") == e.get("phien"):
                pt["pnl"] = e["pnl"]
                hit = True
            if hit:
                pt["net"] = pt.get("net", 0) + corr

    def resolve(self, e, result, mult=None):
        e["res"] = result
        win = e["side"] == result
        e["win"] = win
        if win:
            payout = math.floor(e["amount"] * (mult or AB_MULTI))
            self.balance += payout
            e["pnl"] = payout - e["amount"]
            self.w += 1
        else:
            self.l += 1
        self.pnl += e["pnl"]
        pt = dict(e)
        pt["t"] = int(time.time())
        pt["net"] = self.net()
        pt["bal"] = self.balance
        self.series.append(pt)
        if len(self.series) > AB_SERIES_KEEP:
            del self.series[:len(self.series) - AB_SERIES_KEEP]
        return win

    def to_dict(self):
        return {"balance": self.balance, "start_bal": self.start_bal, "nick": self.nick, "rounds": self.rounds,
                "w": self.w, "l": self.l, "withdrawn": self.withdrawn, "staked": self.staked, "series": self.series, "t0": self.t0, "pnl_total": self.pnl}

    @classmethod
    def from_dict(cls, d):
        o = cls(int(d.get("start_bal") or 0), d.get("nick") or "")
        o.balance = int(d.get("balance") or 0)
        o.rounds, o.w, o.l = int(d.get("rounds") or 0), int(d.get("w") or 0), int(d.get("l") or 0)
        o.withdrawn = int(d.get("withdrawn") or 0)
        o.series = [x for x in (d.get("series") or []) if isinstance(x, dict)][-AB_SERIES_KEEP:]
        o.staked = int(d.get("staked") or sum(int(x.get("amount") or 0) for x in o.series))
        o.t0 = d.get("t0") or time.time()
        o.pnl = int(d["pnl_total"]) if d.get("pnl_total") is not None else (o.balance + o.withdrawn - o.start_bal)   # phiên lưu từ bản cũ: giữ đúng lãi/lỗ đang có
        return o


AB_STOP_REASONS = ("ready", "target", "nofund", "wd_stop", "error", "restart", "expired", "floor", "trail", "tp", "sl", "limit")
_ab_lock = threading.RLock()
_ab_fin_lk = threading.RLock()  # đạt mục tiêu lãi chung: chỉ MỘT bàn được chốt "dừng cả 2 bàn + rút" (bàn kia thấy cờ _fin_done thì bỏ qua)
_ab_sessions = {}               # sid -> AbSession
_ab_leader = {"ok": None, "fd": None}
_ab_save_t = {"t": 0.0}


def ab_sid(username, table="lcmd5"):
    """id phiên = hash(username) (+ hậu tố bàn). Bàn MD5 giữ NGUYÊN id cũ để phiên đã lưu từ bản trước vẫn nhận ra."""
    base = hashlib.sha1(username.strip().lower().encode("utf-8")).hexdigest()[:10]
    return base if table == "lcmd5" else base + "_" + table[2:]


def _ab_owner_valid(owner):
    """Key chủ phiên còn dùng được không (còn tồn tại · đúng game autolc · chưa hết hạn). Phiên cũ không có owner -> coi như hợp lệ. Lỗi đọc file -> KHÔNG dừng oan."""
    if not owner:
        return True
    try:
        with _kv_lock:
            r = _kv_load()["keys"].get(owner)
        return bool(r and r.get("type") == "user" and _key_game(r) == "autolc" and not _is_expired(r, int(time.time())))
    except Exception:  # noqa: BLE001
        return True


def _ab_siblings(s):
    """Các phiên của CÙNG tài khoản + CÙNG key nhưng ở bàn khác (MD5 <-> Hũ)."""
    u = (s.username or "").strip().lower()
    with _ab_lock:
        return [x for x in _ab_sessions.values() if x is not s and (x.username or "").strip().lower() == u and x.owner == s.owner]


def _ab_ensure_pair(s):
    """Đảm bảo tài khoản có đủ phiên cho CẢ 2 bàn (phiên lưu từ bản cũ chỉ có MD5 -> tự thêm phiên Hũ, config mặc định, chưa chạy)."""
    with _ab_lock:
        for t in AB_TABLE_KEYS:
            sid = ab_sid(s.username, t)
            if sid in _ab_sessions:
                continue
            n = AbSession(s.username, s.password, s.jwt, s.ledger.balance, s.nick, t)
            n.owner = s.owner
            n.cfg.update({k: s.cfg.get(k) for k in AB_SHARED_KEYS})            # mục tiêu lãi + tự rút dùng chung
            n.stop_reason = "ready"
            _ab_sessions[sid] = n


class AbSession:
    """1 tài khoản LC79 đang auto cược trên 1 BÀN (MD5 hoặc Hũ). Toàn bộ logic thắng/thua/x2/giảm/pause ported nguyên từ AutoBetSession của bot."""

    _off_noted = False                                                     # đã ghi nhật ký "server đang OFF" chưa (bàn nguồn OFF SERVER)

    def __init__(self, username, password, jwt, balance, nick, table="lcmd5"):
        self.table = table if table in AB_TABLES else "lcmd5"       # BÀN của phiên này: "lcmd5" (MD5) | "lchu" (Hũ) — mỗi bàn 1 phiên riêng: cfg · sổ cược · WS riêng
        self.sid = ab_sid(username, self.table)
        self.username, self.password, self.jwt, self.nick = username, password, jwt, nick
        self.cfg = dict(AB_CFG_DEFAULT)
        self.ledger = AbLedger(balance, nick)
        self.mlock = threading.RLock()
        self.alive = False                 # luồng đang chạy
        self.hold = False                  # tạm dừng thủ công (không cược, không đổi trạng thái)
        self.stop_reason = "ready"         # ready | stopped | target | nofund | wd_stop | error | restart
        self.logs = []
        self.reset_state()
        self.open = None                   # ván đang chờ kết quả: {phien, side, entry|None(ảo), attempts}
        self.last_phien = 0                # phiên cuối đã xử lý (cược / theo dõi ảo / bỏ qua)
        self._attempts = {}                # phien -> số lần thử cược
        self.wd_count = 0
        self._wd_lock = False
        self._wd_fails = 0
        self._wd_next = 0.0
        self._bal_fail = 0
        self._fin_done = False             # đã chốt mục tiêu lãi chung (dừng cả 2 bàn + rút) — chống chạy lặp
        self._run_to_zero = False          # đoạn «rút xong cược tiếp»: bỏ mọi mốc dừng (mục tiêu / sàn / chốt lời đuổi / chốt lãi · cắt lỗ · giới hạn ván · giờ), CHỈ dừng khi số dư về 0
        self._grp_stop = None              # (lý do, thông báo): bàn này sẽ tự dừng ngay khi ván THẬT đang chờ có kết quả
        self._sync_lk = threading.Lock()   # tuần tự hoá các lần quét số dư (không 2 lần chạy chồng nhau)
        self._login_money = None           # số dư lấy từ lần đăng nhập lại gần nhất (dự phòng khi API số dư không đọc được)
        self._ev_t = 0.0                   # lúc xảy ra sự kiện tiền gần nhất (đặt cược / kết quả / rút) — đối soát đợi đủ AB_SETTLE giây sau đó
        self._unrec = []                   # các ván đã chấm nhưng CHƯA đối soát với ví thật
        self._jwt_chk = 0.0                # lần cuối kiểm tra hạn JWT
        self.thread = None
        self.wake = threading.Event()      # WS đánh thức khi mở cược / có kết quả
        self.ws = AbWs(self)               # WebSocket cược của bàn (Socket.IO /txmd5 hoặc /tx)
        self.owner = ""                    # key AUTO CƯỢC LC sở hữu phiên này ("" = phiên cũ tạo trước bản có key)
        # thống kê rủi ro (hiện trên giao diện)
        self.peak = balance                # số dư cao nhất từ lúc bấm chạy (dùng cho chốt lời đuổi + sụt giảm tối đa)
        self.mdd = 0                       # sụt giảm tối đa từ đỉnh (max drawdown)
        self.max_ls = self.max_ws = 0      # chuỗi thua / thắng THẬT dài nhất
        self.max_bet_used = 0              # mức cược lớn nhất đã đặt
        self.skips = 0                     # số ván bỏ qua do bộ lọc (phong độ / chỉ 1 cửa)
        self._t_start = 0.0                # lúc bấm chạy (giới hạn thời gian)
        self._r0 = 0                       # số ván lúc bấm chạy (giới hạn số ván)
        self._skip_note = None             # lý do bỏ ván gần nhất đã ghi nhật ký (không ghi lặp)

    def reset_state(self):
        self.loss_streak = self.win_streak = self.recovery_wins = 0
        self.paused = False
        self._is_reduced = self._loss_x2_triggered = self._x2_active = False
        self._steps = 0                    # số lần gấp liên tiếp (x2 / gỡ lỗ / Fibonacci)
        self._lost = 0                     # tổng tiền thua của chuỗi đang gỡ (chế độ gỡ lỗ)
        self._fib = 0                      # vị trí trong dãy Fibonacci
        self._flip = False                 # đang cược NGƯỢC dự đoán (chế độ tự đảo chiều)
        self._flip_left = 0                # (flip_back_on) còn mấy ván cược NGƯỢC nữa thì tự về bình thường
        self._last_base = self.base_bet
        self.current_bet = self._last_base

    # ── nhật ký sự kiện (hiện ở UI) ──
    def log(self, kind, msg, **extra):
        e = {"t": int(time.time()), "kind": kind, "msg": msg, "r": self.ledger.rounds}
        e.update(extra)
        self.logs.append(e)
        if len(self.logs) > AB_LOG_KEEP:
            del self.logs[:len(self.logs) - AB_LOG_KEEP]

    # ── dẫn xuất từ cấu hình (các công tắc trên UI) ──
    @property
    def base_bet(self):
        c = self.cfg
        if c.get("bet_mode") == "pct":                                     # cược gốc theo % số dư ví (làm tròn xuống 1.000, tối thiểu 1.000)
            v = int(max(self.ledger.balance, 0) * float(c.get("bet_pct") or 1) / 100) // 1000 * 1000
            v = max(v, 1000)
            if c.get("max_bet"):
                v = min(v, c["max_bet"])
            return v
        return c["bet"]

    def _unit(self):
        b = self.base_bet
        return 100 if b >= 100 and b % 100 == 0 else 1                  # làm tròn LÊN tới 100đ (x2 cược chẵn nghìn vẫn ra số chẵn nghìn)

    def _to_base(self):
        """Về cược gốc + xoá mọi tiến trình gấp."""
        self._steps, self._lost, self._fib = 0, 0, 0
        self._x2_active = False
        self._last_base = self.base_bet
        self.current_bet = self._last_base

    def _set_bet(self, v, step=True):
        """Đặt mức cược ván kế: làm tròn lên theo đơn vị, áp TRẦN CƯỢC + SỐ LẦN GẤP TỐI ĐA, không vượt số dư."""
        c = self.cfg
        u = self._unit()
        v = int(math.ceil(max(v, 1) / u) * u)
        if step:
            self._steps += 1
            if c.get("max_steps") and self._steps > c["max_steps"]:
                self.log("info", f"Đã gấp {c['max_steps']} lần vẫn thua — chấp nhận lỗ chuỗi, về cược gốc")
                self._to_base()
                return
        if c.get("max_bet") and v > c["max_bet"]:
            if c.get("cap_act") == "reset":
                self.log("info", f"Mức cược {v:,} vượt trần {c['max_bet']:,} — về cược gốc")
                self._to_base()
                return
            v = c["max_bet"]
        if self.ledger.balance > 0:
            v = min(v, self.ledger.balance)
        self.current_bet = max(v, 1)

    @property
    def double_on_loss(self):
        return self.cfg["loss_mode"] == "x2"

    @property
    def reset_on_loss(self):
        return self.cfg["loss_mode"] == "reset"

    @property
    def double_on_win(self):
        return self.cfg["win_mode"] == "x2"

    @property
    def reset_on_win(self):
        return self.cfg["win_mode"] == "reset"

    @property
    def martingale(self):
        return self.double_on_loss

    # ── logic thắng / thua (ported) ──
    def on_win(self, profit=0):
        c = self.cfg
        lm = c.get("loss_mode")
        with self.mlock:
            self.win_streak += 1
            self.loss_streak = 0
            if self.paused:
                self.recovery_wins += 1
                return
            if self._loss_x2_triggered:
                self._loss_x2_triggered = False
                self._to_base()
                return
            if self._is_reduced:
                self._is_reduced = False
                self._to_base()
                return
            if self.double_on_win:
                threshold = c["win_x2_streak"] if c["win_x2_streak"] > 0 else 1
                if self.win_streak >= threshold:
                    doubled = self.base_bet * 2
                    if self.current_bet < doubled:
                        self._set_bet(doubled, step=False)
                        self._x2_active = self.current_bet > self.base_bet
                    elif self._x2_active:
                        if not c["win_x2_keep"]:
                            self._to_base()
                            self.win_streak = 0
            elif lm == "recover" and self._lost > 0:                       # gỡ lỗ: trừ phần đã gỡ được, còn thiếu thì tính tiếp
                self._lost -= max(int(profit), 0)
                if self._lost <= 0:
                    self._to_base()
                else:
                    m = ab_mult(self.table) - 1
                    self._set_bet(self.base_bet + self._lost / max(m, 0.01), step=False)
            elif lm == "fibo" and self._fib > 0:                            # Fibonacci: thắng lùi 2 bậc
                self._fib = max(self._fib - 2, 0)
                if self._fib == 0:
                    self._to_base()
                else:
                    self._steps = self._fib
                    self._set_bet(self.base_bet * AB_FIB[self._fib], step=False)
            elif self.reset_on_win or lm in ("x2", "recover", "fibo"):
                self._to_base()
                self.win_streak = 0
            elif self.current_bet == self._last_base and self.base_bet != self._last_base:   # cược theo % số dư: cập nhật cược gốc mới
                self._to_base()

    def on_loss(self, amount=0):
        c = self.cfg
        lm = c.get("loss_mode")
        with self.mlock:
            self.loss_streak += 1
            self.win_streak = 0
            if self.paused:
                self.recovery_wins = 0
                return
            self._lost += max(int(amount), 0)
            lx2 = c["loss_x2_streak"] if c["loss_x2_on"] else 0
            if lx2 > 0 and self.loss_streak >= lx2:
                if not self._loss_x2_triggered:
                    self._loss_x2_triggered = True
                    self._set_bet(self.base_bet * 2, step=False)
                return
            lsr = c["reduce_streak"] if c["reduce_on"] else 0
            if lsr > 0 and self.loss_streak >= lsr and not self._is_reduced:
                self._is_reduced = True
                self._steps, self._lost, self._fib = 0, 0, 0
                self.current_bet = max(c["reduce_bet"] or self.base_bet, 1)
                return
            if self.double_on_win:
                self._to_base()
            elif lm == "x2":
                self._set_bet(self.current_bet * float(c.get("loss_mult") or 2))
            elif lm == "recover":                                           # cược đủ để 1 ván thắng bù hết lỗ chuỗi + lãi bằng 1 ván gốc
                m = ab_mult(self.table) - 1
                self._set_bet(self.base_bet + self._lost / max(m, 0.01))
            elif lm == "fibo":
                self._fib = min(self._fib + 1, len(AB_FIB) - 1)
                self._set_bet(self.base_bet * AB_FIB[self._fib])
            elif self.reset_on_loss:
                self._to_base()

    def should_pause(self):
        return self.cfg["pause_on"] and self.cfg["pause_streak"] > 0 and self.loss_streak >= self.cfg["pause_streak"]

    def should_resume(self):
        return self.paused and self.cfg["resume_wins"] > 0 and self.recovery_wins >= self.cfg["resume_wins"]

    def group_net(self):
        """TỔNG lãi/lỗ của cả tài khoản (MD5 + Hũ) — mục tiêu lãi dùng CHUNG nên so với tổng này."""
        return self.ledger.net() + sum(x.ledger.net() for x in _ab_siblings(self))

    def group_open(self):
        """Tổng tiền cược THẬT đang chờ kết quả của cả tài khoản (đã bị trừ khỏi số dư sổ)."""
        return sum(int(x.open["entry"]["amount"]) for x in [self] + _ab_siblings(self) if x.open and x.open.get("entry") is not None)

    def hit_target(self):
        """Đạt MỤC TIÊU SỐ DƯ chung: số dư ví (chưa tính tiền đang treo ở ván chờ — thận trọng) ≥ goal_bal."""
        c = self.cfg
        return (not self._fin_done) and (not self._run_to_zero) and c.get("goal_on") and c.get("goal_bal", 0) > 0 and self.ledger.balance >= c["goal_bal"]

    def _peak_update(self):
        """Cập nhật đỉnh số dư + sụt giảm tối đa (chỉ khi cả tài khoản không còn ván thật đang treo)."""
        if self.group_open():
            return
        b = self.ledger.balance
        grp = [self] + _ab_siblings(self)
        pk = max(max(x.peak for x in grp), b)
        for x in grp:
            x.peak = pk
            x.mdd = max(x.mdd, pk - b)

    def trail_hit(self):
        """Chốt lời đuổi: đã từng lãi (đỉnh > số dư lúc chạy) và số dư tụt ≥ trail_drop so với đỉnh."""
        c = self.cfg
        if self._fin_done or self._run_to_zero or not c.get("trail_on") or c.get("trail_drop", 0) <= 0 or self.group_open():
            return False
        return self.peak > self.ledger.start_bal and self.peak - self.ledger.balance >= c["trail_drop"]

    def apply_cfg(self, newcfg):
        """Đổi cấu hình khi đang chạy: cược gốc đổi thì cược hiện tại theo (nếu đang ở mức gốc); công tắc nào tắt thì bỏ trạng thái đặc biệt tương ứng."""
        with self.mlock:
            old = self.cfg
            was_base = self.current_bet == self._last_base
            self.cfg = newcfg
            changed = False
            if any(old.get(k) != newcfg.get(k) for k in ("loss_mode", "bet_mode", "bet_pct", "loss_mult")):
                self._steps, self._lost, self._fib, changed = 0, 0, 0, True
            if newcfg.get("dir_mode") != "flip" and self._flip:
                self._flip = False
            if newcfg.get("dir_mode") != "flip" or not newcfg.get("flip_back_on") or not self._flip:
                self._flip_left = 0                                        # hết dùng "đảo n ván" / không còn đang đảo -> bỏ đếm
            else:                                                          # đang đảo + vẫn bật "đảo n ván": đổi n giữa chừng thì co lại nếu n mới nhỏ hơn
                self._flip_left = min(self._flip_left, newcfg["flip_rounds"]) if self._flip_left > 0 else newcfg["flip_rounds"]
            if not self.double_on_win and self._x2_active:
                self._x2_active, changed = False, True
            if not newcfg["loss_x2_on"] and self._loss_x2_triggered:
                self._loss_x2_triggered, changed = False, True
            if not newcfg["reduce_on"] and self._is_reduced:
                self._is_reduced, changed = False, True
            if not newcfg["pause_on"] and self.paused:
                self.paused, self.recovery_wins, self.loss_streak, changed = False, 0, 0, True
                self.log("info", "Đã tắt Pause — cược lại bình thường")
            if changed or was_base:
                self._to_base()
            elif newcfg.get("max_bet") and self.current_bet > newcfg["max_bet"]:   # vừa đặt trần thấp hơn mức đang cược
                self.current_bet = newcfg["max_bet"]

    # ── vòng đời ──
    def start(self, run_to_zero=False):
        with _ab_lock:
            if self.alive:
                return
            self.alive = True
            self.stop_reason = "running"
            self._run_to_zero = bool(run_to_zero)                          # bấm chạy tay -> False (mốc dừng bình thường); chỉ _resume_to_zero / khởi động lại giữa đoạn «cược tiếp» mới truyền True
            self._fin_done, self._grp_stop = False, None
            self._t_start, self._r0, self._skip_note = time.time(), self.ledger.rounds, None
            self.peak = max(self.ledger.balance, max([x.peak for x in _ab_siblings(self) if x.alive] or [0]))
            self.thread = threading.Thread(target=self._run, daemon=True, name=f"autobet-{self.sid}")
            self.thread.start()
            self.ws.start()
            _ab_bal_ensure(self)                                           # WS số dư /minigame (1 kết nối / tài khoản, 2 bàn dùng chung)
        self.log("info", f"Bắt đầu auto cược bàn {self.tlabel}")
        ab_save(force=True)

    def stop(self, reason="stopped", msg=None):
        self.alive = False
        self.stop_reason = reason
        try:
            self.ws.close()
        except Exception:  # noqa: BLE001
            pass
        try:
            _ab_bal_release(self)                                          # hết bàn nào còn chạy -> đóng WS số dư
        except Exception:  # noqa: BLE001
            pass
        if msg:
            self.log("warn" if reason in ("nofund", "error", "wd_stop", "expired", "floor", "sl") else "info", msg)
        ab_save(force=True)

    def _zero_guard(self):
        """Số dư về 0 -> DỪNG HẲN auto cược (kể cả đang pause / tạm dừng). Chỉ kết luận khi KHÔNG còn ván cược THẬT đang chờ kết quả
        (tiền cược vừa bị trừ khỏi số dư nên all-in sẽ tạm về 0 — phải chờ kết quả: thắng thì số dư có lại)."""
        if not self.alive:
            return False
        o = self.open
        if o and o.get("entry") is not None:
            return False
        if self.ledger.balance >= (AB_MIN_STAKE if self._run_to_zero else 1):   # đoạn «cược tiếp»: dưới mức cược tối thiểu của LC79 = không cược được nữa = hết
            return False
        self.hold = False
        _left = self.ledger.balance
        self.stop("nofund", "Số dư về 0 — đã dừng hẳn auto cược" if _left <= 0 else
                  f"Số dư còn {_left:,} — dưới mức cược tối thiểu {AB_MIN_STAKE:,}, coi như hết — đã dừng hẳn auto cược")
        return True

    def _run(self):
        nxt = 0.0
        while self.alive and self.thread is threading.current_thread():     # bàn vừa được chạy lại (rút xong cược tiếp) -> luồng cũ tự thoát, không để 2 luồng cùng cược
            try:
                now = time.time()
                if now >= nxt:                                             # định kỳ kiểm tra key chủ phiên: hết hạn / bị xoá / sai game -> tự dừng
                    nxt = now + AB_KEY_RECHECK
                    if not _ab_owner_valid(self.owner):
                        self.stop("expired", "Key auto cược đã hết hạn hoặc bị xoá — auto cược tự dừng")
                        break
                self._tick()
            except Exception as e:  # noqa: BLE001 - giữ luồng sống
                self.log("error", f"Lỗi nội bộ: {type(e).__name__}: {e}")
            self.wake.wait(AB_TICK)
            self.wake.clear()

    @property
    def tlabel(self):
        return AB_TABLES[self.table]["label"]

    def _feed(self):
        tb = HIT_TABLES.get(self.table)
        if tb is None or not tb.active:
            return None, 0, None
        pend = tb.pending if isinstance(tb.pending, dict) else None
        try:
            latest = max(tb.hist) if tb.hist else 0
        except ValueError:
            latest = 0
        if ab_table_off(self.table):                                       # công tắc "Auto cược LC" hoặc bàn nguồn đang OFF SERVER -> KHÔNG nhận dự đoán mới (ván đang mở vẫn được chấm theo tb.hist)
            pend = None
        return tb, latest, (dict(pend) if pend else None)

    def _tick(self):
        if self._zero_guard():                                             # số dư về 0 -> dừng hẳn (chạy mỗi nhịp, trước mọi việc khác)
            return
        if self._grp_stop is not None and not (self.open and self.open.get("entry") is not None):   # bàn kia đã chạm mục tiêu chung: đợi ván thật đang mở có kết quả rồi dừng
            why = self._grp_stop
            self._grp_stop = None
            self.stop(why[0], why[1])
            return
        if self.password and time.time() >= self._jwt_chk:                 # JWT sống 8 giờ -> tự đăng nhập lại khi còn < 15 phút (không đợi bị 401)
            self._jwt_chk = time.time() + 20
            if ab_jwt_dead(self.jwt):
                self._relogin()
        self.ws.watchdog()                                                 # WS không nghe được -> báo lý do vào nhật ký + ép nối lại
        _ab_bal_tick(self)                                                 # WS số dư: chết / im lặng quá lâu -> dựng lại
        tb, latest, pend = self._feed()
        if tb is None:
            return
        o = self.open
        if o:                                                              # 1) có ván đang chờ -> xem đã có kết quả chưa
            rec = tb.hist.get(o["phien"])
            if rec:
                self._on_result(o, rec["actual"])
            elif latest > o["phien"]:                                      # API không trả phiên đó -> huỷ ván, đồng bộ lại số dư
                self.open = None
                if o.get("entry"):
                    o["entry"]["res"], o["entry"]["win"], o["entry"]["pnl"] = "?", None, 0
                    self.ledger.rounds -= 1
                    self.ledger.staked -= int(o["entry"].get("amount") or 0)
                    self.log("warn", f"Phiên #{o['phien']} không có kết quả từ nguồn — đã bỏ qua ván, đồng bộ lại số dư")
                    self._sync_after(AB_SETTLE, check_target=False)        # đối soát ở luồng nền (không chặn vòng cược)
            return
        if not self.alive or self.hold:
            return
        if ab_table_off(self.table):                                       # server Auto cược LC / server của bàn đang OFF -> không đặt cược mới, báo 1 lần vào nhật ký; bật lại là tự chạy tiếp
            if not self._off_noted:
                self._off_noted = True
                _who = OFFSRV_LABEL["autolc"] if offsrv_table_off("autolc") else OFFSRV_LABEL.get(self.table, self.table)
                self.log("warn", f"Server {_who} đang OFF — tạm ngừng đặt cược mới, tự chạy tiếp khi server bật lại")
            return
        self._off_noted = False
        c = self.cfg
        if c.get("time_limit") and not self._run_to_zero and time.time() - self._t_start >= c["time_limit"] * 60:   # hết giờ chạy (chỉ dừng khi không còn ván thật đang chờ — đã return ở trên nếu có)
            self.stop("limit", f"Đã chạy đủ {c['time_limit']} phút — dừng bàn {self.tlabel}")
            return
        if not pend or pend["phien"] <= latest or pend["phien"] <= self.last_phien:        # 2) phiên mới có dự đoán -> đặt cược
            return
        phien = pend["phien"]
        pred = "TAI" if pend["du_doan"] == TAI else "XIU"
        side, why = self._choose_side(pred, tb)
        if side is None:                                                   # bộ lọc: bỏ ván này (không cược, không theo dõi ảo)
            self.last_phien = phien
            self.skips += 1
            if why != self._skip_note:
                self._skip_note = why
                self.log("info", f"#{phien} bỏ qua — {why}")
            return
        if self._skip_note:
            self._skip_note = None
            self.log("info", f"#{phien} điều kiện lọc đạt lại — cược tiếp")
        if self.paused:                                                    # đang pause: theo dõi ảo, không tốn tiền
            self.last_phien = phien
            self.open = {"phien": phien, "side": side, "entry": None}
            return
        if c.get("bet_mode") == "pct" and self.current_bet == self._last_base and self.base_bet != self._last_base and not self._steps:
            self._to_base()                                                # cược theo % số dư: số dư đổi -> cược gốc đổi theo
        if c.get("floor_on") and c.get("floor_bal", 0) > 0 and not self._run_to_zero and self.ledger.balance - self.current_bet < c["floor_bal"]:
            if self.group_open():                                          # bàn kia đang treo tiền cược -> chờ kết quả rồi xét lại
                return
            self._finish_group("floor", f"Ván kế cược {self.current_bet:,} — nếu thua số dư sẽ dưới sàn {c['floor_bal']:,} (đang {self.ledger.balance:,}) — đã dừng cả 2 bàn để giữ vốn")
            return
        if self._run_to_zero and AB_MIN_STAKE <= self.ledger.balance < self.current_bet:
            self.current_bet = self.ledger.balance                         # đoạn cược nốt: không đủ mức cược hiện tại -> cược hết phần còn lại
        if self.ledger.balance < self.current_bet:
            self.stop("nofund", f"Không đủ số dư để cược (cần {self.current_bet:,}, còn {self.ledger.balance:,}) — đã dừng")
            return
        rid = self.ws.round_id
        if AB_WS_MATCH and rid and self.ws.healthy() and phien != rid:      # dự đoán KHÔNG cùng ván với ván WS đang mở (API lịch sử trễ / lệch) -> cược sẽ rơi nhầm ván: chờ dự đoán đúng ván
            self.ws._log_once("warn", f"#{phien}: dự đoán chưa khớp ván WS đang mở #{rid} — chờ dự đoán đúng ván rồi mới cược", every=30.0)
            return
        if not self.ws.can_bet():                                          # WS chưa vào namespace / state chưa phải BETTING -> chờ, chưa tính là lần thử
            if not self.ws.healthy():
                self.ws._log_once("warn", f"#{phien}: WS chưa sẵn sàng nên chưa gửi được cược", every=45.0)
            return
        n = self._attempts.get(phien, 0)
        if n >= AB_BET_RETRY:
            self.last_phien = phien
            self.log("warn", f"Phiên #{phien}: gửi cược thất bại {n} lần — bỏ qua ván này")
            return
        self._attempts[phien] = n + 1
        if len(self._attempts) > 20:
            for k in sorted(self._attempts)[:-5]:
                del self._attempts[k]
        try:
            ok, st, raw = self.ws.send_bet(side, self.current_bet)
        except Exception as e:  # noqa: BLE001 - timeout: không rõ nhà cái đã nhận chưa -> KHÔNG thử lại để khỏi cược đôi
            self.last_phien = phien
            self.log("warn", f"Phiên #{phien}: không rõ cược đã gửi chưa ({type(e).__name__}) — bỏ qua, sẽ đồng bộ số dư")
            self._sync_after(AB_SYNC_DELAY, check_target=False)
            return
        if not ok:
            if st in (401, 403):
                self._relogin()
            self.log("warn", f"Phiên #{phien}: Gửi cược thất bại ({raw}) — thử lại ({n + 1}/{AB_BET_RETRY})")
            return
        self.last_phien = phien
        entry = self.ledger.bet(side, self.current_bet, phien)
        entry["bt"] = self._ev_t = time.time()
        if side != pred:
            entry["rev"] = True                                            # ván cược NGƯỢC dự đoán
        self.max_bet_used = max(self.max_bet_used, self.current_bet)
        for sib in _ab_siblings(self):                                     # ví CHUNG 2 bàn: tiền cược trừ ở cả 2 sổ
            sib.ledger.balance -= entry["amount"]
        self.open = {"phien": phien, "side": side, "entry": entry}
        self.ws.claim(entry)                                               # bet-result của server (có thể đã về trước) -> xác nhận / huỷ cược ngay
        self.log("bet", f"#{phien} đặt {'Tài' if side == 'TAI' else 'Xỉu'} {self.current_bet:,}" + (" (ngược dự đoán)" if side != pred else ""), phien=phien)
        self._sync_after(AB_SETTLE, check_target=False)                    # đợi nhà cái trừ tiền rồi đối soát với ví thật (xác nhận cược có thật · không đọc sớm gây lệch)

    def form(self, tb=None, n=None):
        """Phong độ dự đoán của bàn: (số ván đúng, số ván xét) trong n ván đã chấm gần nhất của nguồn dự đoán."""
        tb = tb or HIT_TABLES.get(self.table)
        n = n or int(self.cfg.get("form_n") or 10)
        try:
            g = [x for x in list(tb.graded)[-n:] if isinstance(x, dict) and "ok" in x]
        except Exception:  # noqa: BLE001
            return 0, 0
        return sum(1 for x in g if x["ok"]), len(g)

    def _choose_side(self, pred, tb):
        """Cửa sẽ cược cho dự đoán `pred` -> (side | None nếu bỏ ván, lý do bỏ)."""
        c = self.cfg
        opp = "XIU" if pred == "TAI" else "TAI"
        side = pred
        if c.get("dir_mode") == "reverse" or (c.get("dir_mode") == "flip" and self._flip):
            side = opp
        if c.get("form_on"):
            ok, n = self.form(tb)
            need = int(c.get("form_n") or 10)
            if n >= need and ok * 100 < int(c.get("form_min") or 0) * n:
                pct = round(ok * 100 / n)
                if c.get("form_act") == "reverse":
                    side = "XIU" if side == "TAI" else "TAI"
                else:
                    return None, f"phong độ dự đoán {ok}/{n} ván đúng ({pct}%) < {c['form_min']}%"
        so = c.get("side_only") or "both"
        if so != "both" and side != so:
            return None, f"chỉ cược cửa {'Tài' if so == 'TAI' else 'Xỉu'}"
        return side, None

    def _on_result(self, o, actual):
        """Có kết quả phiên o['phien'] (actual = TÀI | XỈU)."""
        self.open = None
        phien = o["phien"]
        res = "TAI" if actual == TAI else "XIU"
        res_txt = "Tài" if res == "TAI" else "Xỉu"
        if o.get("entry") is None:                                         # ván ẢO (đang pause)
            virt_win = o["side"] == res
            self.on_win() if virt_win else self.on_loss()
            if self.should_resume():
                self.paused, self.recovery_wins, self.loss_streak = False, 0, 0
                self._to_base()
                self.log("info", f"Thắng đủ {self.cfg['resume_wins']} ván liên tiếp — cược lại, mức {self.current_bet:,}")
            else:
                need = max(self.cfg["resume_wins"] - self.recovery_wins, 0)
                self.log("virt", f"#{phien} (theo dõi ảo) {'✅' if virt_win else '❌'} — còn cần thắng {need} ván liên tiếp", ok=virt_win)
            return
        entry = o["entry"]
        win = self.ledger.resolve(entry, res, ab_mult(self.table))
        pnl = entry["pnl"]
        entry["st"] = self._ev_t = time.time()
        if win:
            for sib in _ab_siblings(self):                                 # ví CHUNG: tiền thắng cộng ở cả 2 sổ
                sib.ledger.balance += pnl + entry["amount"]
        self._unrec.append(entry)
        del self._unrec[:-50]
        self.log("win" if win else "loss", f"#{phien} KQ {res_txt} · {'+' if pnl > 0 else ''}{pnl:,}", phien=phien, pnl=pnl)
        c = self.cfg
        was_rev = bool(self._flip and c.get("dir_mode") == "flip" and c.get("flip_back_on"))   # ván vừa có kết quả là ván cược NGƯỢC trong đoạn "đảo n ván"
        if was_rev:
            self._flip_left = max(self._flip_left - 1, 0)
            if self._flip_left <= 0:                                       # đảo đủ n ván -> tự về bình thường (theo dự đoán)
                self._flip = False
                self.log("info", f"Đã đảo đủ {int(c.get('flip_rounds') or 1)} ván — tự về bình thường: từ giờ cược THEO dự đoán")
        if win:
            was_reduced, was_x2 = self._is_reduced, self._x2_active
            self.on_win(pnl)
            self.max_ws = max(self.max_ws, self.win_streak)
            if was_reduced and not self._is_reduced:
                self.log("info", f"Thắng — về cược gốc {self.current_bet:,}")
            elif was_x2 and self.double_on_win and not c["win_x2_keep"] and not self._x2_active:
                self.log("info", f"Thắng x2 — về cược gốc {self.current_bet:,}")
            elif was_x2 is False and self._x2_active:
                self.log("info", f"Thắng {self.win_streak} ván liên tiếp — x2 cược: {self.current_bet:,}")
            self._peak_update()
            if self.hit_target():                                          # đạt mục tiêu số dư theo sổ -> ĐỐI SOÁT ví thật trước (chưa có thật thì không dừng / không rút)
                with self._sync_lk:
                    self._sync_balance(phien, check_target=False)
                if self.hit_target():
                    self._finish_target()                                  # dừng toàn bộ cược (+ rút luôn nếu đã chọn)
                    return
        else:
            self.on_loss(entry["amount"])
            self.max_ls = max(self.max_ls, self.loss_streak)
            if self._loss_x2_triggered and self.loss_streak == c["loss_x2_streak"]:
                self.log("info", f"Thua {self.loss_streak} ván liên tiếp — x2 một lần: {self.current_bet:,}")
            if self._is_reduced and self.loss_streak == c["reduce_streak"]:
                self.log("info", f"Thua {self.loss_streak} ván liên tiếp — giảm cược xuống {self.current_bet:,}")
            elif self.should_pause():
                self.paused, self.recovery_wins = True, 0
                need = c["resume_wins"] if c["resume_wins"] > 0 else "?"
                self.log("pause", f"Thua {self.loss_streak} ván liên tiếp — TẠM DỪNG, chờ thắng {need} ván liên tiếp để cược lại")
            if c.get("dir_mode") == "flip" and c.get("flip_streak", 0) > 0 and self.loss_streak % c["flip_streak"] == 0:
                if c.get("flip_back_on"):                                  # "đảo n ván rồi về bình thường": chỉ VÀO đảo khi đang THEO (về bình thường rồi mới được đảo lại); trong đoạn đảo thì đếm ván, không đảo qua đảo lại
                    if not was_rev and not self._flip:
                        self._flip, self._flip_left = True, max(int(c.get("flip_rounds") or 1), 1)
                        self.log("info", f"Thua {self.loss_streak} ván liên tiếp — đảo chiều: cược NGƯỢC dự đoán {self._flip_left} ván rồi tự về bình thường")
                else:
                    self._flip = not self._flip
                    self.log("info", f"Thua {self.loss_streak} ván liên tiếp — đảo chiều: từ giờ cược {'NGƯỢC' if self._flip else 'THEO'} dự đoán")
            self._peak_update()
            if self.trail_hit():
                self._finish_group("trail", f"Chốt lời đuổi: số dư {self.ledger.balance:,} tụt {self.peak - self.ledger.balance:,} so với đỉnh {self.peak:,} — đã dừng cả 2 bàn giữ lãi")
                return
        # ── điều kiện dừng RIÊNG của bàn ──
        net = self.ledger.net()
        if self._run_to_zero:
            pass                                                           # đoạn «rút xong cược tiếp»: bỏ chốt lãi / cắt lỗ / giới hạn ván của bàn — chỉ dừng khi số dư về 0
        elif c.get("tp_on") and c.get("tp", 0) > 0 and net >= c["tp"]:
            self.stop("tp", f"Chốt lãi bàn {self.tlabel}: lãi {net:+,} ≥ {c['tp']:,} — đã dừng bàn")
        elif c.get("sl_on") and c.get("sl", 0) > 0 and net <= -c["sl"]:
            self.stop("sl", f"Cắt lỗ bàn {self.tlabel}: lỗ {net:,} (giới hạn {c['sl']:,}) — đã dừng bàn")
        elif not win and c.get("sls_on") and c.get("sls_streak", 0) > 0 and self.loss_streak >= c["sls_streak"]:
            self.stop("sl", f"Thua {self.loss_streak} ván thật liên tiếp — dừng hẳn bàn {self.tlabel}")
        elif c.get("max_rounds") and self.ledger.rounds - self._r0 >= c["max_rounds"]:
            self.stop("limit", f"Đã cược đủ {c['max_rounds']} ván — dừng bàn {self.tlabel}")
        self._sync_after(AB_SYNC_DELAY)                                    # có kết quả -> đợi ~2s rồi quét số dư 1 lần (nền)
        if self.alive and self.ledger.balance < self.current_bet and not self.paused and not (self._run_to_zero and self.ledger.balance >= AB_MIN_STAKE):
            self.stop("nofund", f"Không đủ số dư để cược tiếp (cần {self.current_bet:,}, còn {self.ledger.balance:,}) — đã dừng")

    # ── đồng bộ số dư thật + auto rút ──
    def _relogin(self):
        if not (self.username and self.password):
            self.ws._log_once("warn", "Token hết hạn nhưng không còn mật khẩu để đăng nhập lại — hãy đăng nhập lại trên giao diện", every=300.0)
            return False
        old = self.jwt
        with _ab_login_locks.setdefault(self.username, threading.Lock()):
            if self.jwt != old and not ab_jwt_dead(self.jwt, margin=0):    # bàn kia vừa lấy token mới
                return True
            if time.time() - getattr(self, "_login_try", 0.0) < 20:        # không dội đăng nhập liên tục
                return not ab_jwt_dead(self.jwt, margin=0)                 # token vừa lấy còn dùng được -> không tính là thất bại
            self._login_try = time.time()
            try:
                jwt, bal, _nick, err = ab_login(self.username, self.password)
            except Exception as e:  # noqa: BLE001
                jwt, bal, err = None, 0, type(e).__name__
            if not jwt:
                self.log("warn", f"Đăng nhập lại thất bại: {err}")
                return False
            _ab_dead_jwt.discard(jwt)
            for x in [self] + _ab_siblings(self):                          # 2 bàn dùng chung token mới
                x.jwt, x._login_money, x._login_try = jwt, bal, self._login_try
                x.ws.restart()
            _ab_bal_restart(self.username)                                 # WS số dư cũng nối lại bằng token mới
            ex = _ab_jwt_exp(jwt)
            self.log("info", "Đã đăng nhập lại, lấy token mới" + (f" (sống thêm {int((ex - time.time()) / 60)} phút)" if ex else ""))
            return True

    def _bal_read(self):
        """'Gọi số dư' 1 lần -> (số_dư | None, nguồn). Ưu tiên số dư WS đẩy về (/minigame BALANCE_UPDATE + postBalance của bet-result): nhanh, không dính JWT.
        WS chưa có số dư thì mới gọi REST (REST 401 KHÔNG còn bị coi là token chết)."""
        lv = _ab_live_get(self.username)
        if lv is not None:
            return lv["bal"], "ws"
        r = ab_fetch_balance(self.jwt)
        if r is None and ab_jwt_dead(self.jwt, margin=0) and self._relogin():   # chỉ đăng nhập lại khi token THẬT SỰ hết hạn / WS từ chối
            r = ab_fetch_balance(self.jwt)
        return r, "rest"

    def _bet_rejected(self, entry, why):
        """Server từ chối lệnh cược (out_of_time, ...) -> huỷ khỏi sổ, trả lại tiền cược trong sổ của cả 2 bàn (ví chung), bỏ qua ván."""
        o = self.open
        if not o or o.get("entry") is not entry:
            return
        amt = int(entry.get("amount") or 0)
        entry["res"], entry["win"], entry["pnl"] = "?", None, 0
        self.ledger.rounds -= 1
        self.ledger.staked -= amt
        self.ledger.balance += amt
        for sib in _ab_siblings(self):
            sib.ledger.balance += amt
        self.open = None
        self.log("warn", f"Phiên #{entry.get('phien')}: server TỪ CHỐI cược ({str(why)[:100]}) — đã huỷ khỏi sổ cược, bỏ qua ván", phien=entry.get("phien"))
        self._sync_after(AB_WS_SETTLE, check_target=False)

    def _peek_balance(self, grp):
        """Gọi số dư khi WS báo kết quả. Còn ván chưa chấm thì chỉ ghi nhật ký (tránh cộng tiền thắng 2 lần);
        sổ được đối soát ngay sau khi ván được chấm."""
        def run():
            time.sleep(AB_SYNC_DELAY)
            r, _src = self._bal_read()
            if r is None:
                return
            if any(x.open and x.open.get("entry") is not None for x in grp):
                self.log("info", f"Số dư ví sau kết quả WS: {r:,}" + (" (WS)" if _src == "ws" else ""))
            else:
                with self._sync_lk:
                    self._sync_balance(self.last_phien)
        threading.Thread(target=run, daemon=True, name=f"abpeek-{self.sid}").start()

    def _sync_after(self, delay=0.0, check_target=True):
        """Quét số dư thật ở luồng nền sau `delay` giây (không chặn vòng cược). Chỉ gọi theo SỰ KIỆN: ngay sau khi đặt cược · sau khi có kết quả + AB_SYNC_DELAY."""
        def run():
            if delay > 0:
                time.sleep(delay)
            with self._sync_lk:
                try:
                    self._sync_balance(self.last_phien, check_target)
                except Exception as e:  # noqa: BLE001
                    self.log("warn", f"Lỗi quét số dư: {type(e).__name__}: {e}")
        threading.Thread(target=run, daemon=True, name=f"abbal-{self.sid}").start()

    def _sync_balance(self, phien, check_target=True):
        """ĐỐI SOÁT sổ cược với VÍ THẬT trên LC79 (ví dùng chung 2 bàn).
        · Chỉ đọc khi sự kiện tiền gần nhất đã qua AB_SETTLE giây; chênh lệch chỉ được chấp nhận khi 2 lần đọc liên tiếp ra cùng 1 số (tránh đọc lúc nhà cái chưa trừ / chưa cộng tiền).
        · Cược đã ghi sổ mà tiền KHÔNG rời ví -> nhà cái không nhận -> huỷ khỏi sổ. Chênh lệch nhỏ so với các ván vừa chấm -> chỉnh LÃI/LỖ theo thực tế (+ học hệ số thắng thật).
        · Chênh lệch lớn (nạp / rút tay ngoài tool) -> chỉ đồng bộ số dư, KHÔNG tính vào lãi/lỗ (không gây đạt mục tiêu giả)."""
        grp = [self] + _ab_siblings(self)
        prev, real = None, None
        for i in range(AB_RECON_TRIES):
            if i:
                time.sleep(AB_RECON_GAP)
            ws_ok = _ab_live_get(self.username) is not None                # số dư đang được WS đẩy về (nhanh, không dính JWT) -> đợi ngắn hơn
            if time.time() - max(x._ev_t for x in grp) < (AB_WS_SETTLE if ws_ok else AB_SETTLE):
                prev = None
                continue
            r, src = self._bal_read()                                      # lỗi mạng thường thì KHÔNG đăng nhập lại
            if r is None:
                prev = None
                continue
            if r == self.ledger.balance or (prev is not None and r == prev and i >= (1 if src == "ws" else 3)):
                real = r
                break
            prev = r
        if real is None:
            self._bal_fail += 1
            if self._bal_fail == 3:
                self.log("warn", f"Chưa đối soát được số dư thật ({self._bal_fail} lần) — đang dùng số dư theo sổ {self.ledger.balance:,}")
            return
        self._bal_fail = 0
        self._apply_real(grp, real)
        ab_save()
        if self.alive:
            self._peak_update()
        if check_target and self.alive and self.hit_target():              # ví thật xác nhận đạt mục tiêu số dư -> dừng hết + rút luôn
            self._finish_target()
        if self.alive:
            self._zero_guard()                                             # số dư thật về 0 -> dừng hẳn

    def _apply_real(self, grp, real):
        with _ab_recon_lk:
            est = self.ledger.balance
            diff = real - est
            now = time.time()
            if diff > 0:                                                   # tiền cược KHÔNG rời ví -> ván ghi sổ nhưng nhà cái chưa nhận
                cand = [x for x in grp if x.open and x.open.get("entry") is not None and not x.open["entry"].get("conf")
                        and now - x.open["entry"].get("bt", now) >= AB_SETTLE]
                pick = None
                for sub in ([[c] for c in cand] + ([cand] if len(cand) > 1 else [])):
                    if sum(int(x.open["entry"]["amount"]) for x in sub) == diff:
                        pick = sub
                        break
                for x in pick or []:
                    en = x.open["entry"]
                    amt = int(en["amount"])
                    en["res"], en["win"], en["pnl"] = "?", None, 0
                    x.ledger.rounds -= 1
                    x.ledger.staked -= amt
                    x.open = None
                    x.log("warn", f"Phiên #{en['phien']}: nhà cái KHÔNG nhận cược (ví không bị trừ {amt:,}) — đã huỷ khỏi sổ cược", phien=en["phien"])
                if pick:
                    diff = 0
            if diff == 0:
                for x in grp:
                    if x.open and x.open.get("entry") is not None:
                        x.open["entry"]["conf"] = True                     # tiền cược đã thật sự rời ví
            else:
                ents = [(x, e) for x in grp for e in x._unrec]
                stk = sum(int(e.get("amount") or 0) for _, e in ents)
                if ents and abs(diff) <= AB_RECON_MAX * stk:
                    x, e = max(ents, key=lambda p: p[1].get("st", 0))
                    if len(ents) == 1 and e.get("win") and e["amount"] > 0:        # 1 ván thắng duy nhất -> suy ra hệ số tiền thắng thật của nhà cái
                        m = (e["amount"] + e["pnl"] + diff) / e["amount"]
                        if 1.0 < m <= 3.0:
                            last = _ab_mult_obs.get(x.table)
                            _ab_mult_obs[x.table] = m
                            if last is not None and abs(last - m) <= 0.003:
                                _ab_mult[x.table] = round(m, 4)
                    x.ledger.adjust(e, diff)
                    self.log("info", f"Đối soát ví thật: sổ {est:,} → thực tế {real:,} ({'+' if diff > 0 else ''}{diff:,}) — đã chỉnh lãi/lỗ ván #{e.get('phien')} theo thực tế")
                else:
                    self.log("info", f"Số dư ví lệch sổ cược ({'+' if diff > 0 else ''}{diff:,}): sổ {est:,} → thực tế {real:,} — chỉ đồng bộ số dư, KHÔNG tính vào lãi/lỗ")
            for x in grp:
                x.ledger.balance = real
                x._unrec.clear()
            L = max((x.ledger for x in grp if x.ledger.series), key=lambda q: q.series[-1].get("t", 0), default=None)
            if L is not None:                                              # điểm cuối biểu đồ theo số dư + lãi/lỗ thật
                L.series[-1]["bal"] = real
                L.series[-1]["net"] = L.net()

    def _finish_group(self, reason, msg, withdraw=False):
        """Chạm mốc CHUNG của tài khoản (mục tiêu số dư · sàn số dư · chốt lời đuổi): DỪNG CẢ 2 BÀN, rồi (nếu là mục tiêu + đã chọn) rút.
        Rút xong + bật «Rút xong cược tiếp» -> chạy lại các bàn vừa dừng, cược nốt số dư còn lại tới khi về 0. Chỉ chạy 1 lần cho cả tài khoản."""
        with _ab_fin_lk:
            if not self.alive or self._fin_done:
                return
            others = _ab_siblings(self)
            grp = [self] + others
            was_alive = [x for x in grp if x.alive]                        # các bàn đang chạy lúc chạm mốc — «cược tiếp» chạy lại đúng các bàn này
            for x in grp:
                x._fin_done = True
            self.stop(reason, msg)
            for x in others:
                if x.alive:
                    x.hold = True                                          # không đặt thêm ván mới; ván thật đang chờ vẫn được chấm rồi bàn tự dừng
                    x._grp_stop = (reason, f"Bàn {self.tlabel} đã chạm mốc chung của tài khoản — dừng bàn {x.tlabel}")
        if not (withdraw and self.cfg.get("wd_on")):
            return
        t_end = time.time() + 25                                           # chờ ván THẬT đang mở của bàn kia có kết quả (tối đa 25s) để rút đúng số dư
        while time.time() < t_end and any(x.alive and x.open and x.open.get("entry") is not None for x in others):
            time.sleep(1)
        done = self._withdraw_all()
        if done and self.cfg.get("wd_continue"):                           # chỉ cược tiếp khi lệnh rút ĐÃ được LC79 nhận (rút lỗi / không rõ -> giữ nguyên trạng thái dừng)
            self._resume_to_zero(was_alive, reason)

    def _finish_target(self):
        """Đạt MỤC TIÊU SỐ DƯ chung: dừng cả 2 bàn (+ tự rút nếu đã chọn)."""
        c = self.cfg
        self._finish_group("target", f"Số dư đạt {self.ledger.balance:,} (mục tiêu {c.get('goal_bal', 0):,}) — đã dừng cả 2 bàn", withdraw=True)

    def _wd_at(self, force=False):
        """accessToken RIÊNG của tài khoản (có từ lúc đăng nhập). Chưa có (phiên khôi phục sau khi server khởi động) hoặc force -> đăng nhập lại để lấy."""
        k = _ab_ukey(self.username)
        if (force or not _ab_acc_at.get(k)) and self.password:
            self._login_try = 0.0                                          # bỏ khoảng nghỉ 20s của _relogin: cần accessToken ngay
            self._relogin()
        return _ab_acc_at.get(k, "")

    def _wd_verify(self, before, amt):
        """Không rõ lệnh rút đã tới LC79 chưa -> đối chiếu số dư thật (~8 giây). -> (đã bị trừ?, số dư sau)."""
        after = None
        for _ in range(4):
            time.sleep(2)
            a = ab_fetch_balance(self.jwt)
            if a is not None:
                after = a
                if before is not None and a <= before - amt:
                    return True, a
        return False, after

    def _withdraw_all(self):
        """Gửi ĐÚNG 1 lệnh rút (không chia nhỏ, KHÔNG tự gửi lại để khỏi rút trùng): số tiền theo wd_amt_mode — toàn bộ lãi tool tạo ra · toàn bộ số dư · số cố định.
        -> True nếu LC79 đã nhận lệnh, False nếu không rút được / không rõ."""
        c = self.cfg
        kind = "bank" if c.get("wd_kind") == "bank" else "momo"
        dest = _ab_wd_label(kind, c["wd_code"], c["wd_number"])
        self._wd_lock = True
        done = False
        try:
            bal, _src = self._bal_read()
            if bal is None and self._relogin():
                bal = ab_fetch_balance(self.jwt)
            if bal is not None:
                self.ledger.balance = bal
                for sib in _ab_siblings(self):
                    sib.ledger.balance = bal
            mode = c.get("wd_amt_mode") or "profit"
            if mode == "all":
                want = bal if bal is not None else self.ledger.balance
            elif mode == "fixed":
                want = int(c.get("wd_amount") or 0)
            else:
                want = max(self.group_net(), 0)                            # lãi chung 2 bàn do tool tạo ra
            amt = want if bal is None else min(want, bal)                  # số dư không đủ thì rút tối đa số dư đang có
            if amt <= 0:
                self.log("warn", "Rút: không có lãi / số dư để rút", ok=False)
                return False
            _, mn, mx = _ab_wd_limits(kind)
            if amt > mx:
                self.log("warn", f"Rút: {amt:,} vượt hạn mức {mx:,}/lệnh — chỉ rút {mx:,}, phần còn lại ở lại ví", ok=False)
                amt = mx
            if amt < mn:
                self.log("warn", f"Rút: {amt:,} thấp hơn mức rút tối thiểu {mn:,}/lệnh — CHƯA rút (số dư giữ nguyên, hãy rút tay hoặc đổi cách chọn số tiền rút)", ok=False)
                return False
            at = self._wd_at()
            if not at:
                self.log("warn", "Rút: chưa có accessToken của tài khoản (cần mật khẩu để đăng nhập lại) — hãy đăng nhập lại trên giao diện hoặc rút tay", ok=False)
                return False
            self.log("wd", f"Đang gửi lệnh rút {amt:,} → {dest}")
            before = bal
            ok, msg, info = ab_withdraw(self.jwt, amt, kind, c["wd_code"], c["wd_number"], c["wd_name"], at)
            state = info.get("state")
            if state == "auth":                                            # CHƯA rút gì (token bị từ chối) -> đăng nhập lại lấy token mới rồi gửi lại ĐÚNG 1 lần
                at2 = self._wd_at(force=True)
                if at2:
                    ok, msg, info = ab_withdraw(self.jwt, amt, kind, c["wd_code"], c["wd_number"], c["wd_name"], at2)
                    state = info.get("state")
            if state in ("net", "unknown"):                                # không rõ lệnh đã tới LC79 chưa -> đối chiếu số dư, TUYỆT ĐỐI không gửi lại
                gone, _after = self._wd_verify(before, amt)
                if gone:
                    ok, msg = True, "Lệnh rút đã được ghi nhận (xác nhận qua số dư)"
                else:
                    self.log("warn", f"Rút: {msg} — KHÔNG rõ lệnh đã gửi chưa. Hãy xem lịch sử rút trên LC79 trước khi rút tay (tool không tự gửi lại để tránh rút trùng)", ok=False)
                    return False
            if ok:
                self.wd_count += 1
                self._ev_t = time.time()
                self.ledger.balance -= amt
                for sib in _ab_siblings(self):                             # ví CHUNG: tiền rút trừ ở cả 2 sổ
                    sib.ledger.balance -= amt
                self.ledger.withdrawn += amt
                self.log("wd", f"ĐÃ GỬI LỆNH RÚT {amt:,} → {dest}", amount=amt, ok=True)
                done = True
            else:
                self.log("warn", f"Rút thất bại: {str(msg)[:160]} — hãy rút tay trên LC79", ok=False)
        except Exception as e:  # noqa: BLE001
            self.log("warn", f"Lỗi khi rút: {type(e).__name__}: {e}", ok=False)
        finally:
            self._wd_lock = False
            ab_save(force=True)
        return done

    def _resume_to_zero(self, group, reason):
        """Rút xong + bật «Rút xong cược tiếp»: chạy lại các bàn vừa bị dừng chung để cược nốt phần số dư còn lại.
        Giai đoạn này bỏ MỌI mốc dừng (mục tiêu · sàn · chốt lời đuổi · chốt lãi / cắt lỗ / giới hạn ván / giờ của bàn) — CHỈ dừng khi số dư về 0."""
        bal = self.ledger.balance                                          # sổ đã trừ tiền rút; WS số dư sẽ đối soát lại với ví thật ngay sau đó
        if bal < AB_MIN_STAKE:
            self.log("info", f"Đã rút xong, số dư còn {bal:,} — dưới mức cược tối thiểu {AB_MIN_STAKE:,} nên không cược tiếp")
            return
        for x in [self] + _ab_siblings(self):
            x.ledger.balance = bal                                         # ví CHUNG
        for x in group:
            x._grp_stop = None                                             # bàn còn đang đợi ván thật có kết quả để dừng -> huỷ lệnh dừng
            x.hold = False
            x._fin_done = False
            x._run_to_zero = True
            x.peak = bal
        for x in group:
            x.log("info", f"Đã rút xong — cược tiếp số dư còn {bal:,}, chỉ dừng khi số dư về 0")
            if not x.alive:
                x.reset_state()                                            # cược gốc / chuỗi gấp bắt đầu lại từ số dư còn lại
                x.start(run_to_zero=True)
        time.sleep(1.5)
        for x in group:                                                    # bàn kia có thể vừa tự dừng theo lệnh dừng chung đúng lúc ta gỡ cờ -> chạy lại
            if not x.alive and x.stop_reason == reason:
                x.reset_state()
                x.start(run_to_zero=True)

    # ── xuất dữ liệu cho UI (KHÔNG có mật khẩu / JWT) ──
    def status(self):
        if not self.alive:
            return self.stop_reason if self.stop_reason in AB_STOP_REASONS else "stopped"
        if self.hold:
            return "hold"
        return "paused" if self.paused else "running"

    def view(self, full=False):
        L = self.ledger
        n = L.net()
        o = self.open
        d = {
            "id": self.sid, "username": self.username, "nick": self.nick, "status": self.status(), "alive": self.alive, "hold": self.hold,
            "table": self.table, "table_label": self.tlabel, "table_short": AB_TABLES[self.table]["short"],
            "paused": self.paused, "balance": L.balance, "start_bal": L.start_bal, "net": n, "rounds": L.rounds, "w": L.w, "l": L.l,
            "wr": round(L.w / (L.w + L.l) * 100, 1) if (L.w + L.l) else None,
            "bet": self.current_bet, "base_bet": self.base_bet, "withdrawn": L.withdrawn, "wd_count": self.wd_count,
            "loss_streak": self.loss_streak, "win_streak": self.win_streak, "recovery_wins": self.recovery_wins,
            "x2_active": self._x2_active or self._loss_x2_triggered, "reduced": self._is_reduced,
            "open": ({"phien": o["phien"], "side": o["side"], "virtual": o.get("entry") is None,
                      "amount": (o["entry"] or {}).get("amount")} if o else None),
            "cfg": self.cfg, "t0": L.t0, "has_pw": bool(self.password), "ws": self.ws.info(), "ws_bal": _ab_bal_info(self.username),
            "staked": L.staked, "peak": self.peak, "mdd": self.mdd, "max_ls": self.max_ls, "max_ws": self.max_ws,
            "max_bet_used": self.max_bet_used, "skips": self.skips, "steps": self._steps, "flip": self._flip, "flip_left": self._flip_left,
            "roi": round(n / L.staked * 100, 2) if L.staked else None,
            "run_s": int(time.time() - self._t_start) if self.alive and self._t_start else 0,
            "run_rounds": max(L.rounds - self._r0, 0) if self.alive else 0,
            "r2z": bool(self.alive and self._run_to_zero),                 # đang ở đoạn «rút xong cược tiếp» (chỉ dừng khi số dư về 0)
        }
        ok_f, n_f = self.form(n=int(self.cfg.get("form_n") or 10))
        d["form"] = {"ok": ok_f, "n": n_f, "pct": round(ok_f * 100 / n_f) if n_f else None}
        if full:
            d["series"] = [{"r": p["r"], "t": p["t"], "net": p["net"], "bal": p["bal"], "pnl": p["pnl"], "win": p["win"],
                            "side": p["side"], "res": p["res"], "amount": p["amount"], "phien": p["phien"]} for p in L.series]
            d["logs"] = self.logs[-AB_LOG_KEEP:]
        return d

    def dump(self):
        d = {"username": self.username, "table": self.table, "nick": self.nick, "cfg": self.cfg, "ledger": self.ledger.to_dict(), "alive": self.alive,
             "hold": self.hold, "owner": self.owner, "stop_reason": self.stop_reason, "wd_count": self.wd_count, "logs": self.logs[-AB_LOG_KEEP:],
             "state": {"current_bet": self.current_bet, "loss_streak": self.loss_streak, "win_streak": self.win_streak,
                       "recovery_wins": self.recovery_wins, "paused": self.paused, "reduced": self._is_reduced,
                       "lx2": self._loss_x2_triggered, "x2": self._x2_active, "steps": self._steps, "lost": self._lost,
                       "fib": self._fib, "flip": self._flip, "flip_left": self._flip_left, "last_base": self._last_base, "r2z": self._run_to_zero},
             "stats": {"peak": self.peak, "mdd": self.mdd, "max_ls": self.max_ls, "max_ws": self.max_ws,
                       "max_bet_used": self.max_bet_used, "skips": self.skips}, "last_phien": self.last_phien}
        if AB_SAVE_PW:
            _e = _ab_encrypt(self.password)
            if _e:                                          # không mã hoá được (thiếu SUNVIW_SECRET / thư viện cryptography) -> KHÔNG lưu mật khẩu
                d["pw_enc"], d["jwt"] = _e, ""
        return d


def _ab_fernet():
    sec = os.environ.get("SUNVIW_SECRET", "")
    if len(sec) < 24:
        return None
    try:
        from cryptography.fernet import Fernet
        return Fernet(base64.urlsafe_b64encode(hashlib.sha256(b"sunviw-ab-pw:" + sec.encode("utf-8")).digest()))
    except Exception:  # noqa: BLE001
        return None


def _ab_encrypt(pw):
    f = _ab_fernet()
    return f.encrypt(str(pw or "").encode("utf-8")).decode() if f and pw else ""


def _ab_decrypt(tok):
    f = _ab_fernet()
    try:
        return f.decrypt(str(tok).encode()).decode("utf-8") if f and tok else ""
    except Exception:  # noqa: BLE001
        return ""


def ab_save(force=False):
    """Lưu mọi phiên ra file (tối đa 1 lần / 2 giây trừ khi force)."""
    now = time.time()
    if not force and now - _ab_save_t["t"] < 2.0:
        return
    _ab_save_t["t"] = now
    try:
        with _ab_lock:
            data = {"luu_luc": _now(), "mult": dict(_ab_mult), "sessions": [s.dump() for s in _ab_sessions.values()]}
        tmp = AB_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, AB_PATH)
    except Exception:  # noqa: BLE001
        pass


def ab_is_leader():
    """Chỉ MỘT worker được chạy auto cược (khoá file) -> không bao giờ 2 tiến trình cùng đặt cược 1 ván."""
    if _ab_leader["ok"] is not None:
        return _ab_leader["ok"]
    if fcntl is None:
        _ab_leader["ok"] = True
        return True
    try:
        fd = open(AB_LOCK_PATH, "a+")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _ab_leader["fd"] = fd                              # giữ fd mở suốt đời tiến trình
        _ab_leader["ok"] = True
    except Exception:  # noqa: BLE001
        _ab_leader["ok"] = False
    return _ab_leader["ok"]


def ab_boot():
    """Gọi 1 lần khi server khởi động: nạp phiên đã lưu. Có AUTOBET_SAVE_PW + mật khẩu -> tự chạy lại phiên đang chạy; không thì để ở trạng thái dừng (cần đăng nhập lại)."""
    if not AB_ENABLED or not ab_is_leader():
        return
    try:
        with open(AB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:  # noqa: BLE001
        return
    for _t, _m in ((data.get("mult") or {}) if isinstance(data, dict) and isinstance(data.get("mult"), dict) else {}).items():
        try:
            if _t in AB_TABLES and 1.0 < float(_m) <= 3.0:
                _ab_mult[_t] = float(_m)
        except (TypeError, ValueError):
            pass
    for d in (data.get("sessions") or []) if isinstance(data, dict) else []:
        try:
            u = str(d.get("username") or "")
            if not u:
                continue
            tbl = str(d.get("table") or "lcmd5")
            tbl = tbl if tbl in AB_TABLES else "lcmd5"                     # phiên lưu từ bản cũ không có "table" -> MD5
            s = AbSession(u, _ab_decrypt(d.get("pw_enc") or ""), d.get("jwt") or "", 0, d.get("nick") or u, tbl)
            s.cfg = ab_clean_cfg(d.get("cfg") or {}, AB_CFG_DEFAULT) if d.get("cfg") else s.cfg
            s.ledger = AbLedger.from_dict(d.get("ledger") or {})
            s.logs = [x for x in (d.get("logs") or []) if isinstance(x, dict)][-AB_LOG_KEEP:]
            s.wd_count = int(d.get("wd_count") or 0)
            s.hold = bool(d.get("hold"))
            s.owner = str(d.get("owner") or "")
            st = d.get("state") or {}
            s.current_bet = int(st.get("current_bet") or s.cfg["bet"])
            s.loss_streak, s.win_streak = int(st.get("loss_streak") or 0), int(st.get("win_streak") or 0)
            s.recovery_wins, s.paused = int(st.get("recovery_wins") or 0), bool(st.get("paused"))
            s._is_reduced, s._loss_x2_triggered, s._x2_active = bool(st.get("reduced")), bool(st.get("lx2")), bool(st.get("x2"))
            s._steps, s._lost, s._fib = int(st.get("steps") or 0), int(st.get("lost") or 0), min(int(st.get("fib") or 0), len(AB_FIB) - 1)
            s._flip, s._last_base = bool(st.get("flip")), int(st.get("last_base") or s.base_bet)
            s._flip_left = max(int(st.get("flip_left") or 0), 0)
            s._run_to_zero = bool(st.get("r2z"))
            sx = d.get("stats") or {}
            s.peak = int(sx.get("peak") or s.ledger.balance)
            s.mdd, s.max_ls, s.max_ws = int(sx.get("mdd") or 0), int(sx.get("max_ls") or 0), int(sx.get("max_ws") or 0)
            s.max_bet_used, s.skips = int(sx.get("max_bet_used") or 0), int(sx.get("skips") or 0)
            s.last_phien = int(d.get("last_phien") or 0)
            was_alive = bool(d.get("alive"))
            s.stop_reason = d.get("stop_reason") or "stopped"
            _ab_sessions[s.sid] = s
            if was_alive and AB_SAVE_PW and s.password:
                if not s.jwt or ab_fetch_balance(s.jwt) is None:
                    s._relogin()
                real = ab_fetch_balance(s.jwt) if s.jwt else None
                if real is not None:
                    s.ledger.balance = real
                    s.log("info", "Server khởi động lại — tự chạy tiếp auto cược")
                    s.start(run_to_zero=s._run_to_zero)                    # đang ở đoạn «rút xong cược tiếp» thì chạy tiếp đúng đoạn đó
                    continue
            if was_alive:
                s.stop_reason = "restart"
                s.log("warn", "Server đã khởi động lại — auto cược dừng, cần đăng nhập lại để chạy tiếp")
        except Exception:  # noqa: BLE001
            continue
    with _ab_lock:
        for s0 in list(_ab_sessions.values()):                             # phiên cũ chỉ có MD5 -> thêm phiên Hũ (chưa chạy)
            try:
                _ab_ensure_pair(s0)
            except Exception:  # noqa: BLE001
                pass
        for s0 in list(_ab_sessions.values()):                             # mục tiêu lãi + tự rút phải GIỐNG NHAU ở 2 bàn
            try:
                _ab_unify_shared(s0)
            except Exception:  # noqa: BLE001
                pass


# ── Trang + API ──
def ab_table_off(table):
    """Auto cược LC ở bàn `table` có đang bị ngừng không: công tắc OFF SERVER riêng "autolc" HOẶC bàn nguồn (lcmd5 / lchu) đang OFF."""
    return offsrv_table_off("autolc") or offsrv_table_off(table)


def _ab_gate():
    """MỖI request tới /tool/autocuoc/api/* (và /tool/autocuoc/ui) PHẢI kèm KEY AUTO CƯỢC LC (header X-User-Key) + HWID thiết bị (header X-HWID) — y như các endpoint dự đoán.
    Key sai / hết hạn / sai game (key Sun · Hit · LC79 không dùng được ở đây) / thiết bị đã đủ chỗ -> 401 / 403, KHÔNG trả dữ liệu (kể cả dự đoán).
    Trả None nếu cho qua (và ghi flask_g.ab_key = key đang dùng), ngược lại trả Response."""
    pre = getattr(flask_g, "ab_env", None)
    if pre is None and AB_ENC_REQUIRED:
        abort(404)                                      # đường lẻ (header X-User-Key kiểu cũ) không còn tồn tại: chỉ nhận phong bì mã hoá /tool/autocuoc/api/x
    if pre is not None:
        hw, alts, hfresh, k = pre["hw"], pre["alts"], pre["fresh"], pre["k"]
    else:
        hw, alts, hfresh = req_hw_ids(request.get_json(silent=True) if request.method == "POST" else None)
        k = _norm_key(request.headers.get("X-User-Key", ""))
    ip = client_ip()
    w = _rl_wait(ip)
    if w:
        return _json({"ok": False, "can_key": True, "loi": f"nhap sai qua nhieu, thu lai sau {w}s"}, 429)
    if not _rate_ok(f"abip:{ip}", RATE_IP) or (k and not _rate_ok(f"abk:{k}", 240)):
        return _too_many()
    if offsrv_table_off("autolc"):                      # OFF SERVER "Auto cược LC": chặn TRƯỚC khi kiểm key -> không kích hoạt key / không gắn thiết bị / không tính lần dùng
        return _offsrv_block("autolc")
    rec, err, exists, kg = _check_user_key(k, hw, ip, request.headers.get("User-Agent", ""), alts, hfresh, "autolc", bind=AB_KEY_BIND_DEVICE)
    if not rec:
        if k and not exists:
            _rl_fail(ip)
        if err.startswith(WRONG_GAME_MSG):
            return _json({"ok": False, "sai_game": True, "can_key": True, "game_can": kg, "game": "autolc", "loi": err}, 403)
        hint = " (gui header X-User-Key)" if err in ("thieu key", "key khong hop le") else ""
        return _json({"ok": False, "can_key": True, "dev_locked": err.startswith("Key đã đủ"), "loi": err + hint}, 401)
    _rl_reset(ip)
    flask_g.ab_key = k
    if not AB_ENABLED:
        return _json({"ok": False, "loi": "Auto cược đang TẮT (AUTOBET=0)."}, 503)
    if not ab_is_leader():
        return _json({"ok": False, "loi": "Worker này không giữ khoá auto cược — hãy chạy gunicorn với --workers 1."}, 503)
    return None


def _ab_owner():
    return getattr(flask_g, "ab_key", "")


def _ab_body():
    """Body của request auto cược: trong phong bì mã hoá (đã giải mã) hoặc JSON thường (chế độ cũ)."""
    pre = getattr(flask_g, "ab_env", None)
    return pre["b"] if pre is not None else (request.get_json(silent=True) or {})


def _ab_arg(name, default=""):
    pre = getattr(flask_g, "ab_env", None)
    return pre["b"].get(name, default) if pre is not None else request.args.get(name, default)


# ── PHONG BÌ MÃ HOÁ cho /tool/autocuoc/api/x ────────────────────────────────────────────────────────────────
#   Tab Network (F12) chỉ thấy MỘT đường duy nhất + chuỗi base64 vô nghĩa: không thấy key, tài khoản / mật khẩu LC79, HWID, lệnh (state / login / start / ...), số dư, lãi lỗ.
#   Key KHÔNG bao giờ được gửi: client gửi kid = SHA256("ab-kid|"+KEY)[:16] + chữ ký HMAC; thân (lệnh + dữ liệu) mã hoá bằng keystream HMAC-SHA256-CTR có xác thực (tag 16 byte).
#   Mỗi request có nonce 16 byte dùng 1 lần + mốc giờ (lệch > 300s bị loại) -> chống phát lại. Phản hồi cũng mã hoá bằng nonce riêng, gắn với nonce của request.
#   Mọi lỗi tầng phong bì (kid lạ, sai chữ ký, hết hạn, phát lại, sai định dạng) -> 404 trống. Chỉ key AUTO CƯỢC LC mới có kid hợp lệ (key Sun / Hit / LC79 thường -> 404).
#   AUTOBET_ENC_REQUIRED=0 (mặc định 1): nhận lại kiểu cũ (header X-User-Key) cho tool tự viết · LƯU Ý: giao diện cũ trong code (AUTOBET_SERVE_UI=1) cũng cần =0.
AB_ENC_REQUIRED = _env_bool("AUTOBET_ENC_REQUIRED", True)
AB_ENV_PATH = AB_API_PREFIX + "x"
AB_ENV_SKEW = 300
_ab_nonce_seen = {}
_ab_nonce_lk = threading.Lock()
_ab_kid_cache = {"t": 0.0, "map": {}}


def _ab_kid(nk):
    return hashlib.sha256(b"ab-kid|" + nk.encode("utf-8")).hexdigest()[:16]


def _ab_kid_lookup(kid):
    nk = _ab_kid_cache["map"].get(kid)
    now = time.time()
    if nk is None and now - _ab_kid_cache["t"] > 2.0:         # kid lạ -> nạp lại danh sách key AUTO CƯỢC (tối đa 1 lần / 2 giây, chống dội)
        _ab_kid_cache["t"] = now
        try:
            keys = _kv_load()["keys"]
        except Exception:  # noqa: BLE001
            keys = {}
        _ab_kid_cache["map"] = {_ab_kid(k): k for k, r in keys.items() if isinstance(r, dict) and _key_game(r) == "autolc"}
        nk = _ab_kid_cache["map"].get(kid)
    return nk


def _ab_b64e(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")


def _ab_b64d(x):
    x = str(x)
    return base64.urlsafe_b64decode(x + "=" * (-len(x) % 4))


def _ab_ek_mk(nk, nonce):
    kb = nk.encode("utf-8")
    return hmac.new(kb, b"E|" + nonce, hashlib.sha256).digest(), hmac.new(kb, b"M|" + nonce, hashlib.sha256).digest()


def _ab_xor_ks(ek, data):
    n = len(data)
    ks = b"".join(hmac.new(ek, i.to_bytes(4, "big"), hashlib.sha256).digest() for i in range((n + 31) // 32))[:n]
    return (int.from_bytes(data, "big") ^ int.from_bytes(ks, "big")).to_bytes(n, "big") if n else b""


def _ab_replay_ok(kid, nonce):
    now = time.time()
    k = kid + _ab_b64e(nonce)
    with _ab_nonce_lk:
        if len(_ab_nonce_seen) > 20000:
            for x in [x for x, e in _ab_nonce_seen.items() if e < now]:
                del _ab_nonce_seen[x]
            if len(_ab_nonce_seen) > 20000:
                _ab_nonce_seen.clear()
        if _ab_nonce_seen.get(k, 0) > now:
            return False
        _ab_nonce_seen[k] = now + AB_ENV_SKEW * 2 + 5
    return True


def _ab_op_ping():
    g = _ab_gate()
    if g is not None:
        return g
    return _json({"ok": True, "t": int(time.time())})


@app.route(AB_ENV_PATH, methods=["POST"])
def tool_autocuoc_env():
    ip = client_ip()
    if not _rate_ok(f"abe:{ip}", 900):
        abort(404)
    raw = request.get_data(cache=False)
    if not raw or len(raw) > 65536:
        abort(404)
    try:
        e = json.loads(raw)
        kid, nonce, ts = str(e["k"]), _ab_b64d(e["n"]), int(e["t"])
        ct, tag = _ab_b64d(e["c"]), _ab_b64d(e["m"])
    except Exception:  # noqa: BLE001
        abort(404)
    if len(nonce) != 16 or len(tag) != 16 or abs(time.time() - ts) > AB_ENV_SKEW:
        abort(404)
    nk = _ab_kid_lookup(kid)
    if not nk:
        if not _rate_ok(f"bad:{ip}", RATE_BADKEY):
            _pg_strike(ip, 2)
        abort(404)
    ek, mk = _ab_ek_mk(nk, nonce)
    want = hmac.new(mk, b"q|" + kid.encode() + b"|" + str(ts).encode() + b"|" + nonce + ct, hashlib.sha256).digest()[:16]
    if not hmac.compare_digest(want, tag):
        _pg_strike(ip, 2)
        abort(404)
    if not _ab_replay_ok(kid, nonce):
        abort(404)
    try:
        req = json.loads(_ab_xor_ks(ek, ct).decode("utf-8"))
        op, h, body = str(req.get("op") or ""), req.get("h") or {}, req.get("b") or {}
        if not isinstance(h, dict) or not isinstance(body, dict):
            raise ValueError
    except Exception:  # noqa: BLE001
        abort(404)
    alts = []
    for x in (h.get("alt") if isinstance(h.get("alt"), list) else [])[:6]:
        n = _norm_hwid(x)
        if n and n != _norm_hwid(h.get("hw")) and n not in alts:
            alts.append(n)
    flask_g.ab_env = {"k": nk, "hw": _norm_hwid(h.get("hw")), "alts": tuple(alts[:4]), "fresh": bool(h.get("fresh")), "b": body}
    fn = _AB_OPS.get(op)
    if fn is None:
        status, payload = 404, {"ok": False, "loi": "not found"}
    else:
        try:
            resp = fn()
            status, payload = resp.status_code, json.loads(resp.get_data(as_text=True))
            if 200 <= status < 400 and getattr(flask_g, "ab_key", ""):
                flask_g.ab_ok = True
        except HTTPException_:
            status, payload = 404, {"ok": False, "loi": "not found"}
        except Exception as ex:  # noqa: BLE001
            _err500(ex, "autocuoc:" + op)
            status, payload = 500, {"ok": False, "loi": "loi may chu"}
    if isinstance(payload, dict):
        payload["_t"] = int(time.time())                 # giờ server: client tự bù lệch đồng hồ máy (chống bị loại vì lệch > 300s)
    out = json.dumps({"s": status, "j": payload}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    n2 = secrets.token_bytes(16)
    ek2, mk2 = _ab_ek_mk(nk, n2)
    c2 = _ab_xor_ks(ek2, out)
    t2 = hmac.new(mk2, b"r|" + nonce + n2 + c2, hashlib.sha256).digest()[:16]
    r = Response(json.dumps({"n": _ab_b64e(n2), "c": _ab_b64e(c2), "m": _ab_b64e(t2)}, separators=(",", ":")), content_type="application/json")
    r.headers["Cache-Control"] = "no-store"
    return r


def _ab_feed_view(table="lcmd5"):
    AB_FEED_KEY = table if table in AB_TABLES else "lcmd5"
    tb = HIT_TABLES.get(AB_FEED_KEY)
    if tb is None:
        return {"ok": False}
    pend = tb.pending if isinstance(tb.pending, dict) else None
    try:
        latest = max(tb.hist) if tb.hist else 0
    except ValueError:
        latest = 0
    with tb.slock:
        err = tb.state.get("error")
    last = tb.hist.get(latest) if latest else None
    _off = ab_table_off(AB_FEED_KEY)                                       # công tắc "Auto cược LC" hoặc bàn nguồn OFF SERVER -> trang auto cược KHÔNG thấy dự đoán
    if _off:
        pend = None
    return {"ok": bool(tb.active and not err and not _off), "ban": tb.label,
            "loi": ("server dang OFF" if _off else ("nguon du doan tam thoi loi" if err else None)),
            "off_server": _off or None,
            "phien": pend["phien"] if pend and pend["phien"] > latest else None,
            "du_doan": pend["du_doan"] if pend and pend["phien"] > latest else None,
            "phien_truoc": latest or None, "ket_qua_truoc": last["actual"] if last else None,
            "xuc_xac": [last["d1"], last["d2"], last["d3"]] if last else None}


def _ab_get(sid):
    """Phiên theo id, CHỈ khi thuộc key đang gọi (key này không thấy / không điều khiển được tài khoản của key khác)."""
    with _ab_lock:
        s = _ab_sessions.get(sid or "")
    return s if s is not None and s.owner == _ab_owner() else None


@app.route("/tool/autocuoc")
@app.route("/tool/autocuoc/")
@app.route("/api/autocuoc")
@app.route("/api/autocuoc/")
@app.route("/autocuoc")
def tool_autocuoc():
    """Chỉ trả MÀN NHẬP KEY (không chứa giao diện auto cược). Nhập đúng key -> trình duyệt gọi /tool/autocuoc/ui kèm key để nhận giao diện."""
    if not AB_SERVE_UI:                                  # giao diện đã tách ra file autocuoc.html (host riêng) -> chuyển hướng sang AUTOBET_UI_URL
        if AB_UI_URL and AB_REDIRECT:
            resp = redirect(AB_UI_URL, 302)
            resp.headers["Cache-Control"] = "no-store"
            return resp
        abort(404)
    resp = Response(AB_SHELL.replace("/*__HWID_JS__*/", HWID_JS), content_type="text/html; charset=utf-8")
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@app.route("/tool/autocuoc/ui")
def tool_autocuoc_ui():
    """Giao diện auto cược (css + html + js) — CHỈ trả khi key AUTO CƯỢC LC hợp lệ (header X-User-Key + X-HWID)."""
    if not AB_SERVE_UI:
        abort(404)
    g = _ab_gate()
    if g is not None:
        return g
    resp = _json({"ok": True, **AB_UI})
    resp.headers["Cache-Control"] = "no-store"
    return resp


_AB_ST_ORDER = ("running", "paused", "hold", "target", "trail", "floor", "tp", "sl", "limit", "expired", "nofund", "error", "restart", "wd_stop", "stopped", "ready")


def _ab_groups(own):
    """Các TÀI KHOẢN của key `own`: mỗi tài khoản = [phiên MD5, phiên Hũ] (1 tài khoản = 1 tab trên giao diện)."""
    with _ab_lock:
        sess = [s for s in _ab_sessions.values() if s.owner == own]
    by = {}
    for s in sess:
        by.setdefault((s.username or "").strip().lower(), []).append(s)
    return [sorted(g, key=lambda x: AB_TABLE_KEYS.index(x.table)) for g in by.values()]


def _ab_acc_view(grp, full=False):
    """Gộp 2 bàn của 1 tài khoản thành 1 hồ sơ: ví dùng chung, tổng lãi/lỗ, khoá cấu hình CHUNG (mục tiêu lãi + tự rút) + view từng bàn."""
    base = next((x for x in grp if x.table == "lcmd5"), grp[0])
    ref = next((x for x in grp if x.alive), base)                         # số dư ví: lấy ở bàn đang chạy (được quét thật), không thì MD5
    sts = [x.status() for x in grp]
    st = next((k for k in _AB_ST_ORDER if k in sts), "ready")
    w, l = sum(x.ledger.w for x in grp), sum(x.ledger.l for x in grp)
    return {
        "id": base.sid, "username": base.username, "nick": base.nick or base.username, "status": st, "alive": any(x.alive for x in grp),
        "hold": any(x.alive and x.hold for x in grp), "balance": ref.ledger.balance, "start_bal": ref.ledger.start_bal,
        "net": sum(x.ledger.net() for x in grp), "rounds": sum(x.ledger.rounds for x in grp), "w": w, "l": l,
        "wr": round(w / (w + l) * 100, 1) if (w + l) else None, "withdrawn": sum(x.ledger.withdrawn for x in grp),
        "wd_count": sum(x.wd_count for x in grp), "has_pw": bool(base.password),
        "shared": {k: base.cfg.get(k) for k in AB_SHARED_KEYS},
        "r2z": any(x.alive and x._run_to_zero for x in grp),
        "peak": max(x.peak for x in grp), "mdd": max(x.mdd for x in grp), "staked": sum(x.ledger.staked for x in grp),
        "tables": {x.table: x.view(full=full) for x in grp},
    }


@app.route("/tool/autocuoc/api/state")
def tool_autocuoc_state():
    g = _ab_gate()
    if g is not None:
        return g
    own = _ab_owner()
    with _ab_lock:
        for s0 in [s for s in _ab_sessions.values() if s.owner == own]:
            _ab_ensure_pair(s0)                                             # mỗi tài khoản luôn có đủ 2 bàn (MD5 + Hũ)
    groups = _ab_groups(own)
    want = _ab_arg("id")
    sel = next((g2 for g2 in groups if any(x.sid == want for x in g2)), None)
    if sel is None and groups:
        sel = next((g2 for g2 in groups if any(x.alive for x in g2)), groups[0])
    feeds = {t: _ab_feed_view(t) for t in AB_TABLE_KEYS}
    return _json({"ok": True, "feeds": feeds,
                  "tables": {t: {"label": AB_TABLES[t]["label"], "short": AB_TABLES[t]["short"]} for t in AB_TABLE_KEYS},
                  "accounts": [_ab_acc_view(g2) for g2 in groups],
                  "selected": _ab_acc_view(sel, full=True) if sel else None,
                  "luu_mk": AB_SAVE_PW, "multi": ab_mult("lcmd5"), "multi_by": {t: ab_mult(t) for t in AB_TABLE_KEYS},
                  "wd_limits": {"momo": [AB_MOMO_MIN, AB_MOMO_MAX], "bank": [AB_BANK_MIN, AB_BANK_MAX]}})


@app.route("/tool/autocuoc/api/login", methods=["POST"])
def tool_autocuoc_login():
    g = _ab_gate()
    if g is not None:
        return g
    b = _ab_body()
    u, p = str(b.get("username") or "").strip()[:60], str(b.get("password") or "")[:120]
    if not u or not p:
        return _json({"ok": False, "loi": "Nhập tên đăng nhập và mật khẩu LC79"}, 400)
    owner = _ab_owner()
    with _ab_lock:
        group = [x for x in (_ab_sessions.get(ab_sid(u, t)) for t in AB_TABLE_KEYS) if x is not None]
        foreign = [x for x in group if x.owner and x.owner != owner]
        if foreign:
            if any(x.alive for x in foreign):
                return _json({"ok": False, "loi": "Tài khoản LC79 này đang được key khác dùng để auto cược."}, 409)
            for x in foreign:                                  # phiên cũ của key khác đã dừng -> bắt đầu phiên mới (không lộ lịch sử cũ)
                _ab_sessions.pop(x.sid, None)
            group = [x for x in group if x not in foreign]
        if not group and len(_ab_sessions) >= AB_MAX_SESSIONS * len(AB_TABLE_KEYS):
            return _json({"ok": False, "loi": f"Tối đa {AB_MAX_SESSIONS} tài khoản"}, 400)
    jwt, bal, nick, err = ab_login(u, p)
    if not jwt:
        if "Không kết nối" in str(err):                      # LC79 không phản hồi (KHÔNG phải sai mật khẩu)
            return _json({"ok": False, "sai_tk": False, "loi": err}, 502)
        return _json({"ok": False, "sai_tk": True, "loi": "Sai tài khoản hoặc mật khẩu"}, 400)   # KHÔNG dùng 401: 401 = key hỏng -> giao diện bị đá về màn nhập key
    tables = {}
    with _ab_lock:
        for t in AB_TABLE_KEYS:                              # 1 lần đăng nhập -> đủ phiên cho CẢ 2 bàn (mỗi bàn config + sổ cược riêng)
            sid_t = ab_sid(u, t)
            cur = _ab_sessions.get(sid_t)
            if cur is None:
                cur = AbSession(u, p, jwt, bal, nick, t)
                _ab_sessions[sid_t] = cur
            else:
                cur.password, cur.jwt, cur.nick, cur.ledger.nick = p, jwt, nick, nick
                if not cur.alive:
                    cur.ledger.balance = bal                 # bắt đầu lại / chạy tiếp: số dư thật hiện tại (bàn đang chạy thì để nó tự đồng bộ)
            if not cur.alive and not cur.ledger.rounds:
                cur.stop_reason = "ready"
            cur.owner = owner
            tables[t] = {"id": sid_t, "label": AB_TABLES[t]["label"], "cfg": cur.cfg, "co_lich_su": cur.ledger.rounds > 0, "alive": cur.alive}
    ab_save(force=True)
    m5 = tables["lcmd5"]
    return _json({"ok": True, "id": m5["id"], "nick": nick, "balance": bal, "co_lich_su": m5["co_lich_su"], "cfg": m5["cfg"], "shared": {k: m5["cfg"].get(k) for k in AB_SHARED_KEYS}, "tables": tables})


@app.route("/tool/autocuoc/api/start", methods=["POST"])
def tool_autocuoc_start():
    g = _ab_gate()
    if g is not None:
        return g
    b = _ab_body()
    s = _ab_get(b.get("id"))
    if s is None:
        return _json({"ok": False, "loi": "Không thấy tài khoản — đăng nhập lại"}, 404)
    if s.alive:
        return _json({"ok": False, "loi": "Bàn này đang chạy rồi"}, 409)
    try:
        cfg, others = ab_prepare_cfg(s, b.get("cfg") or {})
    except ValueError as e:
        return _json({"ok": False, "loi": str(e)}, 400)
    real = ab_fetch_balance(s.jwt)
    if real is None and s._relogin():                        # JWT vừa lấy mới -> còn hạn; không đọc được số dư thì dùng số dư của lần login
        real = ab_fetch_balance(s.jwt)
        if real is None:
            real = s._login_money
    if real is None:
        return _json({"ok": False, "sai_tk": True, "loi": "Không lấy được số dư / phiên đăng nhập hết hạn — đăng nhập lại"}, 409)
    if b.get("reset") or not s.ledger.rounds:                # bắt đầu MỚI: vốn = số dư thật hiện tại, biểu đồ về 0
        s.ledger = AbLedger(real, s.nick)
        s.wd_count, s.logs, s.open, s.last_phien = 0, [], None, 0
    else:                                                    # chạy TIẾP lịch sử cũ
        s.ledger.balance = real
    s._unrec.clear()
    for x in _ab_siblings(s):                                # ví CHUNG 2 bàn: bàn kia cũng nhận số dư thật (bàn đang chạy thì để nó tự đối soát)
        if not x.alive:
            x.ledger.balance = real
    s.cfg = cfg
    for x, nc in others:                                     # mục tiêu lãi + tự rút dùng chung: bàn kia nhận luôn
        x.apply_cfg(nc)
    if b.get("reset") or not s.ledger.rounds:
        s.peak, s.mdd, s.max_ls, s.max_ws, s.max_bet_used, s.skips = real, 0, 0, 0, 0, 0
    s.reset_state()
    s.hold, s._wd_fails, s._wd_next, s._bal_fail = False, 0, 0.0, 0
    if real < s.base_bet:
        return _json({"ok": False, "loi": f"Số dư {real:,} không đủ cho mức cược {s.base_bet:,}"}, 400)
    if cfg["goal_on"] and real >= cfg["goal_bal"]:
        return _json({"ok": False, "loi": f"Số dư hiện tại {real:,} đã ≥ mục tiêu số dư {cfg['goal_bal']:,} — đặt mục tiêu cao hơn"}, 400)
    if cfg["floor_on"] and real - s.base_bet < cfg["floor_bal"]:
        return _json({"ok": False, "loi": f"Số dư {real:,} trừ 1 ván cược {s.base_bet:,} đã dưới sàn {cfg['floor_bal']:,} — hạ sàn số dư xuống"}, 400)
    s.start()
    return _json({"ok": True, "id": s.sid})


@app.route("/tool/autocuoc/api/config", methods=["POST"])
def tool_autocuoc_config():
    """Lưu cấu hình. Gửi kèm khoá RIÊNG của bàn (cược gốc, thua / thắng, x2, giảm cược, pause) -> chỉ bàn đó đổi; khoá CHUNG (mục tiêu lãi, tự rút) -> cả 2 bàn đổi."""
    g = _ab_gate()
    if g is not None:
        return g
    b = _ab_body()
    s = _ab_get(b.get("id"))
    if s is None:
        return _json({"ok": False, "loi": "Không thấy tài khoản"}, 404)
    try:
        cfg, others = ab_prepare_cfg(s, b.get("cfg") or {})
    except ValueError as e:
        return _json({"ok": False, "loi": str(e)}, 400)
    s.apply_cfg(cfg)
    for x, nc in others:
        x.apply_cfg(nc)
    ab_save(force=True)
    return _json({"ok": True, "cfg": s.cfg})


@app.route("/tool/autocuoc/api/action", methods=["POST"])
def tool_autocuoc_action():
    g = _ab_gate()
    if g is not None:
        return g
    b = _ab_body()
    s = _ab_get(b.get("id"))
    if s is None:
        return _json({"ok": False, "loi": "Không thấy tài khoản"}, 404)
    act = b.get("act")
    grp = [s] + _ab_siblings(s)                              # cả tài khoản (2 bàn)
    if act == "hold":
        s.hold = True
        s.log("info", "Tạm dừng thủ công — không đặt cược mới")
    elif act == "unhold":
        s.hold = False
        s.log("info", "Tiếp tục cược")
    elif act == "stop":
        s.stop("stopped", "Đã dừng auto cược")
    elif act == "hold_all":
        for x in grp:
            if x.alive and not x.hold:
                x.hold = True
                x.log("info", "Tạm dừng thủ công — không đặt cược mới")
    elif act == "unhold_all":
        for x in grp:
            if x.alive and x.hold:
                x.hold = False
                x.log("info", "Tiếp tục cược")
    elif act == "stop_all":
        for x in grp:
            if x.alive:
                x.stop("stopped", "Đã dừng auto cược")
    elif act == "remove":
        if any(x.alive for x in grp):
            return _json({"ok": False, "loi": "Dừng auto cược cả 2 bàn trước khi xoá tài khoản"}, 409)
        with _ab_lock:
            for x in grp:
                _ab_sessions.pop(x.sid, None)
    else:
        return _json({"ok": False, "loi": "Lệnh không hợp lệ"}, 400)
    ab_save(force=True)
    return _json({"ok": True})


@app.route("/tool/autocuoc/api/wallets", methods=["POST"])
def tool_autocuoc_wallets():
    """Lấy STK ngân hàng / ví Momo đã liên kết trên LC79 (khỏi nhập tay)."""
    g = _ab_gate()
    if g is not None:
        return g
    b = _ab_body()
    s = _ab_get(b.get("id"))
    if s is None:
        return _json({"ok": False, "loi": "Không thấy tài khoản"}, 404)
    kind = "bank" if b.get("kind") == "bank" else "momo"
    ws = ab_wallets(s.jwt, kind, at=_ab_acc_at.get(_ab_ukey(s.username), ""))
    return _json({"ok": True, "wallets": [{"code": str(w.get("type") or ""), "number": str(w.get("wallet_number") or ""),
                                           "name": str(w.get("wallet_name") or "")} for w in ws]})




_AB_OPS = {"ping": _ab_op_ping, "state": tool_autocuoc_state, "login": tool_autocuoc_login, "start": tool_autocuoc_start,
           "config": tool_autocuoc_config, "action": tool_autocuoc_action, "wallets": tool_autocuoc_wallets}


def _ab_mask(s, keep=4):
    s = str(s or "")
    return ("•" * max(0, len(s) - keep) + s[-keep:]) if s else ""


def ab_shared_lines(cfg):
    """Các dòng mô tả điều kiện CHUNG của tài khoản (theo số dư ví dùng chung 2 bàn)."""
    c = cfg or {}
    gi = lambda k, d=0: int(c.get(k) or d)
    out = []
    if c.get("goal_on") and gi("goal_bal") > 0:
        tail = " → dừng cược"
        if c.get("goal_wd") or c.get("wd_on"):
            amt = {"all": "toàn bộ số dư", "fixed": f"{gi('wd_amount'):,}"}.get(c.get("wd_amt_mode"), "toàn bộ lãi")
            tail = f" → dừng + tự rút {amt} về " + ("Momo" if c.get("wd_kind") == "momo" else "Ngân hàng")
            if c.get("wd_continue"):
                tail += ", rồi cược tiếp số còn lại tới khi số dư về 0"
        out.append(f"Mục tiêu số dư ví {gi('goal_bal'):,}" + tail)
    if c.get("floor_on") and gi("floor_bal") > 0:
        out.append(f"Sàn số dư {gi('floor_bal'):,} — không cược ván có thể làm số dư xuống dưới mức này")
    if c.get("trail_on") and gi("trail_drop") > 0:
        out.append(f"Chốt lời đuổi: đã lãi mà số dư tụt {gi('trail_drop'):,} so với đỉnh → dừng")
    return out


def ab_strategy(cfg, label="LC MD5"):
    """Mô tả CHIẾN THUẬT cược RIÊNG của 1 bàn từ cấu hình -> {"ten": tên ngắn, "dong": [các dòng mô tả]} (hồ sơ tài khoản trên trang admin)."""
    c = cfg or {}
    gi = lambda k, d=0: int(c.get(k) or d)
    lm, wm = c.get("loss_mode", "keep"), c.get("win_mode", "keep")
    act = {"keep": "giữ nguyên mức cược", "reset": "về cược gốc",
           "x2": f"gấp thếp x{float(c.get('loss_mult') or 2):g}", "recover": "gỡ lỗ (1 ván thắng bù hết lỗ chuỗi + lãi 1 ván gốc)",
           "fibo": "tăng theo dãy Fibonacci (thắng lùi 2 bậc)"}
    goc = f"{float(c.get('bet_pct') or 1):g}% số dư" if c.get("bet_mode") == "pct" else f"{gi('bet'):,}"
    dir_t = {"reverse": " · cược NGƯỢC dự đoán", "flip": f" · tự đảo chiều sau mỗi {gi('flip_streak', 2)} ván thua liên tiếp" + (f" (đảo {gi('flip_rounds', 3)} ván rồi tự về bình thường)" if c.get("flip_back_on") else "")}.get(c.get("dir_mode"), "")
    dong = [f"Cược gốc {goc} / ván — theo dự đoán bàn {label}{dir_t}"]
    dong.append("Khi THUA → " + act.get(lm, str(lm)))
    if wm == "x2":
        dong.append(f"Khi THẮNG → nhân đôi sau {gi('win_x2_streak', 1)} ván thắng liên tiếp" + (" · giữ x2 tới khi thua" if c.get("win_x2_keep") else " · thắng 1 ván x2 xong về cược gốc"))
    else:
        dong.append("Khi THẮNG → " + {"keep": "giữ nguyên mức cược", "reset": "về cược gốc"}.get(wm, str(wm)))
    if gi("max_bet"):
        dong.append(f"Trần cược {gi('max_bet'):,} → " + ("về cược gốc" if c.get("cap_act") == "reset" else "giữ ở trần"))
    if gi("max_steps"):
        dong.append(f"Gấp tối đa {gi('max_steps')} lần, quá thì chấp nhận lỗ về gốc")
    if c.get("loss_x2_on"):
        dong.append(f"Thua {gi('loss_x2_streak', 3)} ván liên tiếp → nhân đôi một lần (thắng lại về gốc)")
    if c.get("reduce_on"):
        dong.append(f"Thua {gi('reduce_streak', 3)} ván liên tiếp → giảm cược xuống {gi('reduce_bet'):,}")
    if c.get("pause_on"):
        dong.append(f"Thua {gi('pause_streak', 5)} ván liên tiếp → pause (theo dõi ảo), thắng {gi('resume_wins')} ván liên tiếp thì cược lại")
    if c.get("form_on"):
        dong.append(f"Lọc phong độ: {gi('form_n', 10)} ván gần nhất đúng < {gi('form_min')}% → " + ("cược ngược" if c.get("form_act") == "reverse" else "bỏ ván"))
    if c.get("side_only") in ("TAI", "XIU"):
        dong.append("Chỉ cược cửa " + ("Tài" if c["side_only"] == "TAI" else "Xỉu"))
    if c.get("tp_on") and gi("tp"):
        dong.append(f"Chốt lãi bàn {gi('tp'):,} → dừng bàn")
    if c.get("sl_on") and gi("sl"):
        dong.append(f"Cắt lỗ bàn {gi('sl'):,} → dừng bàn")
    if c.get("sls_on"):
        dong.append(f"Thua {gi('sls_streak', 8)} ván thật liên tiếp → dừng hẳn bàn")
    if gi("max_rounds") or gi("time_limit"):
        dong.append("Giới hạn: " + " · ".join(x for x in ((f"{gi('max_rounds')} ván" if gi("max_rounds") else ""), (f"{gi('time_limit')} phút" if gi("time_limit") else "")) if x))
    dong.append("Số dư về 0 → tự dừng hẳn auto cược")
    ten = {"x2": "Gấp thếp", "recover": "Gỡ lỗ thông minh", "fibo": "Fibonacci"}.get(lm)
    if not ten:
        ten = "Tăng cược khi thắng" if wm == "x2" else "x2 một lần sau chuỗi thua" if c.get("loss_x2_on") else \
            "Cược gốc, reset theo kết quả" if (lm == "reset" or wm == "reset") else "Cược phẳng"
    ex = [t for t, on in (("% số dư", c.get("bet_mode") == "pct"), ("trần", gi("max_bet")), ("giảm cược", c.get("reduce_on")), ("pause", c.get("pause_on")),
                          ("lọc phong độ", c.get("form_on")), ("đảo chiều", c.get("dir_mode") in ("reverse", "flip")),
                          ("chốt lãi / cắt lỗ", c.get("tp_on") or c.get("sl_on") or c.get("sls_on"))) if on]
    if ex:
        ten += " + " + " · ".join(ex)
    return {"ten": ten, "dong": dong}


def _ab_admin_tbl(s):
    """Hồ sơ 1 BÀN (MD5 hoặc Hũ) của 1 tài khoản auto cược — nằm BÊN TRONG hồ sơ gộp của tài khoản.
    KHÔNG có mật khẩu / JWT / số tài khoản rút; khoá cấu hình CHUNG (mục tiêu lãi + tự rút) hiện ở cấp tài khoản, không lặp ở từng bàn."""
    L = s.ledger
    tong = L.w + L.l
    st = ab_strategy(s.cfg, s.tlabel)
    stt = s.status()
    return {
        "table": s.table, "ban": s.tlabel, "short": AB_TABLES[s.table]["short"], "co_phien": True,
        "status": stt, "alive": bool(s.alive), "hold": bool(s.hold), "paused": bool(s.paused),
        "dang_cuoc": bool(s.alive and not s.hold and not s.paused),          # bàn này đang BẬT và đang đặt cược thật (không pause / tạm dừng)
        "net": L.net(), "withdrawn": L.withdrawn, "rounds": L.rounds, "wins": L.w, "losses": L.l,
        "wr": round(L.w / tong * 100, 1) if tong else None,
        "total_bet": int(getattr(L, "staked", 0) or 0), "current_bet": s.current_bet,
        "win_streak": s.win_streak, "loss_streak": s.loss_streak,
        "ten": st["ten"], "chien_thuat": st["dong"],
        "peak": s.peak, "mdd": s.mdd, "max_ls": s.max_ls, "max_ws": s.max_ws, "max_bet_used": s.max_bet_used,
        "cfg": {k: v for k, v in s.cfg.items() if k not in AB_SHARED_KEYS},
        "recent": [{k: p.get(k) for k in ("phien", "side", "res", "amount", "pnl", "win", "t", "bal")} for p in list(L.series[-12:])[::-1]],
        "logs": list(s.logs[-20:])[::-1],
    }


def _ab_admin_acc(grp):
    """Hồ sơ GỘP của 1 tài khoản (grp = các phiên cùng tài khoản + cùng key: MD5, Hũ): ví dùng chung, tổng lãi/lỗ, và `bans` = trạng thái TỪNG bàn
    (bàn nào đang bật cược). Luôn đủ mọi bàn trong AB_TABLES — bàn chưa có phiên báo co_phien=False. Chỉ admin chính nhận được; không mật khẩu / JWT."""
    by = {x.table: x for x in grp}
    base = by.get("lcmd5") or grp[0]
    ref = next((x for x in grp if x.alive), base)                            # số dư ví: lấy ở bàn đang chạy (được quét thật), không thì MD5
    sts = [x.status() for x in grp]
    st = next((k for k in _AB_ST_ORDER if k in sts), "ready")
    w, l = sum(x.ledger.w for x in grp), sum(x.ledger.l for x in grp)
    bans = [_ab_admin_tbl(by[t]) if t in by else
            {"table": t, "ban": AB_TABLES[t]["label"], "short": AB_TABLES[t]["short"], "co_phien": False, "status": "none",
             "alive": False, "hold": False, "paused": False, "dang_cuoc": False}
            for t in AB_TABLE_KEYS]
    mt = " · ".join(ab_shared_lines(base.cfg)) or None
    t0 = [int(x.ledger.t0 or 0) for x in grp if x.ledger.t0]
    return {
        "id": base.sid, "username": base.username, "nick": base.nick or base.username, "owner": base.owner or "",
        "status": st, "alive": any(x.alive for x in grp), "hold": any(x.alive and x.hold for x in grp),
        "bat_ban": [b["table"] for b in bans if b["alive"]],                 # các bàn đang bật cược của tài khoản này (rỗng = không bàn nào)
        "balance": ref.ledger.balance, "start_bal": ref.ledger.start_bal, "net": sum(x.ledger.net() for x in grp),
        "rounds": sum(x.ledger.rounds for x in grp), "wins": w, "losses": l, "wr": round(w / (w + l) * 100, 1) if (w + l) else None,
        "total_bet": sum(int(getattr(x.ledger, "staked", 0) or 0) for x in grp), "withdrawn": sum(x.ledger.withdrawn for x in grp),
        "wd_count": sum(x.wd_count for x in grp), "t0": min(t0) if t0 else 0, "has_pw": bool(base.password),
        "muc_tieu": mt, "bans": bans,
    }


def _ab_admin_groups():
    """Gom MỌI phiên auto cược theo TÀI KHOẢN (cùng key chủ + cùng tên đăng nhập) -> mỗi tài khoản đúng 1 nhóm [phiên MD5, phiên Hũ]."""
    with _ab_lock:
        sess = list(_ab_sessions.values())
    by = {}
    for s in sess:
        by.setdefault((s.owner or "", (s.username or "").strip().lower()), []).append(s)
    return [sorted(g, key=lambda x: AB_TABLE_KEYS.index(x.table) if x.table in AB_TABLE_KEYS else 99) for g in by.values()]


def _ab_admin_find(gid):
    """Nhóm phiên của tài khoản có 1 phiên mang id `gid` (nhận id của bàn nào cũng được). Không thấy -> []."""
    with _ab_lock:
        ss = _ab_sessions.get(gid)
    if ss is None:
        return []
    return sorted([ss] + _ab_siblings(ss), key=lambda x: AB_TABLE_KEYS.index(x.table) if x.table in AB_TABLE_KEYS else 99)


def _need_main_cuoc():
    s, err = _need_admin()
    if err:
        return None, err
    if not _has_perm(s, "autocuoc"):
        _audit("perm_denied", role=s["r"], perm="autocuoc")
        return None, _json({"ok": False, "loi": "khong co quyen xem trang thai cuoc"}, 403)
    return s, None


@app.route("/api/admin/cuocstatus")
def api_admin_cuocstatus():
    """Trạng thái auto cược cho trang admin (CHỈ admin chính): MỖI TÀI KHOẢN = ĐÚNG 1 DÒNG (gộp bàn MD5 + Hũ) kèm `bans` = từng bàn có đang bật cược hay không + hồ sơ chiến thuật / lãi lỗ."""
    s, err = _need_main_cuoc()
    if err:
        return err
    out = []
    for grp in _ab_admin_groups():
        try:
            out.append(_ab_admin_acc(grp))
        except Exception:  # noqa: BLE001 - 1 tài khoản lỗi không làm hỏng cả bảng
            continue
    out.sort(key=lambda x: (not x["alive"], -x["balance"]))
    return _json({"ok": True, "accounts": out, "bat": AB_ENABLED, "so_tai_khoan": len(out), "dang_chay": sum(1 for x in out if x["alive"])})


@app.route("/api/admin/cuocstatus/action", methods=["POST"])
def api_admin_cuocstatus_action():
    """Admin chính: {"id","act":"stop","table":"all"|"lcmd5"|"lchu"} dừng auto cược cả tài khoản hoặc CHỈ 1 bàn (mặc định all) · {"id","act":"remove"} xoá hẳn tài khoản (cả 2 bàn; đang chạy thì dừng trước)."""
    s, err = _need_main_cuoc()
    if err:
        return err
    b = request.get_json(silent=True) or {}
    grp = _ab_admin_find(str(b.get("id") or ""))
    if not grp:
        return _json({"ok": False, "loi": "Không thấy tài khoản"}, 404)
    act = b.get("act")
    tbl = str(b.get("table") or "all")
    if act == "stop":
        if tbl != "all" and tbl not in AB_TABLE_KEYS:
            return _json({"ok": False, "loi": "Bàn không hợp lệ"}, 400)
        tg = grp if tbl == "all" else [x for x in grp if x.table == tbl]
        if not tg:
            return _json({"ok": False, "loi": "Tài khoản chưa có bàn này"}, 404)
        for x in tg:
            if x.alive:
                x.stop("stopped", "Admin đã dừng auto cược" + ("" if tbl == "all" else f" bàn {x.tlabel}"))
    elif act == "remove":
        for x in grp:                                          # xoá tài khoản = xoá cả 2 bàn
            if x.alive:
                x.stop("stopped", "Admin đã xoá tài khoản")
            with _ab_lock:
                _ab_sessions.pop(x.sid, None)
    else:
        return _json({"ok": False, "loi": "Lệnh không hợp lệ"}, 400)
    ab_save(force=True)
    return _json({"ok": True})


def ab_health():
    with _ab_lock:
        return {"bat": AB_ENABLED, "leader": _ab_leader["ok"], "luu_mk": AB_SAVE_PW, "so_tai_khoan": len(_ab_sessions),
                "dang_chay": sum(1 for s in _ab_sessions.values() if s.alive), "file": AB_PATH}



AB_HTML = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<title>Auto cược LC79</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=Unbounded:wght@500;600;700&display=swap" rel="stylesheet">
<style>
:root{
  --ink:#060a13; --ink2:#0a1020; --pan:#0f1729; --pan2:#141f36; --line:#22304d; --line2:#34476f;
  --tx:#e8eefb; --mut:#8c9aba; --dim:#5d6a8a;
  --md5:#4cc9ff; --md5d:rgba(76,201,255,.13); --hu:#ffb020; --hud:rgba(255,176,32,.13);
  --vault:#b690ff; --vaultd:rgba(182,144,255,.13);
  --up:#3ddc97; --upd:rgba(61,220,151,.14); --dn:#ff5d73; --dnd:rgba(255,93,115,.15);
  --gold:#ffd166; --r:18px; --r2:12px; color-scheme:dark;
}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
html,body{margin:0}
body{min-height:100vh;background:var(--ink);color:var(--tx);font:14px/1.5 'Be Vietnam Pro',system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}
button,input{font:inherit;color:inherit}
button{cursor:pointer}
.num{font-family:'Unbounded','Be Vietnam Pro',system-ui,sans-serif;font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.up{color:var(--up)}.dn{color:var(--dn)}.gold{color:var(--gold)}.mut{color:var(--mut)}
.bgfx{position:fixed;inset:0;z-index:0;pointer-events:none;
  background:radial-gradient(640px 420px at 8% -6%,rgba(76,201,255,.16),transparent 70%),radial-gradient(640px 420px at 96% -4%,rgba(255,176,32,.12),transparent 70%),radial-gradient(900px 500px at 50% 118%,rgba(182,144,255,.12),transparent 70%)}
.bgfx::after{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(140,160,210,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(140,160,210,.05) 1px,transparent 1px);background-size:46px 46px;-webkit-mask-image:linear-gradient(180deg,#000,transparent 70%);mask-image:linear-gradient(180deg,#000,transparent 70%)}
.toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%);z-index:60;display:none;max-width:min(92vw,520px);padding:12px 18px;border-radius:14px;background:#1b2745;border:1px solid var(--line2);box-shadow:0 18px 50px rgba(0,0,0,.55);font-weight:600}

/* ── khung ── */
.app{position:relative;z-index:1;display:grid;grid-template-columns:272px minmax(0,1fr);min-height:100vh}
.rail{position:sticky;top:0;height:100vh;display:flex;flex-direction:column;gap:14px;padding:20px 14px 16px;background:linear-gradient(180deg,rgba(10,16,32,.92),rgba(7,11,22,.96));border-right:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:12px;padding:2px 6px 10px}
.mark{width:42px;height:42px;flex:none}
.brand b{display:block;font-size:19px;font-weight:800;letter-spacing:-.01em;line-height:1.15}
.brand small{color:var(--mut);font-size:12px}
.accs{display:flex;flex-direction:column;gap:8px;overflow:auto;flex:1;min-height:0;padding:2px}
.acc{display:grid;grid-template-columns:38px minmax(0,1fr) auto;align-items:center;gap:11px;width:100%;text-align:left;padding:11px 12px;border-radius:14px;border:1px solid var(--line);background:var(--pan);transition:border-color .15s,background .15s}
.acc:hover{border-color:var(--line2)}
.acc.sel{border-color:transparent;background:linear-gradient(var(--pan2),var(--pan2)) padding-box,linear-gradient(120deg,var(--md5),var(--vault) 55%,var(--hu)) border-box;border:1.5px solid transparent;box-shadow:0 10px 34px -14px rgba(182,144,255,.55)}
.av{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;font-weight:800;font-size:16px;background:linear-gradient(135deg,var(--md5d),var(--hud));border:1px solid var(--line2)}
.ab{min-width:0;display:flex;flex-direction:column;gap:5px}
.an{font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap{display:flex;gap:5px}
.pl{font-style:normal;font-size:10.5px;font-weight:800;padding:1px 7px;border-radius:99px;border:1px solid var(--line2);color:var(--dim)}
.pl.md5{--c:var(--md5)}.pl.hu{--c:var(--hu)}
.pl.running{background:var(--c);border-color:var(--c);color:#04101a;box-shadow:0 0 12px -2px var(--c)}
.pl.paused,.pl.hold{border:1px dashed var(--c);color:var(--c)}
.pl.target,.pl.trail,.pl.tp{border-color:var(--vault);color:var(--vault)}
.pl.nofund,.pl.error,.pl.expired,.pl.restart,.pl.floor,.pl.sl{border-color:var(--dn);color:var(--dn)}
.ax{font-size:12.5px;font-weight:700;font-variant-numeric:tabular-nums}
.add{height:44px;border-radius:13px;border:1.5px dashed var(--line2);background:transparent;color:var(--mut);font-weight:700}
.add:hover{color:var(--tx);border-color:var(--md5)}
.rail-foot .add{width:100%;height:38px;font-size:12.5px;border-style:solid;border-color:var(--line)}
.main{padding:22px 30px 70px;min-width:0;max-width:1320px;width:100%}

/* ── bảng giá trực tiếp ── */
.ticker{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
.tk{display:flex;align-items:center;flex-wrap:wrap;gap:8px 12px;padding:11px 16px;border-radius:14px;background:var(--pan);border:1px solid var(--line);border-left:4px solid var(--c)}
.tk.md5{--c:var(--md5)}.tk.hu{--c:var(--hu)}
.live{display:inline-flex;align-items:center;gap:6px;font-weight:800;color:var(--c)}
.live::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--c);box-shadow:0 0 0 0 var(--c);animation:ping 1.8s infinite}
@keyframes ping{70%{box-shadow:0 0 0 8px transparent}100%{box-shadow:0 0 0 0 transparent}}
.tk .ph{font-weight:700}.tk .bk{margin-left:auto;display:flex;align-items:center;gap:7px;color:var(--mut);font-size:13px}
.sd{display:inline-block;font-size:11.5px;font-weight:800;padding:2px 10px;border-radius:8px}
.sd.t{background:rgba(255,176,32,.18);color:#ffc24d}.sd.x{background:rgba(76,201,255,.18);color:#6dd4ff}.sd.n{background:var(--pan2);color:var(--dim)}
.dice{display:inline-flex;gap:4px}.dice i{font-style:normal;width:22px;height:22px;border-radius:6px;background:#e9eefb;color:#0a1020;display:grid;place-items:center;font-weight:800;font-size:12px}

/* ── hero ── */
.hero{display:grid;grid-template-columns:minmax(300px,360px) minmax(0,1fr);gap:0;border-radius:22px;background:var(--pan);border:1px solid var(--line);overflow:hidden;margin-bottom:18px}
.hero-l{padding:24px 24px 20px;display:flex;flex-direction:column;gap:18px;border-right:1px solid var(--line);background:linear-gradient(160deg,rgba(76,201,255,.07),transparent 45%),linear-gradient(20deg,rgba(255,176,32,.06),transparent 50%)}
.idr{display:flex;align-items:center;gap:13px}
.idr .av{width:48px;height:48px;border-radius:15px;font-size:20px}
.idr h1{margin:0;font-size:20px;font-weight:800;letter-spacing:-.01em;line-height:1.2;word-break:break-all}
.ids{display:flex;align-items:center;gap:9px;flex-wrap:wrap;margin-top:3px;font-size:12.5px}
.chip{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:700;padding:3px 11px;border-radius:99px;background:var(--pan2);border:1px solid var(--line2);color:var(--mut)}
.chip::before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor}
.chip.running{color:var(--up);background:var(--upd);border-color:rgba(61,220,151,.4)}
.chip.running::before{animation:ping2 1.6s infinite}
@keyframes ping2{50%{opacity:.25}}
.chip.paused,.chip.hold{color:var(--hu);background:var(--hud);border-color:rgba(255,176,32,.4)}
.chip.target,.chip.trail,.chip.tp{color:var(--vault);background:var(--vaultd);border-color:rgba(182,144,255,.45)}
.chip.nofund,.chip.error,.chip.expired,.chip.restart,.chip.floor,.chip.sl{color:var(--dn);background:var(--dnd);border-color:rgba(255,93,115,.45)}
.figs{display:grid;gap:14px}
.fig .fl{display:block;color:var(--mut);font-size:12.5px;margin-bottom:2px}
.fig b{display:block;font-size:30px;font-weight:700;line-height:1.15;word-break:break-all}
.fig.net b{font-size:38px}
.fig b small{font-family:'Be Vietnam Pro',sans-serif;font-size:13px;font-weight:600;color:var(--mut);margin-left:5px;letter-spacing:0}
.mini{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.mini div{padding:9px 11px;border-radius:12px;background:rgba(6,10,19,.55);border:1px solid var(--line)}
.mini div>span:first-child{display:block;font-size:11.5px;color:var(--mut)}.mini b{display:block;font-size:14.5px;font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap}
.acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
.btn{height:42px;padding:0 18px;border-radius:12px;border:1px solid var(--line2);background:var(--pan2);font-weight:700;transition:transform .1s,border-color .15s}
.btn:hover{border-color:var(--tx)}.btn:active{transform:translateY(1px)}
.btn:disabled{opacity:.5;cursor:wait}
.btn.go{border:0;background:linear-gradient(110deg,var(--md5),var(--up) 55%,var(--hu));color:#04121a;box-shadow:0 10px 30px -10px rgba(61,220,151,.6)}
.btn.warn{border-color:rgba(255,176,32,.55);color:var(--hu)}
.btn.stop{border-color:rgba(255,93,115,.55);color:var(--dn)}
.btn.ghost{background:transparent;color:var(--mut);border-color:var(--line)}
.btn.sm{height:34px;padding:0 13px;font-size:12.5px;border-radius:10px}
.hero-r{padding:18px 20px 14px;min-width:0;display:flex;flex-direction:column}
.cbar{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;margin-bottom:8px}
.seg{display:inline-flex;padding:3px;border-radius:11px;background:rgba(6,10,19,.7);border:1px solid var(--line);gap:2px}
.seg button{border:0;background:transparent;padding:6px 13px;border-radius:8px;color:var(--mut);font-weight:700;font-size:12.5px;white-space:nowrap}
.seg button.on{background:var(--pan2);color:var(--tx);box-shadow:inset 0 0 0 1px var(--line2)}
.seg.src button[data-v="lcmd5"].on{box-shadow:inset 0 0 0 1px var(--md5);color:var(--md5)}
.seg.src button[data-v="lchu"].on{box-shadow:inset 0 0 0 1px var(--hu);color:var(--hu)}
#chartwrap{position:relative;flex:1;min-height:290px}
#chart{position:absolute;inset:0;width:100%;height:100%;display:block}
#tip{position:absolute;display:none;pointer-events:none;z-index:3;padding:9px 12px;border-radius:11px;background:#0b1325;border:1px solid var(--line2);font-size:12.5px;line-height:1.55;box-shadow:0 14px 40px rgba(0,0,0,.55);white-space:nowrap}
#tip b{display:block}
.empty{position:absolute;inset:0;display:grid;place-items:center;text-align:center;color:var(--mut);padding:0 24px}

/* ── 2 bàn ── */
.decks{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:stretch}
.deck{--c:var(--md5);--cd:var(--md5d);position:relative;display:flex;flex-direction:column;border-radius:var(--r);background:linear-gradient(180deg,var(--cd),transparent 150px),var(--pan);border:1px solid var(--line);overflow:hidden}
.deck.hu{--c:var(--hu);--cd:var(--hud)}
.deck::before{content:"";position:absolute;left:0;right:0;top:0;height:3px;background:var(--c);box-shadow:0 0 22px 1px var(--c)}
.dk-h{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:20px 20px 4px}
.dk-t{display:flex;align-items:center;gap:11px}
.dk-t i{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;background:var(--cd);border:1px solid var(--c);color:var(--c);font-style:normal;font-weight:800;font-size:11.5px}
.dk-t h3{margin:0;font-size:17px;font-weight:800;line-height:1.2}.dk-t small{color:var(--mut);font-size:12px}
.dk-s{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding:12px 20px 4px}
.dk-s div{padding:8px 10px;border-radius:11px;background:rgba(6,10,19,.5);border:1px solid var(--line);min-width:0}
.dk-s div>span:first-child{display:block;font-size:11px;color:var(--mut);white-space:nowrap}.dk-s b{display:block;font-size:13.5px;font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dk-a{display:flex;flex-wrap:wrap;gap:8px;padding:12px 20px 6px}
.dk-a .btn.go{background:var(--c);box-shadow:0 10px 26px -10px var(--c)}
.dk-c{padding:6px 20px 8px}
.rw{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:13px 0;border-top:1px solid var(--line)}
.rt{min-width:0}.rt b{display:block;font-weight:700;font-size:13.5px}.rt small{display:block;color:var(--mut);font-size:12px;line-height:1.35;margin-top:1px}
.sub{margin:-2px 0 12px;padding:10px 13px;border-radius:11px;background:rgba(6,10,19,.55);border:1px dashed var(--line2);color:var(--mut);font-size:13px;display:flex;flex-wrap:wrap;align-items:center;gap:7px}
.ni{height:36px;width:84px;padding:0 10px;border-radius:9px;border:1px solid var(--line2);background:var(--ink);color:var(--tx);text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
.ni:focus,.fi:focus{outline:0;border-color:var(--c,var(--md5));box-shadow:0 0 0 3px rgba(76,201,255,.15)}
.betbox{padding:12px 0 6px}
.money{display:flex;align-items:center;gap:8px;margin-top:8px;height:54px;padding:0 16px;border-radius:14px;background:var(--ink);border:1px solid var(--line2)}
.money:focus-within{border-color:var(--c,var(--md5))}
.money input{flex:1;min-width:0;border:0;background:transparent;font:700 24px 'Unbounded','Be Vietnam Pro',sans-serif;letter-spacing:-.03em;outline:0}
.money em{font-style:normal;color:var(--mut);font-weight:700}
.qk{display:flex;gap:7px;margin-top:9px;flex-wrap:wrap}
.qk button{height:30px;padding:0 13px;border-radius:99px;border:1px solid var(--line2);background:var(--pan2);font-weight:700;font-size:12.5px;color:var(--mut)}
.qk button:hover{color:var(--tx);border-color:var(--c,var(--md5))}
.sw{position:relative;flex:none;width:44px;height:25px;display:inline-block}
.sw input{position:absolute;opacity:0;inset:0;width:100%;height:100%;margin:0;cursor:pointer;z-index:1}
.sw span{position:absolute;inset:0;border-radius:99px;background:var(--pan2);border:1px solid var(--line2);transition:.18s}
.sw span::after{content:"";position:absolute;left:3px;top:3px;width:17px;height:17px;border-radius:50%;background:var(--dim);transition:.18s}
.sw input:checked+span{background:var(--c,var(--md5));border-color:var(--c,var(--md5))}
.sw input:checked+span::after{left:22px;background:#06121c}
.sw input:focus-visible+span{box-shadow:0 0 0 3px rgba(76,201,255,.35)}
.ck{display:inline-flex;align-items:center;gap:7px;color:var(--tx);font-weight:600}
.ck input{accent-color:var(--c,var(--md5));width:16px;height:16px}
.dk-f{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:2px 20px 16px;min-height:38px;margin-top:auto}
.sv{font-size:12px;color:var(--dim);font-weight:600}.sv.ok{color:var(--up)}.sv.bad{color:var(--dn)}
.gh2{margin:16px 0 0;padding:9px 0 0;border-top:1px solid var(--line);font-size:11.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--c,var(--md5))}
.gh2+.rw{border-top:0}
.dk-x{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding:0 20px 4px}
.dk-x div{padding:6px 10px;border-radius:10px;background:rgba(6,10,19,.35);border:1px dashed var(--line);min-width:0}
.dk-x div>span:first-child{display:block;font-size:10.5px;color:var(--dim);white-space:nowrap}.dk-x b{display:block;font-size:12.5px;font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.warnbox{margin:-2px 0 10px;padding:9px 12px;border-radius:11px;background:var(--dnd);border:1px solid rgba(255,93,115,.35);color:#ffb3bf;font-size:12.5px}
.err{margin:0 20px 12px;padding:9px 13px;border-radius:11px;background:var(--dnd);border:1px solid rgba(255,93,115,.4);color:#ff9aa9;font-size:13px;font-weight:600}

/* ── cầu nối + ví chung ── */
.bridge{position:relative;height:50px}
.bridge .arm{position:absolute;top:0;width:25%;height:26px;border:2px solid;border-top:0;opacity:.85}
.bridge .arm.l{left:25%;border-color:var(--md5);border-right:0;border-radius:0 0 0 16px}
.bridge .arm.r{right:25%;border-color:var(--hu);border-left:0;border-radius:0 0 16px 0}
.bridge .stem{position:absolute;left:50%;top:26px;bottom:0;width:2px;margin-left:-1px;background:linear-gradient(var(--hu),var(--vault))}
.bridge .tag{position:absolute;left:50%;top:7px;transform:translateX(-50%);padding:2px 12px;border-radius:99px;background:var(--ink2);border:1px solid var(--vault);color:var(--vault);font-size:12px;font-weight:800;white-space:nowrap;z-index:1}
.vault{--c:var(--vault);position:relative;border-radius:var(--r);background:linear-gradient(135deg,var(--vaultd),transparent 55%),var(--pan);border:1px solid rgba(182,144,255,.42);overflow:hidden;box-shadow:0 20px 60px -30px rgba(182,144,255,.55)}
.vt{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;padding:20px 22px 0}
.vt h3{margin:0;font-size:18px;font-weight:800}.vt small{display:block;color:var(--mut);font-size:12.5px;margin-top:2px}
.vbadge{padding:5px 13px;border-radius:99px;border:1px solid var(--vault);background:var(--vaultd);color:var(--vault);font-weight:800;font-size:12px}
.prog{margin:16px 22px 0}
.pbar{height:11px;border-radius:99px;background:var(--ink);border:1px solid var(--line);overflow:hidden}
.pbar i{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,var(--md5),var(--vault) 55%,var(--hu));transition:width .5s}
.ptx{display:flex;justify-content:space-between;gap:10px;margin-top:6px;font-size:12.5px;color:var(--mut);font-weight:600;flex-wrap:wrap}
.vg{display:grid;grid-template-columns:1fr 1fr;gap:0 26px;padding:6px 22px 8px}
.vg>div{min-width:0}
.gl{font-size:12.5px;color:var(--mut);font-weight:600;margin:6px 0 2px}
.fi{width:100%;height:42px;margin-top:8px;padding:0 13px;border-radius:11px;border:1px solid var(--line2);background:var(--ink);color:var(--tx)}
.kind{display:flex;width:100%}.kind button{flex:1;height:38px}
.pull{margin-top:10px;width:100%}
.wlist{display:grid;gap:7px;margin-top:8px}
.wcard{text-align:left;padding:9px 13px;border-radius:11px;border:1px solid var(--line2);background:var(--pan2)}
.wcard.on{border-color:var(--vault);background:var(--vaultd)}
.wcard b{display:block;font-size:13px}.wcard small{color:var(--mut)}
.wsum{margin-top:12px;padding:11px 14px;border-radius:12px;background:var(--vaultd);border:1px solid rgba(182,144,255,.4);font-size:13px;line-height:1.55}
.hint{margin-top:8px;color:var(--dim);font-size:12px}
.vault .dk-f{padding-top:6px}

/* ── hoạt động ── */
.act{margin-top:18px;border-radius:var(--r);background:var(--pan);border:1px solid var(--line);overflow:hidden}
.act-h{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:14px 18px;border-bottom:1px solid var(--line)}
.list{max-height:420px;overflow:auto;padding:6px 8px 10px}
.it{display:grid;grid-template-columns:auto auto minmax(0,1fr) auto;align-items:center;gap:10px;padding:8px 10px;border-radius:10px;font-size:13px}
.it:nth-child(even){background:rgba(6,10,19,.4)}
.it .ph{color:var(--dim);font-variant-numeric:tabular-nums}.it .am{font-weight:700;font-variant-numeric:tabular-nums}
.it.open{background:var(--hud);outline:1px dashed rgba(255,176,32,.5)}
.tg{font-style:normal;font-size:10.5px;font-weight:800;padding:1px 8px;border-radius:99px;border:1px solid var(--c);color:var(--c)}
.tg.md5{--c:var(--md5)}.tg.hu{--c:var(--hu)}
.lg{display:grid;grid-template-columns:62px auto minmax(0,1fr);gap:10px;padding:7px 10px;font-size:13px;border-radius:10px}
.lg .tm{color:var(--dim);font-variant-numeric:tabular-nums}
.lg.win,.lg.wd{color:var(--up)}.lg.loss,.lg.error{color:#ff8d9d}.lg.warn,.lg.pause{color:var(--gold)}.lg.virt,.lg.info{color:var(--mut)}.lg.bet{color:var(--tx)}
.nothing{padding:34px 16px;text-align:center;color:var(--dim)}

/* ── đăng nhập ── */
.login{max-width:520px;margin:6vh auto 0;padding:32px 30px;border-radius:24px;background:var(--pan);border:1px solid var(--line);box-shadow:0 30px 80px -30px rgba(0,0,0,.7)}
.login h2{margin:0 0 6px;font-size:24px;font-weight:800;letter-spacing:-.01em}
.login .lead{margin:0 0 20px;color:var(--mut)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 20px}
.two div{padding:11px 13px;border-radius:12px;background:var(--ink);border:1px solid var(--line);border-left:3px solid var(--c);font-size:12.5px;color:var(--mut)}
.two b{display:block;color:var(--tx);font-size:13.5px}
.two .a{--c:var(--md5)}.two .b{--c:var(--hu)}.two .c{--c:var(--vault);grid-column:1/3}
.fld{display:block;margin-bottom:14px}.fld>span{display:block;font-size:12.5px;font-weight:600;color:var(--mut);margin-bottom:6px}
.fld input{width:100%;height:48px;padding:0 15px;border-radius:13px;border:1px solid var(--line2);background:var(--ink);font-size:16px}
.fld input:focus{outline:0;border-color:var(--md5);box-shadow:0 0 0 3px rgba(76,201,255,.18)}
.pwb{position:relative}.pwb input{padding-right:50px}
.eye{position:absolute;right:6px;top:6px;width:36px;height:36px;border:0;border-radius:10px;background:transparent;color:var(--mut);display:grid;place-items:center}
.eye:hover{color:var(--tx);background:var(--pan2)}.eye svg{width:20px;height:20px}
.login .btn.go{width:100%;height:50px;font-size:15px}
.msg{min-height:20px;margin-top:12px;color:var(--dn);font-weight:600}

:focus-visible{outline:2px solid var(--md5);outline-offset:2px}
::-webkit-scrollbar{width:9px;height:9px}::-webkit-scrollbar-thumb{background:var(--line2);border-radius:9px}::-webkit-scrollbar-track{background:transparent}

@media (max-width:1100px){
  .hero{grid-template-columns:1fr}.hero-l{border-right:0;border-bottom:1px solid var(--line)}
  .figs{grid-template-columns:1fr 1fr}
}
@media (max-width:980px){
  .app{grid-template-columns:1fr}
  .rail{position:static;height:auto;flex-direction:row;align-items:center;padding:12px;gap:10px;border-right:0;border-bottom:1px solid var(--line);overflow-x:auto}
  .brand,.rail-foot{display:none}
  .accs{flex-direction:row;overflow:visible;flex:none}
  .acc{width:auto;min-width:210px}.add{white-space:nowrap;padding:0 16px;flex:none}
  .main{padding:16px 14px 60px}
  .decks{grid-template-columns:1fr}.bridge{display:none}.vault{margin-top:18px}
  .vg{grid-template-columns:1fr}.ticker{grid-template-columns:1fr}
}
@media (max-width:560px){
  .dk-s,.dk-x{grid-template-columns:1fr 1fr}.mini{grid-template-columns:1fr 1fr 1fr}.fig.net b{font-size:32px}
  .rw{flex-wrap:wrap}.rw .seg{width:100%}.rw .seg button{flex:1}.two{grid-template-columns:1fr}.two .c{grid-column:auto}
  .login{padding:24px 18px;margin-top:2vh}.dk-h,.dk-s,.dk-a,.dk-c,.dk-f,.dk-x{padding-left:15px;padding-right:15px}.err{margin-left:15px;margin-right:15px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<div id="toast" class="toast" role="status"></div>
<div class="bgfx" aria-hidden="true"></div>
<div class="app" id="app">
  <aside class="rail">
    <div class="brand">
      <svg class="mark" viewBox="0 0 44 44" aria-hidden="true"><rect x="2" y="9" width="27" height="27" rx="8" fill="#0f1729" stroke="#4cc9ff" stroke-width="2.2"/><circle cx="10" cy="17" r="2.4" fill="#4cc9ff"/><circle cx="21" cy="28" r="2.4" fill="#4cc9ff"/><circle cx="15.5" cy="22.5" r="2.4" fill="#4cc9ff"/><rect x="15" y="4" width="27" height="27" rx="8" fill="#0f1729" stroke="#ffb020" stroke-width="2.2"/><circle cx="23" cy="12" r="2.4" fill="#ffb020"/><circle cx="34" cy="23" r="2.4" fill="#ffb020"/><circle cx="23" cy="23" r="2.4" fill="#ffb020"/><circle cx="34" cy="12" r="2.4" fill="#ffb020"/></svg>
      <div><b>Auto cược</b><small>LC79 · MD5 + Hũ</small></div>
    </div>
    <nav class="accs" id="accs"></nav>
    <button class="add" id="addbtn" type="button">+ Thêm tài khoản</button>
    <div class="rail-foot" id="railfoot"></div>
  </aside>
  <main class="main" id="main"></main>
</div>

<script>
/*__HWID_JS__*/
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=n=>Math.round(n||0).toLocaleString('en-US');
const fmtS=n=>(n>0?'+':'')+fmt(n);
const BASE='/tool/autocuoc/api/';
const TK=['lcmd5','lchu'];
const TBL={lcmd5:{s:'MD5',n:'Bàn MD5',c:'md5',sub:'Luật cược riêng của bàn MD5'},lchu:{s:'Hũ',n:'Bàn Hũ',c:'hu',sub:'Luật cược riêng của bàn Hũ'}};
const SHARED_KEYS=['goal_on','goal_bal','goal_wd','wd_continue','wd_amt_mode','wd_amount','floor_on','floor_bal','trail_on','trail_drop','wd_kind','wd_code','wd_number','wd_name'];
const STATUS={expired:'Key hết hạn',running:'Đang cược',paused:'Pause · theo dõi ảo',hold:'Tạm dừng',ready:'Sẵn sàng',stopped:'Đã dừng',target:'Đạt mục tiêu số dư',floor:'Chạm sàn số dư',trail:'Chốt lời đuổi',tp:'Chốt lãi bàn',sl:'Cắt lỗ bàn',limit:'Hết giới hạn',nofund:'Hết số dư',wd_stop:'Dừng sau khi rút',error:'Lỗi',restart:'Cần đăng nhập lại'};
/* ── mỗi máy chỉ thấy tài khoản đã đăng nhập trên máy đó (localStorage theo HWID) ── */
const AB_LS_KEY='ab_accs_'+HWID;
function lsGetAccs(){try{return JSON.parse(localStorage.getItem(AB_LS_KEY)||'[]')}catch(e){return[]}}
function lsAddAcc(u){const a=lsGetAccs();if(!a.includes(u)){a.push(u);try{localStorage.setItem(AB_LS_KEY,JSON.stringify(a))}catch(e){}}}
function lsRemAcc(u){const a=lsGetAccs().filter(x=>x!==u);try{localStorage.setItem(AB_LS_KEY,JSON.stringify(a))}catch(e){}}
function filterMyAccs(list){const mine=lsGetAccs();if(!mine.length)return list;return list.filter(s=>mine.includes(s.username))}

async function api(p,body){
  const o={headers:Object.assign({'Content-Type':'application/json','X-User-Key':ABKEY},HWID_HDR)};
  if(body!==undefined){o.method='POST';o.body=JSON.stringify(body)}
  const r=await fetch(BASE+p,o);let j={};try{j=await r.json()}catch(e){}
  if((r.status===401&&!j.sai_tk)||(r.status===403&&(j.sai_game||j.can_key))){ABK_BAD(j.loi);return j}   /* key hết hạn / bị xoá / sai game -> về màn nhập key */
  if(!r.ok&&!j.loi)j.loi='Lỗi '+r.status;j._st=r.status;return j;
}
function toast(m){const t=$('#toast');t.textContent=m;t.style.display='block';clearTimeout(toast._t);toast._t=setTimeout(()=>t.style.display='none',3400)}

/* ── trạng thái giao diện ── */
let S=null,SEL='',ADDING=false,PREFILL='',FORMKEY='',FM={},SRC='all',MODE='net',RANGE=0,TAB='bets',BUSY=false;
const ST={};
async function poll(){
  try{
    const j=await api('state'+(SEL?('?id='+SEL):''));
    if(j.ok){S=j;if(!SEL&&j.selected)SEL=j.selected.id;render()}
  }catch(e){}
  setTimeout(poll,2000);
}
async function poll_now(){const j=await api('state'+(SEL?('?id='+SEL):''));if(j.ok){S=j;render()}}
$('#addbtn').onclick=()=>{ADDING=true;PREFILL='';FORMKEY='';render()};
poll();

function render(){
  if(!S)return;
  const accs=filterMyAccs(S.accounts||[]);
  if(!accs.length&&!ADDING)ADDING=true;
  if(!ADDING&&accs.length&&!accs.some(a=>a.id===SEL)){SEL=accs[0].id;FORMKEY='';poll_now();return}
  $('#accs').innerHTML=accs.map(a=>`<button type="button" class="acc ${a.id===SEL&&!ADDING?'sel':''}" data-id="${a.id}">
    <span class="av">${esc((a.nick||a.username||'?').trim().charAt(0).toUpperCase())}</span>
    <span class="ab"><span class="an">${esc(a.nick||a.username)}</span><span class="ap">${TK.map(k=>`<i class="pl ${TBL[k].c} ${a.tables[k]?a.tables[k].status:''}">${TBL[k].s}</i>`).join('')}</span></span>
    <span class="ax ${a.net>=0?'up':'dn'}">${fmtS(a.net)}</span></button>`).join('');
  document.querySelectorAll('.acc').forEach(b=>b.onclick=()=>{SEL=b.dataset.id;ADDING=false;FORMKEY='';poll_now()});
  $('#railfoot').innerHTML='<button class="add" id="klo" type="button">Đăng xuất key</button>';$('#klo').onclick=()=>ABK_OUT();
  if(ADDING){renderLogin();return}
  const a=S.selected;if(!a||a.id!==SEL)return;
  renderAccount(a);
}

/* ── đăng nhập ── */
const EYE='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
const EYE_OFF='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.5 10.5 0 0 1 12 19c-6.4 0-10-7-10-7a18.6 18.6 0 0 1 4.06-5.06M9.9 4.24A9.9 9.9 0 0 1 12 5c6.4 0 10 7 10 7a18.5 18.5 0 0 1-2.16 3.19M14.12 14.12a3 3 0 1 1-4.24-4.24"/><path d="M1 1l22 22"/></svg>';
function renderLogin(){
  const key='login|'+PREFILL;if(FORMKEY===key)return;FORMKEY=key;
  $('#main').innerHTML=`<section class="login"><h2>Thêm tài khoản LC79</h2>
    <p class="lead">Đăng nhập một lần. Tài khoản mở thành một tab, chứa cả bàn MD5 và bàn Hũ.</p>
    <div class="two"><div class="a"><b>Bàn MD5</b>Luật cược riêng</div><div class="b"><b>Bàn Hũ</b>Luật cược riêng</div><div class="c"><b>Mục tiêu số dư, sàn giữ vốn và rút tiền</b>Dùng chung cho cả 2 bàn</div></div>
    <label class="fld"><span>Tên đăng nhập</span><input id="lu" value="${esc(PREFILL)}" autocomplete="username" autocapitalize="none" spellcheck="false"></label>
    <div class="fld"><span>Mật khẩu</span><div class="pwb"><input id="lp" type="password" autocomplete="current-password"><button type="button" class="eye" id="lpe" aria-label="Hiện mật khẩu">${EYE}</button></div></div>
    <button class="btn go" id="lgo" type="button">Đăng nhập</button><div class="msg" id="lmsg"></div></section>`;
  const go=async()=>{
    const u=$('#lu').value.trim(),p=$('#lp').value;if(!u||!p){$('#lmsg').textContent='Nhập đủ tên đăng nhập và mật khẩu';return}
    $('#lgo').disabled=true;$('#lgo').textContent='Đang đăng nhập…';$('#lmsg').textContent='';
    const j=await api('login',{username:u,password:p});
    if(!j.ok){$('#lgo').disabled=false;$('#lgo').textContent='Đăng nhập';$('#lmsg').textContent=j.loi||'Đăng nhập thất bại';const pe=$('#lp');if(pe){pe.focus();pe.select()}return}
    lsAddAcc(u);ADDING=false;SEL=j.id;FORMKEY='';PREFILL='';await poll_now();toast('Đã đăng nhập '+(j.nick||u)+' · số dư '+fmt(j.balance));
  };
  $('#lgo').onclick=go;$('#lp').onkeydown=e=>{if(e.key==='Enter')go()};
  $('#lpe').onclick=()=>{const i=$('#lp'),sh=i.type==='password';i.type=sh?'text':'password';$('#lpe').innerHTML=sh?EYE_OFF:EYE;$('#lpe').setAttribute('aria-label',sh?'Ẩn mật khẩu':'Hiện mật khẩu');i.focus()};
  setTimeout(()=>{const e=PREFILL?$('#lp'):$('#lu');e&&e.focus()},50);
}

/* ── ô cấu hình ── */
const sw=(k,on)=>`<label class="sw"><input type="checkbox" data-k="${k}" ${on?'checked':''}><span></span></label>`;
const seg=(k,list,val,cls)=>`<div class="seg ${cls||''}" data-k="${k}">${list.map(x=>`<button type="button" data-v="${x[0]}" class="${val===x[0]?'on':''}">${x[1]}</button>`).join('')}</div>`;
const ni=(k,v,w,ph)=>`<input class="ni" data-k="${k}" inputmode="numeric" value="${esc(v==null?'':v)}" ${ph?`placeholder="${ph}"`:''} ${w?`style="width:${w}px"`:''}>`;
const rt=(t,d)=>`<div class="rt"><b>${t}</b><small>${d}</small></div>`;
function deckCfg(c){
  return `<div class="betbox"><div class="rw" style="border-top:0;padding-top:0">${rt('Cược gốc mỗi ván','Cố định, hoặc theo % số dư ví (tự tăng / giảm theo vốn)')}${seg('bet_mode',[['fixed','Cố định'],['pct','% số dư']],c.bet_mode)}</div>
    <div data-show="bet_mode=fixed"><div class="money"><input data-k="bet" inputmode="numeric" value="${esc(c.bet)}" aria-label="Cược gốc"><em>đ</em></div>
    <div class="qk">${[1000,5000,10000,50000,100000].map(v=>`<button type="button" data-set="bet" data-val="${v}">${v>=1000?(v/1000)+'k':v}</button>`).join('')}</div></div>
    <div class="sub" data-show="bet_mode=pct">Cược gốc = ${ni('bet_pct',c.bet_pct,64)} % số dư ví · làm tròn xuống 1.000, tối thiểu 1.000, tính lại mỗi lần về gốc</div></div>
  <div class="gh2">Khi thua / thắng</div>
  <div class="rw">${rt('Khi thua','Giữ · về gốc · gấp thếp · gỡ lỗ · Fibonacci')}${seg('loss_mode',[['keep','Giữ'],['reset','Về gốc'],['x2','Gấp'],['recover','Gỡ lỗ'],['fibo','Fibo']],c.loss_mode)}</div>
  <div class="sub" data-show="loss_mode=x2">Mỗi ván thua nhân cược với hệ số ${ni('loss_mult',c.loss_mult,64)} <span class="mut">(2 = x2 cổ điển · ~2.05 để bù hệ số trả 1.98)</span></div>
  <div class="sub" data-show="loss_mode=recover">Ván kế = cược gốc + tiền thua của chuỗi ÷ (hệ số trả − 1) → thắng 1 ván là gỡ hết lỗ chuỗi và lãi thêm bằng 1 ván gốc. Tăng chậm hơn gấp x2 khi chuỗi thua ngắn.</div>
  <div class="sub" data-show="loss_mode=fibo">Thua tiến 1 bậc dãy 1-1-2-3-5-8-13… × cược gốc, thắng lùi 2 bậc. Tăng chậm, an toàn hơn gấp thếp.</div>
  <div class="rw">${rt('Khi thắng','Giữ mức, về gốc hoặc nhân đôi')}${seg('win_mode',[['keep','Giữ'],['reset','Về gốc'],['x2','Nhân đôi']],c.win_mode)}</div>
  <div class="sub" data-show="win_mode=x2">Nhân đôi sau ${ni('win_x2_streak',c.win_x2_streak,60)} ván thắng liên tiếp <label class="ck"><input type="checkbox" data-k="win_x2_keep" ${c.win_x2_keep?'checked':''}> giữ x2 tới khi thua</label></div>
  <div class="rw">${rt('x2 sau chuỗi thua','Nhân đôi một lần, thắng lại về gốc')}${sw('loss_x2_on',c.loss_x2_on)}</div>
  <div class="sub" data-show="loss_x2_on">Sau ${ni('loss_x2_streak',c.loss_x2_streak,60)} ván thua liên tiếp</div>
  <div class="gh2">Bảo vệ vốn</div>
  <div class="rw">${rt('Trần cược','Gấp không bao giờ vượt mức này (0 = không giới hạn)')}<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">${ni('max_bet',c.max_bet||'',110,'0')}${seg('cap_act',[['hold','Giữ ở trần'],['reset','Về gốc']],c.cap_act)}</div></div>
  <div class="rw">${rt('Số lần gấp tối đa','Gấp N lần vẫn thua → chấp nhận lỗ, về gốc (0 = không giới hạn)')}${ni('max_steps',c.max_steps||'',70,'0')}</div>
  <div class="rw">${rt('Giảm cược khi thua dài','Hạ xuống mức thấp hơn, thắng lại về gốc')}${sw('reduce_on',c.reduce_on)}</div>
  <div class="sub" data-show="reduce_on">Sau ${ni('reduce_streak',c.reduce_streak,60)} ván thua, cược ${ni('reduce_bet',c.reduce_bet||'',100,'mức giảm')}</div>
  <div class="rw">${rt('Pause khi thua dài','Ngừng cược nhưng vẫn theo dõi ảo')}${sw('pause_on',c.pause_on)}</div>
  <div class="sub" data-show="pause_on">Pause sau ${ni('pause_streak',c.pause_streak,60)} ván thua, cược lại khi thắng ${ni('resume_wins',c.resume_wins,60)} ván liên tiếp</div>
  <div class="gh2">Hướng cược và bộ lọc</div>
  <div class="rw">${rt('Hướng cược','Theo dự đoán · luôn ngược · tự đảo chiều khi thua chuỗi')}${seg('dir_mode',[['follow','Theo'],['reverse','Ngược'],['flip','Tự đảo']],c.dir_mode)}</div>
  <div class="sub" data-show="dir_mode=flip">Mỗi khi thua ${ni('flip_streak',c.flip_streak,60)} ván liên tiếp thì đổi chiều (theo ↔ ngược dự đoán)</div>
  <div class="rw" data-show="dir_mode=flip">${rt('Đảo số ván rồi tự về bình thường','Đảo đủ N ván thì tự quay lại theo dự đoán, không đảo nữa')}${sw('flip_back_on',c.flip_back_on)}</div>
  <div class="sub" data-show="dir_mode=flip,flip_back_on">Thua đủ số ván ở trên thì cược NGƯỢC đúng ${ni('flip_rounds',c.flip_rounds,60)} ván, rồi tự về bình thường (theo dự đoán)</div>
  <div class="rw">${rt('Lọc phong độ dự đoán','Dự đoán đang trật nhiều thì bỏ ván hoặc cược ngược')}${sw('form_on',c.form_on)}</div>
  <div class="sub" data-show="form_on">Trong ${ni('form_n',c.form_n,56)} ván gần nhất, dự đoán đúng dưới ${ni('form_min',c.form_min,56)} % thì ${seg('form_act',[['skip','Bỏ ván'],['reverse','Cược ngược']],c.form_act)}<span class="mut" data-form></span></div>
  <div class="rw">${rt('Chỉ cược 1 cửa','Ván dự đoán cửa còn lại sẽ bỏ qua')}${seg('side_only',[['both','Cả 2'],['TAI','Tài'],['XIU','Xỉu']],c.side_only)}</div>
  <div class="gh2">Dừng riêng bàn này</div>
  <div class="rw">${rt('Chốt lãi bàn','Lãi của bàn này đạt mức → dừng bàn')}${sw('tp_on',c.tp_on)}</div>
  <div class="sub" data-show="tp_on">Lãi ≥ ${ni('tp',c.tp||'',110,'vd 100000')} đ</div>
  <div class="rw">${rt('Cắt lỗ bàn','Lỗ của bàn này chạm mức → dừng bàn')}${sw('sl_on',c.sl_on)}</div>
  <div class="sub" data-show="sl_on">Lỗ ≥ ${ni('sl',c.sl||'',110,'vd 200000')} đ</div>
  <div class="rw">${rt('Dừng khi thua liên tiếp','Khác pause: dừng hẳn, không tự chạy lại')}${sw('sls_on',c.sls_on)}</div>
  <div class="sub" data-show="sls_on">Thua ${ni('sls_streak',c.sls_streak,60)} ván thật liên tiếp</div>
  <div class="rw">${rt('Giới hạn phiên chạy','Dừng sau N ván cược hoặc N phút (0 = tắt)')}<div style="display:flex;gap:6px;align-items:center">${ni('max_rounds',c.max_rounds||'',64,'0')}<span class="mut">ván</span>${ni('time_limit',c.time_limit||'',64,'0')}<span class="mut">phút</span></div></div>
  <div class="warnbox" data-warn></div>`;
}
function riskWarn(box,F){
  const w=box.querySelector('[data-warn]');if(!w)return;const m=[];
  if((F.loss_mode==='x2'||F.loss_mode==='recover'||F.loss_mode==='fibo')&&!(+F.max_bet)&&!(+F.max_steps))m.push('Đang gấp cược mà chưa đặt <b>trần cược</b> hoặc <b>số lần gấp tối đa</b> — chuỗi thua dài có thể cháy tài khoản.');
  if(F.loss_mode==='x2'&&(+F.loss_mult||2)<2.03)m.push('Hệ số trả ~1.98 nên gấp x2 thắng lại chỉ hoà vốn chuỗi, không lãi. Hệ số ≈ 2.05 hoặc chế độ <b>Gỡ lỗ</b> sẽ có lãi.');
  if(F.win_mode==='x2'&&F.loss_mode!=='keep'&&F.loss_mode!=='reset')m.push('Đang bật Nhân đôi khi thắng — luật gấp khi thua sẽ không chạy (thua là về gốc).');
  w.innerHTML=m.join('<br>');w.hidden=!m.length;
}
function vaultCfg(c){
  return `<div class="vg"><div>
      <div class="rw" style="border-top:0">${rt('Dừng khi số dư đạt','Số dư ví (dùng chung 2 bàn) chạm mức → dừng cả 2 bàn')}${sw('goal_on',c.goal_on)}</div>
      <div data-show="goal_on"><div class="gl">Mục tiêu số dư ví</div>
        <div class="money"><input data-k="goal_bal" inputmode="numeric" value="${esc(c.goal_bal||'')}" placeholder="vd 1000000" aria-label="Mục tiêu số dư"><em>đ</em></div>
        <div class="qk"><button type="button" data-goal="1.1">+10%</button><button type="button" data-goal="1.2">+20%</button><button type="button" data-goal="1.5">+50%</button><button type="button" data-goal="2">x2 vốn</button><button type="button" data-set="goal_bal" data-val="">Xoá</button></div>
        <div class="hint" id="goal_hint"></div></div>
      <div class="rw">${rt('Sàn số dư (giữ vốn)','Ván kế mà thua sẽ làm số dư dưới mức này → dừng cả 2 bàn')}${sw('floor_on',c.floor_on)}</div>
      <div data-show="floor_on"><div class="money"><input data-k="floor_bal" inputmode="numeric" value="${esc(c.floor_bal||'')}" placeholder="vd 300000" aria-label="Sàn số dư"><em>đ</em></div>
        <div class="qk"><button type="button" data-floor="0.9">−10%</button><button type="button" data-floor="0.8">−20%</button><button type="button" data-floor="0.5">−50%</button></div></div>
      <div class="rw">${rt('Chốt lời đuổi','Đã có lãi, số dư tụt quá X so với đỉnh cao nhất → dừng, giữ phần lãi')}${sw('trail_on',c.trail_on)}</div>
      <div data-show="trail_on"><div class="money"><input data-k="trail_drop" inputmode="numeric" value="${esc(c.trail_drop||'')}" placeholder="vd 100000" aria-label="Mức tụt từ đỉnh"><em>đ</em></div></div>
    </div><div>
      <div class="rw" data-show="goal_on" style="border-top:0">${rt('Tự rút khi đạt mục tiêu','Dừng xong gửi 1 lệnh rút')}${sw('goal_wd',c.goal_wd)}</div>
      <div data-show="goal_on,goal_wd"><div class="gl">Số tiền rút</div>
        ${seg('wd_amt_mode',[['profit','Toàn bộ lãi'],['all','Toàn bộ số dư'],['fixed','Số cố định']],c.wd_amt_mode,'kind')}
        <div data-show="wd_amt_mode=fixed"><div class="money"><input data-k="wd_amount" inputmode="numeric" value="${esc(c.wd_amount||'')}" placeholder="Số tiền rút" aria-label="Số tiền rút"><em>đ</em></div></div>
        <div class="gl" style="margin-top:12px">Rút về</div>
        ${seg('wd_kind',[['momo','Momo'],['bank','Ngân hàng']],c.wd_kind,'kind')}
        <button type="button" class="btn sm ghost pull" id="wd_pull">Lấy tài khoản đã liên kết từ LC79</button>
        <div id="wd_list" class="wlist"></div>
        <input class="fi" data-k="wd_number" id="f_wd_number" placeholder="${c.wd_kind==='bank'?'Số tài khoản':'SĐT Momo'}" value="${esc(c.wd_number)}" inputmode="numeric">
        <input class="fi" data-k="wd_name" placeholder="Tên chủ tài khoản (tuỳ chọn)" value="${esc(c.wd_name)}">
        <div class="rw">${rt('Rút xong cược tiếp','Cược nốt số dư còn lại, bỏ mọi mốc dừng — chỉ dừng khi số dư về 0')}${sw('wd_continue',c.wd_continue)}</div>
        <div class="hint">Gửi đúng 1 lệnh, không làm tròn hay chia nhỏ. Mỗi lệnh từ 200.000 đến 10.000.000.</div></div>
    </div></div>
    <div style="padding:0 22px 6px"><div class="wsum" id="wd_sum"></div></div>`;
}

/* ── gắn sự kiện chung cho 1 khối cấu hình (scope = lcmd5 | lchu | shared) ── */
function showRules(box,scope){
  box.querySelectorAll('[data-show]').forEach(e=>{
    const F=FM[scope];
    e.hidden=!e.dataset.show.split(",").every(r=>{const p=r.split('=');return p.length>1?F[p[0]]===p[1]:!!F[p[0]]});
  });
}
function bindBox(box,scope){
  const F=()=>FM[scope];
  box.oninput=e=>{const t=e.target;if(t.dataset&&t.dataset.k&&t.type!=='checkbox'){F()[t.dataset.k]=t.value.trim();dirty(scope)}};
  box.onchange=e=>{const t=e.target;if(t.type==='checkbox'&&t.dataset.k){F()[t.dataset.k]=t.checked;showRules(box,scope);dirty(scope)}};
  box.onclick=e=>{
    const sb=e.target.closest('.seg button');
    if(sb&&box.contains(sb)){const sg=sb.parentNode,k=sg.dataset.k;F()[k]=sb.dataset.v;sg.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===sb));
      if(k==='wd_kind'){const n=$('#f_wd_number');if(n)n.placeholder=F()[k]==='bank'?'Số tài khoản':'SĐT Momo';if(F()[k]==='momo')F().wd_code='MOMO';const l=$('#wd_list');if(l)l.innerHTML=''}
      showRules(box,scope);dirty(scope);return}
    const st=e.target.closest('[data-set]');
    if(st&&box.contains(st)){const k=st.dataset.set;F()[k]=st.dataset.val;const i=box.querySelector('input[data-k="'+k+'"]');if(i)i.value=st.dataset.val;dirty(scope);return}
    const gq=e.target.closest('[data-goal],[data-floor]');
    if(gq&&box.contains(gq)){const a=S&&S.selected;const bal=a?a.balance:0;if(!bal)return;const k=gq.dataset.goal?'goal_bal':'floor_bal';const v=String(Math.round(bal*(+(gq.dataset.goal||gq.dataset.floor))/1000)*1000);
      F()[k]=v;const i=box.querySelector('input[data-k="'+k+'"]');if(i)i.value=v;dirty(scope);return}
    const ad=e.target.closest('[data-add]');
    if(ad&&box.contains(ad)){const k=ad.dataset.add;F()[k]=String((+F()[k]||0)+(+ad.dataset.val));const i=box.querySelector('input[data-k="'+k+'"]');if(i)i.value=F()[k];dirty(scope);return}
    if(e.target.closest('#wd_pull'))pullWallets();
  };
  showRules(box,scope);if(scope!=='shared')riskWarn(box,FM[scope]);
}
async function pullWallets(){
  const a=S&&S.selected;if(!a)return;const F=FM.shared,l=$('#wd_list');l.innerHTML='<span class="mut">Đang lấy…</span>';
  const j=await api('wallets',{id:a.tables.lcmd5.id,kind:F.wd_kind});
  if(!j.ok||!(j.wallets||[]).length){l.innerHTML='<span class="mut">LC79 chưa liên kết '+(F.wd_kind==='bank'?'tài khoản ngân hàng':'ví Momo')+' nào. Nhập tay bên dưới.</span>';return}
  l.innerHTML=j.wallets.map((w,i)=>`<button type="button" class="wcard ${w.number===F.wd_number?'on':''}" data-i="${i}"><b>${esc((w.code||F.wd_kind).toUpperCase())} · ${esc(w.number)}</b><small>${esc(w.name||'')}</small></button>`).join('');
  l.querySelectorAll('button').forEach(b=>b.onclick=()=>{const w=j.wallets[+b.dataset.i];
    F.wd_number=w.number;F.wd_name=w.name;if(F.wd_kind==='bank')F.wd_code=w.code;
    $('#cfg_shared').querySelector('input[data-k="wd_number"]').value=w.number;$('#cfg_shared').querySelector('input[data-k="wd_name"]').value=w.name||'';
    l.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));dirty('shared')});
}
function setSv(scope,t,cls){if(scope!=='shared'){const b=$('#cfg_'+scope);if(b)riskWarn(b,FM[scope])}const e=$('#sv_'+scope);if(e){e.textContent=t;e.className='sv '+(cls||'')}}
function dirty(scope){
  if(scope==='shared')sumVault();
  clearTimeout(ST[scope]);setSv(scope,'Đang lưu…');
  ST[scope]=setTimeout(()=>saveScope(scope),600);
}
async function saveScope(scope){
  const a=S&&S.selected;if(!a)return;
  const id=scope==='shared'?a.tables.lcmd5.id:a.tables[scope].id;
  const j=await api('config',{id,cfg:FM[scope]});const e=$('#err_'+scope);
  if(j.ok){setSv(scope,'Đã lưu','ok');if(e){e.textContent='';e.hidden=true}}
  else{setSv(scope,'Chưa lưu','bad');if(e){e.textContent=j.loi||'Cấu hình chưa hợp lệ';e.hidden=false}}
}
function sumVault(){
  const e=$('#wd_sum');if(!e)return;const F=FM.shared,a=S&&S.selected,bal=a?a.balance:0;const parts=[];
  const gh=$('#goal_hint');if(gh)gh.textContent=(+F.goal_bal&&bal)?('Số dư hiện tại '+fmt(bal)+' · còn thiếu '+fmt(Math.max(0,+F.goal_bal-bal))+(+F.goal_bal<=bal?' — mục tiêu phải LỚN HƠN số dư hiện tại':'')):'';
  if(F.goal_on){const t=+F.goal_bal?fmt(+F.goal_bal):'…';
    let w='';if(F.goal_wd){const amt=F.wd_amt_mode==='all'?'toàn bộ số dư':F.wd_amt_mode==='fixed'?('<b>'+(+F.wd_amount?fmt(+F.wd_amount):'…')+'</b>'):'toàn bộ lãi tool tạo ra';
      const to=F.wd_number?((F.wd_kind==='bank'?(F.wd_code&&F.wd_code!=='MOMO'?F.wd_code.toUpperCase()+' ':'Ngân hàng '):'Momo ')+esc(F.wd_number)):'<i>chưa chọn nơi nhận</i>';w=', rút '+amt+' về <b>'+to+'</b>'+(F.wd_continue?', rồi cược tiếp số còn lại tới khi số dư về 0':'')}
    parts.push('Số dư ví ≥ <b>'+t+'</b> → dừng cả 2 bàn'+w+'.')}
  if(F.floor_on)parts.push('Không cược ván nào mà thua sẽ làm số dư xuống dưới <b>'+(+F.floor_bal?fmt(+F.floor_bal):'…')+'</b>.');
  if(F.trail_on)parts.push('Đã có lãi mà số dư tụt <b>'+(+F.trail_drop?fmt(+F.trail_drop):'…')+'</b> so với đỉnh → dừng giữ lãi.');
  e.innerHTML=parts.length?parts.join('<br>'):'Chưa bật mốc dừng chung nào. Hai bàn chạy cho tới khi bạn dừng, chạm điều kiện riêng của bàn hoặc hết số dư.';
}

/* ── màn hình 1 tài khoản (1 tab = cả 2 bàn) ── */
function dice(a){return a?`<span class="dice">${a.map(x=>`<i>${x}</i>`).join('')}</span>`:''}
function sidePill(d){return d==='TÀI'||d==='TAI'?'<span class="sd t">TÀI</span>':d==='XỈU'||d==='XIU'?'<span class="sd x">XỈU</span>':'<span class="sd n">—</span>'}
function deckHTML(tk){
  const t=TBL[tk];
  return `<section class="deck ${t.c}" id="deck_${tk}">
    <header class="dk-h"><div class="dk-t"><i>${t.s}</i><div><h3>${t.n}</h3><small>${t.sub}</small></div></div><span class="chip" id="dc_${tk}"></span></header>
    <div class="dk-s" id="ds_${tk}"></div>
    <div class="dk-x" id="dx_${tk}"></div>
    <div class="dk-a" id="da_${tk}"></div>
    <div class="dk-c" id="cfg_${tk}"></div>
    <div class="err" id="err_${tk}" hidden></div>
    <div class="dk-f"><span class="sv" id="sv_${tk}"></span></div></section>`;
}
function renderAccount(a){
  const m=$('#main');
  if(FORMKEY!==a.id){
    FORMKEY=a.id;
    FM={shared:{}};SHARED_KEYS.forEach(k=>FM.shared[k]=a.shared[k]);
    TK.forEach(k=>{const c=Object.assign({},a.tables[k].cfg);SHARED_KEYS.concat('wd_on').forEach(x=>delete c[x]);FM[k]=c});
    m.innerHTML=`<div class="ticker" id="ticker"></div>
    <section class="hero">
      <div class="hero-l">
        <div class="idr"><span class="av" id="h_av"></span><div><h1 id="h_nick"></h1><div class="ids"><span class="chip" id="h_chip"></span><span class="mut" id="h_sub"></span></div></div></div>
        <div class="figs"><div class="fig"><span class="fl">Số dư ví</span><b class="num gold" id="h_bal"></b></div>
          <div class="fig net"><span class="fl">Lãi / lỗ chung 2 bàn</span><b class="num" id="h_net"></b></div></div>
        <div class="mini" id="h_mini"></div>
        <div class="acts" id="h_act"></div>
      </div>
      <div class="hero-r">
        <div class="cbar"><div class="seg src" id="srcseg"><button data-v="all">Tổng</button><button data-v="lcmd5">MD5</button><button data-v="lchu">Hũ</button></div>
          <div style="display:flex;gap:8px;flex-wrap:wrap"><div class="seg" id="modeseg"><button data-v="net">Lãi / Lỗ</button><button data-v="bal">Số dư</button></div>
          <div class="seg" id="rangeseg"><button data-v="50">50 ván</button><button data-v="200">200 ván</button><button data-v="0">Tất cả</button></div></div></div>
        <div id="chartwrap"><canvas id="chart"></canvas><div id="tip"></div><div class="empty" id="chartempty" hidden>Chưa có ván nào có kết quả.<br>Biểu đồ vẽ ngay khi ván đầu tiên được chấm.</div></div>
      </div>
    </section>
    <div class="decks">${TK.map(deckHTML).join('')}</div>
    <div class="bridge"><i class="arm l"></i><i class="arm r"></i><i class="stem"></i><span class="tag">Dùng chung</span></div>
    <section class="vault" id="vault">
      <div class="vt"><div><h3>Mục tiêu số dư, giữ vốn và rút tiền</h3><small>Theo số dư ví dùng chung — một cấu hình cho cả MD5 và Hũ</small></div><span class="vbadge">Dùng chung 2 bàn</span></div>
      <div class="prog"><div class="pbar"><i id="vp_bar"></i></div><div class="ptx"><span id="vp_l"></span><span id="vp_r"></span></div></div>
      <div id="cfg_shared"></div>
      <div class="err" id="err_shared" hidden style="margin-top:6px"></div>
      <div class="dk-f"><span class="sv" id="sv_shared"></span></div>
    </section>
    <section class="act"><div class="act-h"><div class="seg" id="tabseg"><button data-v="bets">Ván cược</button><button data-v="logs">Nhật ký</button></div><span class="mut" id="actn"></span></div><div class="list" id="list"></div></section>`;
    TK.forEach(k=>{const b=$('#cfg_'+k);b.innerHTML=deckCfg(FM[k]);bindBox(b,k)});
    const vb=$('#cfg_shared');vb.innerHTML=vaultCfg(FM.shared);bindBox(vb,'shared');sumVault();
    const mk=(id,get,set)=>{$(id).onclick=e=>{const b=e.target.closest('button');if(!b)return;set(b.dataset.v);paintSegs();drawChart();if(id==='#tabseg')paintList()}};
    mk('#srcseg',()=>SRC,v=>SRC=v);mk('#modeseg',()=>MODE,v=>MODE=v);mk('#rangeseg',()=>RANGE,v=>RANGE=+v);mk('#tabseg',()=>TAB,v=>TAB=v);
    bindChart();
  }
  paintAccount(a);
}
function paintSegs(){
  const on=(id,v)=>document.querySelectorAll(id+' button').forEach(b=>b.classList.toggle('on',b.dataset.v===String(v)));
  on('#srcseg',SRC);on('#modeseg',MODE);on('#rangeseg',RANGE);on('#tabseg',TAB);
}
function setHTML(id,h){const e=$(id);if(e&&e.dataset.h!==h){e.dataset.h=h;e.innerHTML=h}return e}
function paintAccount(a){
  const T=a.tables;
  /* bảng giá 2 bàn */
  setHTML('#ticker',TK.map(k=>{const f=(S.feeds&&S.feeds[k])||{};const c=TBL[k].c;
    return f.ok?`<div class="tk ${c}"><span class="live">${esc(f.ban||TBL[k].n)}</span><span class="ph">Phiên ${f.phien?('#'+f.phien):'—'}</span>${sidePill(f.du_doan)}<span class="bk">Trước ${f.phien_truoc?('#'+f.phien_truoc):'—'} ${sidePill(f.ket_qua_truoc)} ${dice(f.xuc_xac)}</span></div>`
    :`<div class="tk ${c}"><span class="live">${esc(f.ban||TBL[k].n)}</span><span class="dn">Nguồn dự đoán lỗi: ${esc(f.loi||'chưa có dữ liệu')}. Bàn này sẽ không đặt ván mới.</span></div>`}).join(''));
  /* hero */
  $('#h_av').textContent=(a.nick||a.username||'?').trim().charAt(0).toUpperCase();
  $('#h_nick').textContent=a.nick||a.username;
  const ch=$('#h_chip');ch.className='chip '+a.status;ch.textContent=STATUS[a.status]||a.status;
  $('#h_sub').textContent=a.username;
  $('#h_bal').textContent=fmt(a.balance);
  const n=$('#h_net');n.className='num '+(a.net>0?'up':a.net<0?'dn':'');n.innerHTML=fmtS(a.net)+'<small>đ</small>';
  setHTML('#h_mini',`<div><span>Thắng / Thua</span><b><span class="up">${a.w}</span> / <span class="dn">${a.l}</span></b></div><div><span>Tỉ lệ thắng</span><b>${a.wr==null?'—':a.wr+'%'}</b></div><div><span>Đã rút</span><b>${fmt(a.withdrawn)}</b></div><div><span>Đỉnh số dư</span><b>${fmt(a.peak)}</b></div><div><span>Sụt tối đa</span><b class="${a.mdd?'dn':''}">${a.mdd?'−'+fmt(a.mdd):'0'}</b></div><div><span>Tổng đã cược</span><b>${fmt(a.staked)}</b></div>`);
  /* nút điều khiển cả tài khoản */
  const run=TK.filter(k=>T[k].alive),idle=TK.filter(k=>!T[k].alive);
  const anyHeld=run.some(k=>T[k].hold),anyFree=run.some(k=>!T[k].hold);
  let ah='';
  if(idle.length)ah+=`<button class="btn go" data-a="start_all" data-r="1">${run.length?('Chạy bàn '+idle.map(k=>TBL[k].s).join(' + ')):(a.rounds?'Chạy mới cả 2 bàn':'Chạy cả 2 bàn')}</button>`;
  if(!run.length&&a.rounds)ah+='<button class="btn" data-a="start_all" data-r="0">Chạy tiếp lịch sử</button>';
  if(anyFree)ah+='<button class="btn warn" data-a="hold_all">Tạm dừng</button>';
  if(anyHeld)ah+='<button class="btn" data-a="unhold_all">Tiếp tục cược</button>';
  if(run.length)ah+='<button class="btn stop" data-a="stop_all">Dừng tất cả</button>';
  if(!run.length)ah+='<button class="btn ghost" data-a="remove">Xoá tài khoản</button>';
  const act=$('#h_act');if(act.dataset.h!==ah){act.dataset.h=ah;act.innerHTML=ah;act.querySelectorAll('button').forEach(b=>b.onclick=()=>doAct(b.dataset.a,b.dataset.r))}
  /* 2 bàn */
  TK.forEach(k=>{
    const t=T[k],c=$('#dc_'+k);c.className='chip '+t.status;c.textContent=STATUS[t.status]||t.status;
    const st=t.win_streak?('thắng '+t.win_streak):t.loss_streak?('thua '+t.loss_streak):'—';
    const note=(t.flip?('đang cược ngược'+(t.flip_left?' (còn '+t.flip_left+' ván)':'')+' · '):'')+(t.x2_active?'đang x2':t.reduced?'đang giảm':t.steps?('gấp bậc '+t.steps):t.paused?'pause':'gốc '+fmt(t.base_bet));
    const fm=t.form||{},rt2=s=>s?(s>=3600?Math.floor(s/3600)+'h'+String(Math.floor(s%3600/60)).padStart(2,'0'):Math.floor(s/60)+'p'):'—';
    setHTML('#dx_'+k,`<div><span>Phong độ dự đoán</span><b class="${fm.pct==null?'':fm.pct>=55?'up':fm.pct<45?'dn':''}">${fm.n?fm.ok+'/'+fm.n+' ('+fm.pct+'%)':'—'}</b></div><div><span>Thua dài nhất</span><b>${t.max_ls||0} ván</b></div><div><span>Cược lớn nhất</span><b>${fmt(t.max_bet_used)}</b></div><div><span>${t.alive?'Đã chạy':'ROI'}</span><b>${t.alive?(t.run_rounds+' ván · '+rt2(t.run_s)):(t.roi==null?'—':(t.roi>0?'+':'')+t.roi+'%')}</b></div>`);
    const fe=document.querySelector('#cfg_'+k+' [data-form]');if(fe)fe.textContent=fm.n?(' · hiện '+fm.ok+'/'+fm.n+' đúng'):'';
    setHTML('#ds_'+k,`<div><span>Lãi / lỗ bàn</span><b class="${t.net>0?'up':t.net<0?'dn':''}">${fmtS(t.net)}</b></div><div><span>Thắng / Thua</span><b><span class="up">${t.w}</span> / <span class="dn">${t.l}</span></b></div><div><span>Cược ván kế${t.steps?' · bậc '+t.steps:''}${t.flip?' · ngược':''}</span><b title="${note}">${fmt(t.bet)}</b></div><div><span>Chuỗi</span><b>${st}</b></div>`);
    let h='';
    if(t.alive){h+=t.hold?`<button class="btn sm go" data-a="unhold" data-t="${k}">Tiếp tục</button>`:`<button class="btn sm warn" data-a="hold" data-t="${k}">Tạm dừng</button>`;h+=`<button class="btn sm stop" data-a="stop" data-t="${k}">Dừng bàn ${TBL[k].s}</button>`}
    else{h+=`<button class="btn sm go" data-a="start" data-t="${k}" data-r="1">Chạy bàn ${TBL[k].s}</button>`;if(t.rounds)h+=`<button class="btn sm" data-a="start" data-t="${k}" data-r="0">Chạy tiếp</button>`}
    const da=$('#da_'+k);if(da.dataset.h!==h){da.dataset.h=h;da.innerHTML=h;da.querySelectorAll('button').forEach(b=>b.onclick=()=>doAct(b.dataset.a,b.dataset.r,b.dataset.t))}
  });
  /* tiến độ mục tiêu chung */
  const sh=a.shared||{},tg=+sh.goal_bal||0,b0=a.start_bal||0;
  if(sh.goal_on&&tg>0){const span=Math.max(tg-b0,1),p=Math.max(0,Math.min(100,(a.balance-b0)/span*100));$('#vp_bar').style.width=p+'%';$('#vp_l').textContent='Số dư '+fmt(a.balance)+' / mục tiêu '+fmt(tg)+(sh.floor_on&&+sh.floor_bal?' · sàn '+fmt(+sh.floor_bal):'');$('#vp_r').textContent=(a.status==='target'?'Đã đạt mục tiêu':Math.round(p)+'% · còn '+fmt(Math.max(0,tg-a.balance)))}
  else{$('#vp_bar').style.width='0%';$('#vp_l').textContent='Chưa đặt mục tiêu số dư'+(sh.floor_on&&+sh.floor_bal?' · sàn '+fmt(+sh.floor_bal):'');$('#vp_r').textContent=''}
  sumVault();
  window.__a=a;paintSegs();drawChart();paintList();
}
async function doAct(act,r,tk){
  if(BUSY)return;const a=S.selected;if(!a)return;
  if(act==='remove'&&!confirm('Xoá tài khoản này khỏi danh sách? Xoá cả 2 bàn MD5 + Hũ và mất lịch sử.'))return;
  if(act==='stop_all'&&!confirm('Dừng hẳn cả 2 bàn?'))return;
  if(act==='stop'&&!confirm('Dừng hẳn bàn '+TBL[tk].s+'?'))return;
  BUSY=true;
  try{
    if(act==='start'||act==='start_all'){
      const list=act==='start'?[tk]:TK.filter(k=>!a.tables[k].alive);
      for(const k of list){
        const j=await api('start',{id:a.tables[k].id,cfg:Object.assign({},FM[k],FM.shared),reset:r==='1'});
        if(!j.ok){toast(TBL[k].s+': '+(j.loi||'Không bắt đầu được'));if(j.sai_tk){ADDING=true;PREFILL=a.username;FORMKEY=''}break}
      }
    }else{
      const id=(tk?a.tables[tk]:a.tables.lcmd5).id;
      const j=await api('action',{id,act});
      if(!j.ok)toast(j.loi||'Không thực hiện được');
      if(act==='remove'&&j.ok){lsRemAcc(a.username);SEL='';FORMKEY=''}
    }
  }finally{BUSY=false}
  await poll_now();
}
function paintList(){
  const L=$('#list'),a=window.__a;if(!L||!a)return;
  const tm=t=>new Date(t*1000).toLocaleTimeString('vi-VN',{hour:'2-digit',minute:'2-digit',second:'2-digit'});
  const tag=k=>`<i class="tg ${TBL[k].c}">${TBL[k].s}</i>`;
  let h='',n=0;
  if(TAB==='bets'){
    TK.forEach(k=>{const o=a.tables[k].open;if(o)h+=`<div class="it open">${tag(k)}<span class="ph">#${o.phien}</span><span>${o.virtual?'Theo dõi ảo':'Đang chờ kết quả'} · ${o.side==='TAI'?'Tài':'Xỉu'}</span><span class="am gold">${o.amount?fmt(o.amount):'—'}</span></div>`});
    const all=[];TK.forEach(k=>(a.tables[k].series||[]).forEach(p=>all.push(Object.assign({tb:k},p))));
    all.sort((x,y)=>(y.t-x.t)||(y.phien-x.phien));n=all.length;
    h+=all.slice(0,80).map(p=>`<div class="it">${tag(p.tb)}<span class="ph">#${p.phien}</span><span>${p.side==='TAI'?'Tài':'Xỉu'} ${fmt(p.amount)} → ${p.res==='TAI'?'Tài':'Xỉu'} ${p.win?'✅':'❌'}</span><span class="am ${p.pnl>=0?'up':'dn'}">${fmtS(p.pnl)}</span></div>`).join('');
    $('#actn').textContent=n?('Tổng '+n+' ván đã chấm'):'';
    L.innerHTML=h||'<div class="nothing">Chưa có ván nào. Ván đầu tiên sẽ hiện ở đây.</div>';
  }else{
    const all=[];TK.forEach(k=>(a.tables[k].logs||[]).forEach(e=>all.push(Object.assign({tb:k},e))));
    all.sort((x,y)=>y.t-x.t);$('#actn').textContent='';
    L.innerHTML=all.slice(0,100).map(e=>`<div class="lg ${e.kind}"><span class="tm">${tm(e.t)}</span>${tag(e.tb)}<span>${esc(e.msg)}</span></div>`).join('')||'<div class="nothing">Chưa có sự kiện nào.</div>';
  }
}

/* ── biểu đồ (canvas, không dùng thư viện): Tổng = gộp 2 bàn theo thời gian ── */
let HOVER=-1,PTS=[];
function bindChart(){
  const cv=$('#chart');
  cv.onmousemove=e=>{const r=cv.getBoundingClientRect();hover(e.clientX-r.left)};
  cv.ontouchmove=e=>{const r=cv.getBoundingClientRect();hover(e.touches[0].clientX-r.left)};
  cv.onmouseleave=()=>{HOVER=-1;$('#tip').style.display='none';drawChart()};
  if(window.ResizeObserver)new ResizeObserver(()=>drawChart()).observe($('#chartwrap'));
}
function chartData(a){
  const T=a.tables,mk=k=>(T[k].series||[]).map(p=>Object.assign({tb:k},p));
  let arr,base,ghost=false;
  if(SRC==='all'){
    const all=mk('lcmd5').concat(mk('lchu')).sort((x,y)=>(x.t-y.t)||(x.phien-y.phien));
    const last={};TK.forEach(k=>{const f=(T[k].series||[])[0];last[k]=f?(f.net-f.pnl):0});
    arr=all.map((p,i)=>{last[p.tb]=p.net;return Object.assign({},p,{r:i+1,v:MODE==='net'?last.lcmd5+last.lchu:p.bal,g1:last.lcmd5,g2:last.lchu,tot:last.lcmd5+last.lchu})});
    base=MODE==='net'?0:(a.start_bal||0);ghost=MODE==='net';
  }else{
    arr=mk(SRC).map(p=>Object.assign({},p,{v:MODE==='net'?p.net:p.bal,tot:p.net}));
    base=MODE==='net'?0:(T[SRC].start_bal||0);
  }
  arr.unshift({r:0,v:base,g1:0,g2:0,tot:0});
  if(RANGE>0&&arr.length>RANGE+1)arr=arr.slice(-(RANGE+1));
  return{pts:arr,base,ghost};
}
function hover(x){
  if(!PTS.length)return;let best=0,bd=1e9;
  PTS.forEach((p,i)=>{const d=Math.abs(p.x-x);if(d<bd){bd=d;best=i}});
  HOVER=best;drawChart();
  const p=PTS[best],t=$('#tip');if(!p.d.phien){t.style.display='none';return}
  const q=p.d;
  t.innerHTML=`<b>${q.tb?TBL[q.tb].s+' · ':''}#${q.phien}</b>${q.side==='TAI'?'Tài':'Xỉu'} ${fmt(q.amount)} → ${q.res==='TAI'?'Tài':'Xỉu'} ${q.win?'✅':'❌'}<br>Ván này <span class="${q.pnl>=0?'up':'dn'}">${fmtS(q.pnl)}</span><br>Lãi/lỗ <span class="${q.tot>=0?'up':'dn'}">${fmtS(q.tot)}</span> · Dư ${fmt(q.bal)}`;
  t.style.display='block';const w=$('#chartwrap').clientWidth;t.style.left=Math.min(Math.max(p.x-80,4),w-190)+'px';t.style.top='6px';
}
function drawChart(){
  const cv=$('#chart'),a=window.__a;if(!cv||!a)return;const wrap=$('#chartwrap');
  const W=wrap.clientWidth,H=wrap.clientHeight,dpr=window.devicePixelRatio||1;if(!W||!H)return;
  cv.width=W*dpr;cv.height=H*dpr;const g=cv.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,W,H);
  const D=chartData(a),pts=D.pts,base=D.base;
  $('#chartempty').hidden=pts.length>1;
  const vals=pts.map(p=>p.v).concat([base]);
  if(D.ghost)pts.forEach(p=>{vals.push(p.g1,p.g2)});
  let lo=Math.min.apply(null,vals),hi=Math.max.apply(null,vals);if(lo===hi){lo-=1;hi+=1}
  const pad=(hi-lo)*.12;lo-=pad;hi+=pad;
  const step=niceStep((hi-lo)/4);lo=Math.floor(lo/step)*step;hi=Math.ceil(hi/step)*step;
  const L=8,R=60,T=14,B=24,cw=W-L-R,ch=H-T-B;
  const X=i=>L+(pts.length<2?cw/2:i*cw/(pts.length-1)),Y=v=>T+(hi-v)/(hi-lo)*ch;
  g.font='11.5px "Be Vietnam Pro",system-ui,sans-serif';g.textBaseline='middle';
  g.strokeStyle='rgba(140,160,210,.14)';g.fillStyle='#7c8bad';g.lineWidth=1;
  for(let v=lo;v<=hi+step/2;v+=step){const y=Y(v);g.beginPath();g.moveTo(L,y);g.lineTo(W-R,y);g.stroke();g.textAlign='left';g.fillText((v>0&&MODE==='net'?'+':'')+shortN(v),W-R+8,y)}
  const zy=Y(base);g.save();g.setLineDash([5,5]);g.strokeStyle='rgba(232,238,251,.38)';g.beginPath();g.moveTo(L,zy);g.lineTo(W-R,zy);g.stroke();g.restore();
  g.textAlign='center';g.fillStyle='#7c8bad';g.textBaseline='alphabetic';
  if(pts.length>1){g.fillText('ván '+pts[1].r,L+16,H-7);g.fillText('ván '+pts[pts.length-1].r,W-R-18,H-7)}
  PTS=pts.map((p,i)=>({x:X(i),y:Y(p.v),d:p}));
  if(pts.length<2)return;
  const path=(f)=>{g.beginPath();pts.forEach((p,i)=>{const y=Y(f(p));i?g.lineTo(X(i),y):g.moveTo(X(i),y)})};
  if(D.ghost){[['g1','#4cc9ff'],['g2','#ffb020']].forEach(z=>{path(p=>p[z[0]]);g.strokeStyle=z[1];g.globalAlpha=.85;g.lineWidth=1.6;g.lineJoin='round';g.stroke();g.globalAlpha=1})}
  const area=(top,c0,c1,line)=>{
    g.save();g.beginPath();if(top)g.rect(0,0,W,zy);else g.rect(0,zy,W,H-zy);g.clip();
    const gr=g.createLinearGradient(0,top?T:zy,0,top?zy:T+ch);gr.addColorStop(0,c0);gr.addColorStop(1,c1);
    path(p=>p.v);g.lineTo(X(pts.length-1),zy);g.lineTo(X(0),zy);g.closePath();g.fillStyle=gr;g.fill();
    path(p=>p.v);g.shadowColor=line;g.shadowBlur=14;g.strokeStyle=line;g.lineWidth=2.6;g.lineJoin='round';g.stroke();g.restore()};
  area(true,'rgba(61,220,151,.38)','rgba(61,220,151,0)','#3ddc97');
  area(false,'rgba(255,93,115,0)','rgba(255,93,115,.38)','#ff5d73');
  /* mốc rút tiền */
  const r0=pts[1]?pts[1].r:0;
  TK.forEach(k=>(a.tables[k].logs||[]).filter(e=>e.kind==='wd'&&e.ok===true).forEach(e=>{
    const idx=pts.findIndex(p=>p.r>=e.r&&p.r>0);const i=idx<0?pts.length-1:idx;if(e.r<r0&&RANGE>0&&SRC!=='all')return;
    const p=PTS[i];g.save();g.translate(p.x,p.y);g.rotate(Math.PI/4);g.fillStyle='#ffd166';g.shadowColor='#ffd166';g.shadowBlur=12;g.fillRect(-5.5,-5.5,11,11);g.restore()}));
  const last=PTS[PTS.length-1],lc=pts[pts.length-1].v>=base?'#3ddc97':'#ff5d73';
  g.beginPath();g.arc(last.x,last.y,4.8,0,7);g.shadowColor=lc;g.shadowBlur=18;g.fillStyle=lc;g.fill();g.shadowBlur=0;
  if(HOVER>=0&&PTS[HOVER]){const p=PTS[HOVER];g.strokeStyle='rgba(232,238,251,.4)';g.lineWidth=1;g.beginPath();g.moveTo(p.x,T);g.lineTo(p.x,T+ch);g.stroke();g.beginPath();g.arc(p.x,p.y,5,0,7);g.fillStyle='#e8eefb';g.fill()}
}
function niceStep(r){const e=Math.pow(10,Math.floor(Math.log10(r)));const f=r/e;return(f<=1.5?1:f<=3?2:f<=7?5:10)*e}
function shortN(v){const a=Math.abs(v);if(a>=1e6)return(v/1e6).toFixed(a>=1e7?0:1)+'M';if(a>=1e3)return(v/1e3).toFixed(a>=1e4?0:1)+'k';return Math.round(v)}
</script>
</body>
</html>"""


AB_SHELL = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<title>Auto cược LC79</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=Unbounded:wght@500;600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;color:#e8eefb;font:15px/1.5 'Be Vietnam Pro',system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased;
  background:radial-gradient(620px 420px at 10% -4%,rgba(76,201,255,.2),transparent 70%),radial-gradient(620px 420px at 94% 0%,rgba(255,176,32,.15),transparent 70%),radial-gradient(800px 480px at 50% 120%,rgba(182,144,255,.16),transparent 70%),#060a13}
#kg{min-height:100vh;display:grid;place-items:center;padding:24px}
.kbox{width:100%;max-width:410px;border:1.5px solid transparent;border-radius:26px;padding:34px 28px 30px;text-align:center;background:linear-gradient(#0f1729,#0b1222) padding-box,linear-gradient(120deg,#4cc9ff,#b690ff 55%,#ffb020) border-box;box-shadow:0 30px 90px -30px rgba(182,144,255,.5)}
.kmark{width:64px;height:64px;margin:0 auto 14px;display:block}
.kbox h2{margin:0 0 6px;font-size:26px;font-weight:800;letter-spacing:-.01em}
.kbox p{margin:0 0 22px;color:#8c9aba;font-size:14px}
.kbox input{width:100%;height:50px;padding:0 16px;border-radius:14px;border:1px solid #34476f;background:#060a13;color:#e8eefb;font:inherit;font-size:16px;margin-bottom:13px}
.kbox input:focus{outline:0;border-color:#4cc9ff;box-shadow:0 0 0 3px rgba(76,201,255,.2)}
.kbox button{width:100%;height:50px;border:0;border-radius:14px;background:linear-gradient(110deg,#4cc9ff,#3ddc97 55%,#ffb020);color:#04121a;font:inherit;font-weight:800;font-size:15px;cursor:pointer;box-shadow:0 12px 32px -10px rgba(61,220,151,.6)}
.kbox button:disabled{opacity:.6;cursor:wait}
#kmsg{margin:12px 0 0!important;color:#ff5d73!important;min-height:20px;font-weight:600}
</style></head><body>
<div id="kg"><div class="kbox">
  <svg class="kmark" viewBox="0 0 44 44" aria-hidden="true"><rect x="2" y="9" width="27" height="27" rx="8" fill="#0f1729" stroke="#4cc9ff" stroke-width="2.2"/><circle cx="10" cy="17" r="2.4" fill="#4cc9ff"/><circle cx="21" cy="28" r="2.4" fill="#4cc9ff"/><circle cx="15.5" cy="22.5" r="2.4" fill="#4cc9ff"/><rect x="15" y="4" width="27" height="27" rx="8" fill="#0f1729" stroke="#ffb020" stroke-width="2.2"/><circle cx="23" cy="12" r="2.4" fill="#ffb020"/><circle cx="34" cy="23" r="2.4" fill="#ffb020"/><circle cx="23" cy="23" r="2.4" fill="#ffb020"/><circle cx="34" cy="12" r="2.4" fill="#ffb020"/></svg>
  <h2>Auto cược LC79</h2>
  <p>Nhập key auto cược LC để mở công cụ</p>
  <input id="kin" type="password" placeholder="Key auto cược LC" autocomplete="off" autocapitalize="characters" spellcheck="false">
  <button id="kgo" type="button">Vào</button>
  <p id="kmsg"></p>
</div></div>
<script>
/*__HWID_JS__*/
const ABK_LS='ablc_key';
let ABKEY='';
function ABK_BAD(m){try{localStorage.removeItem(ABK_LS)}catch(e){}try{sessionStorage.setItem('ablc_msg',m||'Key không hợp lệ hoặc đã hết hạn')}catch(e){}location.reload()}
function ABK_OUT(){try{localStorage.removeItem(ABK_LS)}catch(e){}location.reload()}
async function _kunlock(key){
  const r=await fetch('/tool/autocuoc/ui',{cache:'no-store',headers:Object.assign({'X-User-Key':key},HWID_HDR)});
  if(r.status===404){document.body.innerHTML='';return{fatal:true}}
  let j={};try{j=await r.json()}catch(e){}
  if(!r.ok||!j.ok)return{ok:false,loi:j.loi||('Lỗi '+r.status)};
  return{ok:true,ui:j};
}
function _kmount(ui,key){
  ABKEY=key;
  try{localStorage.setItem(ABK_LS,key)}catch(e){}
  const st=document.createElement('style');st.textContent=ui.css;document.head.appendChild(st);
  document.getElementById('kg').remove();
  document.body.insertAdjacentHTML('beforeend',ui.body);
  const sc=document.createElement('script');sc.textContent=ui.js;document.body.appendChild(sc);
}
async function _kgo(key,silent){
  const m=document.getElementById('kmsg'),b=document.getElementById('kgo');
  key=String(key||'').trim();
  if(!key){m.textContent='Nhập key để vào';return}
  b.disabled=true;b.textContent='Đang kiểm tra…';m.textContent='';
  try{
    const o=await _kunlock(key);
    if(o.fatal)return;
    if(o.ok){_kmount(o.ui,key);return}
    if(silent){try{localStorage.removeItem(ABK_LS)}catch(e){}}
    m.textContent=o.loi;
  }catch(e){m.textContent='Không kết nối được server…'}
  b.disabled=false;b.textContent='Vào';
}
document.getElementById('kgo').onclick=()=>_kgo(document.getElementById('kin').value,false);
document.getElementById('kin').onkeydown=e=>{if(e.key==='Enter')_kgo(e.target.value,false)};
(function(){
  let msg='',saved='';
  try{msg=sessionStorage.getItem('ablc_msg')||'';sessionStorage.removeItem('ablc_msg')}catch(e){}
  try{saved=localStorage.getItem(ABK_LS)||''}catch(e){}
  if(msg)document.getElementById('kmsg').textContent=msg;
  if(saved&&!msg){document.getElementById('kin').value=saved;_kgo(saved,true)}
})();
</script></body></html>"""


def _ab_split_ui():
    """Tách AB_HTML thành css / body / js — gửi qua /tool/autocuoc/ui SAU KHI key đúng (trang /tool/autocuoc không chứa giao diện)."""
    h = AB_HTML
    css = re.search(r"<style>(.*?)</style>", h, re.S).group(1)
    i = h.index("<body>") + len("<body>")
    j = h.index("<script>", i)
    body = re.sub(r'<div id="gate">.*?</p></div></div>', "", h[i:j], count=1, flags=re.S)
    js = h[j + len("<script>"):h.rindex("</script>")].replace("/*__HWID_JS__*/", "")
    return {"css": css, "body": body, "js": js}


AB_UI = _ab_split_ui()


@app.route("/")
def index():
    abort(404)                                           # gốc không lộ gì (healthcheck dùng /health)


def _sec_report():
    w = []
    if not os.environ.get("SUNVIW_MAIN_PASS"):
        w.append("SUNVIW_MAIN_PASS CHUA DAT -> dang dung mat khau TAM ngau nhien (xem dong [SEC] o tren). Dat SUNVIW_MAIN_PASS (>= 16 ky tu)")
    elif len(os.environ.get("SUNVIW_MAIN_PASS", "")) < 16:
        w.append("SUNVIW_MAIN_PASS qua ngan (< 16 ky tu)")
    if AB_SAVE_PW and not _ab_fernet():
        w.append("AUTOBET_SAVE_PW=1 nhung thieu SUNVIW_SECRET (>= 24 ky tu) hoac thu vien cryptography -> mat khau LC79 se KHONG duoc luu xuong dia")
    if SUNWIN_ENABLED:
        _miss = [k for k in ("SUNWIN_WS_URL", "SUNWIN_INFO", "SUNWIN_SIGNATURE", "SUNWIN_REFRESH_TOKEN") if not os.environ.get(k)]
        if _miss:
            w.append("Sun.Win: chua dat " + " / ".join(_miss) + " -> token / tai khoan Sun.Win dang nam trong code (nen chuyen sang Railway Variables)")
    if not (os.environ.get("LC_MD5_API_URL") or os.environ.get("TELE68_API_URL")) or not os.environ.get("LC_HU_API_URL"):
        w.append("LC_MD5_API_URL / LC_HU_API_URL chua dat -> URL (kem token at=) dang nam trong code")
    if not os.environ.get("BV_MD5_API_URL") or not os.environ.get("BV_HU_API_URL"):
        w.append("BV_MD5_API_URL / BV_HU_API_URL chua dat -> URL BetVip (kem token at=) dang nam trong code")
    if not (os.environ.get("MX_ACCESS_TOKEN") or (os.environ.get("MX_MD5_API_URL") and os.environ.get("MX_HU_API_URL"))):
        w.append("MX_ACCESS_TOKEN chua dat -> access_token Max789 dang nam trong code")
    if not os.environ.get("AUTOBET_AT_TOKENS"):
        w.append("AUTOBET_AT_TOKENS chua dat -> token at dang nam trong code")
    if not BOT_ENABLED:
        w.append("SUNVIW_BOT_SECRET chua dat (>= 24 ky tu) -> bot Telegram KHONG mua key / lay gia duoc (moi duong bot = 404). Dat cung gia tri o Railway Variables va config.env cua bot")
    elif not BOT_IPS:
        w.append("SUNVIW_BOT_IPS chua dat -> bot API chi dua vao chu ky HMAC (da du an toan). Neu VPS cua bot co IP co dinh, dat SUNVIW_BOT_IPS=<ip> de them 1 lop khoa")
    if not AB_SERVE_UI and not AB_ALLOWED_ORIGINS:
        w.append("AUTOBET_SERVE_UI=0 nhung AUTOBET_UI_URL va AUTOBET_ALLOWED_ORIGINS deu trong -> file autocuoc.html KHONG goi duoc API (dat AUTOBET_UI_URL hoac AUTOBET_ALLOWED_ORIGINS=https://panel-cua-ban)")
    if "*" in AB_ALLOWED_ORIGINS:
        w.append("AUTOBET_ALLOWED_ORIGINS=* -> moi trang web deu goi cheo duoc API auto cuoc (van can key + HWID) · nen ghi dung origin cua panel")
    if IP_TRUST_PROXY and not IP_HEADER:
        w.append(f"IP client lay tu X-Forwarded-For, phan tu thu {IP_PROXY_HOPS} tinh tu cuoi (SUNVIW_PROXY_HOPS). Neu nhieu nguoi bi tinh CHUNG 1 IP (khoa nham) thi tang SUNVIW_PROXY_HOPS hoac dat SUNVIW_IP_HEADER")
    if not DEV_TOKEN_STRICT:
        w.append("SUNVIW_DEV_TOKEN_STRICT=0: thiet bi panel da duyet tu truoc se tu gan token o lan mo panel dau tien. Sau khi moi may da mo panel 1 lan, dat =1")
    for x in w:
        print("[SEC] " + x, file=sys.stderr)


def _security_selfcheck():
    """Chạy 1 lần lúc khởi động (sau khi mọi route đã đăng ký). Trả danh sách vấn đề (rỗng = ổn):
       · route /api/predict* chưa có trong bảng OFFSRV_PATH_TABLE (không tắt server riêng được) hoặc chưa nằm trong cổng key -> TỰ VÁ vào cổng key (bắt buộc key) rồi báo.
       · endpoint trong bảng nhưng không có route / thiếu ở cổng key / thiếu _view_guard."""
    probs = []
    rules = {r.rule: r for r in app.url_map.iter_rules()}
    for p in sorted(rules):
        if p.startswith("/api/predict"):
            if p not in OFFSRV_PATH_TABLE:
                probs.append(f"route {p} giong endpoint du doan nhung CHUA co trong OFFSRV_PATH_TABLE -> chua tat server rieng duoc (da tu dua vao cong key)")
            if p not in _GATED_EXACT:
                _GATED_EXACT.add(p)
                probs.append(f"route {p} chua nam trong _GATED_EXACT -> da tu them vao cong key")
    for p, tk in OFFSRV_PATH_TABLE.items():
        if p not in rules:
            probs.append(f"OFFSRV_PATH_TABLE co {p} nhung khong co route")
            continue
        if p not in _GATED_EXACT:
            _GATED_EXACT.add(p)
            probs.append(f"{p} chua nam trong _GATED_EXACT -> da tu them vao cong key")
        if tk != "sun" and tk not in HIT_TABLES:
            probs.append(f"{p} tro toi ban '{tk}' khong ton tai")
    for fn in (api_predict, api_predict_hit_thuong, api_predict_hit_md5, api_predict_lc_md5, api_predict_lc_hu, api_predict_bv_md5, api_predict_bv_hu, api_predict_mx_md5, api_predict_mx_hu):
        try:
            if "_view_guard" not in fn.__code__.co_names and "_hit_predict" not in fn.__code__.co_names:
                probs.append(f"view {fn.__name__} khong goi _view_guard")
        except Exception:  # noqa: BLE001
            pass
    if "_view_guard" not in _hit_predict.__code__.co_names:
        probs.append("_hit_predict khong goi _view_guard")
    for x in probs:
        print("[SEC] LOI CONG: " + x, file=sys.stderr)
    return probs


_SELFCHECK = _security_selfcheck()
_sec_report()

# Chạy dưới gunicorn (Railway) thì main() không được gọi -> bật poller ngay khi import.
if __name__ != "__main__":
    ensure_poller()


def main():
    global POLL_SEC, FLIP_FINAL, WR_FLIP_WEIGHT, HIT_ENABLED
    global AF_ENABLED, AF_FLIP_LOW, AF_FLIP_HIGH, AF_MIN_GAMES, AF_MODE_WINDOW, AF_MODE_BELOW, AF_FLIP_FINAL, AF_FLIP_FINAL_CT, AF_FLIP_FINAL_CAO, AF_FLIP_FINAL_THAP, AF_FLIP_FINAL_ALL, AF_MODE_FLIP
    global AF_FLIP_BAND, AF_FLIP_LOW_MIN, AF_FLIP_LOW_MAX, AF_FLIP_HIGH_MIN, AF_FLIP_HIGH_MAX
    global AF_GROUP_FLIPPED_ONLY, AF_GROUP_NEED_MAJORITY, AF_SWITCH, AF_SWITCH_NEED, AF_SWITCH_LEAD, AF_SWITCH_PRIO
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="SUNVIW - API JSON (SUN + HITCLUB: 13 logic chuoi/xuc xac/tong/so phien · key theo game)")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 5000)))
    ap.add_argument("--upstream", default=None, help=argparse.SUPPRESS)      # cờ CŨ: SUN không còn gọi API ngoài -> chỉ nhận để lệnh khởi động cũ không báo lỗi, bỏ qua giá trị
    ap.add_argument("--poll", type=float, default=POLL_SEC, help="chu ky lay phien moi tu bo dem WebSocket Sun.Win (giay)")
    ap.add_argument("--no-hit", action="store_true", help="TAT ca 2 ban HITCLUB (tx thuong + tx md5)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--flip", action="store_true", help="BẬT bẻ final (đảo TÀI<->XỈU)")
    g.add_argument("--no-flip", action="store_true", help="TẮT bẻ final (giữ nguyên final của các logic đang dùng)")
    wg = ap.add_mutually_exclusive_group()
    wg.add_argument("--wr-flip", action="store_true", help="BẬT flip trọng số WR của SUN (ván CŨ nhất nặng nhất -> giảm dần tới ván MỚI nhất)")
    wg.add_argument("--no-wr-flip", action="store_true", help="TẮT flip trọng số WR của SUN (ván mới nhất nặng nhất)")
    ag = ap.add_mutually_exclusive_group()
    ag.add_argument("--af", action="store_true", help="BẬT AF (auto-flip + CAO/THẤP + bẻ theo WR chế độ) cho SUN")
    ag.add_argument("--no-af", action="store_true", help="TẮT AF, quay về cách chốt cũ của SUN")
    ap.add_argument("--af-low", type=float, default=None, help="AF: WR logic dưới mức này (%%) -> bẻ logic (mặc định AF_FLIP_LOW_DEFAULT)")
    ap.add_argument("--af-high", type=float, default=None, help="AF: WR logic trên mức này (%%) -> bẻ logic (mặc định AF_FLIP_HIGH_DEFAULT)")
    bg = ap.add_mutually_exclusive_group()
    bg.add_argument("--af-band", action="store_true", help="BẬT giới hạn vùng bẻ logic của AF (chỉ bẻ khi WR trong vùng thấp / cao)")
    bg.add_argument("--af-no-band", action="store_true", help="TẮT giới hạn vùng bẻ (quay về ngưỡng --af-low / --af-high như cũ)")
    gfg = ap.add_mutually_exclusive_group()
    gfg.add_argument("--af-group-flipped", action="store_true", help="BẬT: chỉ logic ĐÃ BỊ BẺ mới vào nhóm CAO/THẤP (logic không bẻ mặc định ALL)")
    gfg.add_argument("--af-no-group-flipped", action="store_true", help="TẮT: mọi logic đều được chia nhóm CAO/THẤP như bản trước")
    gmg = ap.add_mutually_exclusive_group()
    gmg.add_argument("--af-group-majority", action="store_true", help="BẬT: nhóm CAO/THẤP phải có >= đa số toàn bộ logic, không thì dùng ALL")
    gmg.add_argument("--af-no-group-majority", action="store_true", help="TẮT: nhóm đông hơn luôn được chọn dù ít logic")
    swg = ap.add_mutually_exclusive_group()
    swg.add_argument("--af-switch", action="store_true", help="BẬT: đổi chế độ ALL/CAO/THẤP chỉ cần --af-switch-need phiếu (mặc định 6/13) thay vì đa số 7/13")
    swg.add_argument("--af-no-switch", action="store_true", help="TẮT: quay về cách gốc (nhóm đông hơn thắng, nhóm CAO/THẤP cần đa số 7/13)")
    ap.add_argument("--af-switch-need", type=int, default=None, help="AF: số phiếu (trên tổng số logic) để đổi sang chế độ khác (mặc định AF_SWITCH_NEED_DEFAULT = 6)")
    slg = ap.add_mutually_exclusive_group()
    slg.add_argument("--af-switch-lead", action="store_true", help="êm hơn: chế độ mới còn phải DẪN ĐẦU duy nhất (nhiều phiếu hơn cả chế độ đang chạy) mới đổi")
    slg.add_argument("--af-no-switch-lead", action="store_true", help="chỉ cần chế độ khác đủ --af-switch-need phiếu là đổi, kể cả khi chế độ đang chạy nhiều phiếu hơn (mặc định)")
    spg = ap.add_mutually_exclusive_group()
    spg.add_argument("--af-switch-prio", action="store_true", help="BẬT: 2 chế độ còn lại cùng đủ phiếu đổi -> ưu tiên theo chế độ ván trước (ALL->CAO · CAO->ALL · THẤP->CAO) (mặc định)")
    spg.add_argument("--af-no-switch-prio", action="store_true", help="TẮT: 2 chế độ cùng đủ phiếu -> lấy chế độ nhiều phiếu hơn, bằng nhau giữ chế độ hiện tại")
    ap.add_argument("--af-low-min", type=float, default=None, help="AF vùng bẻ THẤP: WR tối thiểu (%%) mới bẻ (mặc định 32)")
    ap.add_argument("--af-low-max", type=float, default=None, help="AF vùng bẻ THẤP: WR tối đa (%%) mới bẻ (mặc định 40)")
    ap.add_argument("--af-high-min", type=float, default=None, help="AF vùng bẻ CAO: WR tối thiểu (%%) mới bẻ (mặc định 60)")
    ap.add_argument("--af-high-max", type=float, default=None, help="AF vùng bẻ CAO: WR tối đa (%%) mới bẻ (mặc định 68)")
    ap.add_argument("--af-min", type=int, default=None, help="AF: số ván đã chấm tối thiểu mới bẻ logic / chia nhóm (mặc định AF_MIN_GAMES_DEFAULT)")
    ap.add_argument("--af-mode-window", type=int, default=None, help="AF: số ván gần nhất của mỗi chế độ để tính WR chế độ (mặc định AF_MODE_WINDOW_DEFAULT)")
    ap.add_argument("--af-mode-below", type=float, default=None, help="AF: WR chế độ dưới mức này (%%) -> bẻ final (mặc định AF_MODE_BELOW_DEFAULT)")
    amg = ap.add_mutually_exclusive_group()
    amg.add_argument("--af-mode-flip", action="store_true", help="BẬT bước 3 của AF: bẻ final theo WR chế độ (mặc định TẮT)")
    amg.add_argument("--af-no-mode-flip", action="store_true", help="TẮT bước 3 của AF: không bẻ final theo WR chế độ")
    afg = ap.add_mutually_exclusive_group()
    afg.add_argument("--af-flip", action="store_true", help="BẺ riêng kết quả AF (đảo TÀI<->XỈU)")
    afg.add_argument("--af-no-flip", action="store_true", help="TẮT bẻ riêng kết quả AF")
    afc = ap.add_mutually_exclusive_group()
    afc.add_argument("--af-flip-ct", action="store_true", help="CHỈ bẻ final của AF khi chế độ CAO/THẤP (chế độ ALL giữ nguyên)")
    afc.add_argument("--af-no-flip-ct", action="store_true", help="TẮT bẻ final riêng cho chế độ CAO/THẤP")
    afcao = ap.add_mutually_exclusive_group()
    afcao.add_argument("--af-flip-cao", action="store_true", help="CHỈ bẻ final của AF khi chế độ CAO (THẤP + ALL giữ nguyên)")
    afcao.add_argument("--af-no-flip-cao", action="store_true", help="TẮT bẻ final riêng cho chế độ CAO")
    afthap = ap.add_mutually_exclusive_group()
    afthap.add_argument("--af-flip-thap", action="store_true", help="CHỈ bẻ final của AF khi chế độ THẤP (CAO + ALL giữ nguyên)")
    afthap.add_argument("--af-no-flip-thap", action="store_true", help="TẮT bẻ final riêng cho chế độ THẤP")
    afa = ap.add_mutually_exclusive_group()
    afa.add_argument("--af-flip-all", action="store_true", help="CHỈ bẻ final của AF khi chế độ ALL (CAO/THẤP giữ nguyên)")
    afa.add_argument("--af-no-flip-all", action="store_true", help="TẮT bẻ final riêng cho chế độ ALL")
    a = ap.parse_args()
    POLL_SEC = a.poll
    if a.upstream:
        print("[SUN] --upstream da bo (SUN lay du lieu truc tiep tu WebSocket Sun.Win) -> bo qua", file=sys.stderr)
    if a.no_hit:
        HIT_ENABLED = False
    if a.af:
        AF_ENABLED = True
    elif a.no_af:
        AF_ENABLED = False
    if a.af_low is not None:
        AF_FLIP_LOW = a.af_low
    if a.af_high is not None:
        AF_FLIP_HIGH = a.af_high
    if a.af_band:
        AF_FLIP_BAND = True
    elif a.af_no_band:
        AF_FLIP_BAND = False
    if a.af_group_flipped:
        AF_GROUP_FLIPPED_ONLY = True
    elif a.af_no_group_flipped:
        AF_GROUP_FLIPPED_ONLY = False
    if a.af_group_majority:
        AF_GROUP_NEED_MAJORITY = True
    elif a.af_no_group_majority:
        AF_GROUP_NEED_MAJORITY = False
    if a.af_switch:
        AF_SWITCH = True
    elif a.af_no_switch:
        AF_SWITCH = False
    if a.af_switch_need is not None:
        AF_SWITCH_NEED = a.af_switch_need
    if a.af_switch_prio:
        AF_SWITCH_PRIO = True
    elif a.af_no_switch_prio:
        AF_SWITCH_PRIO = False
    if a.af_switch_lead:
        AF_SWITCH_LEAD = True
    elif a.af_no_switch_lead:
        AF_SWITCH_LEAD = False
    if a.af_low_min is not None:
        AF_FLIP_LOW_MIN = a.af_low_min
    if a.af_low_max is not None:
        AF_FLIP_LOW_MAX = a.af_low_max
    if a.af_high_min is not None:
        AF_FLIP_HIGH_MIN = a.af_high_min
    if a.af_high_max is not None:
        AF_FLIP_HIGH_MAX = a.af_high_max
    if a.af_min is not None:
        AF_MIN_GAMES = a.af_min
    if a.af_mode_window is not None:
        AF_MODE_WINDOW = a.af_mode_window
    if a.af_mode_below is not None:
        AF_MODE_BELOW = a.af_mode_below
    if a.af_mode_flip:
        AF_MODE_FLIP = True
    elif a.af_no_mode_flip:
        AF_MODE_FLIP = False
    if a.af_flip:
        AF_FLIP_FINAL = True
    elif a.af_no_flip:
        AF_FLIP_FINAL = False
    if a.af_flip_ct:
        AF_FLIP_FINAL_CT = True
    elif a.af_no_flip_ct:
        AF_FLIP_FINAL_CT = False
    if a.af_flip_cao:
        AF_FLIP_FINAL_CAO = True
    elif a.af_no_flip_cao:
        AF_FLIP_FINAL_CAO = False
    if a.af_flip_thap:
        AF_FLIP_FINAL_THAP = True
    elif a.af_no_flip_thap:
        AF_FLIP_FINAL_THAP = False
    if a.af_flip_all:
        AF_FLIP_FINAL_ALL = True
    elif a.af_no_flip_all:
        AF_FLIP_FINAL_ALL = False
    af_apply_limits()                              # chuẩn hoá tham số AF
    if a.flip:
        FLIP_FINAL = True
    elif a.no_flip:
        FLIP_FINAL = False
    if a.wr_flip:
        WR_FLIP_WEIGHT = True
    elif a.no_wr_flip:
        WR_FLIP_WEIGHT = False
    ensure_poller()
    if DATA_PERSISTENT:
        print(f"DATA        ->  {DATA_DIR} (BEN · khoi dong lan thu {BOOT_INFO.get('count')} · lan dau {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(BOOT_INFO.get('first') or 0))})")
    else:
        print("!" * 100)
        print(f"!! DATA        ->  {DATA_DIR} KHONG BEN: dang chay tren Railway ma CHUA gan Volume -> key, lich su game, thiet bi duoc duyet se MAT sau moi lan deploy / restart.")
        print("!!                 Cach sua: Railway -> service -> Settings -> Volumes -> New Volume -> Mount path /data -> redeploy. Code tu nhan (RAILWAY_VOLUME_MOUNT_PATH).")
        print("!" * 100)
    print(f"KEY HAN     ->  {'tinh tu LAN DUNG DAU TIEN (kich hoat)' if KEY_START_ON_ACTIVATE else 'tinh tu luc TAO key (kieu cu)'} · key cu tao truoc do giu nguyen han")
    print(f"SUNVIW API  ->  http://{a.host}:{a.port}/api/predict")
    _sf = SUN_FEED.status()
    print(f"SUN nguon   ->  WebSocket Sun.Win truc tiep (khong qua API ngoai) · {'BAT' if SUNWIN_ENABLED else 'TAT'} · thu vien websocket-client {'CO' if _sf['thu_vien_ws'] else ('THIEU (pip install websocket-client)' if SUNWIN_ENABLED else '-')} · auto-login {'BAT' if SUNWIN_AUTO_LOGIN else 'TAT'} · file phien {SUNWIN_SESSION_FILE}")
    print(f"be final SUN ->  {'BAT' if FLIP_FINAL else 'TAT'}  (chi ap cho van quay ve cach cu; van do AF chot khong bi be)")
    print(f"IP          ->  theo doi {'BAT' if IP_TRACK_ENABLED else 'TAT'} · dang dung = co request trong {IP_ACTIVE_SEC}s · tin proxy {'BAT' if IP_TRUST_PROXY else 'TAT'} · admin key {'CO' if IP_ADMIN_KEY else 'KHONG (ai mo panel cung thay danh sach IP)'} · file {IP_PATH}")
    _be_logic = (f"chi be khi WR trong {AF_FLIP_LOW_MIN:g}-{AF_FLIP_LOW_MAX:g}% hoac {AF_FLIP_HIGH_MIN:g}-{AF_FLIP_HIGH_MAX:g}% (ngoai vung khong be)" if AF_FLIP_BAND
                 else f"be logic WR < {AF_FLIP_LOW:g}% hoac > {AF_FLIP_HIGH:g}%")
    print(f"AF SUN      ->  {'BAT' if AF_ENABLED else 'TAT'} · {_be_logic} (toi thieu {AF_MIN_GAMES} van) · be che do {('BAT (CAO/THAP khi WR ' + str(AF_MODE_WINDOW) + ' van gan nhat cua che do < ' + format(AF_MODE_BELOW, 'g') + '%, can ' + str(AF_MODE_MIN) + ' van)') if AF_MODE_FLIP else 'TAT'} · be rieng AF {'BAT' if AF_FLIP_FINAL else 'TAT'}")
    print(f"AF nhom     ->  chi logic bi be vao nhom CAO/THAP {'BAT (logic khong be = ALL)' if AF_GROUP_FLIPPED_ONLY else 'TAT'} · nhom phai >= da so toan bo logic (n//2+1) {'BAT (ít hon -> dung ALL)' if AF_GROUP_NEED_MAJORITY else 'TAT'}")
    print(f"AF doi che do ->  {('BAT · chi can ' + str(AF_SWITCH_NEED) + ' phieu (tren tong so logic) de doi giua ALL / CAO / THAP, thay vi da so 7/13 · nho che do van truoc · 2 che do con lai cung du phieu: ' + ('uu tien theo van truoc (ALL->CAO · CAO->ALL · THAP->CAO)' if AF_SWITCH_PRIO else 'lay che do nhieu phieu hon')) if AF_SWITCH else 'TAT (cach goc: nhom dong hon thang, can da so 7/13)'}")
    print(f"be final AF ->  moi che do {'BAT' if AF_FLIP_FINAL else 'TAT'} · CAO+THAP gop {'BAT (ALL giu nguyen)' if AF_FLIP_FINAL_CT else 'TAT'} · chi CAO {'BAT' if AF_FLIP_FINAL_CAO else 'TAT'} · chi THAP {'BAT' if AF_FLIP_FINAL_THAP else 'TAT'} · chi ALL {'BAT (CAO/THAP giu nguyen)' if AF_FLIP_FINAL_ALL else 'TAT'}")
    print(f"xoa lich su ->  nut o panel {'BAT' if HIST_CLEAR_ENABLED else 'TAT'} · chi an lich su hien thi (khong dung toi logic / WR / AF) · file moc {HIST_CLEAR_PATH}")
    _off = offsrv_state()["off_list"]
    print(f"OFF SERVER  ->  {('DANG OFF: ' + ', '.join(_off) + ' (tool ngoai khong nhan duoc du doan cua cac ban nay, chi panel / admin nhan)') if _off else 'khong ban nao off'} · bat / tat TUNG BAN o tab 'Off server' trang /api/admin (chi admin chinh) · file {OFFSRV_PATH}")
    print(f"PANEL HTML  ->  thiet bi phai duoc admin chinh duyet (khong can key, vao ca Sun + Hit) · file {PANEL_DEV_PATH} · toi da {PANEL_MAX_PENDING_PER_IP} yeu cau cho duyet / IP")
    print(f"AUTO CUOC   ->  {'BAT' if AB_ENABLED else 'TAT'} · {AB_UI_URL if (AB_UI_URL and not AB_SERVE_UI) else f'http://{a.host}:{a.port}/tool/autocuoc'} · nguon du doan {' + '.join(AB_TABLE_KEYS)} · luu mat khau {'CO (AUTOBET_SAVE_PW=1)' if AB_SAVE_PW else 'KHONG (chi RAM)'} · file {AB_PATH}")
    print(f"DATA WIN     ->  luu toi da {HIST_KEEP} van / ban · SUN dung " + (f"DUNG {DATA_WIN} van gan nhat lam data (moi logic doc dung so van nay)" if DATA_WIN else "cua so rieng tung logic (DATA_WIN = 0)") + " (cac ban khac: xem dong tung ban ben duoi) · doi xong bam nut 'Tinh lai theo config' o panel")
    print(f"WR 100 phien ->  luu toi da {PERSIST_KEEP} van da cham · WR dung/sai xet {EVAL_WINDOW} van gan nhat")
    print(f"WR          ->  xet {WR_WINDOW} van gan nhat, trong so cao nhat x{WR_WEIGHT_NEWEST}, flip trong so {'BAT (cu nhat nang nhat)' if WR_FLIP_WEIGHT else 'TAT (moi nhat nang nhat)'}, trong so (cu -> moi): "
          + " · ".join(f"{w:.2f}" for w in wr_weights_full()))
    print(f"KEY/ADMIN   ->  trang admin /api/admin (1 o nhap key, tu nhan dien · moi key chi thuoc 1 game (sun | hit | lc79 | betvip, chon luc tao; key cu chua gan game = {KEY_LEGACY_GAME}) · moi key gan HWID thiet bi (nhieu thiet bi / key, admin chinh + admin phu deu chon duoc) · bat buoc HWID {'BAT' if HWID_REQUIRED else 'TAT'}) · mat khau admin chinh {'tu env SUNVIW_MAIN_PASS' if _ENV_MAIN_PASS else 'tu hash mac dinh trong code (nen dat SUNVIW_MAIN_PASS)'} · bat key cho API {'BAT' if KEY_GATE_API else 'TAT'} · file key {KEYS_PATH}")
    for _tb in HIT_TABLES.values():
        _c = _tb.cfg
        print(f"HITCLUB {_tb.label:<9} ->  {'BAT' if _tb.active else 'TAT'} · http://{a.host}:{a.port}/api/predict{_tb.key} · gid {_c.GID} · quet moi {_c.POLL_SEC:g}s · file {_tb.path} · "
              f"data {('DUNG ' + str(_c.DATA_WIN)) if _c.DATA_WIN else 'cua so rieng logic'} van (luu toi da {_c.HIST_KEEP}) · AF {'BAT' if _c.AF_ENABLED else 'TAT'} · WR xet {_c.WR_WINDOW} van · be final {'BAT' if _c.FLIP_FINAL else 'TAT'} · config RIENG (khoi CONFIG HITCLUB)")
    app.run(host=a.host, port=a.port, threaded=True)


if __name__ == "__main__":
    main()
