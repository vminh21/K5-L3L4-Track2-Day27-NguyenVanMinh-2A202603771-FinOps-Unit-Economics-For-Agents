# Lab 27 · Chi phí cho mỗi ticket AI giải quyết được

**Người thực hiện chính** · Nguyễn Văn Minh · MSSV 2A202603771

**Đã duyệt ngày 14/12/2026** · Tôi đã rà soát và duyệt toàn bộ nội dung 7 bài, các báo cáo kết quả và 3 phần mở rộng. Tôi chịu trách nhiệm về các kết luận và đề xuất trong bài nộp.

**Công cụ hỗ trợ** · Codex hỗ trợ viết mã, chạy thí nghiệm, đối chiếu số liệu và biên tập báo cáo.

## Kết luận chính

Tôi chọn **cascade Haiku → Sonnet ở ngưỡng 0,6** cho bài kiểm định. Đây là cấu hình duy nhất đạt cả năm điều kiện ở bài 7. Trong kịch bản bài 3 có phí chuyển người 1,50 USD/lượt, tôi chọn **gọi thẳng Sonnet**. Trên 1.000 ticket, Sonnet chỉ chuyển 17 ca cho người xử lý, còn cascade 0,6 chuyển 95 ca. Chênh lệch 117 USD tiền nhân sự vượt khoản tiết kiệm từ model.

## Bài 1 · Unit economics

[Sổ chi phí](cost_ledger.txt) · Mỗi cấu hình nhận 100 ticket. Các khoản tiền trong bảng tính bằng USD.

| Cấu hình | Mỗi call | Tổng tiền model | Công cụ | Chuyển người | Tổng | AI xử lý được | USD/ticket xử lý được |
|---|---:|---:|---:|---:|---:|---:|---:|
| A · Sonnet | 0,0100 | 3,00 | 0,20 | 12,00 | 15,20 | 92 | 0,1652 |
| B · Haiku | 0,0005 | 0,20 | 0,20 | 45,00 | 45,40 | 70 | 0,6486 |

1. **Một call Haiku chỉ tốn 1/20 giá Sonnet**, nhưng chi phí mỗi ticket xử lý được của B cao gấp **3,93 lần** A. Có 30 ticket của B cần người xử lý, chiếm 45/45,40 ≈ 99,1% tổng chi phí.
2. Gọi h là phí mỗi lượt chuyển người. Giải phương trình `(3,20 + 8h)/92 = (0,40 + 30h)/70` được **h ≈ 0,08509 USD**. Tại đó cả hai cùng tốn 0,04218 USD/ticket xử lý được. B rẻ hơn khi h thấp hơn mốc này.
3. Đếm request sẽ ghi nhận 400 lượt gọi của B so với 300 của A, dù B xử lý được ít hơn 22 ticket. Giá token cũng bỏ qua phí công cụ và lao động. Tôi theo dõi tổng chi phí của cả ca thành công lẫn thất bại, chia cho số ticket AI giải quyết đúng, kèm tỷ lệ giải quyết.

## Bài 2 · Visibility và attribution

1. Trong 10 log prod ngày 01/12/2026, **Acme** dẫn đầu [chi phí đã phân bổ](showback.md) với 0,1320 USD, chiếm 40,8% tổng chi phí 0,32375 USD. Lawfirm đứng thứ hai với 0,1160 USD. Khoản 0,0270 USD của `req-012` thiếu tenant. Nếu khoản này thuộc lawfirm, tổng của đội đó sẽ là 0,1430 USD và vượt Acme. Dữ liệu chỉ bao phủ một ngày nên không đủ để xếp hạng cả tháng.
2. Hai log thiếu tag bắt buộc là `req-007` thiếu user và `req-008` thiếu feature, chiếm 0,01875/0,32375 = **5,79%** chi phí. Gateway lấy user từ phiên xác thực hoặc định danh dịch vụ cho tác vụ nền, feature từ route và model sau định tuyến. Chỉ từ chối gọi model nếu sau bước này vẫn thiếu trường bắt buộc. Kiểm tra tenant riêng vì `req-012` vẫn đủ ba trường.
3. Tôi chọn **showback** để từng đội đối soát chi phí. Vì các đội chưa trực tiếp trả tiền, rủi ro là họ chậm xử lý phần vượt ngân sách. Tôi chọn gửi cảnh báo cho đội phụ trách và chỉ tính phí nội bộ khi mọi khoản chi đã có tenant, kể cả `req-012`.

## Bài 3 · Routing và đường Pareto

[11 ngưỡng](pareto.csv) · [So sánh hai mức phí nhân sự](cascade_compare.txt) · 1.000 ticket, seed 42.

