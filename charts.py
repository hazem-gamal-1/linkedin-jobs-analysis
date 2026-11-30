"""Charts and summary tables shared by analysis.ipynb and app.py.

Every function takes already-cleaned data and returns a Matplotlib figure, so the
notebook and the app always draw a result the same way. Chart titles are built
from the data passed in, so they stay correct when the app is filtered.
Functions return None when there is not enough data to draw.
"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

TEAL, AMBER, CORAL, NAVY, GREY = "#0F766E", "#E89B2D", "#D95D4A", "#152B3C", "#7C8B96"
LEVEL_ORDER = ["Internship", "Entry level", "Associate", "Mid-Senior level",
               "Director", "Executive", "Not specified"]
MIN_N = 100      # smallest group used when comparing shares
MIN_PAY_N = 30   # smallest group used when comparing median pay


def set_style():
    sns.set_theme(style="whitegrid", palette=[TEAL, AMBER, CORAL, NAVY, GREY])
    plt.rcParams.update({
        "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False,
        "grid.alpha": 0.35, "legend.frameon": False,
    })


# ---------------------------------------------------------------- tables
def top_values(df, col, n=10, exclude=()):
    s = df[col].dropna()
    return s[~s.isin(exclude)].value_counts().head(n)


def tag_share(jobs, links, col):
    """% of *tagged postings* carrying each tag (a posting can have several)."""
    sub = links[links["job_id"].isin(jobs["job_id"])]
    n = sub["job_id"].nunique()
    if n == 0:
        return pd.Series(dtype=float)
    return sub.groupby(col)["job_id"].nunique().sort_values(ascending=False) / n * 100


def group_rate(df, group, flag="is_remote", min_n=MIN_N):
    g = df.groupby(group)[flag].agg(["count", "mean"])
    return g[g["count"] >= min_n]["mean"] * 100


def pay_summary(df, group, min_n=MIN_PAY_N):
    """Median and quartiles of annual pay, only for groups with enough salaries."""
    g = df.dropna(subset=["annual_salary"]).groupby(group)["annual_salary"]
    out = pd.DataFrame({"n": g.size(), "p25": g.quantile(.25),
                        "median": g.median(), "p75": g.quantile(.75)})
    return out[out["n"] >= min_n].sort_values("median", ascending=False)


# ---------------------------------------------------------------- figures
def bar(series, title, xlabel="Postings", fmt="{:,.0f}", color=TEAL, size=(9, 5)):
    if series is None or len(series) == 0:
        return None
    data = series.iloc[::-1]
    # grow the figure when there are many bars, so labels never overlap
    fig, ax = plt.subplots(figsize=(size[0], max(size[1], .3 * len(data) + 1.2)))
    ax.barh([str(i) for i in data.index], data.values, color=color)
    ax.bar_label(ax.containers[0], labels=[fmt.format(v) for v in data.values], padding=3, fontsize=9)
    ax.set_xlim(0, data.max() * 1.18 if data.max() > 0 else 1)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def count_chart(df, col, what, n=10, exclude=()):
    s = top_values(df, col, n, exclude)
    if s.empty:
        return None
    return bar(s, f"{s.index[0]} is the most common {what} ({s.iloc[0]:,} postings)")


def share_chart(series, title, xlabel="Postings (%)", n=None, color=TEAL, size=(9, 5)):
    s = series.head(n) if n else series
    return bar(s, title, xlabel=xlabel, fmt="{:.1f}%", color=color, size=size)


def work_type_chart(df):
    s = df["work_type"].value_counts(normalize=True) * 100
    if s.empty:
        return None
    return share_chart(s, f"{s.index[0]} makes up {s.iloc[0]:.1f}% of these postings")


def experience_chart(df):
    s = (df["experience"].value_counts(normalize=True) * 100).reindex(LEVEL_ORDER).dropna()
    if s.empty:
        return None
    stated = s.drop("Not specified", errors="ignore")
    title = (f"{stated.idxmax()} is the most common stated level ({stated.max():.1f}%)"
             if len(stated) else "No experience level is stated")
    return share_chart(s, title, color=NAVY)


def remote_rate_chart(df, group, label, order=None, min_n=MIN_N):
    s = group_rate(df, group, min_n=min_n)
    if s.empty:
        return None
    s = s.reindex([x for x in order if x in s.index]) if order else s.sort_values(ascending=False)
    return share_chart(s, f"By {label}, remote flags peak at {s.idxmax()} ({s.max():.1f}%)",
                       xlabel="Flagged remote (%)", color=AMBER)


def heatmap(table, title, fmt=".1f", size=(11, 5.5), cbar_label=None):
    if table is None or table.empty or table.notna().sum().sum() == 0:
        return None
    fig, ax = plt.subplots(figsize=size)
    sns.heatmap(table, annot=True, fmt=fmt, cmap="BuGn", ax=ax,
                cbar_kws={"label": cbar_label} if cbar_label else None)
    ax.set_title(title)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(axis="x", rotation=30)
    for label in ax.get_xticklabels():
        label.set_ha("right")
    ax.tick_params(axis="y", rotation=0)
    fig.tight_layout()
    return fig


def salary_hist(df):
    s = df["annual_salary"].dropna()
    if len(s) < MIN_PAY_N:
        return None
    fig, ax = plt.subplots(figsize=(10, 4.8))
    cap = s.quantile(.99)
    ax.hist(s[s <= cap] / 1000, bins=45, color=TEAL, edgecolor="white")
    ax.axvline(s.median() / 1000, color=CORAL, lw=2.5, label=f"Median ${s.median()/1000:,.1f}K")
    ax.axvline(s.mean() / 1000, color=NAVY, lw=2, ls="--", label=f"Mean ${s.mean()/1000:,.1f}K")
    shape = "right-skewed" if s.mean() > s.median() else "not right-skewed"
    ax.set_title(f"Annual pay is {shape}: median ${s.median()/1000:,.1f}K (n = {len(s):,})")
    ax.set_xlabel("Annual salary, USD thousands (top 1% not shown)")
    ax.set_ylabel("Postings")
    ax.legend()
    fig.tight_layout()
    return fig


def pay_chart(df, group, label, order=None, n=10, min_n=MIN_PAY_N, data=None):
    """Median pay (dot) with the middle 50% (line). `data` overrides `df` for tag tables."""
    s = pay_summary(df if data is None else data, group, min_n)
    if s.empty:
        return None
    best, best_value = s.index[0], s["median"].iloc[0]
    s = s.reindex([x for x in order if x in s.index]) if order else s.head(n)
    s = s.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9.5, max(3.5, .45 * len(s) + 1.6)))
    names = [f"{i}  (n={int(c):,})" for i, c in zip(s.index, s["n"])]
    ax.hlines(names, s["p25"] / 1000, s["p75"] / 1000, color=TEAL, alpha=.35, lw=7)
    ax.scatter(s["median"] / 1000, names, color=NAVY, s=60, zorder=3)
    for y, v in enumerate(s["median"]):
        ax.annotate(f"${v/1000:,.0f}K", (v / 1000, y), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=9)
    ax.set_title(f"By {label}, median pay is highest for {best} (${best_value/1000:,.0f}K)")
    ax.set_xlabel("USD thousands per year: dot = median, line = middle 50%")
    ax.margins(y=.1)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def remote_pay_table(df, min_n=MIN_PAY_N):
    """Median pay for remote vs not-flagged postings *inside each experience level*."""
    d = df.dropna(subset=["annual_salary"])
    g = d.groupby(["experience", "remote"])["annual_salary"].agg(["size", "median"])
    med = g["median"].where(g["size"] >= min_n).unstack()
    if not {"Remote", "Not flagged"}.issubset(med.columns):
        return pd.DataFrame()
    med = med.reindex([x for x in LEVEL_ORDER if x in med.index]).dropna()
    med["difference_%"] = (med["Remote"] / med["Not flagged"] - 1) * 100
    return med


def remote_pay_chart(df):
    t = remote_pay_table(df)
    if t.empty:
        return None
    fig, ax = plt.subplots(figsize=(10, 5))
    (t[["Not flagged", "Remote"]] / 1000).plot.bar(ax=ax, color=[GREY, AMBER], width=.75)
    for c in ax.containers:
        ax.bar_label(c, fmt="$%.0fK", fontsize=9, padding=2)
    higher = int((t["difference_%"] > 0).sum())
    ax.set_title(f"Remote median pay is higher in {higher} of {len(t)} comparable experience levels")
    ax.set_ylabel("Median annual salary (USD thousands)")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0))
    ax.margins(y=.12)
    fig.tight_layout()
    return fig


def daily_chart(df):
    if df.empty:
        return None
    daily = df.groupby(df["listed_date"].dt.floor("D")).size().asfreq("D", fill_value=0)
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(daily.index, daily, color=GREY, alpha=.6, label="Daily")
    ax.plot(daily.index, daily.rolling(7, min_periods=1).mean(), color=TEAL, lw=2.5, label="7-day average")
    ax.set_title(f"Listing dates are uneven: the busiest day has {daily.max():,} postings")
    ax.set_ylabel("Postings")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    return fig
