import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf as pdf_backend
from fpdf import FPDF
import io
import os
import requests
import json
from datetime import datetime

# -------------------- PAGE CONFIG --------------------
st.set_page_config(page_title="Smart Movie Analytics", layout="wide", page_icon="🎬")

# -------------------- CUSTOM CSS --------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Rajdhani:wght@300;400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Rajdhani', sans-serif;
    }
    .main-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 2.2rem;
        color: #4fc3f7;
        text-shadow: 0 0 20px rgba(79,195,247,0.4);
        margin-bottom: 0.2rem;
    }
    .section-header {
        font-family: 'Orbitron', sans-serif;
        font-size: 1.1rem;
        color: #81d4fa;
        border-left: 4px solid #4fc3f7;
        padding-left: 12px;
        margin: 1.2rem 0 0.8rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #0d1b2a 60%, #1a2a3a);
        border: 1px solid #4fc3f7;
        border-radius: 12px;
        padding: 1rem 1.5rem;
        text-align: center;
        box-shadow: 0 0 15px rgba(79,195,247,0.15);
    }
    .metric-card .value {
        font-family: 'Orbitron', sans-serif;
        font-size: 2rem;
        color: #4fc3f7;
    }
    .metric-card .label {
        font-size: 0.85rem;
        color: #90caf9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .ai-box {
        background: linear-gradient(135deg, #0a1628, #132238);
        border: 1px solid #29b6f6;
        border-radius: 10px;
        padding: 1rem 1.4rem;
        color: #b3e5fc;
        font-size: 1rem;
        margin-top: 0.8rem;
        line-height: 1.6;
    }
    .ai-box::before {
        content: "🤖 AI Insight  ";
        font-family: 'Orbitron', sans-serif;
        font-size: 0.8rem;
        color: #4fc3f7;
        display: block;
        margin-bottom: 6px;
        letter-spacing: 1px;
    }
    .stButton>button {
        background: linear-gradient(90deg, #0277bd, #01579b);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.4rem;
        font-family: 'Rajdhani', sans-serif;
        font-size: 1rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #0288d1, #0277bd);
        box-shadow: 0 0 14px rgba(79,195,247,0.4);
    }
    .stTextInput input, .stSelectbox select, .stSlider {
        font-family: 'Rajdhani', sans-serif !important;
    }
    .sidebar .sidebar-content {
        background: #0d1b2a;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- LOAD DATA --------------------
@st.cache_data
def load_data():
    data = pd.read_csv("movies.csv")
    data = data.dropna()
    data = data[['Title', 'Released_Year', 'Genre', 'IMDB_Rating']]
    data['Released_Year'] = pd.to_numeric(data['Released_Year'], errors='coerce')
    data = data.dropna(subset=['Released_Year'])
    data['Released_Year'] = data['Released_Year'].astype(int)
    return data

data = load_data()

# -------------------- TITLE --------------------
st.markdown('<div class="main-title">🎬 Smart Movie Analytics & Report System</div>', unsafe_allow_html=True)
st.caption("Powered by LLM · Real-time Insights · PDF Export")
st.divider()

# -------------------- SIDEBAR --------------------
st.sidebar.markdown("### 📊 Navigation")
option = st.sidebar.radio("Select Feature", [
    "🏠 Home",
    "⭐ Top Movies",
    "🎭 Genre Analysis",
    "🔍 Search Movie",
    "🎬 Genre Wise Top Movies",
    "📅 Year Filter",
    "📈 Rating Trend",
    "📊 Rating Filter",
    "🤖 Ask AI (LLM)",
    "📥 Download PDF Report",
    "📊 Advanced Dashboard"
])

st.sidebar.divider()
st.sidebar.markdown("#### 📁 Dataset Stats")
st.sidebar.metric("Total Movies", len(data))
st.sidebar.metric("Genres", data['Genre'].nunique())
st.sidebar.metric("Year Range", f"{data['Released_Year'].min()}–{data['Released_Year'].max()}")

# ==================== HELPER: CALL CLAUDE API ====================
def call_claude(prompt: str) -> str:
    """Call Claude claude-sonnet-4-20250514 via Anthropic API for LLM insight."""
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"Content-Type": "application/json"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=30
        )
        if response.status_code == 200:
            result = response.json()
            return result["content"][0]["text"]
        else:
            return f"API Error {response.status_code}: {response.text}"
    except Exception as e:
        return f"Connection error: {str(e)}"

# ==================== HELPER: GENERATE PDF ====================
def generate_pdf_report(data: pd.DataFrame) -> bytes:
    """Generate a comprehensive PDF report using fpdf2."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    # ---- Cover Page ----
    pdf.add_page()
    pdf.set_fill_color(13, 27, 42)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(79, 195, 247)
    pdf.ln(40)
    pdf.cell(0, 12, "Smart Movie Analytics", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 16)
    pdf.set_text_color(144, 202, 249)
    pdf.cell(0, 10, "Executive Report", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(200, 220, 240)
    pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%B %d, %Y  %H:%M')}", align="C", new_x="LMARGIN", new_y="NEXT")

    # ---- Summary Stats Page ----
    pdf.add_page()
    pdf.set_fill_color(13, 27, 42)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(79, 195, 247)
    pdf.ln(10)
    pdf.cell(0, 10, "Executive Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(200, 220, 240)
    stats = [
        ("Total Movies Analysed", str(len(data))),
        ("Unique Genres", str(data['Genre'].nunique())),
        ("Year Range", f"{data['Released_Year'].min()} – {data['Released_Year'].max()}"),
        ("Average IMDB Rating", f"{data['IMDB_Rating'].mean():.2f}"),
        ("Highest Rated Movie", data.loc[data['IMDB_Rating'].idxmax(), 'Title']),
        ("Most Common Genre", data['Genre'].value_counts().idxmax()),
    ]
    for label, val in stats:
        pdf.set_text_color(144, 202, 249)
        pdf.cell(90, 9, f"  {label}:", new_x="RIGHT", new_y="NONE")
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 9, val, new_x="LMARGIN", new_y="NEXT")

    # ---- Top 10 Movies ----
    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(79, 195, 247)
    pdf.cell(0, 10, "Top 10 Movies by IMDB Rating", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    top10 = data.sort_values("IMDB_Rating", ascending=False).head(10)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(13, 27, 42)
    pdf.set_fill_color(79, 195, 247)
    pdf.cell(10, 8, "#", border=1, fill=True, new_x="RIGHT", new_y="NONE", align="C")
    pdf.cell(80, 8, "Title", border=1, fill=True, new_x="RIGHT", new_y="NONE")
    pdf.cell(30, 8, "Year", border=1, fill=True, new_x="RIGHT", new_y="NONE", align="C")
    pdf.cell(40, 8, "Genre", border=1, fill=True, new_x="RIGHT", new_y="NONE")
    pdf.cell(30, 8, "Rating", border=1, fill=True, new_x="LMARGIN", new_y="NEXT", align="C")

    pdf.set_font("Helvetica", "", 10)
    for i, (_, row) in enumerate(top10.iterrows(), 1):
        fill = i % 2 == 0
        pdf.set_fill_color(20, 40, 60) if fill else pdf.set_fill_color(13, 27, 42)
        pdf.set_text_color(200, 220, 240)
        pdf.cell(10, 8, str(i), border=1, fill=True, new_x="RIGHT", new_y="NONE", align="C")
        title = row['Title'][:35] + "..." if len(row['Title']) > 35 else row['Title']
        pdf.cell(80, 8, title, border=1, fill=True, new_x="RIGHT", new_y="NONE")
        pdf.cell(30, 8, str(row['Released_Year']), border=1, fill=True, new_x="RIGHT", new_y="NONE", align="C")
        genre = row['Genre'][:18] + ".." if len(row['Genre']) > 18 else row['Genre']
        pdf.cell(40, 8, genre, border=1, fill=True, new_x="RIGHT", new_y="NONE")
        pdf.cell(30, 8, str(row['IMDB_Rating']), border=1, fill=True, new_x="LMARGIN", new_y="NEXT", align="C")

    # ---- Genre Distribution Page ----
    pdf.add_page()
    pdf.set_fill_color(13, 27, 42)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(79, 195, 247)
    pdf.ln(10)
    pdf.cell(0, 10, "Genre Distribution", new_x="LMARGIN", new_y="NEXT")

    # Save chart to buffer
    genre_count = data['Genre'].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(9, 4), facecolor="#0d1b2a")
    ax.set_facecolor("#0d1b2a")
    bars = ax.bar(genre_count.index, genre_count.values,
                  color=["#4fc3f7", "#29b6f6", "#0288d1", "#0277bd", "#01579b",
                         "#81d4fa", "#b3e5fc", "#e1f5fe", "#4dd0e1", "#00bcd4"])
    ax.set_xticklabels(genre_count.index, rotation=45, ha='right', color='#b3e5fc', fontsize=8)
    ax.tick_params(axis='y', colors='#b3e5fc')
    ax.spines[:].set_color('#1a3a5c')
    ax.set_title("Top 10 Genres by Count", color="#4fc3f7", fontsize=12)
    plt.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, facecolor="#0d1b2a")
    buf.seek(0)
    plt.close(fig)
    pdf.image(buf, x=15, w=180)

    # ---- Rating Trend Page ----
    pdf.add_page()
    pdf.set_fill_color(13, 27, 42)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(79, 195, 247)
    pdf.ln(10)
    pdf.cell(0, 10, "Average Rating Trend by Year", new_x="LMARGIN", new_y="NEXT")

    trend = data.groupby('Released_Year')['IMDB_Rating'].mean()
    fig2, ax2 = plt.subplots(figsize=(9, 4), facecolor="#0d1b2a")
    ax2.set_facecolor("#0d1b2a")
    ax2.plot(trend.index, trend.values, color="#4fc3f7", linewidth=2, marker='o', markersize=3)
    ax2.fill_between(trend.index, trend.values, alpha=0.2, color="#4fc3f7")
    ax2.tick_params(colors='#b3e5fc')
    ax2.spines[:].set_color('#1a3a5c')
    ax2.set_title("IMDB Rating Trend Over Years", color="#4fc3f7", fontsize=12)
    plt.tight_layout()

    buf2 = io.BytesIO()
    fig2.savefig(buf2, format="png", dpi=130, facecolor="#0d1b2a")
    buf2.seek(0)
    plt.close(fig2)
    pdf.image(buf2, x=15, w=180)

    return bytes(pdf.output())


# ==================== PAGES ====================

# -------------------- HOME --------------------
if option == "🏠 Home":
    st.markdown('<div class="section-header">Dataset Overview</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    for col, label, val in zip(
        [c1, c2, c3, c4],
        ["Total Movies", "Unique Genres", "Avg Rating", "Year Range"],
        [len(data), data['Genre'].nunique(),
         f"{data['IMDB_Rating'].mean():.2f}",
         f"{data['Released_Year'].min()}–{data['Released_Year'].max()}"]
    ):
        col.markdown(f'<div class="metric-card"><div class="value">{val}</div><div class="label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Sample Data</div>', unsafe_allow_html=True)
    st.dataframe(data.head(10), use_container_width=True)

# -------------------- TOP MOVIES --------------------
elif option == "⭐ Top Movies":
    st.markdown('<div class="section-header">Top 10 Highest Rated Movies</div>', unsafe_allow_html=True)
    n = st.slider("Number of top movies", 5, 20, 10)
    top = data.sort_values(by="IMDB_Rating", ascending=False).head(n)
    st.dataframe(top, use_container_width=True)

    fig, ax = plt.subplots(figsize=(10, 4), facecolor="#0d1b2a")
    ax.set_facecolor("#0d1b2a")
    ax.barh(top['Title'].str[:30], top['IMDB_Rating'], color="#4fc3f7")
    ax.invert_yaxis()
    ax.tick_params(colors='#b3e5fc')
    ax.spines[:].set_color('#1a3a5c')
    ax.set_xlabel("IMDB Rating", color='#b3e5fc')
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(f'<div class="ai-box">Top-rated movies average a rating of {top["IMDB_Rating"].mean():.2f}, with <b>{top.iloc[0]["Title"]}</b> leading the chart. These films represent the gold standard in cinema, combining strong storytelling and audience appeal.</div>', unsafe_allow_html=True)

# -------------------- GENRE ANALYSIS --------------------
elif option == "🎭 Genre Analysis":
    st.markdown('<div class="section-header">Genre Distribution</div>', unsafe_allow_html=True)
    genre_count = data['Genre'].value_counts().head(12)

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots(figsize=(6, 4), facecolor="#0d1b2a")
        ax.set_facecolor("#0d1b2a")
        ax.bar(genre_count.index, genre_count.values, color="#4fc3f7")
        ax.set_xticklabels(genre_count.index, rotation=45, ha='right', color='#b3e5fc', fontsize=8)
        ax.tick_params(axis='y', colors='#b3e5fc')
        ax.spines[:].set_color('#1a3a5c')
        ax.set_title("Bar Chart", color="#4fc3f7")
        plt.tight_layout()
        st.pyplot(fig)
    with col2:
        fig2, ax2 = plt.subplots(figsize=(6, 4), facecolor="#0d1b2a")
        wedges, texts, autotexts = ax2.pie(
            genre_count, labels=genre_count.index, autopct='%1.1f%%',
            colors=plt.cm.Blues(range(30, 250, 20))
        )
        for t in texts + autotexts:
            t.set_color('#b3e5fc')
            t.set_fontsize(7)
        ax2.set_facecolor("#0d1b2a")
        fig2.patch.set_facecolor("#0d1b2a")
        ax2.set_title("Pie Chart", color="#4fc3f7")
        plt.tight_layout()
        st.pyplot(fig2)

# -------------------- SEARCH MOVIE --------------------
elif option == "🔍 Search Movie":
    st.markdown('<div class="section-header">Search Movie</div>', unsafe_allow_html=True)
    movie = st.text_input("🔎 Enter movie name or keyword")
    if movie:
        result = data[data['Title'].str.contains(movie, case=False)]
        if result.empty:
            st.warning("No movies found matching your search.")
        else:
            st.success(f"Found {len(result)} result(s)")
            st.dataframe(result, use_container_width=True)

# -------------------- GENRE WISE TOP --------------------
elif option == "🎬 Genre Wise Top Movies":
    st.markdown('<div class="section-header">Top Movies by Genre</div>', unsafe_allow_html=True)
    genre = st.selectbox("Select Genre", sorted(data['Genre'].unique()))
    genre_data = data[data['Genre'] == genre]
    top_genre = genre_data.sort_values(by="IMDB_Rating", ascending=False).head(5)
    st.dataframe(top_genre, use_container_width=True)
    st.markdown(f'<div class="ai-box">In the <b>{genre}</b> genre, the average IMDB rating is <b>{genre_data["IMDB_Rating"].mean():.2f}</b>, with <b>{len(genre_data)}</b> total movies. <b>{top_genre.iloc[0]["Title"]}</b> tops the chart with a rating of {top_genre.iloc[0]["IMDB_Rating"]}.</div>', unsafe_allow_html=True)

# -------------------- YEAR FILTER --------------------
elif option == "📅 Year Filter":
    st.markdown('<div class="section-header">Filter by Year</div>', unsafe_allow_html=True)
    year = st.selectbox("Select Year", sorted(data['Released_Year'].unique(), reverse=True))
    result = data[data['Released_Year'] == year]
    st.info(f"{len(result)} movies found for {year}")
    st.dataframe(result, use_container_width=True)

# -------------------- RATING TREND --------------------
elif option == "📈 Rating Trend":
    st.markdown('<div class="section-header">Average Rating Trend (Year-wise)</div>', unsafe_allow_html=True)
    trend = data.groupby('Released_Year')['IMDB_Rating'].mean()

    fig, ax = plt.subplots(figsize=(12, 4), facecolor="#0d1b2a")
    ax.set_facecolor("#0d1b2a")
    ax.plot(trend.index, trend.values, color="#4fc3f7", linewidth=2, marker='o', markersize=3)
    ax.fill_between(trend.index, trend.values, alpha=0.15, color="#4fc3f7")
    ax.tick_params(colors='#b3e5fc')
    ax.spines[:].set_color('#1a3a5c')
    ax.set_xlabel("Year", color='#b3e5fc')
    ax.set_ylabel("Avg IMDB Rating", color='#b3e5fc')
    ax.set_title("Rating Trend Over Years", color="#4fc3f7")
    plt.tight_layout()
    st.pyplot(fig)

# -------------------- RATING FILTER --------------------
elif option == "📊 Rating Filter":
    st.markdown('<div class="section-header">Filter by Minimum Rating</div>', unsafe_allow_html=True)
    rating = st.slider("Select Minimum Rating", 0.0, 10.0, 7.0, 0.1)
    result = data[data['IMDB_Rating'] >= rating]
    st.info(f"{len(result)} movies with rating ≥ {rating}")
    st.dataframe(result, use_container_width=True)

# ==================== LLM PAGE ====================
elif option == "🤖 Ask AI (LLM)":
    st.markdown('<div class="section-header">Ask AI – Natural Language Query</div>', unsafe_allow_html=True)
    st.markdown("Ask anything about the movie dataset in plain English. The AI will analyse the data and respond.")

    query = st.text_area("💬 Your question", placeholder="e.g. Which genre has the highest average rating? What trends do you see in movies from the 2000s?", height=100)

    if st.button("🚀 Ask AI"):
        if query.strip():
            with st.spinner("Thinking..."):
                # Build a data summary to pass as context
                genre_avg = data.groupby('Genre')['IMDB_Rating'].mean().sort_values(ascending=False).head(10).to_dict()
                top5 = data.sort_values('IMDB_Rating', ascending=False).head(5)[['Title','IMDB_Rating','Genre','Released_Year']].to_dict(orient='records')
                trend_summary = data.groupby('Released_Year')['IMDB_Rating'].mean().tail(10).to_dict()

                context = f"""
You are a movie data analyst. Use ONLY the following dataset summary to answer the user's question.
Do not make up data. Be concise and insightful.

Dataset: {len(data)} movies, years {data['Released_Year'].min()}–{data['Released_Year'].max()}, {data['Genre'].nunique()} genres.
Average IMDB Rating: {data['IMDB_Rating'].mean():.2f}

Top 5 Movies: {json.dumps(top5, indent=2)}
Genre Average Ratings (top 10): {json.dumps({k: round(v,2) for k,v in genre_avg.items()}, indent=2)}
Recent Year-wise Avg Ratings: {json.dumps({int(k): round(v,2) for k,v in trend_summary.items()}, indent=2)}

User Question: {query}
"""
                answer = call_claude(context)
            st.markdown(f'<div class="ai-box">{answer}</div>', unsafe_allow_html=True)
        else:
            st.warning("Please enter a question.")

    st.divider()
    st.markdown("**💡 Suggested Questions**")
    suggestions = [
        "Which genre has the highest average IMDB rating?",
        "What are the trends in movie ratings over the last 20 years?",
        "Which year had the most movies released?",
        "Compare Drama vs Action in terms of ratings.",
    ]
    for s in suggestions:
        if st.button(s, key=s):
            st.session_state['suggested'] = s

# ==================== PDF REPORT ====================
elif option == "📥 Download PDF Report":
    st.markdown('<div class="section-header">Download Comprehensive PDF Report</div>', unsafe_allow_html=True)
    st.markdown("Generate a full executive-grade PDF report including dataset summary, top movies table, genre distribution chart, and rating trend chart.")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.metric("Movies in Report", len(data))
        st.metric("Charts Included", "2")
        st.metric("Pages", "~4")

    with col2:
        if st.button("📄 Generate & Download PDF Report"):
            with st.spinner("Generating PDF... this may take a moment."):
                try:
                    pdf_bytes = generate_pdf_report(data)
                    st.success("✅ PDF generated successfully!")
                    st.download_button(
                        label="⬇️ Download PDF",
                        data=pdf_bytes,
                        file_name=f"movie_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"PDF generation failed: {e}")
                    st.info("Make sure `fpdf2` is installed: `pip install fpdf2`")

    st.divider()
    st.markdown("**Report Contents:**")
    st.markdown("- 📋 Cover page with generation timestamp")
    st.markdown("- 📊 Executive summary with key statistics")
    st.markdown("- 🏆 Top 10 movies table")
    st.markdown("- 🎭 Genre distribution bar chart")
    st.markdown("- 📈 Year-wise rating trend chart")

# ==================== ADVANCED DASHBOARD ====================
elif option == "📊 Advanced Dashboard":
    st.markdown('<div class="section-header">Advanced Interactive Dashboard</div>', unsafe_allow_html=True)

    # ---- Filters ----
    with st.expander("🔧 Filters", expanded=True):
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            year_range = st.slider("Year Range", int(data['Released_Year'].min()), int(data['Released_Year'].max()),
                                   (int(data['Released_Year'].min()), int(data['Released_Year'].max())))
        with fc2:
            genres = st.multiselect("Genres", sorted(data['Genre'].unique()), default=list(data['Genre'].unique()[:5]))
        with fc3:
            min_rating = st.slider("Min Rating", 0.0, 10.0, 5.0, 0.1)

    filtered = data[
        (data['Released_Year'] >= year_range[0]) &
        (data['Released_Year'] <= year_range[1]) &
        (data['Genre'].isin(genres) if genres else True) &
        (data['IMDB_Rating'] >= min_rating)
    ]

    # ---- KPI Row ----
    k1, k2, k3, k4 = st.columns(4)
    for col, label, val in zip(
        [k1, k2, k3, k4],
        ["Filtered Movies", "Avg Rating", "Top Genre", "Best Movie"],
        [
            len(filtered),
            f"{filtered['IMDB_Rating'].mean():.2f}" if len(filtered) else "—",
            filtered['Genre'].value_counts().idxmax() if len(filtered) else "—",
            filtered.sort_values('IMDB_Rating', ascending=False).iloc[0]['Title'][:20] + "..." if len(filtered) else "—"
        ]
    ):
        col.markdown(f'<div class="metric-card"><div class="value">{val}</div><div class="label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    if len(filtered) == 0:
        st.warning("No data matches current filters.")
    else:
        # Row 1: Rating Distribution + Genre Count
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            st.markdown('<div class="section-header">Rating Distribution</div>', unsafe_allow_html=True)
            fig, ax = plt.subplots(figsize=(6, 3.5), facecolor="#0d1b2a")
            ax.set_facecolor("#0d1b2a")
            ax.hist(filtered['IMDB_Rating'], bins=20, color="#4fc3f7", edgecolor="#0d1b2a")
            ax.tick_params(colors='#b3e5fc')
            ax.spines[:].set_color('#1a3a5c')
            ax.set_xlabel("Rating", color='#b3e5fc')
            ax.set_ylabel("Count", color='#b3e5fc')
            plt.tight_layout()
            st.pyplot(fig)

        with r1c2:
            st.markdown('<div class="section-header">Genre Count</div>', unsafe_allow_html=True)
            gc = filtered['Genre'].value_counts().head(8)
            fig2, ax2 = plt.subplots(figsize=(6, 3.5), facecolor="#0d1b2a")
            ax2.set_facecolor("#0d1b2a")
            ax2.barh(gc.index, gc.values, color="#29b6f6")
            ax2.invert_yaxis()
            ax2.tick_params(colors='#b3e5fc')
            ax2.spines[:].set_color('#1a3a5c')
            plt.tight_layout()
            st.pyplot(fig2)

        # Row 2: Rating Trend + Top 10 Table
        r2c1, r2c2 = st.columns([3, 2])
        with r2c1:
            st.markdown('<div class="section-header">Rating Trend</div>', unsafe_allow_html=True)
            trend = filtered.groupby('Released_Year')['IMDB_Rating'].mean()
            fig3, ax3 = plt.subplots(figsize=(8, 3.5), facecolor="#0d1b2a")
            ax3.set_facecolor("#0d1b2a")
            ax3.plot(trend.index, trend.values, color="#4fc3f7", linewidth=2)
            ax3.fill_between(trend.index, trend.values, alpha=0.15, color="#4fc3f7")
            ax3.tick_params(colors='#b3e5fc')
            ax3.spines[:].set_color('#1a3a5c')
            plt.tight_layout()
            st.pyplot(fig3)

        with r2c2:
            st.markdown('<div class="section-header">Top 10 Movies</div>', unsafe_allow_html=True)
            st.dataframe(
                filtered.sort_values('IMDB_Rating', ascending=False).head(10)[['Title', 'IMDB_Rating']].reset_index(drop=True),
                use_container_width=True, height=260
            )

        # Export filtered data
        st.divider()
        csv = filtered.to_csv(index=False)
        st.download_button("⬇️ Export Filtered Data as CSV", csv, "filtered_movies.csv", mime="text/csv")
