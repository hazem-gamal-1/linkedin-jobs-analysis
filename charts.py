"""All analysis tables and Plotly Express charts, shared by analysis.ipynb and app.py.

Each chart function takes cleaned data and returns a Chart: the Plotly figure (its title
states the finding) and one sentence to show below it. Both are built from the data passed
in, so they stay correct when the app is filtered. A function returns None when there is
not enough data to draw.
"""
from typing import Any, NamedTuple

import numpy as np
import pandas as pd
import plotly.express as px

INDIGO, VIOLET, PINK, ORANGE = "#4F46E5", "#7C3AED", "#EC4899", "#F97316"
AMBER, TEAL, SKY, GREEN, SLATE, INK = "#F59E0B", "#0D9488", "#0EA5E9", "#10B981", "#94A3B8", "#1E1B4B"
PALETTE = [INDIGO, PINK, TEAL, ORANGE, VIOLET, SKY, AMBER, GREEN]

LEVEL_ORDER = ["Internship", "Entry level", "Associate", "Mid-Senior level",
               "Director", "Executive", "Not specified"]
MIN_N = 100      # smallest group used when comparing shares
MIN_PAY_N = 30   # smallest group used when comparing median pay

# colour scales: light to strong
BLUES = ["#A5B4FC", "#6366F1", "#4338CA"]
PINKS = ["#F9A8D4", "#EC4899", "#BE185D"]
TEALS = ["#5EEAD4", "#14B8A6", "#0F766E"]
SUNSET = ["#FCD34D", "#F97316", "#DB2777"]
PURPLES = ["#C4B5FD", "#8B5CF6", "#5B21B6"]
HEAT = ["#F8FAFC", "#C7D2FE", "#818CF8", "#4F46E5", "#312E81"]
HEAT_PINK = ["#FFF7ED", "#FED7AA", "#FB923C", "#DB2777", "#831843"]


class Chart(NamedTuple):
    fig: Any
    note: str


def _finish(fig, title, height=440):
    fig.update_layout(
        title=dict(text=title, x=0.01, xanchor="left", font=dict(size=17, color=INK)),
        height=height, margin=dict(l=10, r=30, t=70, b=40),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=13, color="#334155"),
        hoverlabel=dict(bgcolor="white", font_size=13),
    )
    fig.update_xaxes(gridcolor="#EEF2F7", zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor="#EEF2F7", zeroline=False, automargin=True)
    return fig


# =================================================================== tables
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


def levels_present(jobs, min_n=MIN_N):
    return [x for x in LEVEL_ORDER if (jobs["experience"] == x).sum() >= min_n]


def _links_with_jobs(jobs, links):
    return links.merge(jobs, on="job_id")


def title_profiles(jobs, skill_links, n=10):
    """% of each top title carrying its leading job functions."""
    sj = _links_with_jobs(jobs, skill_links)
    if sj.empty:
        return pd.DataFrame()
    top = jobs[jobs["job_id"].isin(sj["job_id"])]["title"].value_counts().head(n)
    table = pd.crosstab(sj["title"], sj["skill_name"]).reindex(top.index).div(top, axis=0) * 100
    keep = table.apply(lambda r: r.nlargest(2).index.tolist(), axis=1).explode().unique()
    return table[keep]


def function_by_level(jobs, skill_links, n=10):
    """% of each level's tagged postings carrying each of the top job functions."""
    sj = _links_with_jobs(jobs, skill_links)
    levels = levels_present(jobs)
    if sj.empty or not levels:
        return pd.DataFrame()
    top = tag_share(jobs, skill_links, "skill_name").head(n).index
    totals = jobs[jobs["job_id"].isin(sj["job_id"])]["experience"].value_counts()
    table = pd.crosstab(sj["skill_name"], sj["experience"]).div(totals, axis=1)
    return table.reindex(index=top, columns=levels) * 100


def worktype_by_level(jobs):
    levels = levels_present(jobs)
    if not levels:
        return pd.DataFrame()
    return pd.crosstab(jobs["experience"], jobs["work_type"], normalize="index").reindex(levels) * 100


