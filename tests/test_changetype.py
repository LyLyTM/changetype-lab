import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from changetype_lab import *  # noqa: E402,F403

TRUE = (0, 0, 1, 1)
A = (F(0), F(3))
B = (F(4), F(4))
K = 2
COSTS = [uniform_cost(2, c) for c in
         (F(0), F(1, 4), F(1, 2), F(3, 4), F(1), F(2))] + [prohibitive(2)]


def pri(priority, k=K):
    return lambda prof: alloc_priority(prof, priority, k)


def test_benchmark_fixed_greedy():
    assert benchmark(TRUE, A, B, K) == 8
    assert fixed_ratio(TRUE, A, B, K, pri((0, 1))) == 1


def test_greedy_zero_cost_dilution():
    cost = uniform_cost(2, F(0))
    eqs = equilibria(TRUE, A, B, cost, pri((0, 1)))
    assert eqs == [(0, 0, 0, 0)]
    assert surplus(eqs[0], TRUE, A, B, cost, pri((0, 1))) == 5


def test_greedy_worst_case_half():
    assert worst_ratio(TRUE, A, B, K, pri((0, 1)), COSTS) == F(1, 2)


def test_flat_beats_greedy_worst_case():
    flat = lambda p: alloc_flat(p, K)  # noqa: E731
    assert worst_ratio(TRUE, A, B, K, flat, COSTS) == F(5, 8)
    assert fixed_ratio(TRUE, A, B, K, flat) == F(5, 8)


def test_mix_quarter_keeps_worst_raises_fixed():
    mix = lambda p: alloc_mix(p, pri((0, 1)),  # noqa: E731
                              lambda q: alloc_flat(q, K), F(1, 4))
    assert worst_ratio(TRUE, A, B, K, mix, COSTS) == F(5, 8)
    assert fixed_ratio(TRUE, A, B, K, mix) == F(23, 32)


def test_reserved_split_equals_flat_here():
    res = lambda p: alloc_reserved(p, (F(1), F(1)), K)  # noqa: E731
    assert worst_ratio(TRUE, A, B, K, res, COSTS) == F(5, 8)


def test_cost_threshold_and_waste():
    # c < 3/4: có người đổi type; c >= 3/4: không ai đổi, thặng dư đầy đủ.
    for c, expect in ((F(0), F(5)), (F(1, 4), F(9, 2)), (F(3, 4), F(8))):
        cost = uniform_cost(2, c)
        eqs = equilibria(TRUE, A, B, cost, pri((0, 1)))
        assert min(surplus(e, TRUE, A, B, cost, pri((0, 1)))
                   for e in eqs) == expect
    cost = uniform_cost(2, F(1, 4))
    eq = equilibria(TRUE, A, B, cost, pri((0, 1)))[0]
    assert waste(eq, TRUE, cost) == F(1, 2)


def test_equilibrium_selection_gap_at_half():
    cost = uniform_cost(2, F(1, 2))
    eqs = equilibria(TRUE, A, B, cost, pri((0, 1)))
    ss = sorted(surplus(e, TRUE, A, B, cost, pri((0, 1))) for e in eqs)
    assert ss == [F(4), F(11, 2), F(11, 2)]


def test_imbalance_dilution_formula():
    # 1 người d=4, m người d=0, k=1, chi phí 0: mọi người khai type 0,
    # tỉ lệ = 1/(m+1) -> 0 khi m lớn (kiểm chứng census m=1,3,7).
    for m in (1, 3, 7):
        true = (0,) + (1,) * m
        aa, bb = (F(0), F(3)), (F(4), F(3))
        cost = uniform_cost(2, F(0))
        alloc = pri((0, 1), 1)
        eqs = equilibria(true, aa, bb, cost, alloc)
        # Người d=0 thờ ơ nên nhiều cân bằng; tệ nhất là mọi người khai
        # type 0, tốt nhất là khai thật.
        ss = [surplus(e, true, aa, bb, cost, alloc) for e in eqs]
        assert min(ss) / benchmark(true, aa, bb, 1) == F(1, m + 1)
        assert max(ss) == benchmark(true, aa, bb, 1)


def test_supply_sweep():
    assert worst_ratio(TRUE, A, B, 1, pri((0, 1), 1), COSTS) == F(1, 2)
    assert worst_ratio(TRUE, A, B, 3, pri((0, 1), 3), COSTS) == F(2, 3)


def test_three_types():
    true3 = (0, 0, 1, 1, 2, 2)
    a3, b3 = (F(0), F(2), F(3)), (F(4), F(4), F(4))
    costs3 = [uniform_cost(3, c) for c in (F(0), F(1, 2), F(1))] + \
        [prohibitive(3)]
    assert worst_ratio(true3, a3, b3, 2, pri((0, 1, 2), 2), costs3) == F(1, 2)
    flat = lambda p: alloc_flat(p, 2)  # noqa: E731
    assert worst_ratio(true3, a3, b3, 2, flat, costs3) == F(7, 12)


def test_audit_paradox():
    # Audit một phần làm thặng dư giảm (suất bỏ phí, chưa đủ răn đe);
    # audit chắc chắn khôi phục cân bằng tốt nhất nhưng vẫn còn cân
    # bằng tệ với thặng dư 4.
    def make(rho):
        def alloc(prof):
            pr = alloc_priority(prof, (0, 1), K)
            return tuple(pr[i] * (1 - rho) if prof[i] != TRUE[i] else pr[i]
                         for i in range(4))
        return alloc
    cost = uniform_cost(2, F(0))
    for rho, expect in ((F(1, 4), F(19, 4)), (F(1, 2), F(9, 2)),
                        (F(3, 4), F(17, 4))):
        eqs = equilibria(TRUE, A, B, cost, make(rho))
        assert [surplus(e, TRUE, A, B, cost, make(rho)) for e in eqs] == [expect]
    eqs = equilibria(TRUE, A, B, cost, make(F(1)))
    ss = sorted(surplus(e, TRUE, A, B, cost, make(F(1))) for e in eqs)
    assert ss[0] == 4 and ss[-1] == 8


def test_asymmetric_cost_direction_matters():
    cheap_in = ((F(0), F(10 ** 6)), (F(0), F(0)))   # 1->0 rẻ
    cheap_out = ((F(0), F(0)), (F(10 ** 6), F(0)))  # 0->1 rẻ
    for cost, expect in ((cheap_in, F(5)), (cheap_out, F(8))):
        eqs = equilibria(TRUE, A, B, cost, pri((0, 1)))
        assert [surplus(e, TRUE, A, B, cost, pri((0, 1)))
                for e in eqs] == [expect]


def test_comonotonic_and_alloc_sums():
    assert comonotonic(A, B)
    assert not comonotonic(A, (F(4), F(3)))
    for prof in [(0, 0, 0, 0), (0, 1, 0, 1), (1, 1, 1, 1)]:
        assert sum(alloc_priority(prof, (0, 1), K)) == K
        assert sum(alloc_flat(prof, K)) == K
        assert sum(alloc_reserved(prof, (F(1), F(1)), K)) == K