1. **Chọn 0,6** với phí chuyển người bằng 0. Có 174 ticket lên Sonnet, 905 ticket được giải quyết, đạt 90,5% so với yêu cầu 90%. Ngưỡng 0,5 chỉ đạt 87,4%. Mỗi ticket giải quyết được tốn 0,00199430 USD so với 0,00818616 USD của Sonnet, giảm **75,64%**. Tổng chi giảm 77,57% vì hai cấu hình giải quyết được số ticket khác nhau.
2. Với phí 1,50 USD, ngưỡng tối ưu trong các cascade tăng lên **1,0**. So với ngưỡng 0,6, số ca cần người giảm từ 95 xuống 17, tiết kiệm 117 USD phí nhân sự. Tuy vậy, gọi thẳng Sonnet vẫn rẻ hơn, 0,03412716 so với 0,03453646 USD/ticket.
3. Khi phí nhân sự bằng 0, riêng ngưỡng **1,0** đắt hơn Sonnet 5%. Mọi ticket đều phải trả cả hai call rồi dùng kết quả Sonnet. Khi tính phí 1,50 USD, cả 11 ngưỡng đều đắt hơn Sonnet trên mẫu này.
4. Với dữ liệu thực tế, tôi chọn tập ticket ở giai đoạn mới, tách theo tenant và độ khó để đối chiếu điểm confidence với tỷ lệ trả lời đúng. Tôi chỉ mở rộng thử nghiệm khi đạt cả năm điều kiện ở bài 7 sau khi tính đủ phí chuyển người. Nếu một điều kiện trượt, phương án dự phòng là gọi thẳng Sonnet.

![Đường Pareto giữa chi phí và tỷ lệ giải quyết, đánh dấu ngưỡng 0,6 và Sonnet](pareto.png)

## Bài 4 · Prompt caching

1. Hit rate hoà vốn của Sonnet là **20,83% với 5 phút** và **51,28% với 1 giờ**, theo `(write − 1)/(write − read)`. Ở mức hit 80%, TTL 5 phút có hệ số giá prefix là 0,29. Tôi chọn TTL 5 phút và chỉ chuyển sang 1 giờ nếu tỷ lệ hit vượt `(2 − 0,29) / 1,95 ≈ 87,69%`.
2. Đặt mã đơn lên đầu làm thay đổi khoá ngay ở segment đầu. Mô phỏng 10 lượt có **2 hit và 8 miss** vì chỉ A1 và B2 lặp lại. Khi đặt system, policy và tools trước, 8.000 token được dùng chung nên có **9 hit và 1 miss**. Mỗi lần miss vẫn trả phí ghi prefix.
3. Với hit 80%, chi phí giảm từ 0,02140 xuống 0,01004 USD/request, tương ứng 64.200 xuống 30.120 USD mỗi 30 ngày ở 100.000 request/ngày. Output chiếm 0,005/0,01004 = **49,8%**. Tôi ưu tiên rút gọn câu trả lời. Nếu giảm trung bình từ 500 xuống 400 token mà vẫn giữ tỷ lệ xử lý đúng và các chi phí khác, mức tiết kiệm ước tính là 0,001 USD/request, tương đương 100 USD/ngày.
4. **Thí nghiệm llama.cpp** dùng Qwen3 1.7B trên Apple M3 Pro, một slot, bật cache. Đảo thứ tự hai layout qua bốn lượt A–B–B–A, bỏ một mẫu làm nóng mỗi lượt, đo từ lúc gửi đến khi nhận nội dung đầu tiên. Quy ước hit khi dùng lại ít nhất 80% token prompt.

| Lần đo | Layout | Hit / 20 | Tỷ lệ token dùng lại trung bình | TTFT p50 | TTFT p95 |
|---|---|---:|---:|---:|---:|
| 1 | Phần ổn định trước | 20/20 | 99,23% | 18,65 ms | 22,77 ms |
| 1 | Mã đơn trước | 0/20 | 0,49% | 628,58 ms | 636,80 ms |
| 2 | Phần ổn định trước | 20/20 | 99,23% | 18,40 ms | 19,29 ms |
| 2 | Mã đơn trước | 0/20 | 0,49% | 623,03 ms | 625,70 ms |

TTFT trung vị giảm khoảng **97% ở cả hai lần đo** khi đặt phần ổn định trước. Mỗi lượt đo dùng 10 mã khác nhau, nên không có hai hit do lặp mã như trong mô phỏng. Với 20 mẫu mỗi layout, p95 theo nearest-rank là mẫu thứ 19 khi sắp tăng dần. Lần 1 có một mẫu 149,50 ms ở layout ổn định, cao hơn p95. Kết quả phụ thuộc thiết bị và prompt thử nghiệm.