def industry_by_state(jobs, industry_links, n_states=8, n_industries=8):
    states = top_values(jobs, "state", n_states, ["Unknown"]).index
    industries = tag_share(jobs, industry_links, "industry_name").head(n_industries).index
    ij = _links_with_jobs(jobs, industry_links)
    sub = ij[ij["state"].isin(states) & ij["industry_name"].isin(industries)]
    if sub.empty:
        return pd.DataFrame()
    table = pd.crosstab(sub["industry_name"], sub["state"])
    return table.reindex(index=industries, columns=states, fill_value=0)


def remote_by_level_worktype(jobs, min_n=MIN_N):
    levels = levels_present(jobs, min_n)
    types = jobs["work_type"].value_counts().loc[lambda x: x >= min_n].index
    if not levels or len(types) == 0:
        return pd.DataFrame()
    g = jobs[jobs["work_type"].isin(types)].groupby(["experience", "work_type"])["is_remote"].agg(["count", "mean"])
    return (g["mean"].where(g["count"] >= min_n) * 100).unstack().reindex(index=levels, columns=types)


def remote_by_function_level(jobs, skill_links, n=10, min_n=MIN_N):
    sj = _links_with_jobs(jobs, skill_links)
    levels = levels_present(jobs, min_n)
    if sj.empty or not levels:
        return pd.DataFrame()
    top = tag_share(jobs, skill_links, "skill_name").head(n).index
    g = sj.groupby(["skill_name", "experience"])["is_remote"].agg(["count", "mean"])
    return (g["mean"].where(g["count"] >= min_n) * 100).unstack().reindex(index=top, columns=levels)


def pay_by_function_level(jobs, skill_links, n=10, min_n=MIN_PAY_N):
    """Median pay in USD thousands."""
    sj = _links_with_jobs(jobs, skill_links).dropna(subset=["annual_salary"])
    levels = levels_present(jobs)
    if sj.empty or not levels:
        return pd.DataFrame()
    top = tag_share(jobs, skill_links, "skill_name").head(n).index
    g = sj.groupby(["skill_name", "experience"])["annual_salary"].agg(["size", "median"])
    return (g["median"].where(g["size"] >= min_n) / 1000).unstack().reindex(index=top, columns=levels)


def column_wins(table, higher, lower):
    """In how many comparable rows is column `higher` above column `lower`?"""
    if not {higher, lower}.issubset(table.columns):
        return 0, 0
    pair = table[[higher, lower]].dropna()
    return int((pair[higher] > pair[lower]).sum()), len(pair)


# =================================================================== chart builders
def _hbar(series, title, xlabel, note, scale=BLUES, value_format=",.0f", suffix=""):
    """Horizontal bars in the given order, first item at the top."""
    if series is None or len(series) == 0:
        return None
    data = pd.DataFrame({"label": [str(i) for i in series.index], "value": series.to_numpy()})
    fig = px.bar(data, x="value", y="label", orientation="h", color="value",
                 color_continuous_scale=scale, labels={"value": xlabel, "label": ""})
    fig.update_traces(texttemplate="%{x:" + value_format + "}" + suffix, textposition="outside",
                      cliponaxis=False, hovertemplate="%{y}: %{x:" + value_format + "}" + suffix + "<extra></extra>")
    fig.update_yaxes(type="category", categoryorder="array", categoryarray=data["label"].tolist()[::-1],
                     showgrid=False)
    fig.update_xaxes(range=[0, max(float(data["value"].max()), 1) * 1.15])
    fig.update_layout(coloraxis_showscale=False, bargap=0.25)
    return Chart(_finish(fig, title, height=max(380, 30 * len(data) + 130)), note)


def _share_bar(share, title, xlabel, note, scale=BLUES):
    return _hbar(share, title, xlabel, note, scale, value_format=".1f", suffix="%")


def _donut(series, title, note, colors=PALETTE):
    if series is None or len(series) == 0:
        return None
    data = pd.DataFrame({"label": [str(i) for i in series.index], "postings": series.to_numpy()})
    fig = px.pie(data, names="label", values="postings", hole=0.62, color="label",
                 color_discrete_sequence=colors)
    fig.update_traces(sort=False, textinfo="percent", textposition="inside",
                      marker=dict(line=dict(color="white", width=2)),
                      hovertemplate="%{label}: %{value:,} postings (%{percent})<extra></extra>")
    fig.add_annotation(text=f"<b>{data['postings'].sum():,}</b><br>postings", showarrow=False,
                       x=0.5, y=0.5, font=dict(size=16, color=INK))
    fig.update_layout(legend=dict(orientation="h", y=-0.08))
    return Chart(_finish(fig, title), note)


