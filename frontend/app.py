import streamlit as st
import requests
from datetime import datetime, timedelta, timezone

API_URL = "http://localhost:8000/vehicles"

# -------------------------------------------------
# Page Config
# -------------------------------------------------
st.set_page_config(
    page_title="AI Vehicle Intelligence",
    layout="wide"
)

st.title("🚗 AI Vehicle Launch Intelligence System")
st.caption("Autonomous AI Agent Tracking Global Vehicle Launches")

# -------------------------------------------------
# Fetch vehicles
# -------------------------------------------------
@st.cache_data
def fetch_data():
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"API Error: {e}")
        return []


vehicles = fetch_data()

# -------------------------------------------------
# Metrics
# -------------------------------------------------
col1, col2, col3 = st.columns(3)

col1.metric("Total Vehicles", len(vehicles))

ev_count = sum(
    1 for v in vehicles
    if "electric" in str(v.get("fuel_type") or "").lower()
)

col2.metric("Electric Vehicles", ev_count)

brands = len(
    set(v.get("brand", "") for v in vehicles if v.get("brand"))
)

col3.metric("Brands Covered", brands)

st.divider()

# -------------------------------------------------
# Sidebar Filters
# -------------------------------------------------
st.sidebar.header("Filters")

brand_list = sorted(
    list(
        set(
            v.get("brand", "")
            for v in vehicles
            if v.get("brand")
        )
    )
)

selected_brand = st.sidebar.selectbox(
    "Brand",
    ["All"] + brand_list
)


# -------------------------------------------------
# Vehicle Cards
# -------------------------------------------------
for v in vehicles:

    if selected_brand != "All" and v.get("brand") != selected_brand:
        continue

    with st.container():

        # -------------------------
        # Vehicle Title
        # -------------------------
        st.subheader(v.get("vehicle_name", "Unknown Vehicle"))

        # -------------------------
        # Date Display (Timezone Safe)
        # -------------------------
        date_str = v.get("created_at")

        if date_str:
            try:
                dt = datetime.fromisoformat(date_str)

                formatted_date = dt.strftime("%d %b %Y")
                st.caption(f"📅 Added on {formatted_date}")

                now = datetime.now(timezone.utc)

                if now - dt < timedelta(days=2):
                    st.success("🆕 New Launch")

            except Exception:
                pass

        # -------------------------
        # Specs Row
        # -------------------------
        cols = st.columns(4)

        cols[0].write(
            f"**Brand**  \n{v.get('brand','')}"
        )
        cols[1].write(
            f"**Fuel**  \n{v.get('fuel_type','')}"
        )
        cols[2].write(
            f"**Segment**  \n{v.get('segment','')}"
        )
        cols[3].write(
            f"**Range**  \n{v.get('range','')}"
        )

        # -------------------------
        # Summary
        # -------------------------
        summary = str(v.get("summary") or "").strip()

        if summary:
            st.markdown("### 📝 Summary")
            st.write(summary)

        # -------------------------
        # Targeted Users (Verdict)
        # -------------------------
        targeted_users = str(v.get("target") or "").strip()

        if targeted_users:
            st.markdown("#### 🎯 Targeted Users")
            st.write(targeted_users)

        # -------------------------
        # Source Link
        # -------------------------
        article_url = v.get("article_url")

        if article_url:
            st.link_button(
                "🔗 Read Source Article",
                article_url
            )

        st.divider()