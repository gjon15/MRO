#!/usr/bin/env python3
"""Topic 7 - analysis of the OMNeT++ results.

(Plot labels are in Slovene because they go into the report. Lines = theory,
points with bars = simulation mean and 95 % confidence interval.)

Run it from the OMNeT++ shell, after ./run_all.sh :
    python3 analysis.py
It reads results/*.sca and results/*.vec and writes figures/ and tables/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # save pictures, no window needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from omnetpp.scave import results

HERE = Path(__file__).resolve().parent
RES, FIG, TAB = HERE / "results", HERE / "figures", HERE / "tables"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)

MU = 1000.0                                # service rate [1/s]  (mean 1 ms)
P = 0.5 * (1 + np.sqrt((4 - 1) / (4 + 1))) # H2 branch probability for C^2 = 4
RHOS = [0.5, 0.8, 0.9, 1.0, 1.2]
CASES = [(1, "Poisson"), (1, "Hyper"), (2, "Poisson"), (2, "Hyper")]


def title(c, arr):
    return f"{'M' if arr == 'Poisson' else 'H2'}/M/{c}/K"


# ------------------------------------------------------------------ theory
def poisson_probs(c, K, rho):
    """Lecture formulas for M/M/c/K: probabilities p_0 ... p_K."""
    a = rho * c                            # a = lambda / mu
    p = np.ones(K + 1)
    for n in range(1, K + 1):
        p[n] = p[n - 1] * a / min(n, c)    # p_n = p_(n-1) * lambda / (min(n,c) mu)
    return p / p.sum()


def theory(c, K, rho, arr):
    """Loss probability, throughput [1/s], time in system [s], mean queue length."""
    lam = rho * c * MU
    if arr == "Poisson":
        p = poisson_probs(c, K, rho)
        loss = p[K]                        # PASTA: an arrival sees p_K
    else:
        # H2/M/c/K has no short formula: solve the Markov chain numerically.
        # State = (jobs in system n, type j of the running interarrival time).
        prob = [P, 1 - P]
        rate = [2 * P * lam, 2 * (1 - P) * lam]
        size = 2 * (K + 1)
        Q = np.zeros((size, size))
        for n in range(K + 1):
            for j in range(2):
                s = 2 * n + j
                for k in range(2):         # arrival, then draw the next type
                    Q[s, 2 * min(n + 1, K) + k] += rate[j] * prob[k]
                if n > 0:                  # service completion
                    Q[s, 2 * (n - 1) + j] += min(n, c) * MU
        np.fill_diagonal(Q, 0)
        np.fill_diagonal(Q, -Q.sum(axis=1))
        A = Q.T.copy()
        A[-1] = 1                          # replace one equation by sum(pi) = 1
        b = np.zeros(size)
        b[-1] = 1
        pi = np.linalg.solve(A, b).reshape(K + 1, 2)
        p = pi.sum(axis=1)
        arrivals = pi * rate
        loss = arrivals[K].sum() / arrivals.sum()
    n = np.arange(K + 1)
    thr = lam * (1 - loss)
    time = (n * p).sum() / thr             # Little's law, accepted jobs only
    queue = (np.maximum(n - c, 0) * p).sum()
    return loss, thr, time, queue


def min_k(c, rho, arr, limit=1e-3):
    K = c
    while theory(c, K, rho, arr)[0] >= limit:
        K += 1
    return K


# ------------------------------------------------------------------ results
def load(config):
    """One row per (rho, K): mean and 95 % confidence half-width of each metric."""
    files = str(RES / f"{config}-*.sca")
    flt = 'name =~ "dropped:count" OR name =~ "lifeTime:count" OR name =~ "lifeTime:mean"'
    raw = results.read_result_files(files, filter_expression=flt)
    sc = results.get_scalars(raw, include_itervars=True)
    runs = sc.pivot_table(index="runID", columns="name", values="value")
    iv = sc.drop_duplicates("runID").set_index("runID")[["rho", "K"]]
    runs = runs.join(iv.astype(float))

    measured = 1000.0 if config.startswith("Threshold") else 200.0   # seconds
    accepted, dropped = runs["lifeTime:count"], runs["dropped:count"]
    runs["loss"] = dropped / (dropped + accepted)
    runs["thr"] = accepted / measured
    runs["time"] = runs["lifeTime:mean"]

    rows = []
    for (rho, K), g in runs.groupby(["rho", "K"]):
        n = len(g)
        if n < 10:
            raise SystemExit(f"{config} rho={rho} K={K:.0f}: only {n} runs, need 10")
        row = {"rho": rho, "K": int(K), "n": n, "drops": g["dropped:count"].sum()}
        t = stats.t.ppf(0.975, n - 1)      # Student t for 95 %
        for m in ("loss", "thr", "time"):
            row[m] = g[m].mean()
            row[m + "_ci"] = t * g[m].std(ddof=1) / np.sqrt(n)
        rows.append(row)
    df = pd.DataFrame(rows)

    c = 1 if "MM1K" in config else 2
    arr = "Hyper" if "Hyper" in config else "Poisson"
    th = [theory(c, r.K, r.rho, arr) for r in df.itertuples()]
    df["loss_th"], df["thr_th"], df["time_th"] = (np.array([x[i] for x in th]) for i in range(3))
    df.to_csv(TAB / f"{config}.csv", index=False)
    return df


# ------------------------------------------------------------------ figures
def plot_metric(data, metric, ylabel, filename, scale=1.0, log=False):
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6), sharex=True)
    for ax, (c, arr) in zip(axes.flat, CASES):
        df = data[(c, arr)]
        for i, rho in enumerate(RHOS):
            g = df[df.rho == rho]
            color = f"C{i}"
            ax.plot(g.K, g[metric + "_th"] * scale, "-", color=color, lw=1,
                    label=f"ρ = {rho}")
            y = g[metric] * scale
            if log:
                y = y.where(y > 0)         # zero losses cannot be drawn on a log axis
            ax.errorbar(g.K, y, yerr=g[metric + "_ci"] * scale, fmt="o", ms=2.5,
                        color=color, capsize=1.5, lw=0.8)
        if log:
            ax.set_yscale("log")
            ax.set_ylim(1e-5, 1)
            ax.axhline(1e-3, color="black", ls="--", lw=0.8)
        ax.set_title(title(c, arr), fontsize=10)
        ax.grid(alpha=0.3)
    for ax in axes[1]:
        ax.set_xlabel("K")
    for ax in axes[:, 0]:
        ax.set_ylabel(ylabel)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIG / filename, dpi=200)
    plt.close(fig)


def plot_threshold(thr_data):
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.0))
    for ax, c, rho in zip(axes.flat, [1, 1, 2, 2], [0.8, 0.9, 0.8, 0.9]):
        for arr, color in (("Poisson", "C0"), ("Hyper", "C3")):
            g = thr_data[(c, arr)]
            g = g[g.rho == rho]
            xs = np.arange(g.K.min(), g.K.max() + 1)
            ax.plot(xs, [theory(c, k, rho, arr)[0] * 1000 for k in xs], color=color, lw=1,
                    label="Poissonovi prihodi" if arr == "Poisson" else "hipereksponentni (C² = 4)")
            ax.errorbar(g.K, g.loss * 1000, yerr=g.loss_ci * 1000, fmt="o", ms=3,
                        color=color, capsize=2, lw=0.8)
        ax.axhline(1, color="black", ls="--", lw=0.8)
        ax.set_title(f"c = {c},  ρ = {rho}", fontsize=10)
        ax.set_xlabel("K")
        ax.grid(alpha=0.3)
    for ax in axes[:, 0]:
        ax.set_ylabel("verjetnost izgube × 1000")
    axes[0, 0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "threshold.png", dpi=200)
    plt.close(fig)


def plot_warmup():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7))
    cases = [("Warmup_Poisson", "M/M/1/30, ρ = 1.0", theory(1, 30, 1.0, "Poisson")[3]),
             ("Warmup_Hyper", "H2/M/1/105, ρ = 0.9", theory(1, 105, 0.9, "Hyper")[3])]
    for ax, (config, name, steady) in zip(axes, cases):
        raw = results.read_result_files(str(RES / f"{config}-*.vec"),
                                        filter_expression='name =~ "queueLength:vector"')
        vec = results.get_vectors(raw)
        grid = np.arange(0, 20, 0.001)
        series = []
        for r in vec.itertuples():         # sample-and-hold on a common time grid
            idx = np.searchsorted(r.vectime, grid, side="right") - 1
            series.append(np.where(idx >= 0, r.vecvalue[np.maximum(idx, 0)], 0))
        mean = np.mean(series, axis=0)     # average over the replications
        binned = mean.reshape(100, -1).mean(axis=1)
        t = np.arange(100) * 0.2 + 0.1
        running = np.cumsum(mean) / np.arange(1, len(mean) + 1)
        ax.plot(t, binned, lw=0.9, label=f"povprečje {len(series)} ponovitev")
        ax.plot(grid, running, lw=1.2, color="C1", label="tekoče povprečje")
        ax.axhline(steady, color="black", ls=":", lw=1, label="teorija (stacionarno)")
        ax.axvline(10, color="C3", ls="--", lw=1, label="konec ogrevanja (10 s)")
        ax.set_title(name, fontsize=10)
        ax.set_xlabel("čas simulacije [s]")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("dolžina vrste")
    axes[0].legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "warmup.png", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------ main
def main():
    main_data = {(c, a): load(f"MM{c}K_{a}") for c, a in CASES}
    thr_data = {(c, a): load(f"Threshold_MM{c}K_{a}") for c, a in CASES}

    plot_warmup()
    plot_metric(main_data, "loss", "verjetnost izgube", "loss.png", log=True)
    plot_metric(main_data, "thr", "prepustnost [opravil/s]", "throughput.png")
    plot_metric(main_data, "time", "čas bivanja [ms]", "time.png", scale=1000)
    plot_threshold(thr_data)

    # 1) Is the theoretical value inside the 95 % confidence interval?
    rows = []
    for (c, a), df in main_data.items():
        # loss is compared only where at least 100 losses are expected in total
        expected = df.loss_th * df.rho * c * MU * 200 * df.n
        for m in ("loss", "thr", "time"):
            g = df[expected >= 100] if m == "loss" else df
            inside = (np.abs(g[m] - g[m + "_th"]) <= g[m + "_ci"])
            err = np.abs(g[m] / g[m + "_th"] - 1)
            rows.append({"system": title(c, a), "metric": m, "points": len(g),
                         "inside_CI": int(inside.sum()),
                         "share": inside.mean(), "median_rel_error": err.median()})
    check = pd.DataFrame(rows)
    check.to_csv(TAB / "theory_check.csv", index=False)

    # 2) and 3) smallest K with loss below 0.001
    rows = []
    for (c, a), df in thr_data.items():
        for rho in (0.8, 0.9):
            g = df[df.rho == rho].sort_values("K")
            ok = g[g.loss < 1e-3]
            if ok.empty or ok.K.iloc[0] == g.K.iloc[0]:
                raise SystemExit(f"threshold outside the simulated K range: {c} {a} {rho}")
            k_sim = int(ok.K.iloc[0])
            k_th = min_k(c, rho, a)
            s, at = ok.iloc[0], g[g.K == k_th].iloc[0]
            rows.append({"system": title(c, a), "rho": rho, "K_theory": k_th,
                         "K_simulation": k_sim, "loss_at_K_sim": s.loss, "ci": s.loss_ci,
                         "loss_at_K_theory": at.loss, "ci_theory": at.loss_ci,
                         "theory_at_K_theory": at.loss_th})
    kmin = pd.DataFrame(rows)
    kmin.to_csv(TAB / "min_K.csv", index=False)

    print("\nTheory inside the 95 % confidence interval (main series)")
    print(check.to_string(index=False))
    print("\nSmallest K with loss < 0.001")
    print(kmin.to_string(index=False))
    print(f"\nFigures: {FIG}\nTables:  {TAB}")


if __name__ == "__main__":
    main()