def _heat(table, title, note, value_format=".1f", colorbar="%", scale=HEAT):
    if table is None or table.empty or table.notna().sum().sum() == 0:
        return None
    values = table.astype(float)
    text = [["" if pd.isna(v) else format(v, value_format) for v in row] for row in values.to_numpy()]
    fig = px.imshow(values, aspect="auto", color_continuous_scale=scale,
                    labels=dict(x="", y="", color=colorbar))
    fig.update_traces(text=text, texttemplate="%{text}",
                      hovertemplate="%{y}<br>%{x}<br>%{text}<extra></extra>", xgap=3, ygap=3)
    fig.update_xaxes(showgrid=False, type="category", tickangle=-25)
    fig.update_yaxes(showgrid=False, type="category")
    return Chart(_finish(fig, title, height=max(430, 40 * len(values) + 170)), note)


# ------------------------------------------------------------ demand
def top_titles(jobs, n=12):
    counts = jobs["title"].value_counts()
    if counts.empty:
        return None
    return _hbar(counts.head(n), f"{counts.index[0]} is the most posted title ({counts.iloc[0]:,})", "Postings",
                 f"There are {counts.size:,} different titles, and the top one is only {counts.iloc[0] / len(jobs):.2%} "
                 "of postings, so search more than one title.", BLUES)


def job_functions(jobs, skill_links, n=12):
    share = tag_share(jobs, skill_links, "skill_name")
    if share.empty:
        return None
    return _share_bar(share.head(n), f"{share.index[0]} is the most frequent job function ({share.iloc[0]:.1f}%)",
                      "Share of postings that have a job function (%)",
                      "A posting can have several job functions, so the shares can add to more than 100%.", PURPLES)


def industries(jobs, industry_links, n=12):
    share = tag_share(jobs, industry_links, "industry_name")
    if share.empty:
        return None
    lead = ", ".join(f"{k} ({v:.1f}%)" for k, v in share.head(3).items())
    return _share_bar(share.head(n), f"{share.index[0]} is the largest industry ({share.iloc[0]:.1f}%)",
                      "Share of postings that have an industry (%)", f"The leading industries are {lead}.", TEALS)


# ------------------------------------------------------------ places and employers
def state_map(jobs):
    counts = top_values(jobs, "state", 60, ["Unknown"])
    if counts.empty:
        return None
    data = counts.rename_axis("state").reset_index(name="postings")
    fig = px.choropleth(data, locations="state", locationmode="USA-states", scope="usa", color="postings",
                        color_continuous_scale=HEAT, labels={"postings": "Postings"})
    fig.update_traces(hovertemplate="%{location}: %{z:,} postings<extra></extra>")
    unknown = (jobs["state"] == "Unknown").mean()
    return Chart(_finish(fig, f"{counts.index[0]} has the most postings ({counts.iloc[0]:,})", height=480),
                 f"These are counts, not rates per resident; {unknown:.1%} of these postings have no clear state.")


def top_states(jobs, n=12):
    counts = top_values(jobs, "state", n, ["Unknown"])
    if counts.empty:
        return None
    return _hbar(counts, f"The top states are {', '.join(counts.index[:3])}", "Postings",
                 f"The five largest states shown hold {counts.head(5).sum() / len(jobs):.1%} of these postings.", SUNSET)


def top_companies(jobs, n=12):
    counts = top_values(jobs, "company", n)
    if counts.empty:
        return None
    return _hbar(counts, f"{counts.index[0]} advertises the most ({counts.iloc[0]:,} postings)", "Postings",
                 f"The top {len(counts)} advertisers post {counts.sum() / len(jobs):.1%} of these adverts; "
                 "some are job boards or staffing firms.", PINKS)


def company_sizes(jobs):
    counts = jobs["company_size"].value_counts()
    if counts.empty:
        return None
    counts = counts.reindex(sorted(counts.index, key=lambda code: (code == "Unknown", code)))
    known = counts.drop("Unknown", errors="ignore")
    title = (f"Size code {known.idxmax()} has the most postings among known codes" if len(known)
             else "Company size is unknown for these postings")
    return _hbar(counts, title, "Postings",
                 "Size codes run from 1 to 7 as given in the data; they are not head counts.", SUNSET)


