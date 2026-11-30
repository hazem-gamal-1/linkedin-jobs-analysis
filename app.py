"""The LinkedIn Job Hunt: Streamlit app.  Run locally with:  uv run streamlit run app.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import charts as C

DATA = Path(__file__).parent / "data"
FILES = ["jobs", "job_skills", "job_industries", "job_benefits"]

st.set_page_config(page_title="The LinkedIn Job Hunt", page_icon="💼", layout="wide")
C.set_style()


@st.cache_data
def load_data():
    tables = {name: pd.read_csv(DATA / f"{name}.csv.gz") for name in FILES}
    jobs = tables["jobs"]
    jobs["listed_date"] = pd.to_datetime(jobs["listed_date"], format="ISO8601")
    jobs["company_size"] = jobs["company_size"].astype(str)
    return tables


def show(fig, empty="Not enough data for this chart with the current filters."):
    if fig is None:
        st.info(empty)
    else:
        st.pyplot(fig)
        plt.close(fig)


missing = [f for f in FILES if not (DATA / f"{f}.csv.gz").exists()]
if missing:
    st.error("Cleaned data not found. Run all cells of analysis.ipynb, then add the data/ folder "
             f"to the repository. Missing: {', '.join(missing)}")
    st.stop()

tables = load_data()
all_jobs, skills, industries, benefits = (tables[f] for f in FILES)

# ------------------------------------------------------------ filters
st.sidebar.header("🔎 Your job search")
st.sidebar.caption("Leave a filter empty to include everything.")
title_query = st.sidebar.text_input("Job title contains", placeholder="e.g. data analyst")


def pick(label, values):
    return st.sidebar.multiselect(label, values)


f_states = pick("State", sorted(all_jobs["state"].dropna().unique()))
f_levels = pick("Experience level", [x for x in C.LEVEL_ORDER if x in set(all_jobs["experience"])])
f_types = pick("Work type", all_jobs["work_type"].value_counts().index.tolist())
f_skills = pick("Job function", sorted(skills["skill_name"].unique()))
f_inds = pick("Industry", industries["industry_name"].value_counts().index.tolist())
f_remote = st.sidebar.radio("Remote", ["All", "Remote", "Not flagged"], horizontal=True)

mask = pd.Series(True, index=all_jobs.index)
if title_query.strip():
    mask &= all_jobs["title"].str.contains(title_query.strip(), case=False, regex=False, na=False)
for column, chosen in [("state", f_states), ("experience", f_levels), ("work_type", f_types)]:
    if chosen:
        mask &= all_jobs[column].isin(chosen)
if f_skills:
    mask &= all_jobs["job_id"].isin(skills.loc[skills["skill_name"].isin(f_skills), "job_id"])
if f_inds:
    mask &= all_jobs["job_id"].isin(industries.loc[industries["industry_name"].isin(f_inds), "job_id"])
if f_remote != "All":
    mask &= all_jobs["remote"] == f_remote
jobs = all_jobs[mask]

st.title("💼 The LinkedIn Job Hunt")
first, last = all_jobs["listed_date"].min(), all_jobs["listed_date"].max()
st.caption(f"US LinkedIn job postings listed {first:%d %b} to {last:%d %b %Y} · Team: Hazem Gamal, Menna Osama, Ahmed Essam")

if jobs.empty:
    st.warning("No postings match these filters. Remove one or change the title search.")
    st.stop()

skill_sub = skills[skills["job_id"].isin(jobs["job_id"])]
ind_sub = industries[industries["job_id"].isin(jobs["job_id"])]
skill_jobs = skill_sub.merge(jobs, on="job_id")
ind_jobs = ind_sub.merge(jobs, on="job_id")
salaries = jobs["annual_salary"].dropna()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Postings", f"{len(jobs):,}")
k2.metric("Flagged remote", f"{jobs['is_remote'].mean():.1%}")
k3.metric("Median yearly pay", f"${salaries.median()/1000:,.1f}K" if len(salaries) >= C.MIN_PAY_N else "n/a")
k4.metric("With usable salary", f"{len(salaries) / len(jobs):.1%}")
if len(jobs) < C.MIN_N:
    st.warning(f"Only {len(jobs)} postings match. Read percentages with care.")

tab_demand, tab_work, tab_pay, tab_extra, tab_explore = st.tabs(
    ["📈 Demand", "🏠 Work & remote", "💰 Pay", "🎁 Benefits", "🗂️ Job explorer"])

with tab_demand:
    left, right = st.columns(2)
    with left:
        show(C.count_chart(jobs, "title", "job title"))
        show(C.count_chart(jobs, "state", "state", exclude=["Unknown"]))
    with right:
        share = C.tag_share(jobs, skill_sub, "skill_name")
        if len(share):
            show(C.share_chart(share, f"{share.index[0]} is the top job function ({share.iloc[0]:.1f}%)", n=10,
                               xlabel="Share of postings that have a job function (%)"))
        else:
            st.info("No job-function data for these postings.")
        share = C.tag_share(jobs, ind_sub, "industry_name")
        if len(share):
            show(C.share_chart(share, f"{share.index[0]} is the top industry ({share.iloc[0]:.1f}%)", n=10,
                               xlabel="Share of postings that have an industry (%)"))
        else:
            st.info("No industry data for these postings.")
    show(C.count_chart(jobs, "company", "advertiser"))
    st.caption("A posting can have several job functions or industries. Some advertisers are job boards or staffing firms.")

with tab_work:
    left, right = st.columns(2)
    with left:
        show(C.work_type_chart(jobs))
    with right:
        show(C.experience_chart(jobs))
    st.subheader("Where is remote more common?")
    st.caption(f"Groups with fewer than {C.MIN_N} postings are hidden. 'Not flagged' does not prove a job is on-site. "
               "With the Remote filter set, these rates are 0% or 100% by definition.")
    left, right = st.columns(2)
    with left:
        show(C.remote_rate_chart(jobs, "work_type", "work type"))
    with right:
        show(C.remote_rate_chart(jobs, "experience", "experience level", order=C.LEVEL_ORDER))
    show(C.remote_rate_chart(skill_jobs, "skill_name", "job function"))

with tab_pay:
    st.caption("Yearly full-time equivalent in USD, based only on postings with a plausible salary. "
               f"Groups with fewer than {C.MIN_PAY_N} salaries are hidden.")
    show(C.salary_hist(jobs))
    group = st.selectbox("Compare median pay by",
                         ["Experience level", "Work type", "Job function", "Industry", "State"])
    if group == "Experience level":
        show(C.pay_chart(jobs, "experience", "experience level", order=C.LEVEL_ORDER))
    elif group == "Work type":
        show(C.pay_chart(jobs, "work_type", "work type"))
    elif group == "Job function":
        show(C.pay_chart(jobs, "skill_name", "job function", data=skill_jobs, n=12))
    elif group == "Industry":
        show(C.pay_chart(jobs, "industry_name", "industry", data=ind_jobs, n=12))
    else:
        show(C.pay_chart(jobs[jobs["state"] != "Unknown"], "state", "state", n=12))
    st.subheader("Do remote postings pay more at the same level?")
    show(C.remote_pay_chart(jobs),
         "This needs at least 30 salaries for both remote and not-flagged postings in a level. "
         "Set the Remote filter to 'All' or widen the other filters.")
    st.caption("This compares within experience level only. It does not show that remote work causes higher or lower pay.")

with tab_extra:
    share = C.tag_share(jobs, benefits[benefits["job_id"].isin(jobs["job_id"])], "type")
    if len(share):
        show(C.share_chart(share, f"{share.index[0]} is the most mentioned benefit ({share.iloc[0]:.1f}%)", n=12,
                           xlabel="Share of postings that list any benefit (%)", color=C.NAVY))
        st.caption("Many postings have no benefit data. That does not mean the job has no benefits.")
    else:
        st.info("No benefit data for these postings.")

with tab_explore:
    columns = ["title", "company", "location", "work_type", "experience", "remote", "annual_salary"]
    table = jobs.sort_values("listed_date", ascending=False)[columns]
    st.write(f"Showing the newest {min(len(table), 500):,} of {len(table):,} matching postings.")
    st.dataframe(table.head(500), hide_index=True,
                 column_config={"annual_salary": st.column_config.NumberColumn("Yearly pay (USD)", format="$%d")})
    st.download_button("Download these rows (CSV)", table.head(500).to_csv(index=False),
                       "matching_jobs.csv", "text/csv")

with st.expander("About the data and its limits"):
    st.markdown(
        "- Source: [LinkedIn Job Postings on Kaggle](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings). "
        "Reposts are removed.\n"
        "- One platform with very uneven listing dates: no trends, and adverts are not hires.\n"
        "- The remote pay comparison does not control for job function.\n"
        "- Pay exists for only part of the postings. Implausible, unpaid and non-USD salaries are excluded.\n"
        "- Job functions are broad LinkedIn categories, not specific tools.")