[40 mẫu lần 1](llama_prefix.csv) · [40 mẫu lần 2](llama_prefix_recheck.csv) · [Mã đo](ex04_prompt_caching/benchmark_prefix.py)

## Bài 5 · Semantic-cache trap

1. Với trigram ở ngưỡng 0,85, 8/16 cặp hit nhưng **7/8 hit sai (87,5%)**. Ví dụ, hai câu hỏi về đơn #48213 và #48291 chỉ khác vài ký tự. Tái sử dụng đáp án có thể làm lộ thông tin đơn khác.
2. Ở 0,95, trigram trả về **0 hit**. Tỷ lệ sai bằng 0 theo quy ước nhưng cả 8 cặp cùng đáp án đều bị bỏ qua. Cache không tiết kiệm được lượt gọi nào.
3. Với trigram ở ngưỡng 0,85, kiểm tra định danh giữ lại 1 hit đúng và chặn cả 7 hit sai. Hai câu khác nhau ở từ phủ định hoặc ngày tháng viết bằng chữ vẫn có thể có cùng tập định danh. Tôi chọn tách cache theo tenant và user, đồng thời bỏ qua cache cho dữ liệu cá nhân dễ thay đổi.
4. **Thí nghiệm bổ sung với Gemini ngày 14/12/2026.** Tôi đo cùng 8 cặp diễn đạt lại và 8 cặp gần giống nhưng khác đáp án. Với `gemini-embedding-001`, điểm cosine trung bình lần lượt là 0,963 và 0,908. Ở ngưỡng 0,85, Gemini nhận đúng cả 8 cặp diễn đạt lại nhưng cũng dùng lại câu trả lời cho cả 8 cặp khác đáp án. So với trigram, tỷ lệ sai trên các hit giảm từ 87,5% xuống 50% vì có nhiều hit đúng hơn. **Số lần trả lời sai thực tế tăng từ 7 lên 8.**

| Cách so khớp ở 0,85 | Hit đúng | Hit sai | Tỷ lệ sai trong các hit |
|---|---:|---:|---:|
| Trigram | 1 | 7 | 87,5% |
| Trigram + kiểm tra định danh | 1 | 0 | 0% |
| EmbeddingGemma | 4 | 6 | 60% |
| EmbeddingGemma + kiểm tra định danh | 4 | 0 | 0% |
| Gemini embedding 001 | 8 | 8 | 50% |
| Gemini embedding 001 + kiểm tra định danh | 8 | 0 | 0% |

Với Gemini, tăng ngưỡng lên 0,95 loại hết hit sai trên mẫu này nhưng chỉ giữ 5/8 hit đúng. Tôi chọn **0,85 kèm kiểm tra định danh** cho tập thử nghiệm vì giữ cả 8 hit đúng và chặn cả 8 hit sai. Mẫu nhỏ này chưa bao phủ các khác biệt về phủ định, thời gian hay quyền truy cập.

[Trigram và EmbeddingGemma](embedding_compare.csv) · [Gemini](embedding_gemini.csv) · [Mã thí nghiệm](ex05_semantic_cache_trap/compare_embeddings.py)

## Bài 6 · Log sampling

1. Với seed 7, từ 50.000 log còn **8.538**, giảm **5,86 lần** và giữ **98/98 ERROR**. Riêng 567 trace bắt buộc giữ đã có 5.670 log, nên ngay cả khi bỏ hết trace thường cũng chỉ giảm được 8,82 lần. Với 1 triệu log/ngày và 4 KB/log, chi phí giảm từ 2,10 xuống khoảng 0,36 USD/ngày.
2. Dùng chung bucket giúp giữ các bước cùng mức log nhất quán, thuận tiện dựng lại chuỗi sự kiện. Trace thường có bucket dưới 1% giữ cả INFO và DEBUG, từ 1% đến dưới 10% chỉ giữ INFO.
3. Lúc bắt đầu chưa biết tổng độ trễ và chi phí sau các lần retry. Head sampling có thể bỏ một trace kết thúc sau 10 giây hoặc vượt 1 USD trước khi phát hiện bất thường. Tail sampling cho phép giữ đủ các bước trước đó.
4. Tôi giới hạn việc tăng lấy mẫu DEBUG ở một tính năng trong một giờ, tối đa 10.000 log bổ sung mỗi ngày. Với 4 KB/log, chi phí tăng tối đa 0,021 USD/ngày. Hết giờ hoặc đạt hạn mức thì khôi phục tỷ lệ cũ. Các trace thuộc diện bắt buộc vẫn được giữ đầy đủ.