def daily_postings(jobs):
    if jobs.empty:
        return None
    daily = jobs.groupby(jobs["listed_date"].dt.floor("D")).size().asfreq("D", fill_value=0)
    data = daily.rename_axis("date").reset_index(name="postings")
    fig = px.area(data, x="date", y="postings", markers=True, color_discrete_sequence=[VIOLET],
                  labels={"date": "Listing date", "postings": "Postings"})
    fig.update_traces(hovertemplate="%{x|%d %b %Y}: %{y:,} postings<extra></extra>")
    return Chart(_finish(fig, f"Listing dates are uneven: the busiest day has {daily.max():,} postings"),
                 f"The busiest day is {daily.idxmax():%d %B}; this uneven pattern must not be read as a hiring trend.")


# ------------------------------------------------------------ job terms and remote work
def work_types(jobs):
    counts = jobs["work_type"].value_counts()
    if counts.empty:
        return None
    return _donut(counts, f"{counts.index[0]} makes up {counts.iloc[0] / len(jobs):.1%} of postings",
                  "Work type describes the contract offered in the advert.")


def experience_levels(jobs):
    share = (jobs["experience"].value_counts(normalize=True) * 100).reindex(LEVEL_ORDER).dropna()
    if share.empty:
        return None
    stated = share.drop("Not specified", errors="ignore")
    title = (f"{stated.idxmax()} is the most common stated level ({stated.max():.1f}%)"
             if len(stated) else "No experience level is stated")
    return _share_bar(share, title, "Share of postings (%)",
                      f"{share.get('Not specified', 0):.1f}% of these postings state no experience level.", BLUES)


def remote_split(jobs):
    counts = jobs["remote"].value_counts().reindex(["Remote", "Not flagged"]).dropna().astype(int)
    if counts.empty:
        return None
    pct = jobs["is_remote"].mean()
    return _donut(counts, f"{pct:.1%} of postings are flagged remote",
                  "'Not flagged' does not prove that a job is on-site, and hybrid work cannot be identified.",
                  colors=[PINK, "#CBD5E1"] if "Remote" in counts.index else ["#CBD5E1"])


def remote_rate(df, group, label, order=None, min_n=MIN_N, n=None):
    rates = group_rate(df, group, min_n=min_n)
    if rates.empty:
        return None
    ranked = rates.sort_values(ascending=False)
    shown = rates.reindex([x for x in order if x in rates.index]) if order else ranked.head(n or len(ranked))
    note = (f"The highest is {ranked.index[0]} ({ranked.iloc[0]:.1f}%) and the lowest is {ranked.index[-1]} "
            f"({ranked.iloc[-1]:.1f}%); groups under {min_n} postings are hidden.")
    return _share_bar(shown, f"By {label}, remote flags peak at {ranked.index[0]} ({ranked.iloc[0]:.1f}%)",
                      "Flagged remote (%)", note, SUNSET)


# ------------------------------------------------------------ pay
def salary_distribution(jobs, bins=45):
    pay = jobs["annual_salary"].dropna()
    if len(pay) < MIN_PAY_N:
        return None
    shown = pay[pay <= pay.quantile(.99)] / 1000
    counts, edges = np.histogram(shown, bins=bins)
    data = pd.DataFrame({"salary": (edges[:-1] + edges[1:]) / 2, "postings": counts})
    fig = px.bar(data, x="salary", y="postings", color="salary", color_continuous_scale=[SKY, INDIGO, PINK],
                 labels={"salary": "Yearly pay, USD thousands (top 1% not shown)", "postings": "Postings"})
    fig.update_traces(hovertemplate="Around $%{x:.0f}K: %{y:,} postings<extra></extra>")
    fig.add_vline(x=pay.median() / 1000, line_color=INK, line_width=2.5,
                  annotation_text=f"Median ${pay.median() / 1000:,.1f}K", annotation_position="top left")
    fig.add_vline(x=pay.mean() / 1000, line_color=ORANGE, line_width=2.5, line_dash="dash",
                  annotation_text=f"Mean ${pay.mean() / 1000:,.1f}K", annotation_position="top right")
    fig.update_layout(coloraxis_showscale=False, bargap=0.05)
    return Chart(_finish(fig, f"The median yearly salary is ${pay.median() / 1000:,.1f}K (n = {len(pay):,})"),
                 f"The middle half lies between ${pay.quantile(.25):,.0f} and ${pay.quantile(.75):,.0f}; "
                 "the median is used because high salaries pull the mean.")


