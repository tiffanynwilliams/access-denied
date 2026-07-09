import os
import warnings
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
warnings.filterwarnings('ignore')

# ── PATHS ──────────────────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MORTALITY_CSV   = os.path.join(BASE_DIR, 'data', 'raw', 'Underlying Cause of Death, 2018-2024, Single Race.csv')
POLICY_CSV      = os.path.join(BASE_DIR, 'data', 'raw', 'abortion_policy_by_state.csv')

# ── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Access Denied: Reproductive Health in Post-Dobbs America",
    page_icon="🩺",
    layout="wide"
)

# ── CONSTANTS ──────────────────────────────────────────────────────────────────
POLICY_COLORS = {
    'Total Ban':                '#C0392B',
    'Early Limit (6-12wks)':    '#E67E22',
    'Standard Limit (15-22wks)':'#F1C40F',
    'Near Viability':           '#2980B9',
    'No Limit':                 '#27AE60',
}
POLICY_ORDER = [
    'Total Ban', 'Early Limit (6-12wks)',
    'Standard Limit (15-22wks)', 'Near Viability', 'No Limit'
]
STATE_ABBREV = {
    'Alabama':'AL','Alaska':'AK','Arizona':'AZ','Arkansas':'AR',
    'California':'CA','Colorado':'CO','Connecticut':'CT','Delaware':'DE',
    'Florida':'FL','Georgia':'GA','Hawaii':'HI','Idaho':'ID',
    'Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS',
    'Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD',
    'Massachusetts':'MA','Michigan':'MI','Minnesota':'MN','Mississippi':'MS',
    'Missouri':'MO','Montana':'MT','Nebraska':'NE','Nevada':'NV',
    'New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY',
    'North Carolina':'NC','North Dakota':'ND','Ohio':'OH','Oklahoma':'OK',
    'Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI','South Carolina':'SC',
    'South Dakota':'SD','Tennessee':'TN','Texas':'TX','Utah':'UT',
    'Vermont':'VT','Virginia':'VA','Washington':'WA','West Virginia':'WV',
    'Wisconsin':'WI','Wyoming':'WY'
}
STATE_COORDS = {
    'AL':(32.8,-86.8),'AK':(64.2,-153.4),'AZ':(34.3,-111.1),'AR':(34.8,-92.2),
    'CA':(36.8,-119.4),'CO':(39.1,-105.4),'CT':(41.6,-72.7),'DE':(39.0,-75.5),
    'FL':(28.0,-81.5),'GA':(33.2,-83.4),'HI':(20.8,-156.3),'ID':(44.4,-114.6),
    'IL':(40.0,-89.2),'IN':(39.8,-86.1),'IA':(42.1,-93.5),'KS':(38.5,-98.4),
    'KY':(37.7,-84.9),'LA':(31.2,-91.8),'ME':(45.4,-69.2),'MD':(39.1,-76.8),
    'MA':(42.2,-71.5),'MI':(43.3,-84.5),'MN':(46.4,-93.1),'MS':(32.7,-89.7),
    'MO':(38.5,-92.5),'MT':(47.0,-110.5),'NE':(41.5,-99.9),'NV':(39.3,-116.6),
    'NH':(43.7,-71.6),'NJ':(40.1,-74.5),'NM':(34.8,-106.2),'NY':(42.9,-75.5),
    'NC':(35.5,-79.4),'ND':(47.5,-100.5),'OH':(40.4,-82.8),'OK':(35.6,-96.9),
    'OR':(43.9,-120.6),'PA':(40.9,-77.8),'RI':(41.7,-71.5),'SC':(33.9,-80.9),
    'SD':(44.4,-100.2),'TN':(35.8,-86.4),'TX':(31.2,-99.3),'UT':(39.4,-111.1),
    'VT':(44.0,-72.7),'VA':(37.5,-78.5),'WA':(47.4,-120.5),'WV':(38.6,-80.5),
    'WI':(44.3,-89.6),'WY':(43.0,-107.6)
}
RESTRICTIVENESS = {
    'Total Ban':5,'Early Limit (6-12wks)':4,
    'Standard Limit (15-22wks)':3,'Near Viability':2,'No Limit':1
}

