"""Benchmark census exact cho changetype-lab (Fraction, stdlib thuần)."""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from changetype_lab import *  # noqa: E402,F403

# Ví dụ chuẩn: 2 người type 0 (a=0,b=4,d=4), 2 người type 1 (a=3,b=4,d=1), k=2.
TRUE = (0, 0, 1, 1)
A = (F(0), F(3))
B = (F(4), F(4))
K = 2
COSTS = [uniform_cost(2, c) for c in
         (F(0), F(1, 4), F(1, 2), F(3, 4), F(1), F(2))] + [prohibitive(2)]


def pri_alloc(priority, k=K):
    return lambda prof: alloc_priority(prof, priority, k)


def main():
    bn = benchmark(TRUE, A, B, K)
    print(f"Benchmark type cố định (greedy): thặng dư = {bn}")

    print("\n[1] Ví dụ chuẩn: greedy-priority theo chi phí đổi type")
    for c in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1), F(2)):
        cost = uniform_cost(2, c)
        eqs = equilibria(TRUE, A, B, cost, pri_alloc((0, 1)))
        ss = [surplus(e, TRUE, A, B, cost, pri_alloc((0, 1))) for e in eqs]
        print(f"  c={c}: {len(eqs)} cân bằng, thặng dư min={min(ss)} "
              f"max={max(ss)}, tỉ lệ min={min(ss) / bn}")

    print("\n[2] So chính sách trên ví dụ chuẩn (worst-case chi phí + cân bằng)")
    policies = {
        "greedy-priority (0 trước)": pri_alloc((0, 1)),
        "phẳng (xổ số đều)": lambda p: alloc_flat(p, K),
        "ưu tiên type cao (1 trước)": pri_alloc((1, 0)),
        "dự trữ (1,1)": lambda p: alloc_reserved(p, (F(1), F(1)), K),
        "dự trữ (3/2,1/2)": lambda p: alloc_reserved(p, (F(3, 2), F(1, 2)), K),
        "trộn 1/4 greedy + 3/4 phẳng": lambda p: alloc_mix(
            p, pri_alloc((0, 1)), lambda q: alloc_flat(q, K), F(1, 4)),
        "trộn 1/2 greedy + 1/2 phẳng": lambda p: alloc_mix(
            p, pri_alloc((0, 1)), lambda q: alloc_flat(q, K), F(1, 2)),
    }
    for name, alloc in policies.items():
        print(f"  {name}: worst={worst_ratio(TRUE, A, B, K, alloc, COSTS)} "
              f"type-cố-định={fixed_ratio(TRUE, A, B, K, alloc)}")

    print("\n[3] Census 52 instance comonotonic 2 type (2+2 người, k=2)")
    from collections import defaultdict
    worst = defaultdict(list)
    n_inst = 0
    for a1 in (F(0), F(1), F(2), F(3)):
        for b0 in (F(1), F(2), F(3), F(4)):
            for b1 in (F(1), F(2), F(3), F(4), F(6)):
                if b1 < b0 or b1 < a1:
                    continue
                aa, bb = (F(0), a1), (b0, b1)
                if benchmark(TRUE, aa, bb, K) <= 0:
                    continue
                n_inst += 1
                gp = greedy_priority(aa, bb)
                pols = {
                    "greedy": pri_alloc(gp),
                    "phẳng": lambda p: alloc_flat(p, K),
                    "type-cao": pri_alloc((1, 0)),
                    "type-thấp": pri_alloc((0, 1)),
                }
                for name, alloc in pols.items():
                    worst[name].append(
                        worst_ratio(TRUE, aa, bb, K, alloc, COSTS))
    print(f"  instances={n_inst}")
    for name, ws in worst.items():
        print(f"  {name}: min={min(ws)} mean={sum(ws) / len(ws)} "
              f">=3/4: {sum(1 for w in ws if w >= F(3, 4))}/{len(ws)} "
              f"==0: {sum(1 for w in ws if w == 0)}")

    print("\n[4] Mất cân bằng dân số: 1 người d=4, m người d=1 (hoặc d=0), "
          "k=1, chi phí 0, greedy-priority")
    for d_low, b_low in ((F(1), F(4)), (F(0), F(3))):
        for m in (1, 3, 7, 15):
            # Cân bằng tệ nhất: mọi người khai type 0, P(suất)=1/(m+1).
            s = (F(4) + m * d_low) / (m + 1)
            print(f"  d_low={d_low} m={m}: thặng dư={s} tỉ lệ={s / 4}")

    print("\n[5] Ngưỡng chi phí: ví dụ chuẩn, greedy-priority")
    for c in (F(0), F(1, 8), F(1, 4), F(3, 8), F(1, 2), F(5, 8), F(3, 4), F(1)):
        cost = uniform_cost(2, c)
        eqs = equilibria(TRUE, A, B, cost, pri_alloc((0, 1)))
        ss = [surplus(e, TRUE, A, B, cost, pri_alloc((0, 1))) for e in eqs]
        ws = [waste(e, TRUE, cost) for e in eqs]
        print(f"  c={c}: {len(eqs)} cân bằng, thặng dư {min(ss)}..{max(ss)}, "
              f"chi phí đốt {min(ws)}..{max(ws)}")

    print("\n[6] Nguồn cung k trên ví dụ chuẩn (chi phí 0 và worst-case)")
    for k in (1, 2, 3):
        alloc = pri_alloc((0, 1), k)
        eqs = equilibria(TRUE, A, B, uniform_cost(2, F(0)), alloc)
        s0 = min(surplus(e, TRUE, A, B, uniform_cost(2, F(0)), alloc)
                 for e in eqs)
        print(f"  k={k}: benchmark={benchmark(TRUE, A, B, k)} "
              f"chi-phí-0 tỉ lệ={s0 / benchmark(TRUE, A, B, k)} "
              f"worst={worst_ratio(TRUE, A, B, k, alloc, COSTS)}")

    print("\n[7] Ba type: 2+2+2 người, a=(0,2,3), b=(4,4,4), d=(4,2,1)")
    true3 = (0, 0, 1, 1, 2, 2)
    a3, b3 = (F(0), F(2), F(3)), (F(4), F(4), F(4))
    costs3 = [uniform_cost(3, c) for c in (F(0), F(1, 2), F(1))] + \
        [prohibitive(3)]
    for k in (2, 3):
        for name, alloc in {
            "greedy": pri_alloc((0, 1, 2), k),
            "phẳng": lambda p, k=k: alloc_flat(p, k),
            "type-cao": pri_alloc((2, 1, 0), k),
        }.items():
            print(f"  k={k} {name}: worst="
                  f"{worst_ratio(true3, a3, b3, k, alloc, costs3)} "
                  f"type-cố-định={fixed_ratio(true3, a3, b3, k, alloc)}")

    print("\n[8] Kiểm toán (audit): người đổi type bị phát hiện với xác suất "
          "rho thì mất suất (suất bỏ phí), ví dụ chuẩn, chi phí 0")
    for rho in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)):
        def alloc(prof, rho=rho):
            pr = alloc_priority(prof, (0, 1), K)
            return tuple(pr[i] * (1 - rho) if prof[i] != TRUE[i] else pr[i]
                         for i in range(4))
        eqs = equilibria(TRUE, A, B, uniform_cost(2, F(0)), alloc)
        ss = [surplus(e, TRUE, A, B, uniform_cost(2, F(0)), alloc)
              for e in eqs]
        print(f"  rho={rho}: {len(eqs)} cân bằng, thặng dư {min(ss)}..{max(ss)}")

    print("\n[9] Chi phí bất đối xứng: chỉ một chiều rẻ (ví dụ chuẩn, greedy)")
    for name, cost in {
        "1->0 rẻ 0, 0->1 cấm": ((F(0), F(10 ** 6)), (F(0), F(0))),
        "0->1 rẻ 0, 1->0 cấm": ((F(0), F(0)), (F(10 ** 6), F(0))),
        "cả hai 1/4": uniform_cost(2, F(1, 4)),
    }.items():
        eqs = equilibria(TRUE, A, B, cost, pri_alloc((0, 1)))
        ss = [surplus(e, TRUE, A, B, cost, pri_alloc((0, 1))) for e in eqs]
        print(f"  {name}: {len(eqs)} cân bằng, thặng dư {min(ss)}..{max(ss)}")

    print("\n[10] Phá comonotonic: a=(0,3), b=(2,5) (d=(2,2)) và b=(4,3) (d=(4,0))")
    for bb in ((F(2), F(5)), (F(4), F(3))):
        gp = greedy_priority(A, bb)
        print(f"  b={bb} greedy-priority={gp} worst="
              f"{worst_ratio(TRUE, A, bb, K, pri_alloc(gp), COSTS)} "
              f"phẳng worst="
              f"{worst_ratio(TRUE, A, bb, K, lambda p: alloc_flat(p, K), COSTS)}")

    print("\n[11] Chọn cân bằng: chênh lệch best-worst equilibrium trong census [3] "
          "(greedy, chi phí 1/2)")
    gaps = []
    for a1 in (F(0), F(1), F(2), F(3)):
        for b0 in (F(1), F(2), F(3), F(4)):
            for b1 in (F(1), F(2), F(3), F(4), F(6)):
                if b1 < b0 or b1 < a1:
                    continue
                aa, bb = (F(0), a1), (b0, b1)
                if benchmark(TRUE, aa, bb, K) <= 0:
                    continue
                cost = uniform_cost(2, F(1, 2))
                alloc = pri_alloc(greedy_priority(aa, bb))
                ss = [surplus(e, TRUE, aa, bb, cost, alloc)
                      for e in equilibria(TRUE, aa, bb, cost, alloc)]
                gaps.append((max(ss) - min(ss)) / benchmark(TRUE, aa, bb, K))
    print(f"  instances={len(gaps)} gap>0: {sum(1 for g in gaps if g > 0)} "
          f"max gap={max(gaps)} mean={sum(gaps) / len(gaps)}")


if __name__ == "__main__":
    main()
