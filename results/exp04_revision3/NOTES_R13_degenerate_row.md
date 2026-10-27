# Degenerate row in `R13.csv` (audit items A-18 / D-05)

`R13.csv` is unchanged. The two rows `accuracy-matched pairs + decile cells + S1`, sample `expanded_S2` (terms `same_root`, CI -1.66 to +1.89, and `gap0`, SE 114.5, jackknife
CI -224.4 to +224.5; 18,258 pairs) are degenerate: the matched design is not estimable for that cell (the jackknife is dominated by roots whose deletion leaves
almost no matched same-month pairs). **It is not an estimate and is not used in the manuscript, in Fig. 5d, or in any test.** Every other row has a
CI width below 1 (fraction scale) (checked by `test_r13_only_known_cell_is_degenerate`).