def pay_ranges(df, group, label, order=None, n=12, min_n=MIN_PAY_N):
    """Dot = median pay, line = middle 50%."""
    summary = pay_summary(df, group, min_n)
    if summary.empty:
        return None
    best, best_value = summary.index[0], summary["median"].iloc[0]
    low, low_value = summary.index[-1], summary["median"].iloc[-1]
    s = summary.reindex([x for x in order if x in summary.index]) if order else summary.head(n)
    data = pd.DataFrame({
        "label": [str(i) for i in s.index], "median": s["median"].to_numpy() / 1000,
        "above": (s["p75"] - s["median"]).to_numpy() / 1000, "below": (s["median"] - s["p25"]).to_numpy() / 1000,
        "salaries": s["n"].to_numpy(), "p25": s["p25"].to_numpy() / 1000, "p75": s["p75"].to_numpy() / 1000})
    fig = px.scatter(data, x="median", y="label", error_x="above", error_x_minus="below", color="median",
                     color_continuous_scale=[SKY, INDIGO, PINK], custom_data=["p25", "p75", "salaries"],
                     labels={"median": "USD thousands per year (dot = median, line = middle 50%)", "label": ""})
    fig.update_traces(marker_size=14, error_x=dict(thickness=5, width=0, color="rgba(99,102,241,0.30)"),
                      hovertemplate="%{y}<br>Median $%{x:.1f}K<br>Middle half $%{customdata[0]:.1f}K to "
                                    "$%{customdata[1]:.1f}K<br>%{customdata[2]:,} salaries<extra></extra>")
    fig.update_yaxes(type="category", categoryorder="array", categoryarray=data["label"].tolist()[::-1])
    fig.update_layout(coloraxis_showscale=False)
    note = (f"Among groups with at least {min_n} salaries, the median ranges from ${low_value / 1000:,.1f}K "
            f"({low}) to ${best_value / 1000:,.1f}K ({best}).")
    return Chart(_finish(fig, f"By {label}, median pay is highest for {best} (${best_value / 1000:,.1f}K)",
                         height=max(400, 34 * len(data) + 140)), note)


def remote_pay(jobs):
    table = remote_pay_table(jobs)
    if table.empty:
        return None
    data = (table[["Not flagged", "Remote"]].div(1000).rename_axis("experience").reset_index()
            .melt(id_vars="experience", var_name="remote", value_name="pay"))
    fig = px.bar(data, x="experience", y="pay", color="remote", barmode="group",
                 color_discrete_map={"Not flagged": SLATE, "Remote": PINK},
                 labels={"experience": "", "pay": "Median yearly pay (USD thousands)", "remote": ""})
    fig.update_traces(texttemplate="$%{y:.0f}K", textposition="outside", cliponaxis=False,
                      hovertemplate="%{x}: $%{y:.1f}K<extra>%{fullData.name}</extra>")
    fig.update_layout(legend=dict(orientation="h", y=1.02, x=0))
    higher = int((table["difference_%"] > 0).sum())
    note = (f"The gap ranges from {table['difference_%'].min():+.1f}% to {table['difference_%'].max():+.1f}%. "
            "Only experience level is held fixed, so this does not show that remote work raises pay.")
    return Chart(_finish(fig, f"Remote median pay is higher in {higher} of {len(table)} comparable levels",
                         height=480), note)


# ------------------------------------------------------------ patterns across two or three variables
def title_profile_heatmap(jobs, skill_links):
    table = title_profiles(jobs, skill_links)
    if table.empty:
        return None
    return _heat(table, "Popular titles often carry a second job function",
                 "Each cell is the share of that title's postings tagged with the job function; read along each row.",
                 value_format=".0f")


def function_level_heatmap(jobs, skill_links):
    table = function_by_level(jobs, skill_links)
    if table.empty or table.notna().sum().sum() == 0:
        return None
    row, col = table.stack().idxmax()
    return _heat(table, "The job-function mix changes with experience level",
                 f"The strongest cell is {row} at {col} level ({table.loc[row, col]:.1f}% of that level's postings).")


