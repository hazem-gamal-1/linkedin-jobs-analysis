"""The LinkedIn Job Hunt: Streamlit app.  Run locally with:  uv run streamlit run app.py"""
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

import charts as C

DATA = Path(__file__).parent / "data"
FILES = ["jobs", "job_skills", "job_industries", "job_benefits"]
TEAM = "Hazem Gamal · Menna Osama · Ahmed Essam"

# Indigo & Amber palette: indigo for structure and data, amber reserved for emphasis.
INK = "#1E1E32"
PRIMARY = "#4F46E5"   # indigo
DEEP = "#1E1B4B"      # midnight indigo
ACCENT = "#F59E0B"    # amber, the single warm accent
ACCENT_TEXT = "#B45309"  # darker amber, readable as text on white
NEUTRAL = "#CBD0DC"   # "Not flagged" and other background groups
GRID = "#E9EAF3"
INK_SOFT = "#3F4261"
INK_MUTED = "#5F647E"
CHART_FONT = "Plus Jakarta Sans, Inter, Segoe UI, Arial, sans-serif"

st.set_page_config(page_title="The LinkedIn Job Hunt", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap');

:root {
    --night: #1E1B4B;
    --night-2: #2E2A72;
    --primary: #4F46E5;
    --primary-deep: #3730A3;
    --primary-light: #A5B4FC;
    --primary-soft: #EEF2FF;
    --accent: #F59E0B;
    --canvas: #F8F8FC;
    --surface: #FFFFFF;
    --border: #E3E4F0;
    --ink: #1E1E32;
    --ink-soft: #3F4261;
    --muted: #5F647E;
    --display: 'Sora', 'Plus Jakarta Sans', sans-serif;
}

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--ink);
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(900px 420px at 85% -8%, rgba(165, 180, 252, 0.28), transparent 70%),
        var(--canvas);
}
[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

.block-container { padding-top: 2rem; padding-bottom: 3.5rem; max-width: 1280px; }

/* ---------- Sidebar: light indigo panel ---------- */
[data-testid="stSidebar"] {
    background: #F1F2FB;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebarNav"] {
    padding: 0.75rem 0 0.5rem 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 0.75rem;
}
[data-testid="stSidebarNav"] a {
    border-radius: 10px;
    margin: 2px 10px;
    padding: 0.45rem 0.8rem;
    font-weight: 500;
    color: var(--ink-soft);
    transition: background-color 0.15s ease, color 0.15s ease;
}
[data-testid="stSidebarNav"] a:hover { background: var(--primary-soft); color: var(--primary-deep); }
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background: #E0E7FF;
    color: var(--primary-deep);
    font-weight: 700;
    box-shadow: inset 3px 0 0 var(--accent);
}
[data-testid="stNavSectionHeader"], [data-testid="stSidebarNav"] span[data-testid="stNavSectionHeader"] { color: var(--muted); }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] [data-testid="stRadio"] label p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: var(--ink-soft) !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] > div {
    border-radius: 10px;
    background: #FFFFFF;
    border: 1px solid var(--border);
}

.sidebar-brand { padding: 0.25rem 0 0.8rem 0; border-bottom: 1px solid var(--border); margin-bottom: 0.9rem; }
.sidebar-brand .kicker { font-size: 0.78rem; font-weight: 600; color: var(--primary); margin-bottom: 0.15rem; }
.sidebar-brand .heading { font-family: var(--display); font-size: 1.2rem; font-weight: 700; color: var(--ink); letter-spacing: -0.01em; }

.match-pill {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 11px 13px;
    margin-bottom: 0.9rem;
    box-shadow: 0 2px 8px rgba(30, 27, 75, 0.05);
}
.match-pill .row { display: flex; justify-content: space-between; align-items: baseline; font-size: 0.8rem; color: var(--muted); margin-bottom: 8px; }
.match-pill .count { font-weight: 700; color: var(--ink); font-variant-numeric: tabular-nums; }
.match-pill .track { width: 100%; height: 6px; border-radius: 999px; background: #E3E4F0; overflow: hidden; }
.match-pill .fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, var(--primary), var(--accent)); }

