import pandas as pd
import streamlit as st
import altair as alt
import openai

st.set_page_config(page_title="Enron Email Explorer", page_icon="📧", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("data/emails_categorized_cleaned.csv")
    
    # Attempt to parse the date column
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # Drop rows where date parsing failed
    df = df.dropna(subset=['date'])
    
    # Confirm column is datetime64 before using .dt
    if pd.api.types.is_datetime64_any_dtype(df['date']):
        df['year'] = df['date'].dt.year.astype(int)
    else:
        raise TypeError("Date column is still not in datetime format after cleaning.")
    
    df.drop_duplicates(subset=["subject", "date", "from", "to", "body"], inplace=True)
    
    return df



# Load and cache the dataset
df = load_data()

# Sidebar filters
st.sidebar.title("📂 Filter Emails")
st.sidebar.subheader("Select Category")
categories = sorted(df['category'].unique().tolist())
category_counts = df['category'].value_counts().to_dict()
# Display categories with their email counts in the label
category_options = [f"{cat} ({category_counts.get(cat, 0)})" for cat in categories]
selected_category_labels = st.sidebar.multiselect(
    "", options=category_options, default=category_options
)
# Extract actual category names from selected labels
selected_categories = [label.split(" (")[0] for label in selected_category_labels]

st.sidebar.subheader("Select Year Range")
min_year, max_year = int(df['year'].min()), int(df['year'].max())
year_range = st.sidebar.slider("Year", min_value=min_year, max_value=max_year, value=(min_year, max_year))
start_year, end_year = year_range

# Filter dataframe based on selections
filtered_df = df.copy()
if selected_categories:
    filtered_df = filtered_df[filtered_df['category'].isin(selected_categories)]
filtered_df = filtered_df[(filtered_df['year'] >= start_year) & (filtered_df['year'] <= end_year)]

# Main Title
st.title("📧 Enron Email Explorer Dashboard")

# Plot: Emails by Category
st.subheader("📊 Emails by Category")
category_counts_filtered = filtered_df['category'].value_counts().reset_index()
category_counts_filtered.columns = ['category', 'count']
if not category_counts_filtered.empty:
    chart_cat = alt.Chart(category_counts_filtered).mark_bar().encode(
        x=alt.X('category:N', sort='-y'),
        y=alt.Y('count:Q', title="Email Count"),
        tooltip=['category', 'count']
    )
    st.altair_chart(chart_cat, use_container_width=True)
else:
    st.write("No data available for the selected filters.")

# Plot: Emails by Year
st.subheader("📈 Emails by Year")
year_counts = filtered_df['year'].value_counts().sort_index().reset_index()
year_counts.columns = ['year', 'count']
if not year_counts.empty:
    chart_year = alt.Chart(year_counts).mark_area(color='#5276A7').encode(
        x=alt.X('year:O', title='Year'),
        y=alt.Y('count:Q', title='Email Count'),
        tooltip=['year', 'count']
    )
    st.altair_chart(chart_year, use_container_width=True)
else:
    st.write("No data available for the selected year range.")

# Section: Summarize Emails
st.header("🔍 Summarize Emails")
prompt = st.text_input("Ask:", "Summarize emails from 2001 to 2003")
if st.button("Summarize Emails"):
    if prompt:
        # Filter data based on prompt content (e.g., by year range or person name)
        summary_df = df.copy()
        import re
        # Extract year range if present in the prompt
        years_mentioned = re.findall(r'\d{4}', prompt)
        if len(years_mentioned) >= 1:
            years_int = [int(y) for y in years_mentioned]
            start_prompt_year = min(years_int)
            end_prompt_year = max(years_int)
            summary_df = summary_df[(summary_df['year'] >= start_prompt_year) & (summary_df['year'] <= end_prompt_year)]
        # Extract person name if present (e.g., format "emails of Jeff")
        match = re.search(r"of\s+(\w+)", prompt, re.IGNORECASE)
        if match:
            person_name = match.group(1)
            summary_df = summary_df[
                summary_df['from'].str.contains(person_name, case=False) | 
                summary_df['to'].str.contains(person_name, case=False)
            ]
        # Combine email bodies for summarization (truncate if too large)
        all_text = " ".join(summary_df['body'].tolist())[:5000]
        # Call an external summarization model or API (e.g., OpenAI) to get summary
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an assistant summarizing a collection of internal corporate emails."},
                    {"role": "user", "content": f"Summarize the following emails:\n{all_text}"}
                ]
            )
            summary_text = response['choices'][0]['message']['content'].strip()
        except Exception as e:
            # Fallback text if API call fails or not configured
            summary_text = "Summary not available. (Error: {})".format(e)
        st.subheader("📄 Summary")
        st.write(summary_text)

# Section: Most Recent Mails
st.header("📥 Most Recent Mails")
recent_df = filtered_df.sort_values('date', ascending=False).head(5)
for _, row in recent_df.iterrows():
    # Ensure subject is a proper string for expander label
    subject_str = row['subject'] if isinstance(row['subject'], str) and row['subject'] else "No Subject"
    with st.expander(subject_str):
        st.write(row.get("body", ""))
