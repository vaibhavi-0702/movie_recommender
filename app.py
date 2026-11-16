import streamlit as st
import pandas as pd
from src.load_data import load_clean
from src.moods import enrich_movies, filter_movies

st.set_page_config(
    page_title="🎬 Mood Movies",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────── Styling ───────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&family=Pacifico&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #ffeef8 0%, #e8f4ff 50%, #fdf6e3 100%);
}

h1, h2, h3 {
    font-family: 'Poppins', sans-serif;
}

/* Hero title */
.hero {
    text-align: center;
    padding: 2rem 1rem 1rem;
}
.hero h1 {
    font-family: 'Pacifico', cursive;
    font-size: 3.2rem;
    color: #d6336c;
    margin-bottom: 0.2rem;
    text-shadow: 2px 2px 0 #fff, 4px 4px 0 #ffd6e8;
}
.hero p {
    font-size: 1.15rem;
    color: #4a4a4a;
    margin-top: 0;
}

/* Section cards */
.card {
    background: rgba(255,255,255,0.7);
    backdrop-filter: blur(8px);
    border-radius: 20px;
    padding: 1.2rem 1.5rem;
    box-shadow: 0 4px 20px rgba(214, 51, 108, 0.08);
    margin-bottom: 1rem;
    border: 1px solid rgba(255,255,255,0.9);
}

/* Movie cards */
.movie-card {
    background: #fff;
    border-radius: 18px;
    padding: 1.2rem 1.3rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 6px 18px rgba(0,0,0,0.06);
    transition: transform 0.15s, box-shadow 0.15s;
    border-left: 6px solid #ffb3d1;
}
.movie-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 25px rgba(214, 51, 108, 0.15);
}
.movie-title {
    font-size: 1.15rem;
    font-weight: 700;
    color: #2b2b2b;
    margin-bottom: 0.25rem;
}
.movie-meta {
    font-size: 0.88rem;
    color: #7a7a7a;
}
.badge {
    display: inline-block;
    background: #ffe0ec;
    color: #d6336c;
    font-size: 0.72rem;
    padding: 2px 10px;
    border-radius: 12px;
    margin-right: 6px;
    font-weight: 600;
}

/* Streamlit widgets tweak */
.stButton>button {
    background: linear-gradient(135deg, #ff8fab, #d6336c);
    color: white;
    border: none;
    border-radius: 30px;
    padding: 0.7rem 2rem;
    font-weight: 700;
    font-size: 1.05rem;
    box-shadow: 0 4px 15px rgba(214,51,108,0.3);
    transition: 0.2s;
}
.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(214,51,108,0.45);
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────── Data ───────────────────────
@st.cache_data
def get_data():
    _, movies = load_clean()
    return enrich_movies(movies)

movies = get_data()

# ─────────────────────── Hero ───────────────────────
st.markdown("""
<div class="hero">
    <h1>Mood Movies 🍿</h1>
    <p>Pick your vibe. We'll find your next favourite film.</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────── Filters ───────────────────────
st.markdown('<div class="card">', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("**🎭 Industry**")
    industries = st.multiselect(
        "Industry", ["Hollywood", "Bollywood"],
        default=[], label_visibility="collapsed",
        placeholder="Any industry",
    )

    st.markdown("**🎬 Genre**")
    genres = st.multiselect(
        "Genre",
        ["Action", "Adventure", "Animation", "Comedy", "Crime",
         "Documentary", "Drama", "Family", "Fantasy", "Horror",
         "Musical", "Mystery", "Romance", "Sci-Fi", "Thriller",
         "War", "Western"],
        default=[], label_visibility="collapsed",
        placeholder="Any genre",
    )

with col2:
    st.markdown("**📅 Era**")
    eras = st.multiselect(
        "Era", ["pre-1980", "80s", "90s", "2000s", "2010s", "2020s"],
        default=[], label_visibility="collapsed",
        placeholder="Any era",
    )

    st.markdown("**💔 Ending**")
    endings = st.multiselect(
        "Ending", ["happy", "sad", "open"],
        default=[], label_visibility="collapsed",
        placeholder="Any ending",
        help="We only know endings for a handful of movies right now.",
    )

st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────── Search button ───────────────────────
_, mid, _ = st.columns([1, 2, 1])
with mid:
    go = st.button("✨ Find my movie vibe", use_container_width=True)

# ─────────────────────── Results ───────────────────────
if go:
    with st.spinner("Filtering movies…"):
        results = filter_movies(movies,
                                industries=industries,
                                eras=eras,
                                genres=genres,
                                endings=endings)

    if results.empty:
        st.warning("😔 No movies matched. Try removing a filter or two.")
    else:
        # Sort: prefer movies with a year, then alphabetic
        results = results.sort_values(["year", "title"], ascending=[False, True])

        st.markdown(f"### 🎯 Found {len(results):,} movies for you — here's a taste")
        st.caption("Showing the 20 newest matches. Refine your filters to narrow it down.")

        for _, row in results.head(20).iterrows():
            title = row["title"]
            year = row["year"] if pd.notna(row["year"]) else "—"
            genres_str = row["genres"].replace("|", " · ")
            industry = row.get("industry", "—")
            ending = row.get("ending", "unknown")
            ending_str = "" if ending == "unknown" else f"<span class='badge'>{ending} ending</span>"

            st.markdown(f"""
            <div class="movie-card">
                <div class="movie-title">{title}</div>
                <div class="movie-meta">
                    <span class="badge">{industry}</span>
                    <span class="badge">{year}</span>
                    {ending_str}
                    <br/>{genres_str}
                </div>
            </div>
            """, unsafe_allow_html=True)