## Bài 7 · Cut-validation gate

[Kết quả CLI và mã thoát](gate_results.txt) · Baseline của gate có eval 0,920 và chi phí 0,00819 USD/ticket. SLO yêu cầu eval ≥ 0,90, mức giảm ≤ 0,02, p95 latency ≤ 4.000 ms, p95 TTFT ≤ 800 ms và chi phí phải giảm.

| Ứng viên | USD/ticket | Eval | p95 latency / TTFT (ms) | Quyết định |
|---|---:|---:|---:|---|
| Cascade 0,6 | 0,00199 | 0,905 | 3.900 / 700 | **PASS** · giảm 75,70% |
| Haiku-only | 0,00049 | 0,818 | 1.900 / 300 | FAIL · dưới sàn, giảm eval quá mức |
| Scale-to-zero | 0,00680 | 0,920 | 9.400 / 8.900 | FAIL · vượt cả hai p95 |
| Mã đơn trước | 0,00910 | 0,920 | 3.350 / 560 | FAIL · chi phí tăng |

1. **Haiku-only** rẻ nhất, giảm khoảng 94%, nhưng eval giảm 0,102 so với mức cho phép 0,02 và chỉ còn 0,818. Cascade 0,6 là ứng viên duy nhất đủ điều kiện.
2. Tôi loại **scale-to-zero** với độ trễ hiện tại. Phương án khắc phục là làm nóng một worker trước giờ cao điểm và chuyển yêu cầu lúc khởi động sang dịch vụ dự phòng. Tôi chỉ chọn cấu hình này khi p95 tổng không quá 4.000 ms, p95 đến token đầu tiên không quá 800 ms, chất lượng đạt cả hai ngưỡng và chi phí sau dự phòng dưới 0,00819 USD/ticket.
3. Mã đơn đứng đầu làm tăng số lần ghi cache, chi phí cao hơn baseline **11,11%**. Ngay cả khi bằng giá cũ, thay đổi cũng không đạt mục tiêu tiết kiệm.
4. CI chạy gate trên cùng tập eval trước khi phát hành cấu hình router, lưu lý do và chặn khi exit khác 0. Chỉ chủ dịch vụ cùng người phụ trách SLO được duyệt ngoại lệ có thời hạn, kèm lý do, giám sát và kế hoạch quay lui.

## Phương pháp tái lập kết quả

**Kết quả đã xác nhận** · 55/55 test công khai đạt trên Python 3.12.16, NumPy 2.5.5 và pytest 9.2.0. Trong thư mục `exercises/`, hai lệnh tái lập là `python -m pip install -r requirements.txt` và `python -m pytest -q`. Bộ test chính chạy offline.

Ba phần mở rộng đều có dữ liệu kèm theo. Các lệnh dưới đây dùng trên bản sao để giữ nguyên các file đo đã duyệt.

- **Bài 3** dùng Matplotlib. Chạy `python ex03_cascade_pareto/cascade.py` rồi `python ex03_cascade_pareto/plot_pareto.py`.
- **Bài 4** dùng llama.cpp build 12977 với Qwen3 1.7B GGUF. Khởi động `llama-server -m "$MODEL" --host 127.0.0.1 --port 18080 -np 1 -c 4096 --cache-prompt --cache-ram 0`, trong đó `MODEL` là đường dẫn file GGUF. Từ terminal thứ hai, chạy `python ex04_prompt_caching/benchmark_prefix.py`. Mỗi lần chạy ghi 40 mẫu vào `llama_prefix.csv`. Để lặp phép đo, giữ riêng file trước đó rồi khởi động lại server.
- **Bài 5 với Gemini** dùng `google-genai` 3.9.0. Từ `exercises/`, chạy `python -m pip install -r ../requirements.txt`, đặt `GEMINI_API_KEY` trong môi trường hoặc trong `.env` tại thư mục gốc rồi chạy `python ex05_semantic_cache_trap/compare_embeddings.py --gemini`. Lệnh gửi 32 câu mẫu tới Google và ghi 8 cấu hình vào `embedding_gemini.csv`. Mỗi câu chỉ được nhúng một lần cho cả bốn ngưỡng.
- **Bài 5 với EmbeddingGemma** dùng Ollama đã có model `embeddinggemma`. Dừng server bài 4, chạy `OLLAMA_HOST=127.0.0.1:18080 OLLAMA_NO_CLOUD=1 ollama serve`, sau đó chạy `python ex05_semantic_cache_trap/compare_embeddings.py` từ terminal thứ hai. Dừng server sau khi đo.