/* ---------- Hero (the one bold moment) ---------- */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #1E1B4B 0%, #3730A3 55%, #4F46E5 100%);
    padding: 34px 38px 36px 38px;
    border-radius: 20px;
    color: #FFFFFF;
    margin-bottom: 22px;
    box-shadow: 0 18px 40px rgba(55, 48, 163, 0.28);
    animation: rise 0.7s ease-out both;
}
.hero::after {
    content: "";
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 46%;
    background:
        radial-gradient(120% 90% at 20% 110%, rgba(255, 255, 255, 0.14) 0%, rgba(255, 255, 255, 0) 60%),
        radial-gradient(100% 80% at 80% 120%, rgba(255, 255, 255, 0.10) 0%, rgba(255, 255, 255, 0) 60%);
    pointer-events: none;
}
.hero .kicker { position: relative; z-index: 1; font-size: 0.86rem; font-weight: 600; color: #D5DAFF; }
.hero .title {
    position: relative;
    z-index: 1;
    font-family: var(--display);
    font-size: 2.45rem;
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -0.03em;
    margin: 8px 0 10px 0;
    color: #FFFFFF;
}
.hero .sub { position: relative; z-index: 1; font-size: 1rem; color: rgba(255, 255, 255, 0.90); line-height: 1.55; max-width: 720px; }
.hero .byline { position: relative; z-index: 1; margin-top: 10px; font-size: 0.95rem; font-weight: 600; color: #D5DAFF; white-space: nowrap; }
@media (max-width: 700px) { .hero .byline { white-space: normal; } }
@keyframes rise { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
@media (prefers-reduced-motion: reduce) { .hero { animation: none; } }

/* ---------- KPI cards ---------- */
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin-bottom: 22px; }
.kpi {
    position: relative;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 4px 14px rgba(30, 27, 75, 0.06);
}
.kpi::before {
    content: "";
    position: absolute;
    left: 20px; top: 0;
    width: 36px; height: 4px;
    border-radius: 0 0 4px 4px;
    background: var(--primary);
}
.kpi.featured { background: linear-gradient(140deg, #3730A3 0%, #4F46E5 100%); border-color: transparent; box-shadow: 0 12px 26px rgba(55, 48, 163, 0.30); }
.kpi.featured::before { background: var(--accent); }
.kpi .label { font-size: 0.82rem; font-weight: 600; color: var(--muted); margin-top: 4px; }
.kpi.featured .label { color: #E0E4FF; }
.kpi .value { font-family: var(--display); font-size: 1.9rem; font-weight: 700; color: var(--ink); line-height: 1.25; margin: 4px 0 2px 0; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
.kpi.featured .value { color: #FFFFFF; }
.kpi .help { font-size: 0.8rem; color: #686D87; }
.kpi.featured .help { color: #DDE1FB; }

/* ---------- Chart cards ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface);
    border-color: var(--border) !important;
    border-radius: 18px !important;
    box-shadow: 0 6px 20px rgba(30, 27, 75, 0.06);
}
.chart-title { font-family: var(--display); font-size: 1.08rem; font-weight: 700; color: var(--ink); line-height: 1.35; letter-spacing: -0.015em; padding-bottom: 4px; }
.insight {
    background: var(--primary-soft);
    border-left: 3px solid var(--accent);
    color: var(--ink);
    border-radius: 0 12px 12px 0;
    padding: 11px 16px;
    font-size: 0.92rem;
    line-height: 1.55;
    margin: 4px 0;
}
.insight-tag { display: inline-block; font-size: 0.8rem; font-weight: 700; color: var(--primary-deep); margin-right: 8px; }

/* ---------- Info cards ---------- */
.info-card { background: var(--surface); border: 1px solid var(--border); border-radius: 18px; padding: 24px 26px; box-shadow: 0 6px 20px rgba(30, 27, 75, 0.06); height: 100%; }
.info-card h3 { font-family: var(--display); font-size: 1.05rem; font-weight: 700; color: var(--ink); margin: 0 0 10px 0; padding-bottom: 8px; border-bottom: 1px solid var(--border); }
.info-card p, .info-card li { font-size: 0.94rem; color: var(--ink-soft); line-height: 1.6; }
.info-card a { color: var(--primary-deep); }

/* ---------- Tabs as pills ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: none; margin-bottom: 16px; }
.stTabs [data-baseweb="tab"] { background: #FFFFFF; border: 1px solid var(--border); border-radius: 999px; padding: 8px 18px; font-weight: 600; font-size: 0.9rem; color: var(--muted); height: auto; }
.stTabs [data-baseweb="tab"]:hover { color: var(--ink); background: var(--primary-soft); }
.stTabs [aria-selected="true"] { background: var(--night) !important; border-color: var(--night) !important; color: #FFFFFF !important; font-weight: 700 !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- Buttons & tags ---------- */
.stButton > button, .stDownloadButton > button { border-radius: 10px; font-weight: 600; font-size: 0.88rem; border: 1px solid var(--border); transition: all 0.15s ease; }
.stDownloadButton > button[kind="primary"], .stButton > button[kind="primary"] { background: var(--primary); border-color: var(--primary); color: #FFFFFF; }
.stDownloadButton > button[kind="primary"]:hover, .stButton > button[kind="primary"]:hover { background: var(--primary-deep); border-color: var(--primary-deep); }
[data-baseweb="tag"] { background-color: var(--primary-soft) !important; border: 1px solid #C7D2FE !important; color: var(--ink) !important; border-radius: 8px !important; }
[data-baseweb="tag"] span { color: var(--ink) !important; }
[data-baseweb="tag"] svg { fill: var(--primary-deep) !important; }
:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------ data
@st.cache_data
def load_data():
    tables = {name: pd.read_csv(DATA / f"{name}.csv.gz") for name in FILES}
    jobs = tables["jobs"]
    jobs["listed_date"] = pd.to_datetime(jobs["listed_date"], format="ISO8601")
    jobs["company_size"] = jobs["company_size"].astype(str)
    return tables


missing = [f for f in FILES if not (DATA / f"{f}.csv.gz").exists()]
if missing:
    st.error("Cleaned data not found. Run all cells of analysis.ipynb, then add the data/ folder "
             f"to the repository. Missing: {', '.join(missing)}")
    st.stop()

tables = load_data()
all_jobs, all_skills, all_industries, all_benefits = (tables[f] for f in FILES)

# ------------------------------------------------------------ filters (shared by every page)
FILTER_DEFAULTS = {
    "f_title": "",
    "f_states": [],
    "f_levels": [],
    "f_types": [],
    "f_skills": [],
    "f_inds": [],
    "f_remote": "All",
}
for k, default_val in FILTER_DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = list(default_val) if isinstance(default_val, list) else default_val


def reset_filters():
    for k, default_val in FILTER_DEFAULTS.items():
        st.session_state[k] = list(default_val) if isinstance(default_val, list) else default_val


with st.sidebar:
    st.markdown(
        '<div class="sidebar-brand"><div class="kicker">US job market</div>'
        '<div class="heading">Filter postings</div></div>',
        unsafe_allow_html=True,
    )
    match_slot = st.empty()
    title_query = st.text_input("Job title contains", placeholder="e.g. data analyst", key="f_title")
    f_states = st.multiselect("State", sorted(all_jobs["state"].dropna().unique()), key="f_states")
    f_levels = st.multiselect(
        "Experience level",
        [x for x in C.LEVEL_ORDER if x in set(all_jobs["experience"])],
        key="f_levels",
    )
    f_types = st.multiselect("Work type", all_jobs["work_type"].value_counts().index.tolist(), key="f_types")
    f_skills = st.multiselect("Job function", sorted(all_skills["skill_name"].unique()), key="f_skills")
    f_inds = st.multiselect("Industry", all_industries["industry_name"].value_counts().index.tolist(), key="f_inds")
    f_remote = st.radio("Remote status", ["All", "Remote", "Not flagged"], horizontal=True, key="f_remote")

    filters_active = any([
        bool(title_query.strip()),
        bool(f_states),
        bool(f_levels),
        bool(f_types),
        bool(f_skills),
        bool(f_inds),
        f_remote != "All",
    ])
    if filters_active:
        st.button("Reset all filters", on_click=reset_filters, width="stretch")
    st.caption("Empty filters include all postings and apply across every section.")

mask = pd.Series(True, index=all_jobs.index)
if title_query.strip():
    mask &= all_jobs["title"].str.contains(title_query.strip(), case=False, regex=False, na=False)
for column, chosen in [("state", f_states), ("experience", f_levels), ("work_type", f_types)]:
    if chosen:
        mask &= all_jobs[column].isin(chosen)
if f_skills:
    mask &= all_jobs["job_id"].isin(all_skills.loc[all_skills["skill_name"].isin(f_skills), "job_id"])
if f_inds:
    mask &= all_jobs["job_id"].isin(all_industries.loc[all_industries["industry_name"].isin(f_inds), "job_id"])
if f_remote != "All":
    mask &= all_jobs["remote"] == f_remote

jobs = all_jobs[mask]
skills = all_skills[all_skills["job_id"].isin(jobs["job_id"])]
industries = all_industries[all_industries["job_id"].isin(jobs["job_id"])]
benefits = all_benefits[all_benefits["job_id"].isin(jobs["job_id"])]

pct_shown = (len(jobs) / len(all_jobs) * 100) if len(all_jobs) else 0
match_slot.markdown(
    f'<div class="match-pill"><div class="row"><span>Matching postings</span>'
    f'<span class="count">{len(jobs):,} / {len(all_jobs):,} ({pct_shown:.1f}%)</span></div>'
    f'<div class="track"><div class="fill" style="width:{min(pct_shown, 100):.1f}%"></div></div></div>',
    unsafe_allow_html=True,
)


# ------------------------------------------------------------ chart theming & building blocks
_SEQ_SCALE = [[0.0, "#E0E7FF"], [0.5, "#6366F1"], [1.0, DEEP]]
_HEAT_SCALE = [[0.0, "#F8F9FF"], [0.28, "#D4DBFD"], [0.66, "#6366F1"], [1.0, DEEP]]
_MAP_SCALE = [[0.0, "#EEF0FB"], [0.24, "#D4DBFD"], [0.64, "#6366F1"], [1.0, DEEP]]
# Categorical colors alternate in hue and lightness so neighbouring slices stay distinct.
_CAT_COLORS = [PRIMARY, ACCENT, "#0F766E", "#F472B6", "#38BDF8", "#94A3B8", DEEP]


def _theme_chart(fig):
    """Apply the indigo and amber palette to a Plotly figure."""
    trace_types = {t.type for t in fig.data}

    fig.update_layout(
        title=dict(text=""),
        margin=dict(l=8, r=24, t=18, b=36),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=CHART_FONT, size=12.5, color=INK_SOFT),
        hoverlabel=dict(
            bgcolor=INK,
            bordercolor=PRIMARY,
            font=dict(color="#FFFFFF", size=12.5, family=CHART_FONT),
        ),
        legend=dict(font=dict(color=INK_SOFT, size=12)),
    )
    fig.update_xaxes(gridcolor=GRID, tickfont=dict(color=INK_MUTED, size=11.5), title_font=dict(color=INK_SOFT, size=12))
    fig.update_yaxes(gridcolor=GRID, tickfont=dict(color=INK_MUTED, size=11.5), title_font=dict(color=INK_SOFT, size=12))

    if fig.layout.coloraxis and fig.layout.coloraxis.colorscale:
        if "choropleth" in trace_types:
            fig.update_layout(coloraxis=dict(colorscale=_MAP_SCALE, colorbar=dict(tickfont=dict(color=INK_MUTED))))
            fig.update_geos(bgcolor="rgba(0,0,0,0)", lakecolor="#FFFFFF", landcolor="#F2F3F9", subunitcolor="#FFFFFF")
        elif "heatmap" in trace_types:
            fig.update_layout(coloraxis=dict(colorscale=_HEAT_SCALE, colorbar=dict(tickfont=dict(color=INK_MUTED))))
        elif "scatter" in trace_types:
            fig.update_layout(coloraxis=dict(colorscale=[[0.0, "#A5B4FC"], [0.5, PRIMARY], [1.0, DEEP]]))
            fig.update_traces(error_x=dict(color="rgba(79, 70, 229, 0.28)"))
        else:
            fig.update_layout(coloraxis=dict(colorscale=_SEQ_SCALE))

    if "pie" in trace_types:
        for trace in fig.data:
            labels = list(trace.labels) if trace.labels is not None else []
            if labels and set(labels).issubset({"Remote", "Not flagged"}):
                trace.marker.colors = [PRIMARY if lbl == "Remote" else NEUTRAL for lbl in labels]
            else:
                trace.marker.colors = [_CAT_COLORS[i % len(_CAT_COLORS)] for i in range(len(labels))]
            trace.marker.line = dict(color="#FFFFFF", width=2)
        for ann in fig.layout.annotations:
            ann.font.color = INK
    elif "bar" in trace_types and not (fig.layout.coloraxis and fig.layout.coloraxis.colorscale):
        single_series = sum(t.type == "bar" for t in fig.data) == 1
        for trace in fig.data:
            if trace.type != "bar":
                continue
            if trace.name == "Remote":
                trace.marker.color = PRIMARY
            elif trace.name == "Not flagged":
                trace.marker.color = NEUTRAL
            elif single_series and (trace.marker.color is None or isinstance(trace.marker.color, str)):
                # Recolor single-color bars; keep per-bar highlight lists from charts.py.
                trace.marker.color = PRIMARY
        fig.update_traces(textfont=dict(color=INK, size=11.5), selector=dict(type="bar"))
    elif "bar" in trace_types:
        fig.update_traces(textfont=dict(color=INK, size=11.5), selector=dict(type="bar"))
    elif "scatter" in trace_types and not (fig.layout.coloraxis and fig.layout.coloraxis.colorscale):
        fig.update_traces(
            line=dict(color=PRIMARY, width=2.5),
            fillcolor="rgba(79, 70, 229, 0.12)",
            marker=dict(color=DEEP, size=5),
        )

    # Restyle vertical reference lines and annotations (salary distribution)
    if fig.layout.shapes:
        line_colors = [DEEP, ACCENT]
        text_colors = [DEEP, ACCENT_TEXT]
        for idx, shape in enumerate(fig.layout.shapes):
            if shape.type == "line":
                shape.line.color = line_colors[idx % len(line_colors)]
        for idx, ann in enumerate(fig.layout.annotations):
            ann.font.color = text_colors[idx % len(text_colors)]

    return fig


def hero(kicker, title, subtitle, byline=None):
    byline_html = f'<div class="byline">{escape(byline)}</div>' if byline else ""
    st.markdown(
        f'<div class="hero"><div class="kicker">{escape(kicker)}</div>'
        f'<div class="title">{escape(title)}</div><div class="sub">{escape(subtitle)}</div>'
        f'{byline_html}</div>',
        unsafe_allow_html=True,
    )


def kpis(cards):
    """cards: list of (label, value, help text, featured_bool)."""
    html = "".join(
        f'<div class="kpi{" featured" if featured else ""}"><div class="label">{escape(label)}</div>'
        f'<div class="value">{escape(value)}</div><div class="help">{escape(hint)}</div></div>'
        for label, value, hint, featured in cards
    )
    st.markdown(f'<div class="kpis">{html}</div>', unsafe_allow_html=True)


def show(chart, key, empty="Not enough data for this chart with the current filters."):
    """One chart card: finding as heading, interactive figure, one takeaway below."""
    with st.container(border=True):
        if chart is None:
            st.info(empty)
            return
        title_text = chart.fig.layout.title.text or ""
        st.markdown(f'<div class="chart-title">{escape(title_text)}</div>', unsafe_allow_html=True)
        fig = _theme_chart(chart.fig)
        st.plotly_chart(
            fig,
            theme=None,
            width="stretch",
            key=key,
            config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]},
        )
        st.markdown(
            f'<div class="insight"><span class="insight-tag">Takeaway</span>{escape(chart.note)}</div>',
            unsafe_allow_html=True,
        )


def salary_text(series):
    return f"${series.median() / 1000:,.1f}K" if len(series) >= C.MIN_PAY_N else "n/a"


# ------------------------------------------------------------ pages
def overview():
    first, last = all_jobs["listed_date"].min(), all_jobs["listed_date"].max()
    hero(
        f"US LinkedIn job market · {first:%d %b} – {last:%d %b %Y}",
        "The LinkedIn Job Hunt",
        "What does the US job market offer a job seeker?",
        byline=f"Prepared by {TEAM}",
    )
    pay = jobs["annual_salary"].dropna()
    kpis([
        ("Postings", f"{len(jobs):,}", "match active filters", True),
        ("Advertisers", f"{jobs['company'].nunique():,}", "distinct company names", False),
        ("Flagged remote", f"{jobs['is_remote'].mean():.1%}", "unflagged is not proof of on-site", False),
        ("Median yearly pay", salary_text(pay), f"{len(pay):,} usable salaries", False),
        ("Postings with pay", f"{len(pay) / len(jobs):.1%}", "pay metrics use this subset", False),
    ])
    left, right = st.columns(2)
    with left:
        show(C.work_types(jobs), "home_types")
    with right:
        show(C.remote_split(jobs), "home_remote")
    show(C.state_map(jobs), "home_map")
    show(C.pay_ranges(jobs, "experience", "experience level", order=C.LEVEL_ORDER), "home_pay")
    st.caption("Navigate sections using the sidebar on the left.")


def demand():
    hero("Question 1 · Demand", "What is being advertised?", "Most posted job titles, job functions, and hiring industries.")
    tab_titles, tab_functions, tab_industries = st.tabs(["Job titles", "Job functions", "Industries"])
    with tab_titles:
        show(C.top_titles(jobs), "titles")
        show(C.title_profile_heatmap(jobs, skills), "title_profiles")
    with tab_functions:
        show(C.job_functions(jobs, skills), "functions")
        show(C.function_level_heatmap(jobs, skills), "function_level")
    with tab_industries:
        show(C.industries(jobs, industries), "industries")


def places():
    hero("Question 2 · Geography and employers", "Where, and who is hiring?", "State distribution, leading advertisers, company size codes, and listing dates.")
    tab_map, tab_who, tab_when = st.tabs(["States", "Employers", "Listing dates"])
    with tab_map:
        show(C.state_map(jobs), "map")
        show(C.top_states(jobs), "states")
        show(C.industry_state_heatmap(jobs, industries), "industry_state")
    with tab_who:
        show(C.top_companies(jobs), "companies")
        show(C.company_sizes(jobs), "sizes")
    with tab_when:
        show(C.daily_postings(jobs), "daily")


def terms():
    hero("Question 3 · Employment terms", "On what terms?", "Contract structures, seniority levels, and how they intersect.")
    left, right = st.columns(2)
    with left:
        show(C.work_types(jobs), "types")
    with right:
        show(C.experience_levels(jobs), "levels")
    show(C.worktype_level_heatmap(jobs), "type_level")


def remote():
    hero("Question 4 · Remote work", "Can I work from home?", "Prevalence of remote flags across work types, seniority, and job functions.")
    if f_remote != "All":
        st.warning("The Remote filter is active, so remote rates are 0% or 100% by definition. Select 'All' to compare groups.")
    tab_rates, tab_deeper = st.tabs(["Remote rates", "Cross-sections"])
    with tab_rates:
        show(C.remote_split(jobs), "remote_split")
        show(C.remote_rate(jobs, "work_type", "work type"), "remote_type")
        show(C.remote_rate(jobs, "experience", "experience level", order=C.LEVEL_ORDER), "remote_level")
        show(C.remote_rate(skills.merge(jobs, on="job_id"), "skill_name", "job function", n=15), "remote_function")
    with tab_deeper:
        show(C.remote_level_worktype_heatmap(jobs), "remote_level_type")
        show(C.remote_function_level_heatmap(jobs, skills), "remote_function_level")


def pay_page():
    hero("Question 5 · Compensation", "What does it pay?", "Annual full-time equivalent in USD, computed from plausible salary disclosures only.")
    pay = jobs["annual_salary"].dropna()
    if len(pay) >= C.MIN_PAY_N:
        kpis([
            ("Median", salary_text(pay), "middle salary", True),
            ("25th percentile", f"${pay.quantile(.25) / 1000:,.1f}K", "lower quartile", False),
            ("75th percentile", f"${pay.quantile(.75) / 1000:,.1f}K", "upper quartile", False),
            ("Salaries used", f"{len(pay):,}", f"{len(pay) / len(jobs):.1%} of postings", False),
        ])
    show(C.salary_distribution(jobs), "salary_hist")
    group = st.selectbox(
        "Compare median pay by",
        ["Experience level", "Work type", "Job function", "Industry", "State", "Common job title"],
    )
    if group == "Experience level":
        show(C.pay_ranges(jobs, "experience", "experience level", order=C.LEVEL_ORDER), "pay_level")
    elif group == "Work type":
        show(C.pay_ranges(jobs, "work_type", "work type"), "pay_type")
    elif group == "Job function":
        show(C.pay_ranges(skills.merge(jobs, on="job_id"), "skill_name", "job function"), "pay_function")
    elif group == "Industry":
        large = C.tag_share(jobs, industries, "industry_name").head(12).index
        data = industries[industries["industry_name"].isin(large)].merge(jobs, on="job_id")
        show(C.pay_ranges(data, "industry_name", "large industry"), "pay_industry")
    elif group == "State":
        show(C.pay_ranges(jobs[jobs["state"] != "Unknown"], "state", "state"), "pay_state")
    else:
        common = jobs.dropna(subset=["annual_salary"])["title"].value_counts().head(15).index
        show(C.pay_ranges(jobs[jobs["title"].isin(common)], "title", "common job title", n=15), "pay_title")
    show(C.pay_function_level_heatmap(jobs, skills), "pay_function_level")
    st.caption(f"Groups with fewer than {C.MIN_PAY_N} salaries are omitted. Figures reflect observed associations, not causal effects.")


def remote_pay_page():
    hero("Question 6 · Remote pay gap", "Do remote postings pay more?", "Within-level comparison between remote-flagged and not-flagged postings.")
    show(
        C.remote_pay(jobs),
        "remote_pay",
        "Requires at least 30 salaries for both remote and not-flagged postings within an experience level. "
        "Set the Remote filter to 'All' or broaden other filters.",
    )
    table = C.remote_pay_table(jobs)
    if not table.empty:
        with st.container(border=True):
            st.markdown('<div class="chart-title">Median pay breakdown by experience level</div>', unsafe_allow_html=True)
            view = table.rename(columns={"difference_%": "Gap (%)"}).reset_index().rename(columns={"experience": "Level"})
            st.dataframe(
                view,
                hide_index=True,
                width="stretch",
                column_config={
                    "Not flagged": st.column_config.NumberColumn(format="$%d"),
                    "Remote": st.column_config.NumberColumn(format="$%d"),
                    "Gap (%)": st.column_config.NumberColumn(format="%.1f"),
                },
            )
    st.warning("Job function is not held constant. A higher remote median does not establish that remote work raises pay.")


def benefits_page():
    hero("Question 7 · Benefits", "What else is offered?", "Non-wage benefits disclosed in job postings.")
    show(C.benefits_chart(jobs, benefits), "benefits", "No benefit disclosures match the current filters.")


def explorer():
    hero("Interactive explorer", "Job explorer", "Inspect and export the most recent postings matching your filters.")
    columns = ["title", "company", "location", "work_type", "experience", "remote", "annual_salary"]
    table = jobs.sort_values("listed_date", ascending=False)[columns]
    pay = jobs["annual_salary"].dropna()
    kpis([
        ("Matching postings", f"{len(table):,}", f"displaying newest {min(len(table), 500):,}", True),
        ("Employers", f"{jobs['company'].nunique():,}", "distinct advertisers", False),
        ("Median pay", salary_text(pay), f"{len(pay):,} salary records", False),
    ])
    with st.container(border=True):
        st.dataframe(
            table.head(500),
            hide_index=True,
            width="stretch",
            height=500,
            column_config={
                "title": "Job title",
                "company": "Company",
                "location": "Location",
                "work_type": "Work type",
                "experience": "Experience",
                "remote": "Remote",
                "annual_salary": st.column_config.NumberColumn("Yearly pay (USD)", format="$%d"),
            },
        )
    st.download_button(
        "Export CSV (top 500)",
        table.head(500).to_csv(index=False),
        "matching_jobs.csv",
        "text/csv",
        type="primary",
    )


def about():
    hero("Methodology and scope", "About the data and its limits", "Provenance, cleaning decisions, and analytical boundaries.")
    left, right = st.columns(2)
    with left:
        st.markdown(
            """
            <div class="info-card">
                <h3>Source and cleaning</h3>
                <p><strong>Dataset:</strong> <a href="https://www.kaggle.com/datasets/arshkon/linkedin-job-postings" target="_blank">LinkedIn Job Postings on Kaggle</a>.</p>
                <ul>
                    <li><strong>Deduplication:</strong> Reposts with matching title, company, location, and description are counted once.</li>
                    <li><strong>Geography:</strong> States are parsed strictly when the posting location states them unambiguously.</li>
                    <li><strong>Compensation:</strong> Pay is normalized to a yearly full-time USD equivalent; unpaid, non-USD, and implausible figures are excluded.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="info-card">
                <h3>Analytical limitations</h3>
                <ul>
                    <li>Single platform with uneven daily capture; listing counts do not measure hiring trends.</li>
                    <li>Pay and benefit fields cover only a subset of postings.</li>
                    <li>An unflagged remote field denotes unknown status, and hybrid roles cannot be separated.</li>
                    <li>Job functions represent broad LinkedIn categories rather than granular technical skills.</li>
                    <li>Remote pay comparisons do not control for job function and reflect associations, not causes.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.caption(f"Project team: {TEAM}")


pages = st.navigation({
    "Start": [st.Page(overview, title="Overview", default=True)],
    "Analysis": [
        st.Page(demand, title="Demand"),
        st.Page(places, title="Places & employers"),
        st.Page(terms, title="Job terms"),
        st.Page(remote, title="Remote work"),
        st.Page(pay_page, title="Pay"),
        st.Page(remote_pay_page, title="Remote pay"),
        st.Page(benefits_page, title="Benefits"),
    ],
    "Tools": [
        st.Page(explorer, title="Job explorer"),
        st.Page(about, title="About the data"),
    ],
})

if jobs.empty and pages.title != "About the data":
    st.warning("No postings match the current filters. Clear one or reset filters in the sidebar.")
    st.stop()
if len(jobs) < C.MIN_N and not jobs.empty:
    st.warning(f"Only {len(jobs)} postings match the current filters. Interpret percentages cautiously.")

pages.run()