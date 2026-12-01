import streamlit as st
import pandas as pd

st.set_page_config(layout="wide")

st.title("Chicago Food Inspections")

df = pd.read_csv("inspections_small.csv.gz")

st.sidebar.header("Inspection years")

first_year = int(df['Year'].min())

last_year = int(df['Year'].max())

years = st.sidebar.slider("Years", first_year, last_year, (first_year, last_year))


chosen = st.sidebar.multiselect("Facility Type", df['Facility Type'].unique())

if chosen:
    filtered = df[df['Facility Type'].isin(chosen)]
else:
    filtered = df

chosen_risk = st.sidebar.multiselect("Risk level", df['Risk'].unique())

if chosen_risk:
    filtered = filtered[filtered['Risk'].isin(chosen_risk)]

chosen_type = st.sidebar.multiselect("Inspection type", df['Inspection Type'].value_counts().head(10).index)

if chosen_type:

    filtered = filtered[filtered['Inspection Type'].isin(chosen_type)]

filtered = filtered[filtered['Year'].between(years[0], years[1])]



results = filtered['Results'].value_counts()



inspected = filtered[filtered['Results'].isin(['Pass', 'Fail', 'Pass w/ Conditions'])]

col1, col2, col3, col4, col5 = st.columns(5)

fail_rate = results['Fail'] / len(inspected) * 100



pass_rate = results['Pass'] / len(inspected) * 100

cond_rate = results['Pass w/ Conditions'] / len(inspected) * 100

avg_viol = inspected['Violation Count'].mean()

col1.container(border=True).metric("Inspections", f"{len(inspected):,}")
col2.container(border=True).metric("Pass rate", f"{round(pass_rate, 1)}%")
col3.container(border=True).metric("Conditional", f"{round(cond_rate, 1)}%")
col4.container(border=True).metric("Fail rate", f"{round(fail_rate, 1)}%")
col5.container(border=True).metric("Avg violations", round(avg_viol, 2))

tab0, tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["🏠 Overview", "🏪 Business types", "⚠️ Violations", "📊 Risk levels", "📍 Locations", "📈 Trends", "🗂️ Data", "📮 Zip codes"])

with tab1:
    st.subheader("Which types of food establishments experience the highest inspection failure rates?")
    fails = inspected[inspected['Results'] == 'Fail']['Facility Type'].value_counts()
    totals = inspected['Facility Type'].value_counts()
    type_fail_rate = fails / totals * 100
    type_fail_rate = type_fail_rate.round(1).rename("Fail rate (%)")
    st.bar_chart(type_fail_rate.sort_values(ascending=False), horizontal=True, sort=False, y_label="Fail rate (%)")

with tab3:
    st.subheader("How does establishment risk classification relate to inspection outcomes?")
    risk_fails = inspected[inspected['Results'] == 'Fail']['Risk'].value_counts()
    risk_totals = inspected['Risk'].value_counts()
    risk_fail_rate = risk_fails / risk_totals * 100
    risk_fail_rate = risk_fail_rate.round(1).rename("Fail rate (%)")
    st.bar_chart(risk_fail_rate, x_label="Risk level", y_label="Fail rate (%)")


with tab2:
    st.subheader("What are the most common food safety violations found during inspections?")
    with_violations = inspected[~inspected['Violations'].isin(['NONE', 'NOT ASSESSED', 'UNKNOWN'])]
    all_violations = with_violations['Violations'].str.split(' | ', regex=False).explode()
    violation_names = all_violations.str.split(' - Comments', regex=False).str[0]
    top_violations = violation_names.value_counts().head(10)
    top_violations.index = top_violations.index.str.replace('. ', ' - ', n=1, regex=False)
    st.bar_chart(top_violations, horizontal=True, sort=False, y_label="Number of times found")
    st.table(top_violations)


with tab4:
    st.subheader("Which geographical areas in Chicago have the highest concentration of failed inspections?")
    failed = inspected[inspected['Results'] == 'Fail']
    failed = failed.dropna(subset=['Latitude', 'Longitude'])
    st.map(failed, latitude='Latitude', longitude='Longitude', size=20)

with tab5:
    st.subheader("How has the fail rate changed over time?")
    year_fails = inspected[inspected['Results'] == 'Fail']['Year'].value_counts()
    year_totals = inspected['Year'].value_counts()
    year_fail_rate = year_fails / year_totals * 100
    year_fail_rate = year_fail_rate.round(1).rename("Fail rate (%)")
    year_fail_rate.index = year_fail_rate.index.astype(str)
    st.line_chart(year_fail_rate)

with tab7:
    st.subheader("Which zip codes have the highest fail rates?")
    zip_fails = inspected[inspected['Results'] == 'Fail']['Zip'].value_counts()
    zip_totals = inspected['Zip'].value_counts()
    zip_fail_rate = zip_fails/ zip_totals* 100
    zip_fail_rate = zip_fail_rate.round(1).rename("Fail rate (%)")
    zip_fail_rate = zip_fail_rate[zip_totals >= 100]
    st.bar_chart(zip_fail_rate.sort_values(ascending=False).head(10), horizontal=True, sort=False, y_label="Fail rate (%)")
    

with tab0:
    st.subheader("What is the overall food safety compliance performance of food establishments in Chicago?")
    st.bar_chart(inspected['Results'].value_counts(), horizontal=True, sort=False, y_label="Number of inspections")

with tab6:
    st.subheader("Inspection records")
    data_cols = filtered[['Inspection Date', 'DBA Name', 'Facility Type', 'Risk', 'Zip', 'Inspection Type', 'Results', 'Violation Count']]
    st.dataframe(data_cols.head(1000))
    st.download_button("Download filtered data (CSV)", data_cols.to_csv(index=False), file_name="filtered_inspections.csv")