def worktype_level_heatmap(jobs):
    table = worktype_by_level(jobs)
    if table.empty:
        return None
    note = "Each row adds up to 100% of the postings at that experience level."
    if "Full-time" in table:
        note = (f"The full-time share ranges from {table['Full-time'].min():.1f}% ({table['Full-time'].idxmin()}) "
                f"to {table['Full-time'].max():.1f}% ({table['Full-time'].idxmax()}).")
    return _heat(table, "Work type depends on experience level", note, scale=HEAT_PINK)


def industry_state_heatmap(jobs, industry_links):
    table = industry_by_state(jobs, industry_links)
    if table.empty:
        return None
    industry, state = table.stack().idxmax()
    return _heat(table, "Each leading state has its own industry mix",
                 f"The largest combination shown is {industry} in {state} ({int(table.loc[industry, state]):,} postings).",
                 value_format=",.0f", colorbar="Postings")


def remote_level_worktype_heatmap(jobs):
    table = remote_by_level_worktype(jobs)
    if table.empty or table.notna().sum().sum() == 0:
        return None
    wins, compared = column_wins(table, "Contract", "Full-time")
    note = f"Blank cells have fewer than {MIN_N} postings."
    if compared:
        note = f"Contract has a higher remote share than full-time in {wins} of {compared} comparable levels. " + note
    return _heat(table, "Remote share by experience level and work type", note, scale=HEAT_PINK)


def remote_function_level_heatmap(jobs, skill_links):
    table = remote_by_function_level(jobs, skill_links)
    if table.empty or table.notna().sum().sum() == 0:
        return None
    wins, compared = column_wins(table, "Mid-Senior level", "Entry level")
    note = f"Blank cells have fewer than {MIN_N} postings."
    if compared:
        note = f"Mid-Senior has a higher remote share than Entry level in {wins} of {compared} job functions. " + note
    return _heat(table, "Remote share by job function and experience level", note, scale=HEAT_PINK)


def pay_function_level_heatmap(jobs, skill_links):
    table = pay_by_function_level(jobs, skill_links)
    if table.empty or table.notna().sum().sum() == 0:
        return None
    wins, compared = column_wins(table, "Mid-Senior level", "Entry level")
    note = f"Values are USD thousands per year; blank cells have fewer than {MIN_PAY_N} salaries."
    if compared:
        note = f"Mid-Senior median pay is above Entry level in {wins} of {compared} job functions. " + note
    return _heat(table, "Pay depends on both job function and experience level", note,
                 value_format=".0f", colorbar="USD K")


# ------------------------------------------------------------ benefits
def benefits_chart(jobs, benefit_links, n=12):
    share = tag_share(jobs, benefit_links, "type")
    if share.empty:
        return None
    covered = benefit_links[benefit_links["job_id"].isin(jobs["job_id"])]["job_id"].nunique() / len(jobs)
    return _share_bar(share.head(n), f"{share.index[0]} is the most mentioned benefit ({share.iloc[0]:.1f}%)",
                      "Share of postings that list any benefit (%)",
                      f"Only {covered:.1%} of these postings have any benefit data; missing data does not mean "
                      "no benefits.", PURPLES)


# ------------------------------------------------------------ data quality
def missing_values(missing_pct):
    """missing_pct: Series of % missing per raw column."""
    shown = missing_pct[missing_pct > 0].sort_values(ascending=False)
    if shown.empty:
        return None
    return _share_bar(shown, f"{shown.index[0]} is the emptiest column ({shown.iloc[0]:.1f}% missing)", "Missing (%)",
                      f"{int((shown > 50).sum())} of the loaded columns are more than half empty, "
                      "so each result depends on which postings have the data.", BLUES)


def excluded_salaries(status_counts):
    """status_counts: Series of salary records per status, including 'Valid'."""
    excluded = status_counts.drop("Valid", errors="ignore").sort_values(ascending=False)
    if excluded.empty:
        return None
    return _hbar(excluded, f"{int(excluded.sum()):,} salary records are excluded from pay results", "Records",
                 f"The largest reason is '{excluded.index[0]}' ({int(excluded.iloc[0]):,} records); "
                 "each record is counted under the first rule it breaks.", SUNSET)
