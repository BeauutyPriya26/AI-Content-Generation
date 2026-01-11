import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from backend.generator import ContentGenerator
from backend.templates import TemplateManager


# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Content Generator",
    page_icon="🦄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- CSS Styling ----------------
def load_custom_css():
    st.markdown("""
        <style>
        .stApp {
            background-color: #0E1117;
            color: #FAFAFA;
        }
        section[data-testid="stSidebar"] {
            background-color: #161B22;
        }
        .stButton>button {
            background: linear-gradient(90deg, #8A2BE2 0%, #FF0080 100%);
            color: white;
            border-radius: 8px;
            font-weight: 600;
        }
        .feature-card {
            background-color: #1E232F;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            border: 1px solid #30363D;
        }
        </style>
    """, unsafe_allow_html=True)


# ---------------- Helper ----------------
def card(icon, title, desc):
    return f"""
    <div class="feature-card">
        <h3>{icon} {title}</h3>
        <p>{desc}</p>
    </div>
    """


# ---------------- Pages ----------------
def home_page():
    st.markdown("# AI Content Generator 🚀")
    st.markdown("Generate high-quality content with AI.")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(card("🧠", "Smart AI", "Powered by Claude & LLaMA"), unsafe_allow_html=True)
    with col2:
        st.markdown(card("⚡", "Fast Output", "Groq accelerated inference"), unsafe_allow_html=True)


def generate_page():
    st.markdown("## 🚀 Generate Content")

    col1, col2 = st.columns(2)
    with col1:
        content_type = st.selectbox(
            "Content Type",
            ["LinkedIn Post", "Email", "Ad Copy", "Blog Intro"]
        )
        topic = st.text_input("Topic")

    with col2:
        tone = st.select_slider(
            "Tone",
            ["Professional", "Casual", "Enthusiastic", "Persuasive"]
        )
        target_audience = st.text_input("Target Audience")

    if st.button("Generate ✨"):
        if not topic or not target_audience:
            st.error("Please fill all fields.")
            return

        try:
            with st.spinner("Generating..."):

                # ✅ ONLY SUPPORTED PROVIDERS
                provider_map = {
                    "Anthropic (Claude)": "anthropic",
                    "Groq (LLaMA 3.1)": "groq"
                }

                provider_label = st.session_state.get(
                    "model_provider",
                    "Anthropic (Claude)"
                )
                provider = provider_map[provider_label]

                generator = ContentGenerator(provider=provider)

                prompt = TemplateManager.get_prompt(
                    content_type=content_type,
                    topic=topic,
                    target_audience=target_audience,
                    tone=tone
                )

                result = generator.generate_content(prompt)

                st.success("Done!")
                st.text_area("Generated Content", result, height=400)

        except Exception as e:
            st.error(str(e))


def history_page():
    st.info("History feature coming soon.")


def profile_page():
    st.text_input("Username", value="Demo User", disabled=True)


def about_page():
    st.markdown("""
    **AI Content Generator v1.0**  
    Built using Streamlit + LangChain + Anthropic + Groq
    """)


# ---------------- Main ----------------
def main():
    load_custom_css()

    with st.sidebar:
        st.image(
            "https://cdn-icons-png.flaticon.com/512/4712/4712035.png",
            width=80
        )
        st.markdown("### AI Content Studio")

        page = st.radio(
            "Navigate",
            ["Home", "Generate Content", "History", "Profile", "About"],
            label_visibility="collapsed"
        )

        st.markdown("---")

        # ✅ ONLY VALID PROVIDERS
        st.selectbox(
            "Model Provider",
            ["Anthropic (Claude)", "Groq (LLaMA 3.1)"],
            key="model_provider"
        )

    if page == "Home":
        home_page()
    elif page == "Generate Content":
        generate_page()
    elif page == "History":
        history_page()
    elif page == "Profile":
        profile_page()
    else:
        about_page()


if __name__ == "__main__":
    main()
