# Access Denied: Reproductive Health in Post-Dobbs America

> A data storytelling project examining how the 2022 overturning of Roe v. Wade reshaped reproductive healthcare access, outcomes, and disparities across the United States.

![Status](https://img.shields.io/badge/status-in%20progress-blue) ![Python](https://img.shields.io/badge/python-3.11-teal) ![Streamlit](https://img.shields.io/badge/dashboard-Streamlit-purple)

---

## 🏛️ Background

**Roe v. Wade (1973)** established a federal constitutional right to abortion. **Dobbs v. Jackson Women's Health Organization (2022)** overturned it, returning authority to individual states and creating an unequal, rapidly shifting patchwork of reproductive healthcare access across America. This project uses public health data to examine what happened next.

---

## 🔍 Research Questions

**Policy landscape** — How did abortion access change across states post-Dobbs, and which populations were most affected?

**Maternal outcomes** — Did maternal mortality rates shift in states with the most restrictive policies, defined using Guttmacher Institute tiers (total ban → gestational limits → protected)?

**Self-managed abortions** — How did self-managed abortion (SMA) rates trend before and after June 2022?

**Geographic disparities** — Where in the U.S. do racial and socioeconomic disparities in reproductive health outcomes concentrate — and which communities carry the heaviest burden?

---

## 📊 Data Sources

| Dataset | Source | Use |
|---|---|---|
| Maternal mortality rates (race, state, year) | CDC WONDER | Core outcomes metric |
| Abortion policy by state | Guttmacher Institute | Policy classification + restrictiveness score |
| Behavioral risk factors | CDC BRFSS | Access & behavior indicators |
| Self-managed abortion trends | JAMA Network Open + Guttmacher | SMA rate analysis |
| Social determinants of health | County Health Rankings | Equity context layer |
| Race & income demographics | U.S. Census ACS | Disparity analysis |

All data is publicly available. Cleaning and transformation scripts are in `/notebooks`.

---

## 📈 Planned Visualizations

Ordered to build from policy context → outcomes → analysis

**01 — State-level access map** — Choropleth showing abortion policy status post-Dobbs (banned / gestational limits / protected), updated over time

**02 — Ballot measure tracker** — Post-Dobbs reproductive rights ballot outcomes by state, 2022–2024

**03 — Maternal mortality by race & state** — Diverging bar or heatmap highlighting Black maternal mortality disparities

**04 — SMA trend line** — Time series of self-managed abortion rates before and after June 2022

**05 — Policy vs. outcomes scatter** — Restrictiveness score (1–4, derived from Guttmacher tiers) plotted against maternal mortality rate per state

---

## 🧰 Tech Stack

`Python 3.11` `Pandas` `Plotly` `Streamlit` `Jupyter Notebooks`

---

## 📁 Project Structure

```
access-denied-reproductive-health/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/              # Original downloaded datasets
│   └── processed/        # Cleaned, merged datasets
├── notebooks/
│   ├── 01_eda_maternal_mortality.ipynb
│   ├── 02_eda_abortion_policy.ipynb
│   ├── 03_eda_sma_trends.ipynb
│   └── 04_merged_analysis.ipynb
├── app/
│   └── streamlit_app.py
└── assets/
```

---

## 🚀 Getting Started

```bash
git clone https://github.com/tiffanynwilliams/access-denied-reproductive-health.git
cd access-denied-reproductive-health
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

---

## 🌱 Status

- [x] Project scoping & README
- [x] Data collection & cleaning
- [x] Exploratory data analysis (notebooks)
- [x] Core visualizations
- [x] Streamlit dashboard
- [x] Deploy to Streamlit Cloud

---

## 💡 Motivation

This project grew from academic research on digital health and reproductive rights in post-*Dobbs* America. The data makes undeniable what policy debates often obscure: when access disappears, the burden falls heaviest on those already most marginalized — Black and brown women, low-income communities, and people in rural areas with the fewest alternatives. Data cannot replace policy, but it can make the stakes impossible to ignore.

---

## 👩🏾‍💻 Author

**Tiffany Williams**
Data Analytics · Health Equity Researcher · Reproductive Health Data Storyteller

Thanks for reading — feel free to reach out on [LinkedIn](https://www.linkedin.com/in/tiffany-n-williams/) with questions, feedback, or collaboration ideas.

---

*For portfolio and educational purposes. All data sourced from publicly available government and research datasets.*
