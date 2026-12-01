"""The LinkedIn Job Hunt: Streamlit app.  Run locally with:  uv run streamlit run app.py"""
import json
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

import charts as C

DATA = Path(__file__).parent / "data"
FILES = ["jobs", "job_skills", "job_industries", "job_benefits"]
TEAM = "Hazem Gamal · Menna Osama · Ahmed Essam"

st.set_page_config(page_title="The LinkedIn Job Hunt", page_icon="💼", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 3.5rem; padding-bottom: 3rem; max-width: 1300px;}
.hero {padding: 28px 34px; border-radius: 22px; color: white; margin-bottom: 20px;
       box-shadow: 0 14px 34px rgba(79,70,229,.22);}
.hero .kicker {font-size: .78rem; letter-spacing: .16em; text-transform: uppercase; opacity: .85; font-weight: 700;}
.hero .title {font-size: 2.1rem; font-weight: 800; line-height: 1.2; margin: 6px 0;}
.hero .sub {font-size: 1.02rem; opacity: .93;}
.kpis {display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin-bottom: 20px;}
.kpi {padding: 18px 20px; border-radius: 18px; color: white; box-shadow: 0 8px 22px rgba(15,23,42,.12);}
.kpi .label {font-size: .8rem; font-weight: 600; opacity: .9; text-transform: uppercase; letter-spacing: .05em;}
.kpi .value {font-size: 1.85rem; font-weight: 800; line-height: 1.3;}
.kpi .help {font-size: .8rem; opacity: .88;}
.insight {background: #EEF2FF; color: #312E81; border-radius: 12px; padding: 11px 16px;
          font-size: .95rem; margin: 2px 0 6px 0;}
