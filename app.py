# Godavari Guardian AI
# A simple Streamlit app for river pollution awareness and reporting.
# Made for B.Tech IT final submission (beginner-friendly).

import os
import sqlite3
from datetime import datetime

import streamlit as st
from PIL import Image

# -----------------------------
# Page configuration (must be first Streamlit command)
# -----------------------------
st.set_page_config(
    page_title="Godavari Guardian AI",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Custom CSS for a clean blue/white/green theme
# -----------------------------
st.markdown(
    """
    <style>
    /* Main background and text */
    .stApp {
        background: linear-gradient(180deg, #f4fbff 0%, #f7fff9 100%);
    }
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #eaf6ff;
        border-right: 1px solid #d6eaf8;
    }
    /* Card-like boxes */
    .info-card {
        background-color: #ffffff;
        padding: 1.2rem;
        border-radius: 12px;
        border: 1px solid #d9edf7;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 12px;
        border-left: 6px solid #2e8b57;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
        text-align: center;
    }
    .demo-banner {
        background-color: #fff8e1;
        color: #7a5a00;
        padding: 0.8rem 1rem;
        border-radius: 8px;
        border: 1px solid #ffe08a;
        margin-bottom: 1rem;
        font-weight: 500;
    }
    .success-box {
        background-color: #e9f9ef;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #bfe6cf;
    }
    h1, h2, h3 {
        color: #0b4f6c;
    }
    .small-note {
        color: #555;
        font-size: 0.95rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# Database helpers (SQLite)
# -----------------------------
DB_FILE = "pollution_reports.db"


def get_db_connection():
    """Create a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    return conn


def init_db():
    """Create the reports table if it does not exist."""
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            ai_report TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def save_report(location, description, ai_report):
    """Save a pollution report to the database."""
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO reports (location, description, ai_report, created_at) VALUES (?, ?, ?, ?)",
        (location, description, ai_report, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_all_reports():
    """Fetch all reports, newest first."""
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT id, location, description, ai_report, created_at FROM reports ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


# -----------------------------
# Gemini AI helpers
# -----------------------------
def get_api_key():
    """
    Get the Gemini API key safely.
    Priority: Streamlit secrets -> environment variable.
    Returns None if no key is found.
    """
    # Try Streamlit secrets first (recommended for local and Streamlit Cloud)
    try:
        key = st.secrets.get("GEMINI_API_KEY", None)
        if key and str(key).strip() and "YOUR_GEMINI_API_KEY_HERE" not in str(key):
            return str(key).strip()
    except Exception:
        # st.secrets may raise an error if no secrets file exists
        pass

    # Fallback: environment variable
    key = os.getenv("GEMINI_API_KEY")
    if key and key.strip() and "YOUR_GEMINI_API_KEY_HERE" not in key:
        return key.strip()

    return None


def is_demo_mode():
    """Check whether the app should run in demo mode (no valid API key)."""
    return get_api_key() is None


def configure_gemini():
    """
    Configure the Gemini library and return a model object.
    Returns (model, error_message). If something goes wrong, model is None.
    """
    api_key = get_api_key()
    if not api_key:
        return None, "No API key configured."

    try:
        import google.generativeai as genai
    except ImportError:
        return None, (
            "The 'google-generativeai' package is not installed. "
            "Run: pip install google-generativeai"
        )

    try:
        genai.configure(api_key=api_key)
        # Use a current Gemini model that supports both text and images.
        # You can change this name if needed (e.g., "gemini-flash-latest").
        model_name = "gemini-2.5-flash"
        model = genai.GenerativeModel(model_name)
        return model, None
    except Exception as e:
        return None, f"Could not set up Gemini AI: {e}"


def generate_text(prompt):
    """
    Send a text prompt to Gemini and return the response.
    Returns (text, error_message).
    """
    model, error = configure_gemini()
    if error:
        return None, error

    try:
        response = model.generate_content(prompt)
        # Some responses may not have .text; handle safely
        text = getattr(response, "text", None)
        if not text:
            return None, "The AI did not return a readable response. Please try again."
        return text.strip(), None
    except Exception as e:
        return None, f"AI request failed: {e}"


def analyze_image_with_gemini(image, user_note=""):
    """
    Analyze an uploaded image using Gemini Vision.
    Returns (analysis_text, error_message).
    """
    model, error = configure_gemini()
    if error:
        return None, error

    prompt = f"""
You are an environmental awareness assistant for the Godavari River in Nashik, Maharashtra.
Look at the uploaded image and do the following in simple language:

1. Describe what you can see in the image.
2. Identify any visible pollution such as plastic, garbage, bottles, bags, foam, sewage-looking waste, or other litter.
3. Give a simple pollution level: Low, Medium, or High (based only on what is visible).
4. Suggest 2-3 simple actions people or local authorities can take.
5. Add this important note: "This is only a visual check. This tool cannot test chemical water quality."

Be honest and clear. If the image does not show a river or pollution, say so politely.
Do not guess chemical contamination, bacteria, pH, or oxygen levels.
User note (optional): {user_note if user_note else "No extra note provided."}
"""

    try:
        # Pass the prompt and the PIL image directly to Gemini
        response = model.generate_content([prompt, image])
        text = getattr(response, "text", None)
        if not text:
            return None, "The AI did not return a readable analysis. Please try again."
        return text.strip(), None
    except Exception as e:
        return None, f"Image analysis failed: {e}"


# -----------------------------
# Demo mode responses (clearly labeled)
# -----------------------------
def demo_image_analysis():
    """Return a sample analysis for demo mode."""
    return """
**[DEMO MODE - Sample Response, No AI Analysis Performed]**

**What this looks like (example):**
- The image appears to show a riverbank area with some visible litter.

**Visible pollution (example):**
- Plastic bags and small plastic pieces
- Food wrappers and general garbage
- Possible bottle waste near the water edge

**Estimated visible pollution level (example):** Medium

**Suggested actions:**
1. Organize a local clean-up drive with volunteers.
2. Place dustbins near the riverbank and use clear signage.
3. Report the location to the local municipal corporation.

**Important note:** This is only a visual check. This tool cannot test chemical water quality.

*To get real AI image analysis, add your Gemini API key in `.streamlit/secrets.toml` or as an environment variable.*
"""


def demo_report(location, description):
    """Return a sample generated report for demo mode."""
    today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"""
**[DEMO MODE - Sample Report, No AI Used]**

**River Pollution Incident Report (Sample)**
- **River/Area:** Godavari River, Nashik, Maharashtra
- **Reported Location:** {location}
- **Date & Time:** {today}

**Description provided by citizen:**
{description}

**Observed issue (based on description):**
The report suggests visible pollution at the mentioned location. Common concerns may include plastic waste, garbage dumping, or litter near the river.

**Possible impact:**
- Harms river cleanliness and local environment
- Can affect aquatic life and public health
- Reduces the beauty and safety of the river area

**Recommended action:**
- Notify local sanitation/municipal authorities
- Arrange a clean-up activity
- Encourage citizens to avoid dumping waste near the river

**Note:** This is a sample report generated in demo mode. Add a Gemini API key to generate AI-written reports.
"""


def demo_chatbot_answer(question):
    """Return a simple demo chatbot answer."""
    q = question.lower()
    if "plastic" in q:
        answer = (
            "Plastic pollution harms rivers by choking drains, hurting animals, and making water dirty. "
            "We can reduce it by using cloth bags, reusable bottles, and disposing of waste properly."
        )
    elif "clean" in q or "help" in q or "protect" in q:
        answer = (
            "You can help protect the Godavari River by not throwing garbage into the water, joining clean-up drives, "
            "saving water at home, and spreading awareness in your community."
        )
    elif "sdg" in q or "sdg 6" in q:
        answer = (
            "SDG 6 stands for Clean Water and Sanitation. Its goal is to ensure safe water and sanitation for everyone, "
            "and to protect water sources like rivers."
        )
    else:
        answer = (
            "River pollution happens when garbage, plastic, sewage, or chemicals enter the river. "
            "Protecting the Godavari River is important for people, animals, and nature. "
            "Simple steps like proper waste disposal and community clean-ups can make a big difference."
        )

    return f"""**[DEMO MODE - Sample Answer, No AI Used]**

{answer}

*To get real AI answers, add your Gemini API key in `.streamlit/secrets.toml` or as an environment variable.*
"""


# -----------------------------
# UI helper
# -----------------------------
def show_demo_banner():
    """Show a clear demo mode banner."""
    st.markdown(
        """
        <div class="demo-banner">
            ⚠️ <b>Demo Mode is ON</b> — No Gemini API key was found. The app is showing sample/demo responses.
            Real AI analysis is <b>not</b> happening right now. Add your API key to enable AI features.
        </div>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# Page: Home
# -----------------------------
def page_home():
    st.markdown("# 🌊 Godavari Guardian AI")
    st.markdown("### Smart River Pollution Monitoring and Awareness Assistant")
    st.markdown(
        "<p class='small-note'>A student project focused on the Godavari River in Nashik, Maharashtra.</p>",
        unsafe_allow_html=True,
    )

    if is_demo_mode():
        show_demo_banner()

    # Top dashboard cards
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="metric-card">
                <h3>🎯 SDG Goal</h3>
                <p><b>SDG 6</b><br>Clean Water and Sanitation</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="metric-card">
                <h3>📍 Focus Area</h3>
                <p><b>Godavari River</b><br>Nashik, Maharashtra</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        # Show number of reports stored
        report_count = len(get_all_reports())
        st.markdown(
            f"""
            <div class="metric-card">
                <h3>📝 Reports Saved</h3>
                <p><b>{report_count}</b><br>Community pollution reports</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    st.write("")

    left, right = st.columns([2, 1])

    with left:
        st.markdown(
            """
            <div class="info-card">
                <h3>💡 About This Project</h3>
                <p>
                <b>Godavari Guardian AI</b> is a simple web application that helps people notice visible river pollution,
                report pollution incidents, and learn how to protect our rivers. It is designed as an awareness and
                reporting tool for the Godavari River in Nashik.
                </p>
                <p>
                The app uses AI to:
                </p>
                <ul>
                    <li>Analyze uploaded photos for <b>visible</b> pollution (like plastic and garbage)</li>
                    <li>Generate simple pollution reports from citizen descriptions</li>
                    <li>Answer questions about river conservation in easy language</li>
                </ul>
                <p><b>Important:</b> This project does <u>not</u> test chemical water quality. It only supports visual awareness and reporting.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="info-card">
                <h3>🌍 SDG 6: Clean Water and Sanitation</h3>
                <p>
                SDG 6 aims to ensure availability and sustainable management of water and sanitation for all.
                Clean rivers are essential for drinking water, farming, wildlife, and healthy communities.
                </p>
                <p>
                By encouraging people to report pollution and learn good habits, this project supports the message of
                <b>clean water and sanitation</b>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            """
            <div class="info-card">
                <h3>🧭 How to Use</h3>
                <ol>
                    <li><b>Image Analyzer:</b> Upload a river photo to check visible pollution.</li>
                    <li><b>Report Generator:</b> Submit a pollution report for a location.</li>
                    <li><b>Chatbot:</b> Ask questions about river conservation.</li>
                    <li><b>Report History:</b> View saved reports.</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="info-card">
                <h3>🤝 Our Purpose</h3>
                <p>
                To spread awareness, encourage citizen action, and support a cleaner Godavari River for future generations.
                </p>
                <p>🌱 <i>Small actions can create big change.</i></p>
            </div>
            """,
            unsafe_allow_html=True,
        )
# -----------------------------
# Page: AI Pollution Image Analyzer
# -----------------------------
def page_image_analyzer():
    st.markdown("## 📷 AI Pollution Image Analyzer")
    st.markdown(
        "Upload a photo of a river area to check for **visible** pollution like plastic, garbage, or waste."
    )

    if is_demo_mode():
        show_demo_banner()

    st.info(
        "⚠️ **Important:** This tool only looks at what is visible in the photo. "
        "It **cannot** test chemical water quality (like pH, bacteria, or toxins)."
    )

    uploaded_file = st.file_uploader(
        "Upload a river image (JPG or PNG)", type=["jpg", "jpeg", "png"]
    )
    user_note = st.text_input(
        "Optional note (e.g., location or what you noticed)",
        placeholder="Example: Near Ramkund, Nashik - plastic bags on the bank",
    )

    if uploaded_file is not None:
        try:
            # Open the image using Pillow
            image = Image.open(uploaded_file).convert("RGB")

            col1, col2 = st.columns([1, 1])
            with col1:
                st.image(image, caption="Uploaded Image", use_container_width=True)

            with col2:
                st.markdown("### Analysis")
                if st.button("🔍 Analyze Image", type="primary"):
                    if is_demo_mode():
                        # Show a clearly labeled demo response
                        st.warning("Demo mode: showing a sample analysis (no real AI used).")
                        st.markdown(demo_image_analysis())
                    else:
                        with st.spinner("Analyzing the image with AI... Please wait."):
                            analysis, error = analyze_image_with_gemini(image, user_note)
                        if error:
                            st.error(f"Sorry, something went wrong: {error}")
                            st.info(
                                "Tip: Check your API key, internet connection, or try again later. "
                                "You can also run the app in demo mode by removing the API key."
                            )
                        else:
                            st.success("Analysis complete! (AI-generated)")
                            st.markdown(analysis)
        except Exception as e:
            st.error(f"Could not open the image. Please try another file. Details: {e}")
    else:
        st.markdown(
            "<p class='small-note'>👆 Upload a JPG or PNG image to begin.</p>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("#### Tips for better results")
    st.markdown(
        "- Use a clear photo taken in good light.\n"
        "- Show the riverbank or water area clearly.\n"
        "- Remember: this is only a visual awareness tool."
    )


# -----------------------------
# Page: Pollution Report Generator
# -----------------------------
def page_report_generator():
    st.markdown("## 📝 Pollution Report Generator")
    st.markdown(
        "Fill in the details below to create a simple pollution report. The report will be saved for future reference."
    )

    if is_demo_mode():
        show_demo_banner()

    # Input form
    with st.form("report_form"):
        location = st.text_input(
            "📍 Location (where did you see the pollution?) *",
            placeholder="Example: Ramkund Ghat, Nashik",
        )
        description = st.text_area(
            "🗒️ Pollution Description *",
            placeholder="Example: I saw plastic bags, bottles, and food waste near the riverbank...",
            height=150,
        )
        reporter_name = st.text_input(
            "👤 Your Name (optional)", placeholder="Example: Gaurav"
        )
        submitted = st.form_submit_button("Generate & Save Report", type="primary")

    if submitted:
        # Basic validation
        if not location.strip() or not description.strip():
            st.error("Please fill in both the location and the pollution description.")
            return

        # Build a prompt for the AI
        prompt = f"""
You are an assistant helping citizens report river pollution in Nashik, Maharashtra (Godavari River).
Write a clear, simple pollution report based on the details below.

Location: {location.strip()}
Description: {description.strip()}
Reporter name (optional): {reporter_name.strip() if reporter_name.strip() else "Not provided"}
Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

The report should include:
- A short title
- Location and date
- Summary of the issue
- Possible impact (simple language)
- Suggested action for local authorities/community
- A polite closing line

Keep it short, simple, and respectful. Do not claim chemical testing was done.
"""

        if is_demo_mode():
            ai_report = demo_report(location.strip(), description.strip())
            st.warning("Demo mode: generating a sample report (no real AI used).")
        else:
            with st.spinner("Generating report with AI... Please wait."):
                ai_report, error = generate_text(prompt)
            if error:
                st.error(f"Could not generate the AI report: {error}")
                st.info("The report was NOT saved. Please check your API key or internet and try again.")
                return

        # Save to database
        try:
            save_report(location.strip(), description.strip(), ai_report)
            st.success("✅ Report generated and saved successfully!")
            st.markdown("### Generated Report")
            st.markdown(ai_report)
        except Exception as e:
            st.error(f"Report was generated but could not be saved to the database. Details: {e}")
            st.markdown("### Generated Report (not saved)")
            st.markdown(ai_report)


# -----------------------------
# Page: AI Awareness Chatbot
# -----------------------------
def page_chatbot():
    st.markdown("## 🤖 AI Awareness Chatbot")
    st.markdown(
        "Ask questions about river pollution, the Godavari River, or how you can help. "
        "The chatbot gives simple, easy-to-understand answers."
    )

    if is_demo_mode():
        show_demo_banner()

    # Initialize chat history in session state
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "Hello! I am the Godavari Guardian assistant. 🌊 Ask me about river pollution or how to protect the Godavari River.",
            }
        ]

    # Display chat history
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    user_question = st.chat_input("Type your question here...")
    if user_question:
        # Show user message
        st.session_state.chat_messages.append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.markdown(user_question)

        # Build the prompt for the AI
        prompt = f"""
You are a friendly environmental awareness assistant for a student project called "Godavari Guardian AI".
The project focuses on the Godavari River in Nashik, Maharashtra and supports SDG 6 (Clean Water and Sanitation).

Answer the user's question in simple, clear language. Keep the answer short and helpful.
If the question is about chemical testing, politely explain that this project focuses on awareness and visible pollution reporting.
If the question is unrelated to rivers/environment, gently guide the user back to the topic.

User question: {user_question}
"""

        # Generate answer
        with st.chat_message("assistant"):
            if is_demo_mode():
                answer = demo_chatbot_answer(user_question)
                st.markdown(answer)
            else:
                with st.spinner("Thinking..."):
                    answer, error = generate_text(prompt)
                if error:
                    answer = (
                        f"Sorry, I could not get an answer right now. ({error})\n\n"
                        "Please check your API key or internet connection."
                    )
                st.markdown(answer)

        # Save assistant reply to history
        st.session_state.chat_messages.append({"role": "assistant", "content": answer})

    # Helpful sample questions
    st.markdown("---")
    st.markdown("**Try asking:**")
    st.markdown(
        "- How does plastic harm the Godavari River?\n"
        "- What can students do to protect rivers?\n"
        "- What is SDG 6?\n"
        "- Why is river cleanliness important?"
    )

    # Button to clear chat
    if st.button("Clear Chat"):
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "Hello! I am the Godavari Guardian assistant. 🌊 Ask me about river pollution or how to protect the Godavari River.",
            }
        ]
        st.rerun()
# -----------------------------
# Page: Report History
# -----------------------------
def page_history():
    st.markdown("## 📚 Report History")
    st.markdown("Here you can see all pollution reports saved in the app.")

    try:
        reports = get_all_reports()
    except Exception as e:
        st.error(f"Could not read the database. Details: {e}")
        return

    if not reports:
        st.info("No reports saved yet. Go to the 'Pollution Report Generator' page to create one.")
        return

    st.success(f"Total reports saved: {len(reports)}")

    # Show reports in a simple table (location, description, date)
    table_data = []
    for r in reports:
        table_data.append(
            {
                "ID": r["id"],
                "Location": r["location"],
                "Description": r["description"],
                "Date": r["created_at"],
            }
        )
    st.dataframe(table_data, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### View full report details")
    # Let the user pick a report to view the full AI-generated report
    report_options = {f"#{r['id']} - {r['location']} ({r['created_at']})": r for r in reports}
    selected_label = st.selectbox("Select a report to view:", list(report_options.keys()))
    selected = report_options[selected_label]

    st.markdown(
        f"""
        <div class="info-card">
            <p><b>Location:</b> {selected['location']}</p>
            <p><b>Date:</b> {selected['created_at']}</p>
            <p><b>Description:</b> {selected['description']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**Generated Report:**")
    st.markdown(selected["ai_report"])


# -----------------------------
# Main app (navigation)
# -----------------------------
def main():
    # Make sure the database exists
    init_db()

    # Sidebar navigation
    st.sidebar.markdown("# 🌊 Godavari Guardian AI")
    st.sidebar.markdown("**SDG 6: Clean Water & Sanitation**")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Go to",
        [
            "🏠 Home",
            "📷 Image Analyzer",
            "📝 Report Generator",
            "🤖 Awareness Chatbot",
            "📚 Report History",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Project Focus**")
    st.sidebar.markdown("Godavari River, Nashik, Maharashtra")
    st.sidebar.markdown("")

    # Show mode status in sidebar
    if is_demo_mode():
        st.sidebar.warning("Mode: Demo (no API key)")
    else:
        st.sidebar.success("Mode: AI Enabled")

    st.sidebar.markdown("---")
    st.sidebar.caption("B.Tech IT Student Project | SDG 6")

    # Route to the selected page
    if page == "🏠 Home":
        page_home()
    elif page == "📷 Image Analyzer":
        page_image_analyzer()
    elif page == "📝 Report Generator":
        page_report_generator()
    elif page == "🤖 Awareness Chatbot":
        page_chatbot()
    elif page == "📚 Report History":
        page_history()


# Run the app
if __name__ == "__main__":
    main()