# ── DATA LOADING ───────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    # CDC mortality
    df_raw = pd.read_csv(MORTALITY_CSV)
    df = df_raw.copy()
    df.columns = df.columns.str.strip()
    df = df.rename(columns={'Single Race 6':'Race','Crude Rate':'Crude_Rate'})
    df = df[df['State'].notna()]
    df = df[~df['Notes'].notna()]
    df['Deaths']     = pd.to_numeric(df['Deaths'],     errors='coerce')
    df['Population'] = pd.to_numeric(df['Population'], errors='coerce')
    df['Crude_Rate'] = pd.to_numeric(df['Crude_Rate'], errors='coerce')
    df['Year']       = pd.to_numeric(df['Year'],       errors='coerce')
    df['Period']     = df['Year'].apply(lambda x: 'Post-Dobbs' if x >= 2022 else 'Pre-Dobbs')

    # Policy
    policy = pd.read_csv(POLICY_CSV)
    policy['States']        = policy['States'].str.strip()
    policy['Policy_Status'] = policy['Policy_Status'].str.strip()
    policy = policy.rename(columns={'States':'State'})

    # Merge
    df_merged = df.merge(policy, on='State', how='left')

    # State-level Black post-Dobbs rates
    black_post = df_merged[
        (df_merged['Race'] == 'Black or African American') &
        (df_merged['Period'] == 'Post-Dobbs') &
        (df_merged['Deaths'].notna())
    ]
    state_rates = (
        black_post.groupby(['State','Policy_Status'])
        .agg(Total_Deaths=('Deaths','sum'), Total_Pop=('Population','sum'))
        .reset_index()
    )
    state_rates['Rate_per_100k'] = (
        state_rates['Total_Deaths'] / state_rates['Total_Pop']
    ) * 100000
    state_rates['State_Code']            = state_rates['State'].map(STATE_ABBREV)
    state_rates['Restrictiveness_Score'] = state_rates['Policy_Status'].map(RESTRICTIVENESS)
    state_rates['lat'] = state_rates['State_Code'].map(
        lambda x: STATE_COORDS.get(x,(None,None))[0])
    state_rates['lon'] = state_rates['State_Code'].map(
        lambda x: STATE_COORDS.get(x,(None,None))[1])

    # National trends
    national = (
        df.groupby(['Year','Race'])
        .agg(Total_Deaths=('Deaths','sum'), Total_Pop=('Population','sum'))
        .reset_index()
    )
    national['Rate_per_100k'] = (
        national['Total_Deaths'] / national['Total_Pop']
    ) * 100000

    return df, df_merged, state_rates, national, policy

df, df_merged, state_rates, national, policy = load_data()

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.title("🩺 Access Denied")
st.subheader("Reproductive Health in Post-Dobbs America")
st.markdown("""
On **June 24, 2022**, the U.S. Supreme Court overturned *Roe v. Wade*, eliminating the federal
constitutional right to abortion. What followed was a rapidly shifting, unequal patchwork of
reproductive healthcare access across America.

This dashboard uses public health data to ask — and visualize — **what happened next.**
""")

st.divider()

