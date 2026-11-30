# 💼 The LinkedIn Job Hunt

**Team:** Hazem Gamal · Menna Osama · Ahmed Essam

**🔗 Live app:** [https://linkedin-jobs-analysis.streamlit.app/](https://linkedin-jobs-analysis.streamlit.app/)

## Our question
**What does the US job market on LinkedIn offer a job seeker?**

1. Which job titles, job functions and industries have the most postings?
2. Which states and companies advertise the most?
3. What is the mix of work types and experience levels?
4. How common is remote work, and where is it more common?
5. What is the typical pay, and how does it differ between groups?
6. Do remote postings pay more, even within the same experience level?
7. Which benefits do postings mention most?

## Key findings
After removing 4,673 reposts from 123,849 raw postings, we analysed **119,176 postings**.

| | Finding |
|---|---|
| **Demand** | 71,536 different titles; the most common (Customer Service Representative) is only 448 postings. Top job functions: IT (20.8% of postings that have one), Sales (17.3%), Management (16.6%). Top industry: Hospitals and Health Care (14.7% of postings that have one). |
| **Places** | California (11,660), Texas (10,154) and New York (6,424) lead. The top 12 advertisers post only 5.2% of adverts. |
| **Terms** | 79.6% full-time, 9.9% contract, 7.9% part-time. Mid-Senior 33.4%, Entry level 29.1%, not specified 24.3%. |
| **Remote** | 12.2% flagged remote. Contract 26.3% against Full-time 11.0%. Entry level 5.4% against Mid-Senior 14.8%. |
| **Pay** | Median **$82,500** a year (middle half $52,500 to $125,000; n = 34,806). By level: Entry $52,500, Mid-Senior $108,500, Executive $193,750. |
| **Remote pay** | Across all levels the remote median is 46.7% higher ($114,400 against $78,000). Within levels it is higher in 6 of 7, with gaps from -4.3% to +49.2%. Job function is not controlled, so this is not evidence that remote work raises pay. |
| **Benefits** | Of the 23.0% of postings that list any benefit: 401(k) 80.1%, medical 33.4%, vision 31.6%, disability 26.7%, dental 23.2%. |

Only 29.2% of postings have a usable salary. A blank remote flag does not prove that a job is on-site.

## Data
[LinkedIn Job Postings on Kaggle](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings): US postings with listing dates from 24 March to 20 April 2024, mostly from 5 April onward. Check the terms of use on the dataset page before reusing the data.

The raw files are too large for GitHub. The notebook writes small cleaned files to `data/`, which the app reads.

## Repository
| File | What it is |
|---|---|
| `analysis.ipynb` | The full analysis: first look, cleaning, features, one/two/many-variable analysis, answers, conclusion |
| `app.py` | Streamlit app with filters, charts and a job explorer |
| `charts.py` | Static chart code (Matplotlib, Seaborn) shared by the notebook and the app |
| `plotly_charts.py` | Interactive Plotly charts used in the notebook |
| `data/` | Cleaned data written by the notebook |
| `pyproject.toml`, `uv.lock` | Python packages, managed with uv |

## Run it
You need [uv](https://docs.astral.sh/uv/).

1. Create the environment: `uv sync`
2. Unzip the Kaggle files into `data/raw/`, so that `data/raw/postings.csv` exists.
3. Run the notebook: `uv run jupyter lab`, open `analysis.ipynb`, then **Run > Run All Cells**.
The Plotly charts are interactive in Jupyter and VS Code. GitHub's notebook preview does not show them; the static charts and tables show the same data.

4. Start the app: `uv run streamlit run app.py`

## Main cleaning decisions
- A repost (same title, company, location and description) is counted once.
- A blank `remote_allowed` is **Not flagged**; a blank experience level is **Not specified**.
- A state is read only when the location states it clearly. State codes and names come from the ISO 3166-2 list in `pycountry`. 88.0% of postings get a state.
- Pay is converted to a yearly full-time equivalent. Unpaid, non-USD, wrongly labelled and implausible values are excluded, as are values outside $15,080 to $1,000,000 (501 salary records in total).
- `normalized_salary` is not used. Its arithmetic matches our conversion, but it also converts wrongly labelled values, reaching $535.6 million a year.
- Job functions, industries and benefits stay in separate link tables to avoid double counting.

## Limitations
- One platform with very uneven listing dates: no trend claims, and an advert is not a hire.
- Pay and benefit data are often missing, and pay coverage differs between groups.
- Yearly equivalents can overstate what part-time and contract workers earn.
- Remote work is probably under-measured, and hybrid work cannot be identified.
- Job functions are broad categories, not specific skills.
- The results show associations, not causes.
