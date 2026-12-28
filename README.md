# changetype-lab

Census exact (Fraction, thư viện chuẩn thuần) về **phân bổ điều trị
có mục tiêu khi type thay đổi được**: chính sách greedy nhắm type lợi
ích cao nhất bị pha loãng thế nào khi người ta đổi type để chen vào
nhóm được ưu tiên, và chính sách nào giữ được bảo đảm worst-case khi
chi phí đổi type chưa biết.

> **English summary.** Exact-arithmetic toy census of targeted
> treatment with changeable types, inspired only by the abstract of
> arXiv:2612.39233. In a finite Nash model (benefit tied to the true
> type, slots allocated by declared type), greedy priority's
> worst-case surplus ratio is 1/2 on the canonical instance and on a
> 52-instance comonotonic census it never reaches 3/4 (mean
> 1631/3120), while a flat lottery reaches 5/8 worst-case (mean
> 971/1248, ≥3/4 in 34/52). Mixing 1/4 greedy with 3/4 flat keeps
> the 5/8 worst case and raises the fixed-type ratio from 5/8 to
> 23/32. With one high-benefit person among m zero-benefit people,
> greedy's worst equilibrium ratio is exactly 1/(m+1) → 0. Partial
> auditing backfires: surplus falls from 5 to 17/4 as detection
> probability rises to 3/4, because detected slots are wasted before
> deterrence kicks in. Standard library only.

## Nguồn cảm hứng và giới hạn

Chỉ đọc abstract của arXiv:2612.39233, "Targeted Treatment with
Changeable Types" (John Y. Zhu; nộp 23/12/2026): mỗi người có type
thay đổi được, payoff không điều trị và điều trị theo type là
comonotonic; nguồn cung điều trị hạn chế; chính sách cho xác suất
điều trị phụ thuộc type của người đó và phân phối type tổng thể; sau
khi chính sách công bố, mỗi người có thể đổi type với chi phí nào
đó. Bài báo đặc tả chính sách tối ưu worst-case khi chi phí đổi type
chưa biết: khác chính sách greedy (nhắm type lợi ích cao nhất).
Greedy tối ưu khi type cố định nhưng bảo đảm worst-case của nó là 0;
chính sách tối ưu worst-case vẫn bảo đảm 3/4 thặng dư tối ưu của
greedy trong trường hợp benchmark type cố định.

Lab này **không** tái lập chứng minh hay mô hình gốc. Nó tự hình
thức hoá trò chơi hữu hạn: N người, type thật t có payoff a_t (không
điều trị) / b_t (điều trị), lợi ích d_t = b_t − a_t gắn với người;
k suất phân bổ theo type *khai báo* (ưu tiên thứ tự, xổ số phẳng,
suất dự trữ theo type khai báo, trộn ngẫu nhiên); mỗi người chọn
type khai báo tối đa a_t + P(suất)·d_t − c(t,s). Thặng dư trừ
baseline Σa_t; benchmark là greedy khi type cố định; tỉ lệ bảo đảm
lấy min trên cân bằng Nash thuần và kịch bản chi phí. Mọi đại lượng
exact bằng Fraction; các lưới census là giả định của lab.

## Phát hiện chính (exact)

- **Greedy tự pha loãng**: ví dụ chuẩn (2 người d=4, 2 người d=1,
  k=2, benchmark 8): chi phí đổi type 0 → mọi người khai type được
  ưu tiên, thặng dư 5 (tỉ lệ 5/8); worst-case trên chi phí và cân
  bằng là **1/2** (tại c=1/2, cân bằng tệ nhất thặng dư 4). Chỉ khi
  c ≥ 3/4 mới không ai đổi type và thặng dư đầy đủ 8.
- **Phẳng thắng greedy ở worst-case**: xổ số đều worst-case 5/8 và
  cũng 5/8 khi type cố định — không có gì để chen vào nên chi phí
  đổi type vô nghĩa. Dự trữ suất (1,1) cho cùng 5/8; dự trữ
  (3/2,1/2) nâng type-cố-định lên 13/16 nhưng worst-case tụt
  19/32.
- **Trộn là Pareto tốt hơn phẳng thuần**: 1/4 greedy + 3/4 phẳng
  giữ worst-case 5/8 và nâng tỉ lệ type-cố-định 5/8 → 23/32; trộn
  1/2 nâng tiếp 13/16 nhưng worst-case tụt 9/16.
- **Census 52 instance comonotonic** (2+2 người, k=2): greedy
  worst-case min 1/2, trung bình 1631/3120, **0/52 đạt 3/4**; phẳng
  min 1/2, trung bình 971/1248, 34/52 đạt ≥3/4; ưu tiên type cao
  chạm đúng 0 ở 6/52. (Con số 3/4 của bài gốc là bảo đảm của chính
  sách tối ưu worst-case trong mô hình của họ; lab chỉ cho thấy
  greedy/phẳng đơn giản không tự đạt mốc đó trong mô hình đồ chơi.)
- **Pha loãng không giới hạn**: 1 người d=4 giữa m người d=0, k=1,
  chi phí 0: cân bằng tệ nhất mọi người khai type ưu tiên, tỉ lệ
  đúng **1/(m+1)** (m=15 → 1/16) → 0; với d thấp =1 tỉ lệ tiến về
  1/4. Đây là cơ chế hữu hạn đứng sau bảo đảm worst-case 0 của
  greedy: nhóm được nhắm càng nhỏ so với đám đông chen vào càng
  bị pha loãng.
- **Chi phí trung gian tệ hơn chi phí 0**: thặng dư cân bằng tệ
  nhất theo c: 5 (c=0) → 9/2 (1/4) → 4 (1/2) → 43/8 (5/8) → 8
  (3/4). Ở giữa, người ta vẫn đổi type nhưng đốt chi phí thật
  (c=1/4 đốt 1/2) mà pha loãng chưa giảm.
- **Chọn cân bằng là một phần của bảo đảm**: tại c=1/2 có 3 cân
  bằng, thặng dư 4 và 11/2 (chênh 3/16 benchmark); trong census,
  20/52 instance có gap cân bằng > 0 tại c=1/2, gap tối đa 1/4.
- **Audit một phần phản tác dụng**: người đổi type bị phát hiện với
  xác suất ρ thì mất suất (suất bỏ phí): thặng dư 5 (ρ=0) → 19/4
  (1/4) → 9/2 (1/2) → 17/4 (3/4), vì chưa đủ răn đe mà suất đã bị
  phí; ρ=1 khôi phục cân bằng tốt 8 nhưng vẫn tồn tại cân bằng tệ
  thặng dư 4 (người thờ ơ vẫn khai sai).
- **Hướng chi phí quyết định**: chỉ chiều chen vào (1→0) rẻ thì
  thặng dư 5; chỉ chiều ngược lại rẻ thì 8 nguyên vẹn — bất đối
  xứng chi phí quan trọng hơn độ lớn trung bình.
- **Ba type** (d=(4,2,1), 2+2+2 người): k=2 greedy worst 1/2,
  phẳng 7/12, ưu tiên type cao 1/4; k=3 phẳng 7/10. Nguồn cung
  dồi dào hơn cứu greedy một phần: ví dụ chuẩn k=3 worst 2/3 so
  1/2 ở k=1,2.

## Chạy

```bash
python3 benchmarks/run_benchmarks.py   # 11 bảng census, ~4 giây
python3 -m pytest tests -q             # hoặc chạy trực tiếp từng test
```

Thư viện chuẩn thuần, không phụ thuộc ngoài. Giấy phép MIT.