.chart-title {font-size: 1.08rem; font-weight: 750; color: #1E1B4B; line-height: 1.35;}
</style>
""", unsafe_allow_html=True)

GRADIENTS = {
    "indigo": "linear-gradient(135deg,#4F46E5,#7C3AED)",
    "pink": "linear-gradient(135deg,#DB2777,#F97316)",
    "teal": "linear-gradient(135deg,#0F766E,#0EA5E9)",
    "amber": "linear-gradient(135deg,#C2410C,#F59E0B)",
    "violet": "linear-gradient(135deg,#6D28D9,#DB2777)",
}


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
with st.sidebar:
    st.markdown("### 🔎 Filter the job market")
    title_query = st.text_input("Job title contains", placeholder="e.g. data analyst")
    f_states = st.multiselect("State", sorted(all_jobs["state"].dropna().unique()))
    f_levels = st.multiselect("Experience level", [x for x in C.LEVEL_ORDER if x in set(all_jobs["experience"])])
    f_types = st.multiselect("Work type", all_jobs["work_type"].value_counts().index.tolist())
    f_skills = st.multiselect("Job function", sorted(all_skills["skill_name"].unique()))
    f_inds = st.multiselect("Industry", all_industries["industry_name"].value_counts().index.tolist())
    f_remote = st.radio("Remote", ["All", "Remote", "Not flagged"], horizontal=True)
    st.caption("An empty filter includes everything. Filters apply to every page.")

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


# ------------------------------------------------------------ building blocks
def hero(kicker, title, subtitle, color="indigo"):
    st.markdown(
        f'<div class="hero" style="background:{GRADIENTS[color]}"><div class="kicker">{escape(kicker)}</div>'
        f'<div class="title">{escape(title)}</div><div class="sub">{escape(subtitle)}</div></div>',
        unsafe_allow_html=True)


def kpis(cards):
    """cards: list of (label, value, help text, gradient name)."""
    html = "".join(
        f'<div class="kpi" style="background:{GRADIENTS[color]}"><div class="label">{escape(label)}</div>'
        f'<div class="value">{escape(value)}</div><div class="help">{escape(hint)}</div></div>'
        for label, value, hint, color in cards)
    st.markdown(f'<div class="kpis">{html}</div>', unsafe_allow_html=True)


def show(chart, key, empty="Not enough data for this chart with the current filters."):
    """One chart card: finding as heading, interactive figure, one sentence below."""
    with st.container(border=True):
        if chart is None:
            st.info(empty)
            return
        # the heading is shown as page text so that long findings wrap on narrow screens
        st.markdown(f'<div class="chart-title">{escape(chart.fig.layout.title.text)}</div>', unsafe_allow_html=True)
        chart.fig.update_layout(title=dict(text=""), margin=dict(t=30))
        st.plotly_chart(chart.fig, theme=None, key=key, config={"displaylogo": False})
        st.markdown(f'<div class="insight">💡 {escape(chart.note)}</div>', unsafe_allow_html=True)


def salary_text(series):
    return f"${series.median() / 1000:,.1f}K" if len(series) >= C.MIN_PAY_N else "n/a"


# ------------------------------------------------------------ pages
def overview():
    first, last = all_jobs["listed_date"].min(), all_jobs["listed_date"].max()
    hero("US LinkedIn job postings", "💼 The LinkedIn Job Hunt",
         f"What does the job market offer a job seeker? Listings {first:%d %b} to {last:%d %b %Y} · {TEAM}")
    pay = jobs["annual_salary"].dropna()
    kpis([("Postings", f"{len(jobs):,}", "match your filters", "indigo"),
          ("Advertisers", f"{jobs['company'].nunique():,}", "distinct names", "violet"),
          ("Flagged remote", f"{jobs['is_remote'].mean():.1%}", "blank flags are not proof of on-site", "pink"),
          ("Median yearly pay", salary_text(pay), f"{len(pay):,} usable salaries", "teal"),
          ("Postings with pay", f"{len(pay) / len(jobs):.1%}", "pay results use only these", "amber")])
    left, right = st.columns(2)
    with left:
        show(C.work_types(jobs), "home_types")
    with right:
        show(C.remote_split(jobs), "home_remote")
    show(C.state_map(jobs), "home_map")
    show(C.pay_ranges(jobs, "experience", "experience level", order=C.LEVEL_ORDER), "home_pay")
    st.caption("Use the menu on the left to explore each part of the story.")


def demand():
    hero("Question 1", "📈 What is being advertised?", "Job titles, job functions and industries.", "violet")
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
    hero("Question 2", "🗺️ Where, and who is hiring?", "States, industries, advertisers and listing dates.", "teal")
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
    hero("Question 3", "🧾 On what terms?", "Work types and experience levels.", "amber")
    left, right = st.columns(2)
    with left:
        show(C.work_types(jobs), "types")
    with right:
        show(C.experience_levels(jobs), "levels")
    show(C.worktype_level_heatmap(jobs), "type_level")


def remote():
    hero("Question 4", "🏠 Can I work from home?", "How common remote flags are, and where.", "pink")
    if f_remote != "All":
        st.warning("The Remote filter is on, so remote rates are 0% or 100% by definition. Choose 'All' to compare.")
    tab_rates, tab_deeper = st.tabs(["Remote rates", "Look inside groups"])
    with tab_rates:
        show(C.remote_split(jobs), "remote_split")
        show(C.remote_rate(jobs, "work_type", "work type"), "remote_type")
        show(C.remote_rate(jobs, "experience", "experience level", order=C.LEVEL_ORDER), "remote_level")
        show(C.remote_rate(skills.merge(jobs, on="job_id"), "skill_name", "job function", n=15), "remote_function")
    with tab_deeper:
        show(C.remote_level_worktype_heatmap(jobs), "remote_level_type")
        show(C.remote_function_level_heatmap(jobs, skills), "remote_function_level")


def pay_page():
    hero("Question 5", "💰 What does it pay?", "Yearly full-time equivalent in USD, from plausible salaries only.",
         "indigo")
    pay = jobs["annual_salary"].dropna()
    if len(pay) >= C.MIN_PAY_N:
        kpis([("25th percentile", f"${pay.quantile(.25) / 1000:,.1f}K", "a quarter pay less", "teal"),
              ("Median", salary_text(pay), "the middle salary", "indigo"),
              ("75th percentile", f"${pay.quantile(.75) / 1000:,.1f}K", "a quarter pay more", "violet"),
              ("Salaries used", f"{len(pay):,}", f"{len(pay) / len(jobs):.1%} of postings", "amber")])
    show(C.salary_distribution(jobs), "salary_hist")
    group = st.selectbox("Compare median pay by",
                         ["Experience level", "Work type", "Job function", "Industry", "State", "Common job title"])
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
        show(C.pay_ranges(jobs[jobs["state"] != "Unknown"], "state", "state", min_n=C.MIN_N), "pay_state")
    else:
        common = jobs.dropna(subset=["annual_salary"])["title"].value_counts().head(15).index
        show(C.pay_ranges(jobs[jobs["title"].isin(common)], "title", "common job title", n=15), "pay_title")
    show(C.pay_function_level_heatmap(jobs, skills), "pay_function_level")
    st.caption(f"Groups with fewer than {C.MIN_PAY_N} salaries are hidden ({C.MIN_N} for states). "
               "These are associations, not causes.")


def remote_pay_page():
    hero("Question 6", "⚖️ Do remote postings pay more?", "A fair first check: compare within experience level.",
         "violet")
    show(C.remote_pay(jobs), "remote_pay",
         "This needs at least 30 salaries for both remote and not-flagged postings in a level. "
         "Set the Remote filter to 'All' or widen the other filters.")
    table = C.remote_pay_table(jobs)
    if not table.empty:
        view = table.rename(columns={"difference_%": "Gap (%)"}).reset_index().rename(columns={"experience": "Level"})
        st.dataframe(view, hide_index=True, column_config={
            "Not flagged": st.column_config.NumberColumn(format="$%d"),
            "Remote": st.column_config.NumberColumn(format="$%d"),
            "Gap (%)": st.column_config.NumberColumn(format="%.1f")})
    st.warning("Job function is not held fixed. A higher remote median does not show that remote work raises pay.")


def benefits_page():
    hero("Question 7", "🎁 What else is offered?", "Benefits mentioned in job postings.", "teal")
    show(C.benefits_chart(jobs, benefits), "benefits", "No benefit data for these postings.")


def explorer():
    hero("Your turn", "🗂️ Job explorer", "Browse and download the postings that match your filters.", "amber")
    columns = ["title", "company", "location", "work_type", "experience", "remote", "annual_salary"]
    table = jobs.sort_values("listed_date", ascending=False)[columns]
    st.write(f"Showing the newest {min(len(table), 500):,} of {len(table):,} matching postings.")
    st.dataframe(table.head(500), hide_index=True, height=520, column_config={
        "title": "Job title", "company": "Company", "location": "Location", "work_type": "Work type",
        "experience": "Experience", "remote": "Remote",
        "annual_salary": st.column_config.NumberColumn("Yearly pay (USD)", format="$%d")})
    st.download_button("⬇️ Download these rows (CSV)", table.head(500).to_csv(index=False),
                       "matching_jobs.csv", "text/csv")


def quality_page():
    hero("Method", "🧪 Data quality", "Missing values and excluded salary records in the raw data.", "teal")
    st.caption("These two charts describe the whole raw dataset, so the sidebar filters do not apply to them.")
    path = DATA / "quality.json"
    if not path.exists():
        st.info("data/quality.json was not found. Run all cells of analysis.ipynb and add the file to the repository.")
        return
    quality = json.loads(path.read_text())
    show(C.missing_values(pd.Series(quality["missing_pct"], dtype=float)), "missing")
    show(C.excluded_salaries(pd.Series(quality["salary_status"], dtype=int)), "excluded")


def about():
    hero("Method", "ℹ️ About the data and its limits", "Read this before drawing conclusions.", "indigo")
    st.markdown(
        "**Source:** [LinkedIn Job Postings on Kaggle]"
        "(https://www.kaggle.com/datasets/arshkon/linkedin-job-postings).\n\n"
        "**Cleaning:** reposts are removed. A state is read only when the location states it clearly. "
        "Pay is converted to a yearly full-time equivalent; unpaid, non-USD and implausible values are "
        "excluded from pay results.\n\n"
        "**Limits**\n"
        "- One platform with very uneven listing dates: no trends, and adverts are not hires.\n"
        "- Pay and benefit data cover only part of the postings.\n"
        "- A blank remote flag is unknown, and hybrid work cannot be identified.\n"
        "- Job functions are broad LinkedIn categories, not specific tools.\n"
        "- The remote pay comparison does not control for job function.\n"
        "- The results show associations, not causes.\n\n"
        f"**Team:** {TEAM}")


pages = st.navigation({
    "Start": [st.Page(overview, title="Overview", icon="✨", default=True)],
    "The story": [
        st.Page(demand, title="Demand", icon="📈"),
        st.Page(places, title="Places & employers", icon="🗺️"),
        st.Page(terms, title="Job terms", icon="🧾"),
        st.Page(remote, title="Remote work", icon="🏠"),
        st.Page(pay_page, title="Pay", icon="💰"),
        st.Page(remote_pay_page, title="Remote pay", icon="⚖️"),
        st.Page(benefits_page, title="Benefits", icon="🎁"),
    ],
    "Tools": [st.Page(explorer, title="Job explorer", icon="🗂️"),
              st.Page(quality_page, title="Data quality", icon="🧪"),
              st.Page(about, title="About the data", icon="📘")],
}, expanded=True)

unfiltered_pages = {"About the data", "Data quality"}
if jobs.empty and pages.title not in unfiltered_pages:
    st.warning("No postings match these filters. Remove one or change the title search.")
    st.stop()
if len(jobs) < C.MIN_N and not jobs.empty:
    st.warning(f"Only {len(jobs)} postings match. Read percentages with care.")

pages.run()
