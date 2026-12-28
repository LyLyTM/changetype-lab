"""Census exact về targeted treatment khi type thay đổi được.

Mô hình đồ chơi tự hình thức hoá (chỉ lấy cảm hứng từ abstract
arXiv:2612.39233, không tái lập chứng minh gốc):

- N người, mỗi người có type thật t với payoff không điều trị a_t,
  payoff điều trị b_t; comonotonic: a_t và b_t cùng tăng theo t.
  Lợi ích điều trị d_t = b_t - a_t gắn với người (type thật).
- Chính sách công bố trước cách phân bổ k suất điều trị theo type
  *khai báo* s (ưu tiên theo thứ tự, xổ số phẳng, suất dự trữ theo
  type khai báo, hoặc trộn ngẫu nhiên các cách trên). Trong cùng
  type khai báo, suất chia xổ số đều.
- Sau khi chính sách công bố, mỗi người chọn type khai báo s để tối
  đa payoff kỳ vọng a_t + P(điều trị) * d_t - c(t, s), với chi phí
  đổi type c(t, t) = 0, c >= 0 chưa biết trước với người thiết kế.
- Thặng dư = tổng payoff kỳ vọng trừ baseline sum a_t. Benchmark:
  type cố định (chi phí cấm đoán) + greedy theo d_t. Tỉ lệ bảo đảm
  = thặng dư cân bằng Nash thuần tệ nhất / benchmark, lấy min thêm
  trên các kịch bản chi phí khi xét worst-case.
"""
from fractions import Fraction
from itertools import product

F = Fraction


def alloc_priority(profile, priority, k):
    """Ưu tiên type khai báo theo thứ tự priority; trong type xổ số đều."""
    probs = [F(0)] * len(profile)
    left = F(k)
    for t in priority:
        idx = [i for i, s in enumerate(profile) if s == t]
        if not idx or left <= 0:
            continue
        take = min(F(len(idx)), left)
        for i in idx:
            probs[i] = take / len(idx)
        left -= take
    return tuple(probs)


def alloc_flat(profile, k):
    return tuple(F(k, len(profile)) for _ in profile)


def alloc_reserved(profile, reserved, k, realloc=True):
    """Mỗi type khai báo t được dự trữ reserved[t] suất (xổ số trong
    nhóm); suất thừa (nhóm ít người hơn dự trữ) chia phẳng cho người
    chưa chắc chắn nếu realloc, ngược lại bỏ phí."""
    probs = [F(0)] * len(profile)
    used = F(0)
    for t, r in enumerate(reserved):
        idx = [i for i, s in enumerate(profile) if s == t]
        if idx:
            take = min(F(len(idx)), r)
            for i in idx:
                probs[i] = take / len(idx)
            used += take
    left = F(k) - used
    if realloc and left > 0:
        idx = [i for i in range(len(profile)) if probs[i] < 1]
        if idx:
            for i in idx:
                probs[i] += left / len(idx)
    return tuple(probs)


def alloc_mix(profile, alloc_a, alloc_b, q):
    pa, pb = alloc_a(profile), alloc_b(profile)
    return tuple(q * pa[i] + (1 - q) * pb[i] for i in range(len(profile)))


def payoffs(profile, true, a, b, cost, alloc):
    pr = alloc(profile)
    return tuple(
        a[true[i]] + pr[i] * (b[true[i]] - a[true[i]]) - cost[true[i]][s]
        for i, s in enumerate(profile)
    )


def equilibria(true, a, b, cost, alloc):
    """Mọi cân bằng Nash thuần của trò chơi chọn type khai báo."""
    n, T = len(true), len(a)
    eqs = []
    for prof in product(range(T), repeat=n):
        cur = payoffs(prof, true, a, b, cost, alloc)
        ok = True
        for i in range(n):
            for s in range(T):
                if s == prof[i]:
                    continue
                dev = list(prof)
                dev[i] = s
                if payoffs(tuple(dev), true, a, b, cost, alloc)[i] > cur[i]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            eqs.append(prof)
    return eqs


def surplus(profile, true, a, b, cost, alloc):
    return sum(payoffs(profile, true, a, b, cost, alloc)) - sum(
        a[t] for t in true
    )


def waste(profile, true, cost):
    return sum(cost[true[i]][s] for i, s in enumerate(profile))


def benchmark(true, a, b, k):
    """Thặng dư tối ưu khi type cố định: k suất cho d_t cao nhất."""
    d = sorted((b[t] - a[t] for t in true), reverse=True)
    return sum(d[:k])


def greedy_priority(a, b):
    return tuple(sorted(range(len(a)), key=lambda t: (-(b[t] - a[t]), t)))


def uniform_cost(T, c):
    return tuple(tuple(F(0) if i == j else c for j in range(T))
                 for i in range(T))


def prohibitive(T):
    return tuple(tuple(F(0) if i == j else F(10 ** 6) for j in range(T))
                 for i in range(T))


def worst_ratio(true, a, b, k, alloc, costs):
    """Min trên kịch bản chi phí và cân bằng Nash của tỉ lệ thặng dư."""
    bn = benchmark(true, a, b, k)
    return min(
        min(surplus(e, true, a, b, c, alloc)
            for e in equilibria(true, a, b, c, alloc)) / bn
        for c in costs
    )


def fixed_ratio(true, a, b, k, alloc):
    """Tỉ lệ thặng dư khi type cố định (chi phí cấm đoán)."""
    bn = benchmark(true, a, b, k)
    c = prohibitive(len(a))
    return min(surplus(e, true, a, b, c, alloc)
               for e in equilibria(true, a, b, c, alloc)) / bn


def comonotonic(a, b):
    return all(a[i] <= a[i + 1] and b[i] <= b[i + 1]
               for i in range(len(a) - 1))
