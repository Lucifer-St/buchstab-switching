> **Dedicated to the 60th Anniversary of Chen's Theorem (1966–2026): Mathematics for the Millions.**
> *致陈氏定理提出60周年：为百万人的数学*

[简体中文](README.md) · **English** · [Manuscript PDF](paper/k2/main.pdf) · [Contemporaneous Work](#contemporaneous-independent-work) · [Reproduce & Submit Report](k2/reproduction-reports/README.md) · [Checksum Locks](k2/verification/v2/CHECKSUMS.md5)

---

# buchstab-switching

[`k2/`](k2/README.md) provides an **independent, end-to-end complete Lean 4 formalization** of Chen's $1+2$ problem covering **all even integers $N \ge 4 \times 10^{18}$** solely under the Generalized Riemann Hypothesis (GRH) for Dirichlet $L$-functions (`DirichletLNonvanishingRightOfHalf`, theorem `BuchstabSwitchingK2.chen_above_4e18_pure_grh`):

$$N = p + m \qquad (p \text{ prime},\; m \ge 1,\; \Omega(m) \le 2),$$

where $\Omega(m)$ counts prime factors of $m$ with multiplicity. Paired with the classical finite verification premise on $4 \le N < 4 \times 10^{18}$ (`External.SmallEvenPremise`, with $N < 200$ proved directly inside the Lean kernel), this establishes `AllEvenPrimePlusAlmostPrime 2` for **every even integer $N \ge 4$** (`BuchstabSwitchingK2.all_even_one_plus_two_pure_grh`).

[K2 Package](k2/README.md) · [Top-Level Theorem](k2/BuchstabSwitchingK2/AllEvenOnePlusTwo.lean) · [Manuscript PDF](paper/k2/main.pdf) · [v2 Verification Record](k2/reproduction-reports/v2-2026-11-29.md) · [Community Reproduction Guide](k2/reproduction-reports/README.md)

## Trust & Dependency Footprint

- **Pure Dirichlet GRH only**: Zero beyond-$\sqrt{N}$ or sub-$\sqrt{N}$ distribution conjectures and zero external analytic literature axioms on $[4 \times 10^{18}, \infty)$. Version 2 compiles all `264` rounded certificate shards across the `18` fine chunks (`SwF1RoundedAll`) and wires them directly into the top-level theorems.
- **Zero `sorry`**, **zero custom `axiom`**, **zero `native_decide`**: Every proved theorem's `#print axioms` contains strictly `[propext, Classical.choice, Quot.sound]` (or `[propext]` on decidable kernel certificates); `sorryAx` appears exclusively on the standalone specification signature in [`k2/Challenge.lean`](k2/Challenge.lean).
- **Zero third-party Lean repositories**: `k2/` depends solely on official **Lean `v4.36.0`** and pinned **Mathlib** (`fc4f59e577feb1a4956671bc04ac18aaaf8cd842`). (`k3/` and `k4/` on `main` use Lean `v4.37.0-rc1` with Mathlib `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`.)
- **Pinned upstream GRH statement**: `DirichletLNonvanishingRightOfHalf` is copied verbatim from [`lsernau/grh-lean`](https://github.com/lsernau/grh-lean/tree/72fead102f663d5c7a407964a13dc0cf9d977207) (commit `72fead102f663d5c7a407964a13dc0cf9d977207`, `grh-compact/src/Statements.lean`), with definitional agreement (`Iff.rfl`) across all five challenge predicates checked in [`k2/AxiomsCheckK2.lean`](k2/AxiomsCheckK2.lean).

## Verified v2 Snapshot & Checksum Locks (MD5 / SHA-256)

| Metric | Record |
| :--- | :--- |
| Verified proof commit | [`c47c50856b`](https://github.com/Visio-Vanitas/buchstab-switching/commit/c47c50856b) ([v2 verification record](k2/reproduction-reports/v2-2026-11-29.md)) |
| `k2/` codebase & objects | `6,960` `.lean` files, `599,884` lines, `6,953` compiled `.olean`; `1,427` switched audit pairs with `0` missing/stale ([`stats.json`](k2/verification/v2/stats.json)) |
| Fine rounded certificates | All `264` rounded shards across `18` fine chunks wired via `SwF1RoundedAll` |
| `k2/AxiomsCheckK2.lean` | **PASS** (`3.51s`; all 4 top-level theorems and `247` axiom lists strictly `[propext, Classical.choice, Quot.sound]`; [`AxiomsCheckK2.log`](k2/verification/v2/AxiomsCheckK2.log)) |
| `python3 scripts/quick_verify.py` | **4/4 PASS** ([`quick_verify.log`](k2/verification/v2/quick_verify.log)) |
| Module replay & full export | `leanchecker -v BuchstabSwitchingK2.AllEvenOnePlusTwo` **PASS** (`5.55s`, [`leanchecker.log`](k2/verification/v2/leanchecker.log)); `leanexport` of `all_even_one_plus_two_pure_grh` completed in `300.23s` (`5,665,725,784 B`, `151,053` theorem records, [`export.json`](k2/verification/v2/export.json)) |

Verified lockfiles: [`k2/verification/v2/CHECKSUMS.md5`](k2/verification/v2/CHECKSUMS.md5) · [`k2/verification/v2/CHECKSUMS.sha256`](k2/verification/v2/CHECKSUMS.sha256)

| Locked File | Bytes | MD5 | SHA-256 |
| :--- | ---: | :--- | :--- |
| [`k2/Challenge.lean`](k2/Challenge.lean) | `3,291` | `7419a9fa66a36925cbf11e4042939c45` | `0b8c7f87471eac7790454fd7228c484bb51fdf72852e5fca36e0358b83f8d61e` |
| [`k2/AxiomsCheckK2.lean`](k2/AxiomsCheckK2.lean) | `33,397` | `4418bd2a949b0699ba7f7d8d499232b4` | `1ab967a270dd4fe91d34d6e699d83cd1d2e85e8105c0daf0a7bd4b625473bdd8` |
| [`k2/BuchstabSwitchingK2/AllEvenOnePlusTwo.lean`](k2/BuchstabSwitchingK2/AllEvenOnePlusTwo.lean) | `2,333` | `21c7d9b690377e8bf9d4cb8bfa14e195` | `8540872d74e4b745a23749bb35989b2e0ec83ff7c802eaf959c059a07bc447ce` |
| [`k2/lean-toolchain`](k2/lean-toolchain) | `25` | `1d495bde372256f85d2b9ee8399626a0` | `582a63f8f9c5128067b688778c1051cf1464c3ca9d57b9325025c051c29b774a` |
| [`k2/lake-manifest.json`](k2/lake-manifest.json) | `3,236` | `1691dc8d1fbf294e5b42f1625797fb50` | `39f0cbd0a51dec94a3fc1c2011ab7aaf91fb51191daf1e78a086c5e78fc7f4be` |
| [`k2/lakefile.toml`](k2/lakefile.toml) | `555` | `472449dbc86587a6b1f2369393afabe5` | `7fbb8f535fb2480dcfee2d3dccc3c7be22e0a8c134d491d56b3276d63c39f20a` |
| [`paper/k2/main.pdf`](paper/k2/main.pdf) | `671,889` | `356c50258c4af323a81ec18ee6e23c73` | `7bcb0bcdcdd66198d43fc1a732ed75b78d081e8fcd07a7cf2d81ca5d7d390c33` |
| `theorems.ndjson` (full `leanexport`, not committed) | `5,665,725,784` | `d51f7116fb5fd57d542112ae83042d3c` | `f7395d97ce50e35cc258bde2fd26be27fd5e9f1b28c65f2a3464d70417fb54af` |

## Proof Architecture & Companion Packages

| Package | Target ($\forall$ even $N \ge 4$) | Finite Range | Asymptotic Tail |
| :--- | :--- | :--- | :--- |
| [`k2/`](k2/README.md) | **$1+2$ ($\Omega(m) \le 2$)** | `[4·10^18, 10^1600]` (18 fine chunks, `264` rounded shards) + `[10^1600, 10^25000]` (`551` coarse cells; `2,436` finite cells total) | `[10^25000, ∞)` via pure-GRH Bochner–Weil & Cesàro explicit formulas (`TailPureGRH/EastTrackClosure.lean`) |
| [`k3/`](k3/README.md) | **$1+3$ ($\Omega(m) \le 3$)** | `[4·10^18, 10^600)`: `127` slabs (one-step Buchstab–Richert weighted sieve switching) | `[10^600, ∞)`: closed `(H*)` linear sieve + Selberg $\Lambda^2$ |
| [`k4/`](k4/README.md) | **$1+4$ ($\Omega(\eta) \le 4$)** | `[4·10^18, 10^500)`: `58` Brun block slabs | `[10^500, ∞)`: closed `(H*)` linear sieve ($\varepsilon = 1/80$) |
| [`shared/`](shared/README.md) | Shared foundations | Linear-sieve & block-sieve notes (`S1`–`S6`), `(H*)`/`C₁, C₂` certifiers, and provenance inputs | — |

## Contemporaneous Independent Work

We warmly and objectively acknowledge **Our Proof** ([GitHub: `Our-Proof/The-global-1-plus-2-Goldbach-conjecture`](https://github.com/Our-Proof/The-global-1-plus-2-Goldbach-conjecture) | [Website: `our-proof.com/goldbach`](https://our-proof.com/goldbach)), led by **Zihao Shen** and **Nero Ziyu Li**, as contemporaneous independent work on the global $1+2$ problem under GRH. Notably, **Our Proof is also a Chinese research team**: on the 60th anniversary of Chen's theorem (1966–2026), it is inspiring to see two independent Chinese research teams contemporaneously push Chen's $1+2$ theorem under GRH all the way to every even integer via independent approaches. We strongly encourage readers to explore and cross-check both independent works. We congratulate the Our Proof team on this achievement. As peers, we reproduced their Section 4 certificate: all 104 runs replay with their code, and our independent re-implementation on $189\le\log N\le 4600$ gives 910 consecutive positive cells (smallest net +0.00997). Details, including what each check does and does not establish, are in [`peer-reproductions/our-proof-global-1plus2/`](peer-reproductions/our-proof-global-1plus2/README.md).

## Tribute to Professors Hua Loo-Keng & Chen Jingrun — Reproduce & Open a PR

Professor **Hua Loo-Keng** championed *"Mathematics for the Millions"*, believing that mathematics belongs to everyone who engages with it; in 1966, Professor **Chen Jingrun** announced his landmark $1+2$ theorem. Sixty years later, formal verification in Lean 4 brings that spirit to life: any researcher, engineer, student, or enthusiast can independently check every logical step of this proof on their own machine without taking any author's word on faith.

### `k2/` (`1 + 2`, primary proof)

```bash
git rev-parse HEAD
cd k2
md5sum -c verification/v2/CHECKSUMS.md5
sha256sum -c verification/v2/CHECKSUMS.sha256
lake env lean --version
lake exe cache get
lake build Challenge BuchstabSwitchingK2
lake env lean AxiomsCheckK2.lean
python3 scripts/quick_verify.py
lake env leanchecker -v BuchstabSwitchingK2.AllEvenOnePlusTwo
```

See [`k2/reproduction-reports/README.md`](k2/reproduction-reports/README.md) for optional external export verification (`leanexport`, `leanchecker-paranoid`, `lean4lean`, `nanoda_bin`, `comparator`) and open a [Pull Request](https://github.com/Visio-Vanitas/buchstab-switching/pulls) adding your report `k2/reproduction-reports/<github-handle>-<YYYY-MM-DD>.md` from [`k2/reproduction-reports/TEMPLATE.md`](k2/reproduction-reports/TEMPLATE.md).

<details>
<summary>Companion packages: <code>k3/</code> (1+3) and <code>k4/</code> (1+4)</summary>

```bash
# k3/ (1 + 3)
cd k3
lake exe cache get
lake build
lake env lean BuchstabSwitching/Sieve/AxiomsAudit.lean
lake env lean AxiomsCheckK3.lean
python3 scripts/quick_verify.py
python3 scripts/certify_omega_le_3.py
python3 scripts/generate_lean_data.py
bash comparator/run_comparator.sh

# k4/ (1 + 4)
cd k4/certificate
python3 -m unittest discover -s all_even_1p4/tests -t .
python3 -I all_even_1p4_ext/replay.py ../data/certificate/ladder_4e18_500_all.json ../data/certificate/tail/tail_at_500.json

cd ../lean/AllEvenOnePlusFour
lake exe cache get
lake build Challenge AllEvenOnePlusFour
lake env lean AxiomsCheck.lean
bash comparator/run_comparator.sh
```

</details>

## Acknowledgments

We gratefully acknowledge the support that made this work possible:

- Friends and participants from **Zhihu** and the broader online mathematics and formalization community for discussions, feedback, and encouragement;
- **Alibaba Cloud** for providing development and evaluation compute infrastructure;
- **MiniMax** and the **AI model teams** behind the automated reasoning and formalization tools used throughout this work;
- All contributors of **Million Youth's Goldbach Organization**.