# ── NAVIGATION TABS ────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Maternal Mortality Trends",
    "🗺️ Maps: Policy & Outcomes",
    "💊 Self-Managed Abortion",
    "ℹ️ About & Data Sources"
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — MATERNAL MORTALITY TRENDS
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.header("Maternal Mortality by Race, 2018–2024")
    st.markdown("*Deaths per 100,000 population — ICD-10 codes O00–O99*")

    black_2023 = national[
        (national['Race'] == 'Black or African American') & (national['Year'] == 2023)
    ]['Rate_per_100k'].values
    white_2023 = national[
        (national['Race'] == 'White') & (national['Year'] == 2023)
    ]['Rate_per_100k'].values

    col1, col2, col3 = st.columns(3)
    if len(black_2023) > 0 and len(white_2023) > 0:
        ratio = black_2023[0] / white_2023[0]
        col1.metric("Black Maternal Mortality Rate (2023)",
                    f"{black_2023[0]:.1f} per 100k")
        col2.metric("White Maternal Mortality Rate (2023)",
                    f"{white_2023[0]:.1f} per 100k")
        col3.metric("Black-to-White Disparity Ratio (2023)",
                    f"{ratio:.1f}x", delta="Highest in dataset",
                    delta_color="inverse")

    st.divider()

    available_races = national['Race'].dropna().unique().tolist()
    selected_races  = st.multiselect(
        "Select racial groups to display:",
        options=available_races,
        default=['Black or African American', 'White']
    )

    if selected_races:
        filtered = national[national['Race'].isin(selected_races)]
        fig_line = px.line(
            filtered, x='Year', y='Rate_per_100k', color='Race',
            markers=True,
            color_discrete_map={
                'Black or African American': '#C0392B',
                'White': '#2980B9',
                'American Indian or Alaska Native': '#27AE60',
                'Asian': '#8E44AD',
                'More than one race': '#7F8C8D'
            },
            labels={'Rate_per_100k':'Rate per 100,000','Race':''},
            title='U.S. Maternal Mortality Rate by Race, 2018–2024'
        )
        fig_line.add_vline(
            x=2022, line_dash='dash', line_color='black', opacity=0.6,
            annotation_text='Dobbs Decision',
            annotation_position='top right'
        )
        fig_line.update_layout(height=420, hovermode='x unified')
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("Select at least one racial group above.")

    st.divider()

    st.subheader("Black-to-White Disparity Ratio Over Time")
    st.markdown("*How many times more likely are Black women to die from maternal causes than White women?*")

    bw = national[national['Race'].isin(['Black or African American','White'])]
    pivot = bw.pivot(index='Year', columns='Race', values='Rate_per_100k').reset_index()
    if 'Black or African American' in pivot.columns and 'White' in pivot.columns:
        pivot['Ratio'] = pivot['Black or African American'] / pivot['White']
        fig_ratio = px.bar(
            pivot, x='Year', y='Ratio',
            color_discrete_sequence=['#C0392B'],
            labels={'Ratio':'Black-to-White Ratio'},
            title='Black-to-White Maternal Mortality Ratio, 2018–2024'
        )
        fig_ratio.add_hline(y=1, line_dash='dot', line_color='gray')
        fig_ratio.add_vline(x=2021.5, line_dash='dash', line_color='black', opacity=0.5)
        fig_ratio.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig_ratio, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — MAPS
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.header("Geographic Patterns: Policy & Maternal Outcomes")

    map_choice = st.radio(
        "Select map:",
        ["Mortality Rate by State",
         "Abortion Policy by State",
         "Combined: Mortality + Policy"],
        horizontal=True
    )

    if map_choice == "Mortality Rate by State":
        st.markdown("*Black maternal mortality rate per 100,000 — Post-Dobbs (2022–2024)*")
        fig_map1 = px.choropleth(
            state_rates,
            locations='State_Code', locationmode='USA-states',
            color='Rate_per_100k', scope='usa',
            color_continuous_scale='Reds',
            hover_name='State',
            hover_data={
                'State_Code':False,
                'Rate_per_100k':':.1f',
                'Policy_Status':True,
                'Total_Deaths':True
            },
            labels={
                'Rate_per_100k':'Rate per 100k',
                'Policy_Status':'Abortion Policy',
                'Total_Deaths':'Total Deaths'
            }
        )
        fig_map1.update_layout(
            geo=dict(showlakes=True, lakecolor='white'),
            coloraxis_colorbar=dict(title='Rate per<br>100,000', thickness=15),
            height=500, margin=dict(l=0,r=0,t=10,b=0)
        )
        st.plotly_chart(fig_map1, use_container_width=True)

    elif map_choice == "Abortion Policy by State":
        st.markdown("*State abortion policy status as of 2024*")
        policy_map = policy.copy()
        policy_map['State_Code'] = policy_map['State'].map(STATE_ABBREV)
        fig_map2 = px.choropleth(
            policy_map,
            locations='State_Code', locationmode='USA-states',
            color='Policy_Status', scope='usa',
            color_discrete_map=POLICY_COLORS,
            category_orders={'Policy_Status': POLICY_ORDER},
            hover_name='State',
            hover_data={'State_Code':False,'Policy_Status':True},
            labels={'Policy_Status':'Abortion Policy'}
        )
        fig_map2.update_layout(
            geo=dict(showlakes=True, lakecolor='white'),
            height=500, margin=dict(l=0,r=0,t=10,b=0)
        )
        st.plotly_chart(fig_map2, use_container_width=True)

    else:
        st.markdown("*Bubble size = Black maternal mortality rate | Color = abortion policy*")
        map3 = state_rates.dropna(subset=['lat','lon','Rate_per_100k','Policy_Status'])
        fig_map3 = px.scatter_geo(
            map3, lat='lat', lon='lon',
            color='Policy_Status', size='Rate_per_100k',
            scope='usa', hover_name='State',
            hover_data={'lat':False,'lon':False,
                        'Rate_per_100k':':.1f','Policy_Status':True},
            color_discrete_map=POLICY_COLORS,
            category_orders={'Policy_Status':POLICY_ORDER},
            size_max=40,
            labels={'Rate_per_100k':'Rate per 100k','Policy_Status':'Abortion Policy'}
        )
        fig_map3.update_layout(
            geo=dict(scope='usa', showland=True, landcolor='lightgray',
                     showlakes=True, lakecolor='white'),
            height=520, margin=dict(l=0,r=0,t=10,b=0)
        )
        st.plotly_chart(fig_map3, use_container_width=True)

    st.divider()

    st.subheader("Black Maternal Mortality Rate by Policy Status")
    black_post_all = df_merged[
        (df_merged['Race'] == 'Black or African American') &
        (df_merged['Period'] == 'Post-Dobbs') &
        (df_merged['Deaths'].notna()) &
        (df_merged['Policy_Status'].notna())
    ]
    by_policy = (
        black_post_all.groupby('Policy_Status')
        .agg(Total_Deaths=('Deaths','sum'), Total_Pop=('Population','sum'))
        .reset_index()
    )
    by_policy['Rate_per_100k'] = (
        by_policy['Total_Deaths'] / by_policy['Total_Pop']
    ) * 100000
    by_policy['Policy_Status'] = pd.Categorical(
        by_policy['Policy_Status'], categories=POLICY_ORDER, ordered=True
    )
    by_policy = by_policy.sort_values('Policy_Status')

    fig_policy = px.bar(
        by_policy, x='Policy_Status', y='Rate_per_100k',
        color='Policy_Status',
        color_discrete_map=POLICY_COLORS,
        category_orders={'Policy_Status':POLICY_ORDER},
        labels={'Rate_per_100k':'Rate per 100,000','Policy_Status':'Policy Status'},
        title='Black Maternal Mortality Rate by State Abortion Policy (Post-Dobbs)'
    )
    fig_policy.update_layout(showlegend=False, height=380)
    st.plotly_chart(fig_policy, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — SELF-MANAGED ABORTION
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.header("Self-Managed Abortion Trends")
    st.markdown("""
    When formal healthcare access disappears, people turn to alternatives.
    Self-managed abortion (SMA) — ending a pregnancy outside the formal medical system —
    increased sharply after *Dobbs*. This data comes from peer-reviewed survey research
    (ANSIRH/JAMA, 2024) and estimated counts from Guttmacher/Washington Post (2024).
    """)

    col1, col2 = st.columns(2)

    with col1:
        sma_prev = pd.DataFrame({
            'Period':        ['Pre-Dobbs', 'Post-Dobbs'],
            'Attempts':      [5.2, 7.8],
            'Consideration': [12.4, 17.1]
        })
        fig_sma1 = px.bar(
            sma_prev, x='Period', y='Attempts',
            color='Period',
            color_discrete_map={'Pre-Dobbs':'#2980B9','Post-Dobbs':'#C0392B'},
            labels={'Attempts':'% Who Attempted SMA'},
            title='SMA Attempt Rate: Pre vs. Post-Dobbs'
        )
        fig_sma1.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig_sma1, use_container_width=True)

    with col2:
        fig_sma2 = px.bar(
            sma_prev, x='Period', y='Consideration',
            color='Period',
            color_discrete_map={'Pre-Dobbs':'#2980B9','Post-Dobbs':'#C0392B'},
            labels={'Consideration':'% Who Considered SMA'},
            title='SMA Consideration Rate: Pre vs. Post-Dobbs'
        )
        fig_sma2.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig_sma2, use_container_width=True)

    st.divider()

    outside = pd.DataFrame({
        'Period':    ['Pre-Dobbs (Jan-Jun 2022)', 'Post-Dobbs (Jul-Dec 2022)', 'Post-Dobbs (2023)'],
        'Estimated': [9000, 17000, 21000]
    })
    fig_outside = px.bar(
        outside, x='Period', y='Estimated',
        color_discrete_sequence=['#C0392B'],
        labels={'Estimated':'Estimated Monthly Count'},
        title='Estimated Monthly Abortions Outside Medical System (Guttmacher/WaPo, 2024)'
    )
    fig_outside.update_layout(showlegend=False, height=360)
    st.plotly_chart(fig_outside, use_container_width=True)

    st.divider()

    st.subheader("Who Is Most Likely to Attempt SMA Post-Dobbs?")
    demo = pd.DataFrame({
        'Group': [
            'Low income (<$25k/yr)', 'No health insurance',
            'LGBTQ+ individuals', 'People of color',
            'Rural residents', 'White, insured, urban (baseline)'
        ],
        'Relative_Likelihood': [2.8, 2.3, 2.4, 2.1, 1.9, 1.0]
    }).sort_values('Relative_Likelihood')

    fig_demo = px.bar(
        demo, x='Relative_Likelihood', y='Group',
        orientation='h',
        color_discrete_sequence=['#C0392B'],
        labels={'Relative_Likelihood':'Relative Likelihood (1.0 = Baseline)','Group':''},
        title='Relative Likelihood of SMA Attempt by Group (ANSIRH/JAMA, 2024)'
    )
    fig_demo.add_vline(x=1.0, line_dash='dash', line_color='black', opacity=0.5)
    fig_demo.update_layout(showlegend=False, height=380)
    st.plotly_chart(fig_demo, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — ABOUT
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.header("About This Project")
    st.markdown("""
    **Access Denied: Reproductive Health in Post-Dobbs America** is a data storytelling
    project examining how the 2022 overturning of *Roe v. Wade* reshaped reproductive
    healthcare access, outcomes, and disparities across the United States.

    This project grew from academic research on digital health misinformation and
    reproductive rights. The data makes undeniable what policy debates often obscure:
    when access disappears, the burden falls heaviest on those already most marginalized.

    ---

    ### Data Sources

    | Dataset | Source | Use |
    |---|---|---|
    | Maternal Mortality (ICD-10: O00–O99) | CDC WONDER, 2018–2024 | Core outcomes |
    | State Abortion Policy Status | KFF (2024), hand-coded | Policy classification |
    | SMA Prevalence (Pre/Post-Dobbs) | ANSIRH / JAMA Network Open (2024) | SMA trends |
    | Abortions Outside Medical System | Guttmacher / Washington Post (2024) | SMA estimates |

    ---

    ### Methodology Notes
    - CDC WONDER data uses ICD-10 codes O00–O99 as a proxy for maternal mortality
    - Death counts of 9 or fewer are suppressed by CDC to protect privacy
    - Policy classifications reflect status as of early 2024
    - SMA data comes from survey research — true rates are likely higher than reported
    - This analysis identifies correlations, not causation

    ---

    ### Author
    **Tiffany Williams**
    Data Analytics | Health Equity | Reproductive Justice

    [GitHub](https://github.com/tiffanynwilliams) · [LinkedIn](https://linkedin.com/in/tiffany-n-williams)
    """)

# ── FOOTER ─────────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "For portfolio and educational purposes. "
    "All data sourced from publicly available government and research datasets. "
    "This analysis does not constitute medical or legal advice."
)
