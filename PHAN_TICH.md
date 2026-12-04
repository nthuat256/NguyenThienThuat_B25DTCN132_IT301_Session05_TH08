# Phân tích và thiết kế: GrabFood Combo Advisor CLI

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp đặc biệt / dữ liệu sai |
|---|---|---|---|
| Xem thực đơn | Không cần nhập | In mã, tên và giá từng món theo thứ tự menu | Menu mẫu có 7 món; không sửa dữ liệu gốc |
| Gợi ý combo | Ngân sách là số nguyên từ 10.000 đến 2.000.000 | In \`Combo <tổng> (<k> món): <tên món>, ...\` | Nếu không có món phù hợp, hàm trả \`[]\` và CLI in \`Không có món nào vừa ngân sách.\`; ngân sách sai in \`Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000\` |
| Đếm combo | Chọn giải pháp 1 hoặc 2, sau đó nhập ngân sách hợp lệ | In \`Có <số combo> combo trong <ngân sách>.\` | Ngân sách thấp hơn món rẻ nhất hoặc menu rỗng: kết quả 0; combo rỗng không được tính; lựa chọn menu phụ sai in \`Lựa chọn không hợp lệ.\` |
| Đo hai giải pháp | Không cần nhập | In thời gian chạy (ms) với 16, 18, 20 món | Mỗi giải pháp được đo một lần trên cùng dữ liệu và ngân sách 150.000đ |
| Thoát | Chọn 5 | In \`Chúc ngon miệng!\` và kết thúc | Lựa chọn menu chính khác 1–5 in \`Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.\` |

**Quy tắc chọn combo:** tổng giá lớn nhất nhưng không vượt ngân sách; nếu bằng tổng thì chọn combo ít món hơn; nếu vẫn bằng thì chọn bộ chỉ số món nhỏ hơn theo thứ tự từ trái sang phải. Mỗi món chỉ được chọn tối đa một lần và combo không được rỗng.

Các bẫy dữ liệu:

- Ngân sách 4.000đ: không có món phù hợp, số combo bằng 0.
- Ngân sách 5.000đ: chỉ có combo Trà đá; combo rỗng không được tính.
- Nếu nhiều combo cùng tổng, ưu tiên ít món; nếu số món cũng bằng nhau, ưu tiên món xuất hiện trước trong menu.
- Với 40 món và ngân sách 200.000đ, giải pháp 2 trả về 314597 trong thời gian dưới 1 giây trên máy đo.
- \`parse_budget\` kiểm tra chuỗi số nguyên trong khoảng 10.000–2.000.000; menu phụ và menu chính đều kiểm tra lựa chọn không hợp lệ, sau đó tiếp tục vòng lặp.

## 2. Luồng chương trình

1. Tạo menu bằng \`make_menu()\`.
2. Hiển thị menu chính và nhận lựa chọn.
3. Nếu chọn 1, duyệt menu và in từng món.
4. Nếu chọn 2, đọc ngân sách, gọi \`best_combo\`; nếu kết quả rỗng thì in thông báo không có món phù hợp, nếu có thì tính tổng và in tên món.
5. Nếu chọn 3, yêu cầu chọn giải pháp 1 hoặc 2; đọc ngân sách; tạo list giá mới từ menu; gọi hàm đếm tương ứng và in kết quả.
6. Nếu chọn 4, gọi \`benchmark((16, 18, 20), 150000, 1)\` và in bảng.
7. Nếu chọn 5, in lời chào và kết thúc. Nếu lựa chọn hoặc dữ liệu sai, in lỗi và quay lại menu chính.

## 3. Hai giải pháp đếm combo

### Giải pháp 1: Đệ quy vét cạn

Với mỗi món có hai lựa chọn: lấy món hoặc không lấy món. Hàm đệ quy đi đến hết danh sách, sau đó chỉ đếm tập món có tổng lớn hơn 0 và không vượt ngân sách.

- Với \`n\` món, giải pháp 1 xét đủ \`2^n\` tập món (trong đó có một tập rỗng bị loại).
- Số nút của cây lời gọi nhị phân đầy đủ là \`2^(n+1) - 1\`; độ phức tạp thời gian O(2^n), độ sâu ngăn xếp O(n).
- Không cắt nhánh nên cách làm dễ hiểu và phù hợp làm mốc so sánh, nhưng tăng rất nhanh khi số món tăng.

Cây lời gọi minh họa với 3 món A, B, C (L = lấy, B = bỏ):

\`\`\`text
count(0)
├── Bỏ A: count(1)
│   ├── Bỏ B: count(2)
│   │   ├── Bỏ C -> {}
│   │   └── Lấy C -> {C}
│   └── Lấy B: count(2)
│       ├── Bỏ C -> {B}
│       └── Lấy C -> {B,C}
└── Lấy A: count(1)
    ├── Bỏ B: count(2)
    │   ├── Bỏ C -> {A}
    │   └── Lấy C -> {A,C}
    └── Lấy B: count(2)
        ├── Bỏ C -> {A,B}
        └── Lấy C -> {A,B,C}
\`\`\`

Có 8 lá tương ứng 8 tập con; khi đếm thì loại tập \`{}\` và các tập có tổng vượt ngân sách.

### Giải pháp 2: Đệ quy có ghi nhớ và cắt nhánh

Trạng thái của hàm là \`(index, remaining)\`: đang xét món ở vị trí \`index\` và còn \`remaining\` đồng. Từ một trạng thái:

1. Luôn xét nhánh không lấy món hiện tại.
2. Chỉ xét nhánh lấy món nếu giá món \`<= remaining\`.
3. Lưu kết quả theo \`(index, remaining)\` bằng memoization; nếu trạng thái đã tính thì dùng lại, không tính lại cây con.
4. Ở cuối danh sách trả 1 để tính cả cách chọn rỗng; trừ 1 ở kết quả cuối vì combo rỗng không hợp lệ.

Với 3 món, cây lời gọi bắt đầu ở \`(0, ngân_sách)\`, đi đến \`(1, ngân_sách)\` khi bỏ A hoặc \`(1, ngân_sách - giá_A)\` khi lấy A. Mỗi trạng thái tiếp tục theo quy tắc trên. Nếu giá món lớn hơn số tiền còn lại thì không gọi nhánh lấy món. Ví dụ còn 4.000đ mà món tiếp theo giá 5.000đ, nhánh lấy món bị bỏ vì chắc chắn vượt ngân sách.

**Vì sao cắt nhánh vẫn đúng?** Giá món trong dữ liệu là số dương. Khi tổng đã chọn cộng thêm giá món hiện tại mà vượt ngân sách, việc chọn thêm các món khác không thể làm tổng giảm xuống. Vì vậy nhánh chọn món đó không thể chứa combo hợp lệ và bỏ nhánh không làm mất kết quả. Nhánh không lấy món vẫn được xét đầy đủ. Memoization chỉ tái sử dụng kết quả của cùng trạng thái nên không thay đổi số cách đếm.

- Không sắp xếp hoặc sửa \`prices\`; list giá đầu vào được giữ nguyên.
- Số trạng thái tối đa theo cách biểu diễn này là O(n × (B + 1)) với ngân sách nguyên B; mỗi trạng thái xử lý tối đa hai nhánh. Thời gian và bộ nhớ phụ phụ thuộc số trạng thái thực sự được tạo; độ sâu đệ quy O(n).
- Với giá món theo bội số 1.000đ trong dữ liệu giả lập, số mức ngân sách còn lại thực tế nhỏ hơn nhiều so với B tính theo đồng, nên 40 món chạy nhanh.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (đo trên 16/18/20 món) | Chậm tăng theo hàm mũ; 20 món gần 0,78 giây | Nhanh hơn rõ rệt nhờ cắt nhánh và dùng lại trạng thái |
| Bộ nhớ phụ | O(n) cho ngăn xếp đệ quy | O(số trạng thái đã ghi nhớ) và O(n) ngăn xếp |
| Độ sâu đệ quy | O(n) | O(n) |
| Độ dễ đọc | Rất dễ hiểu: lấy hoặc bỏ mỗi món | Phức tạp hơn do trạng thái, cache và điều kiện cắt nhánh |
| Phù hợp thực đơn 40 món | Không phù hợp vì phải xét 2^40 tập | Phù hợp với ngân sách giới hạn; bài kiểm tra 40 món đạt dưới 1 giây |

### Số đo thực tế

- Python: 3.13.5.
- Môi trường đo: Linux x86_64 (container thực thi).
- Ngân sách: 150.000đ; mỗi lần đo chạy một lần (\`number=1\`) trên \`make_big_prices(n)\`.

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 16 | 12.95 | 0.28 |
| 18 | 69.95 | 0.31 |
| 20 | 777.43 | 0.68 |

**Lựa chọn:** dùng giải pháp 2 cho chức năng đếm thực tế vì đạt cùng kết quả nhưng nhanh hơn đáng kể khi ngân sách nhỏ so với tổng giá thực đơn. Giữ giải pháp 1 để minh họa cách vét cạn và làm mốc so sánh. Với dữ liệu kiểm tra 40 món, ngân sách 200.000đ, giải pháp 2 trả đúng 314597 combo và đạt giới hạn 1 giây.
