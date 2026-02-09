import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from backend.generator import ContentGenerator
from backend.templates import TemplateManager
from backend.storage import StorageManager
from backend.analytics import AnalyticsEngine
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
from fpdf import FPDF
import base64

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Personalized Content AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CSS Styling ----------------
def load_enhanced_css(theme="dark"):
    # Define colors based on theme
    if theme == "dark":
        bg_color = "#000000"
        text_color = "#ffffff"
        card_bg = "rgba(20, 25, 40, 0.6)"
        input_bg = "rgba(30, 35, 50, 0.8)"
        input_border = "rgba(255, 255, 255, 0.1)"
        input_text = "white"
        metric_card_bg = "rgba(15, 20, 30, 0.7)"
    else:
        bg_color = "#F7FAFC"
        text_color = "#2D3748"
        card_bg = "rgba(255, 255, 255, 0.8)"
        input_bg = "#FFFFFF"
        input_border = "#E2E8F0"
        input_text = "#2D3748"
        metric_card_bg = "#FFFFFF"

    st.markdown(f"""
        <style>
        /* Import Font */
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Outfit', sans-serif;
            color: {text_color};
        }}

        /* ---------------- Global App Styles ---------------- */
        .stApp {{
            background-color: {bg_color};
        }}
        
        /* Premium Tech Background with Parallax effect */
        .landing-bg {{
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: {f"linear-gradient(135deg, rgba(0,0,0,0.9) 0%, rgba(10,10,30,0.85) 100%), url('https://images.unsplash.com/photo-1451187580459-43490279c0fa?q=80&w=2072&auto=format&fit=crop')" if theme=="dark" else "linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)"};
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            z-index: -1;
            pointer-events: none;
        }}

        /* Buttons */
        .stButton>button {{
            background: { "rgba(255, 255, 255, 0.05)" if theme=="dark" else "rgba(0,0,0,0.05)"};
            border: 1px solid { "rgba(0, 255, 255, 0.3)" if theme=="dark" else "#3182CE"};
            color: {text_color};
            border-radius: 8px;
            padding: 0.6rem 1.2rem;
            font-weight: 500;
            transition: all 0.3s ease;
            backdrop-filter: blur(5px);
        }}
        .stButton>button:hover {{
            background: rgba(0, 229, 255, 0.2);
            border-color: #00E5FF;
            transform: translateY(-3px);
            box-shadow: 0 0 20px rgba(0, 229, 255, 0.6);
        }}
        
        /* Primary Action Button */
        div[data-testid="stForm"] .stButton>button, 
        div[data-testid="stVerticalBlock"] > button {{
             background: linear-gradient(90deg, #00C6FF 0%, #0072FF 100%);
             border: none;
             font-weight: 700;
             box-shadow: 0 4px 15px rgba(0, 114, 255, 0.4);
             color: white;
        }}
        
        /* Feature Cards */
        .feature-card {{
            background: {card_bg};
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid {"rgba(255, 255, 255, 0.08)" if theme=="dark" else "rgba(0,0,0,0.1)"};
            border-radius: 16px;
            padding: 30px;
            text-align: center;
            height: 100%;
            transition: all 0.4s ease;
            position: relative;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        /* Typography */
        h1 {{
            font-size: 4rem;
            font-weight: 800;
            letter-spacing: -1px;
            background: linear-gradient(120deg, #E0F7FA, #00E5FF);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 1rem;
            text-shadow: 0 0 30px rgba(0, 229, 255, 0.3);
        }}
        h2 {{ font-size: 2.2rem; color: {text_color}; margin-top: 3rem; text-align: center; }}
        h3 {{ color: {text_color}; font-size: 1.4rem; }}
        p {{ color: {"#A0AEC0" if theme=="dark" else "#4A5568"}; font-size: 1.1rem; line-height: 1.7; }}
        
        /* Inputs */
        .stTextInput > div > div > input, .stSelectbox > div > div > div, .stTextArea > div > div > textarea {{
            background-color: {input_bg} !important;
            border: 1px solid {input_border} !important;
            color: {input_text} !important;
            border-radius: 8px;
            padding: 10px;
        }}
        
        /* Metrics */
        .glass-card {{
            background: {metric_card_bg};
            border: 1px solid {"rgba(255, 255, 255, 0.08)" if theme=="dark" else "rgba(0,0,0,0.1)"};
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            padding: 20px;
            border-radius: 10px;
        }}
        .metric-label {{ color: {"#A0AEC0" if theme=="dark" else "#718096"}; font-size: 0.9rem; }}
        .metric-value {{ color: {text_color}; font-size: 2rem; font-weight: bold; }}
        </style>
    """, unsafe_allow_html=True)

# ---------------- Helper Functions ----------------

def metric_card(title, value, delta=None):
    delta_html = f"<span style='color: {'#48BB78' if str(delta).startswith('+') else '#F56565'}; font-size: 0.8rem;'>{delta}</span>" if delta else ""
    return f"""
    <div class="glass-card" style="padding: 20px;">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """

def create_gauge(value, title, min_val=0, max_val=100, color="blue"):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = value,
        title = {'text': title, 'font': {'size': 14, 'color': "white"}},
        gauge = {
            'axis': {'range': [min_val, max_val], 'tickcolor': "white"},
            'bar': {'color': color},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 2,
            'bordercolor': "#333",
            'steps': [
                {'range': [0, max_val], 'color': 'rgba(255, 255, 255, 0.05)'}
            ],
        },
        number = {'font': {'color': "white"}}
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=150,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    return fig

# ---------------- Export Functions ----------------

def create_pdf(text, title):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    # Be careful with unicode in FPDF (basic FPDF doesn't support all unicode), stripping simplistic solution
    pdf.cell(200, 10, txt=title.encode('latin-1', 'replace').decode('latin-1'), ln=1, align='C')
    pdf.ln(10)
    pdf.multi_cell(0, 10, txt=text.encode('latin-1', 'replace').decode('latin-1'))
    return pdf.output(dest='S').encode('latin-1')

# ---------------- App Pages ----------------

def landing_page():
    # Background
    st.markdown('<div class="landing-bg"></div>', unsafe_allow_html=True)
    
    # Navbar / Header
    with st.container():
        col1, col2 = st.columns([1, 6])
        with col2:
            st.markdown('<div style="text-align: right; padding: 10px;">', unsafe_allow_html=True)
            if st.button("🚀 Login / Get Started"):
                st.session_state['show_login'] = True
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    # Space
    st.write("")
    st.write("")

    # Hero Section
    col_text, col_img = st.columns([1.2, 1])
    
    with col_text:
        st.markdown("""
            <div style="padding-top: 40px;">
                <h1>AI-Driven Personalized <br><span style="color: #00E5FF">Content Generator</span></h1>
                <p style="font-size: 1.3rem; margin-bottom: 30px; color: #CBD5E0;">
                    Unleash the power of AI to create hyper-personalized content. 
                    From tone analysis to format adaptation, we handle the complexity so you can focus on creativity.
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("✨ Start Creating Now", use_container_width=True):
            st.session_state['show_login'] = True
            st.rerun()
            
    with col_img:
        # Technical/Cyberpunk Illustration
        st.image("https://images.unsplash.com/photo-1485827404703-89b55fcc595e?q=80&w=2070&auto=format&fit=crop", caption="AI Crafting Your Story", use_container_width=True)

    # Features Section
    st.markdown("<h2>🚀 Why Choose Us?</h2>", unsafe_allow_html=True)
    st.write("")
    
    fc1, fc2, fc3 = st.columns(3)
    
    with fc1:
        st.markdown("""
        <div class="feature-card">
            <div style="font-size: 3rem; margin-bottom: 10px;">🧠</div>
            <h3>Deep Context Understanding</h3>
            <p>Our AI doesn't just write; it analyzes your audience, tone, and industry nuances.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with fc2:
        st.markdown("""
        <div class="feature-card">
            <div style="font-size: 3rem; margin-bottom: 10px;">🎨</div>
            <h3>Multi-Format Mastery</h3>
            <p>Instantly switch between LinkedIn posts, Blogs, Emails, and Ad Copy with preserved context.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with fc3:
        st.markdown("""
        <div class="feature-card">
            <div style="font-size: 3rem; margin-bottom: 10px;">📊</div>
            <h3>Real-Time Analytics</h3>
            <p>Get instant feedback on Readability, Engagement, and Sentiment scores.</p>
        </div>
        """, unsafe_allow_html=True)

    # Testimonials
    st.markdown("<h2>💬 Community Feedback</h2>", unsafe_allow_html=True)
    st.write("")
    
    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        st.markdown('<div class="testimonial-card"><div class="testimonial-text">"Generated my entire month\'s content in 10 minutes. The quality is unreal."</div><div class="testimonial-author">Sarah J. - Marketing Lead</div></div>', unsafe_allow_html=True)
    with tc2:
        st.markdown('<div class="testimonial-card"><div class="testimonial-text">"The dashboard analytics helped me refine my writing style significantly."</div><div class="testimonial-author">David K. - Blogger</div></div>', unsafe_allow_html=True)
    with tc3:
        st.markdown('<div class="testimonial-card"><div class="testimonial-text">"Finally, an AI that understands \'Professional but Witty\' tone perfectly."</div><div class="testimonial-author">Team @ StartupX</div></div>', unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)


def login_page():
    # Background
    st.markdown('<div class="landing-bg"></div>', unsafe_allow_html=True)
    
    # Center the Login Form
    c1, c2, c3 = st.columns([1, 1, 1])
    
    with c2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        # We use a container to mimic the modal look
        with st.container():
            st.markdown('<div class="glass-card" style="border: 1px solid #00E5FF;">', unsafe_allow_html=True)
            st.markdown("<h2 style='text-align: center; margin-top: 0;'>🔓 Login</h2>", unsafe_allow_html=True)
            
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="e.g. Beauty")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                
                submitted = st.form_submit_button("Login Now", use_container_width=True)
                
                if submitted:
                    db = StorageManager()
                    # Verify
                    if db.verify_user(username, password):
                        st.session_state['authenticated'] = True
                        st.session_state['username'] = username
                        st.success(f"Welcome back, {username}!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
            st.markdown('</div>', unsafe_allow_html=True)
            
        if st.button("⬅ Back to Home"):
            st.session_state['show_login'] = False
            st.rerun()


# ---------------- App Components (Authenticated) ----------------

def dashboard_page():
    st.markdown("# 📊 Analytics Dashboard")
    db = StorageManager()
    history = db.get_history()
    
    if not history:
        st.info("👋 Welcome! Start generating content to see your dashboard come to life.")
        return

    df = pd.DataFrame(history)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    total_generated = len(df)
    most_popular_type = df['content_type'].mode()[0] if not df['content_type'].empty else "N/A"
    avg_length_count = df['generated_content'].astype(str).apply(lambda x: len(x.split())).mean()

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.markdown(metric_card("Total Content", total_generated), unsafe_allow_html=True)
    with col2: st.markdown(metric_card("Favorite Type", most_popular_type), unsafe_allow_html=True)
    with col3: st.markdown(metric_card("Avg Word Count", f"{int(avg_length_count)}"), unsafe_allow_html=True)
    with col4: st.markdown(metric_card("Status", "Active"), unsafe_allow_html=True)
        
    st.markdown("### 📈 Usage Trends")
    c1, c2 = st.columns([2, 1])
    with c1:
        activity_daily = df.groupby(df['timestamp'].dt.date).size().reset_index(name='Count')
        fig_time = px.area(activity_daily, x='timestamp', y='Count', title="Activity", template="plotly_dark", color_discrete_sequence=['#00E5FF'])
        fig_time.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_time, use_container_width=True)
    with c2:
        type_counts = df['content_type'].value_counts().reset_index()
        type_counts.columns = ['Type', 'Count']
        fig_pie = px.pie(type_counts, names='Type', values='Count', title="Distribution", hole=0.4, template="plotly_dark")
        fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_pie, use_container_width=True)

def generate_page():
    st.markdown("## ✨ Creative Studio")
    db = StorageManager()
    username = st.session_state.get('username', 'Demo User')
    defaults = db.get_preferences(username)
    default_tone = defaults.get("default_tone", "Professional")
    default_industry = defaults.get("industry", "")
    default_length = defaults.get("default_length", "Medium")

    # Check for regeneration Data
    regen_data = st.session_state.get('regeneration_data', {})
    
    # Use regen data if available, otherwise defaults
    current_topic = regen_data.get('topic', '')
    current_keywords = regen_data.get('keywords', '')
    current_type = regen_data.get('content_type', "LinkedIn Post")
    current_tone = regen_data.get('tone', default_tone)
    current_audience = regen_data.get('target_audience', default_industry)
    current_length = regen_data.get('length', default_length)
    
    # Clear regen data so it doesn't persist forever
    if 'regeneration_data' in st.session_state:
        del st.session_state['regeneration_data']
        st.toast("Loaded parameters from history!", icon="🔄")

    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            content_type_idx = ["LinkedIn Post", "Email", "Ad Copy", "Blog Intro"].index(current_type) if current_type in ["LinkedIn Post", "Email", "Ad Copy", "Blog Intro"] else 0
            content_type = st.selectbox("Content Type", ["LinkedIn Post", "Email", "Ad Copy", "Blog Intro"], index=content_type_idx)
            
            topic = st.text_input("Topic", value=current_topic, placeholder="e.g., The Future of AI")
            keywords = st.text_input("Keywords", value=current_keywords, placeholder="AI, efficiency, automation")
        
        with col2:
            tone = st.select_slider("Tone", ["Professional", "Casual", "Enthusiastic", "Persuasive", "Friendly", "Humorous"], 
                                   value=current_tone if current_tone in ["Professional", "Casual", "Enthusiastic", "Persuasive", "Friendly", "Humorous"] else "Professional")
            target_audience = st.text_input("Target Audience", value=current_audience, placeholder="e.g., Professionals")
            
            length_index = ["Short", "Medium", "Long"].index(current_length) if current_length in ["Short", "Medium", "Long"] else 1
            length = st.radio("Length", ["Short", "Medium", "Long"], index=length_index, horizontal=True)

    
        variations = st.slider("Versions", 1, 3, 1)
        
        # Advanced: Prompt customization
        with st.expander("🛠️ Advanced: Prompt Engineering"):
            show_prompt = st.checkbox("Review & Edit Prompt before generating", value=False)
            
        st.markdown('</div>', unsafe_allow_html=True)

    # Logic for Prompt Review or Direct Generation
    prompt_to_use = None
    
    if show_prompt:
        # Generate initial prompt based on inputs
        initial_prompt = TemplateManager.get_prompt(content_type, topic, target_audience, tone, length, keywords)
        st.info("👇 Edit the prompt below to fine-tune your results.")
        custom_prompt = st.text_area("Prompt Preview", value=initial_prompt, height=200)
        
        if st.button("🚀 Confirm & Generate", type="primary"):
            prompt_to_use = custom_prompt
    else:
        if st.button("Generate Magic ✨", type="primary"):
            if not topic or not target_audience:
                st.error("Please fill in Topic and Target Audience.")
                return
            prompt_to_use = TemplateManager.get_prompt(content_type, topic, target_audience, tone, length, keywords)

    # Main Generation Loop
    if prompt_to_use:
        # Clear previous results if new generation
        st.session_state['gen_results'] = []
        
        cols = st.columns(variations)
        # Use provider from session state
        provider = st.session_state.get("model_provider_code", "anthropic")
        
        generator = ContentGenerator(provider=provider)

        for i in range(variations):
            with cols[i]:
                # Custom Loading Animation
                placeholder = st.empty()
                placeholder.markdown("""
                    <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 200px;">
                        <div class="loading-ring"></div>
                        <p style="margin-top: 20px; color: #A0AEC0;">Crafting content...</p>
                    </div>
                """, unsafe_allow_html=True)
                
                # Progress Bar simulation
                progress_bar = st.progress(0)
                for p in range(0, 100, 10):
                    time.sleep(0.05)
                    progress_bar.progress(p + 1)
                
                try:
                    # Generate
                    result = generator.generate_content(prompt_to_use)
                    progress_bar.progress(100)
                    time.sleep(0.2)
                    
                    # Clear loader
                    placeholder.empty()
                    progress_bar.empty()
                    
                    # Analyze
                    analysis = AnalyticsEngine.analyze_content(result)
                    
                    # Save to DB
                    db.save_content_to_history(content_type, topic, tone, target_audience, length, keywords, result)
                    
                    # Store in session state
                    st.session_state['gen_results'].append({
                        "content": result,
                        "analysis": analysis,
                        "id": i
                    })
                    
                except Exception as e:
                    placeholder.error(f"Error: {e}")
        
        # Rerun to show results from state
        st.rerun()

    # Display Results from Session State
    if 'gen_results' in st.session_state and st.session_state['gen_results']:
        st.markdown("### ✨ Generated Results")
        
        # Display in columns or rows? using columns for variations
        cols = st.columns(len(st.session_state['gen_results']))
        
        for idx, item in enumerate(st.session_state['gen_results']):
            with cols[idx]:
                st.markdown(f"#### Variation {idx+1}")
                
                # Editable Content Area
                new_content = st.text_area(f"Content {idx+1}", value=item['content'], height=400, key=f"content_area_{idx}")
                
                # Update content in state if changed manually
                if new_content != item['content']:
                    item['content'] = new_content
                    # We might want to re-analyze here, but skipping for speed
                
                # Analysis
                analysis = item['analysis']
                m1, m2 = st.columns(2)
                st.plotly_chart(create_gauge(analysis['readability_score'], "Readability", color="#38b2ac"), use_container_width=True)
                st.plotly_chart(create_gauge(analysis['engagement_score'], "Engagement", color="#805ad5"), use_container_width=True)
                
                with st.expander("💡 Improvement Suggestions"):
                     if analysis["suggestions"]:
                        for sug in analysis["suggestions"]:
                            st.markdown(f"- {sug}")

                # Refinement Tools
                st.markdown("#### 🛠️ Refine")
                refine_action = st.selectbox("Action", ["Select...", "Make Shorter", "Make Longer", "More Professional", "More Casual", "Fix Grammar"], key=f"refine_sel_{idx}")
                
                if refine_action != "Select...":
                    if st.button(f"Apply: {refine_action}", key=f"btn_refine_{idx}"):
                        with st.spinner("Refining..."):
                            provider = st.session_state.get("model_provider_code", "anthropic")
                            generator = ContentGenerator(provider=provider)
                            refine_prompt = f"Original Content:\n{item['content']}\n\nTask: {refine_action}. Return only the updated content."
                            refined_content = generator.generate_content(refine_prompt)
                            
                            # Update State
                            st.session_state['gen_results'][idx]['content'] = refined_content
                            # Re-analyze
                            st.session_state['gen_results'][idx]['analysis'] = AnalyticsEngine.analyze_content(refined_content)
                            st.rerun()
                            
                # Custom Refine
                custom_refine = st.text_input("Custom Instruction", placeholder="e.g. Add more emojis", key=f"cust_ref_{idx}")
                if st.button("Apply Custom", key=f"btn_cust_{idx}"):
                     with st.spinner("Refining..."):
                        provider = st.session_state.get("model_provider_code", "anthropic")
                        generator = ContentGenerator(provider=provider)
                        refine_prompt = f"Original Content:\n{item['content']}\n\nTask: {custom_refine}. Return only the updated content."
                        refined_content = generator.generate_content(refine_prompt)
                        
                        st.session_state['gen_results'][idx]['content'] = refined_content
                        st.session_state['gen_results'][idx]['analysis'] = AnalyticsEngine.analyze_content(refined_content)
                        st.rerun()

def history_page():
    st.markdown("## 📜 Content History")
    db = StorageManager()
    
    # ---------------- Filters ----------------
    with st.container():
        st.markdown('<div class="glass-card" style="padding: 15px;">', unsafe_allow_html=True)
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1: 
            search_term = st.text_input("🔍 Search", placeholder="Search by topic or keywords...")
        with c2: 
            filter_type = st.selectbox("Content Type", ["All", "LinkedIn Post", "Email", "Ad Copy", "Blog Intro"])
        with c3:
            date_filter = st.date_input("Date Range", [])
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Fetch Data
    filters = {}
    if filter_type != "All": filters["content_type"] = filter_type
    history_data = db.get_history(filters)
    
    if not history_data:
        st.info("No content found created yet.")
        return

    # Filter by Date and Search (Pandas processing)
    df = pd.DataFrame(history_data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    if search_term:
        df = df[df['topic'].str.contains(search_term, case=False, na=False) | df['generated_content'].str.contains(search_term, case=False, na=False)]
    
    # Handle Date Filter (Streamlit date_input returns tuple)
    if len(date_filter) == 2:
        start_date, end_date = date_filter
        df = df[(df['timestamp'].dt.date >= start_date) & (df['timestamp'].dt.date <= end_date)]
    elif len(date_filter) == 1:
        start_date = date_filter[0]
        df = df[df['timestamp'].dt.date == start_date]

    # Export Buttons
    col_export_1, col_export_2, spacer = st.columns([1, 1, 4])
    with col_export_1:
        csv_data = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Export CSV", csv_data, "history.csv", "text/csv")
    
    with col_export_2:
        # Create Bulk PDF
        if not df.empty:
            full_pdf_text = ""
            for _, row in df.iterrows():
                full_pdf_text += f"\n\n--- {row['content_type']}: {row['topic']} ---\n"
                full_pdf_text += f"Date: {row['timestamp']}\n\n"
                full_pdf_text += row['generated_content']
                full_pdf_text += "\n"
            
            bulk_pdf_bytes = create_pdf(full_pdf_text, "Content History Export")
            st.download_button("📄 Export PDF", bulk_pdf_bytes, "history.pdf", "application/pdf")
        
    # ---------------- List View ----------------
    if df.empty:
        st.warning("No records match your filters.")
    
    for idx, row in df.iterrows():
        # Using a container for each item card
        with st.container():
            st.markdown(f"""
            <div style="background: rgba(30, 35, 50, 0.4); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 20px; margin-bottom: 15px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h3 style="margin: 0; color: #00E5FF;">{row['content_type']}</h3>
                    <span style="color: #A0AEC0; font-size: 0.8rem;">{row['timestamp'].strftime('%Y-%m-%d %H:%M')}</span>
                </div>
                <h4 style="margin-top: 5px; color: white;">{row['topic']}</h4>
                <div style="margin: 10px 0; font-size: 0.9rem; color: #CBD5E0;">
                     <strong>Audience:</strong> {row['target_audience']} | <strong>Tone:</strong> {row['tone']}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander("📄 View Content & Options"):
                st.code(row['generated_content'], language="markdown")
                
                ac1, ac2, ac3 = st.columns([1, 1, 1])
                with ac1:
                     # Calculate PDF byte array
                    pdf_bytes = create_pdf(row['generated_content'], f"{row['content_type']} - {row['topic']}")
                    st.download_button(f"📄 Download PDF", pdf_bytes, file_name=f"content_{idx}.pdf", mime="application/pdf", key=f"pdf_{idx}")
                
                with ac2:
                    if st.button("🔄 Regenerate / Edit", key=f"regen_{idx}"):
                        # Set session state and switch page
                        st.session_state['regeneration_data'] = {
                            "content_type": row['content_type'],
                            "topic": row['topic'],
                            "tone": row['tone'],
                            "target_audience": row['target_audience'],
                            "length": row['length'],
                            "keywords": row['keywords']
                        }
                        # Use query param or simple re-run logic if using page nav within same script
                        # Since we use conditional rendering in main(), we can just change session state page? 
                        # But our sidebar widget drives state. We can't programmatically change sidebar widget state easily.
                        # Instead, we'll use a session var override or just toast properly.
                        # Since st.radio drives page, we'll try to use a toast indicating "Go to Create".
                        # Hack: We can't force the sidebar radio to change unless we use a keyed session state which we didn't init.
                        st.toast("Settings loaded! Go to 'Create Content' to regenerate.", icon="🚀")
                        time.sleep(1)


def profile_page():
    """User Preferences Page"""
    st.markdown("# 👤 User Preferences")
    st.markdown("Customize how your AI generates content.")
    
    db = StorageManager()
    username = st.session_state.get('username', 'Demo User')
    prefs = db.get_preferences(username)
    
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        with st.form("profile_form"):
            st.subheader("Your Defaults")
            
            # Default Tone
            default_tone = st.selectbox(
                "Default Tone", 
                ["Professional", "Casual", "Enthusiastic", "Persuasive"], 
                index=["Professional", "Casual", "Enthusiastic", "Persuasive"].index(prefs.get("default_tone", "Professional")),
                help="Set your preferred tone for new content."
            )
            
            # Industry
            industry = st.text_input(
                "Industry", 
                value=prefs.get("industry", ""),
                placeholder="e.g. Technology"
            )
            
            # Writing Style
            writing_style = st.text_input(
                "Writing Style", 
                value=prefs.get("writing_style", ""),
                placeholder="e.g. Formal, Witty, Concise"
            )
            
            if st.form_submit_button("💾 Save Preferences"):
                # We need to preserve content length if it was set in settings
                current_prefs = db.get_preferences(username)
                new_prefs = {
                    "default_tone": default_tone,
                    "industry": industry,
                    "writing_style": writing_style,
                    "default_length": current_prefs.get("default_length", "Medium")
                }
                db.save_preferences(username, new_prefs)
                st.success("Preferences saved!")
        st.markdown('</div>', unsafe_allow_html=True)

def settings_page():
    """App Settings Page"""
    st.markdown("# ⚙️ Settings")
    st.markdown("Customize how content is generated for you. These preferences will be used as defaults across the app.")
    
    db = StorageManager()
    username = st.session_state.get('username', 'Demo User')
    prefs = db.get_preferences(username)
    
    st.markdown("### 📝 Content Preferences")
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
             default_tone = st.selectbox(
                "Default Tone", 
                ["Professional", "Casual", "Enthusiastic", "Persuasive"], 
                index=["Professional", "Casual", "Enthusiastic", "Persuasive"].index(prefs.get("default_tone", "Professional")),
                key="settings_tone"
            )
             
        with col2:
             default_length = st.selectbox(
                "Default Content Length",
                ["Short", "Medium", "Long"],
                index=["Short", "Medium", "Long"].index(prefs.get("default_length", "Medium")),
                key="settings_length"
             )
             
        st.info("💡 These settings will automatically apply when generating new content.")
        
        if st.button("Save Settings"):
            # Update only tone and length, keeping other fields
            current_prefs = db.get_preferences(username)
            current_prefs.update({
                "default_tone": default_tone,
                "default_length": default_length
            })
            db.save_preferences(username, current_prefs)
            st.success("Settings saved successfully!")
            
        st.markdown('</div>', unsafe_allow_html=True)
        
    st.markdown("### 📁 Data Management")
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.write("Manage your generated content and history.")
        if st.button("🗑️ Clear My History"):
            db.clear_history()
            st.warning("History cleared!")
            time.sleep(1)
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

def about_page():
    st.markdown("# ℹ️ About This Project")
    
    st.markdown("""
        <div class="info-box">
            <h4>🌐 Personalized Content Generation System</h4>
            <p>An AI-powered application that helps users generate meaningful, high-quality content quickly and efficiently.</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🎯 Purpose of the Application")
    st.write("This project focuses on simplifying content creation by allowing users to generate AI-based content tailored to their specific needs.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🚀 Core Features")
        st.markdown("""
        *   Personalized content generation
        *   Multiple tone & format support
        *   Regenerate and compare outputs
        *   Easy to use interface
        """)
        
    with col2:
        st.markdown("### 📊 User Benefits")
        st.markdown("""
        *   Saves time and effort
        *   Consistent content quality
        *   Boosts productivity
        *   Data-driven improvements
        """)

def init_user():
    # Helper to ensure 'Beauty' exists
    db = StorageManager()
    if not db.verify_user("Beauty", "Priya123"):
        db.create_user("Beauty", "Priya123")
    # Also ensure a backup demo user
    if not db.verify_user("demo", "demo"):
        db.create_user("demo", "demo")


# ---------------- New Pages for Tasks 3.2 & 3.3 ----------------

def batch_page():
    st.markdown("## 📦 Batch Content Generation")
    st.markdown("Generate content for multiple topics at once using CSV upload.")
    
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Upload CSV", type=["csv"], help="CSV must have a 'topic' column. Optional columns: 'platform', 'audience', 'tone'")
        st.markdown('</div>', unsafe_allow_html=True)

    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        if 'topic' not in df.columns:
            st.error("CSV must contain a 'topic' column.")
            return

        st.dataframe(df.head())
        
        if st.button("🚀 Start Batch Generation"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            results = []
            
            generator = ContentGenerator(provider=st.session_state.get("model_provider_code", "anthropic"))
            db = StorageManager()
            
            total = len(df)
            for index, row in df.iterrows():
                status_text.text(f"Processing {index + 1}/{total}: {row['topic']}")
                
                # Defaults if columns missing
                c_type = row.get('platform', 'LinkedIn Post')
                start_tone = row.get('tone', 'Professional')
                audience = row.get('audience', 'General')
                
                try:
                    # Construct Prompt
                    prompt = TemplateManager.get_prompt(
                        content_type=c_type,
                        topic=row['topic'],
                        target_audience=audience,
                        tone=start_tone,
                        length="Medium",
                        keywords=""
                    )
                    
                    # Generate
                    content = generator.generate_content(prompt)
                    
                    # Save to DB
                    db.save_content_to_history(c_type, row['topic'], start_tone, audience, "Medium", "", content)
                    
                    results.append({
                        "topic": row['topic'],
                        "content": content,
                        "status": "Success"
                    })
                    
                except Exception as e:
                    results.append({
                        "topic": row['topic'],
                        "content": "",
                        "status": f"Failed: {str(e)}"
                    })
                
                progress_bar.progress((index + 1) / total)
            
            status_text.text("Batch Generation Complete!")
            success_df = pd.DataFrame(results)
            st.dataframe(success_df)
            
            # Export
            csv = success_df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Results (CSV)", csv, "batch_results.csv", "text/csv")


def template_library_page():
    st.markdown("## 📚 Template Library")
    st.markdown("Manage your custom prompt templates.")
    
    db = StorageManager()
    
    # 1. Add New Template
    with st.expander("➕ Create New Template"):
        with st.form("new_template"):
            t_name = st.text_input("Template Name", placeholder="e.g. Viral Twitter Thread")
            t_type = st.text_input("Content Type (ID)", placeholder="e.g. Twitter Thread")
            t_content = st.text_area("Template Text", height=200, 
                                     placeholder="Use {topic}, {tone}, etc. as placeholders.")
            
            if st.form_submit_button("Save Template"):
                if t_name and t_content:
                    try:
                        db.save_template(t_name, t_type, t_content)
                        st.success("Template saved!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
                else:
                    st.error("Name and Content are required.")

    # 2. List Existing
    st.markdown("### Existing Templates")
    templates = TemplateManager.get_templates()
    
    # Convert to list for display
    # Default templates are in code, custom in DB. 
    # TemplateManager merges them.
    
    for name, data in templates.items():
        with st.container():
            st.markdown(f"""
            <div style="background: rgba(30, 35, 50, 0.4); border: 1px solid rgba(255,255,255,0.05); border-radius: 8px; padding: 15px; margin-bottom: 10px;">
                <h4 style="color: #00E5FF; margin: 0;">{name}</h4>
                <p style="font-size: 0.8rem; color: #A0AEC0;">Type: {data.get('type','Custom') if isinstance(data, dict) else 'Standard'}</p>
            </div>
            """, unsafe_allow_html=True)
            with st.expander("View Template"):
                st.code(data.get('prompt') if isinstance(data, dict) else data, language="markdown")
                if st.button(f"Delete {name}", key=f"del_{name}"):
                    db.delete_template(name)
                    st.warning(f"Deleted {name} (if it was custom). Defaults cannot be deleted.")
                    time.sleep(1)
                    st.rerun()


# ---------------- Main Flow ----------------
def main():
    # Theme Initialization
    if "theme" not in st.session_state:
        st.session_state["theme"] = "dark"
    
    load_enhanced_css(st.session_state["theme"])
    init_user() 
    
    # Initialize Session State for Provider
    if "model_provider_code" not in st.session_state:
        st.session_state["model_provider_code"] = "anthropic"

    # Authentication Check
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False

    if not st.session_state['authenticated']:
        if st.session_state.get('show_login', False):
            login_page()
        else:
            landing_page()
    else:
        # Onboarding Walkthrough for new users
        if "onboarding_shown" not in st.session_state:
             st.session_state["onboarding_shown"] = False
             
        if not st.session_state["onboarding_shown"]:
            with st.container():
                st.markdown("""
                <div style="background: linear-gradient(90deg, #00C6FF, #0072FF); padding: 20px; border-radius: 10px; margin-bottom: 20px; color: white;">
                    <h3>🚀 Welcome to your AI Creative Studio!</h3>
                    <p>Here's a quick tour:</p>
                    <ul>
                        <li><b>Dashboard:</b> View your usage stats.</li>
                        <li><b>Create Content:</b> Generate Posts, Emails, and more.</li>
                        <li><b>Library:</b> Access your past creations.</li>
                        <li><b>Templates:</b> Build custom prompt structures.</li>
                    </ul>
                    <p>Select a <b>Provider</b> in the sidebar to switch between Claude, GPT-4, etc.</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button("I'm Ready! Close Tour"):
                    st.session_state["onboarding_shown"] = True
                    st.rerun()

        # Authenticated App
        with st.sidebar:
            st.image("https://cdn-icons-png.flaticon.com/512/4712/4712035.png", width=60)
            st.markdown(f"### Hi, {st.session_state.get('username', 'Beauty')}")
            
            # Updated Navigation
            page = st.radio("Navigation", 
                            ["Dashboard", "Create Content", "Batch Generation", "Library", "Templates", "Profile", "Settings", "About"], 
                            label_visibility="collapsed")
            
            st.markdown("---")
            st.markdown("### 🧠 Model Settings")
            
            provider_options = {
                "Anthropic (Claude)": "anthropic",
                "OpenAI (GPT-4)": "openai",
                "Google (Gemini)": "google",
                "Groq (LLaMA 3)": "groq"
            }
            
            # Reverse lookup for index
            current_code = st.session_state.get("model_provider_code", "anthropic")
            labels = list(provider_options.keys())
            try:
                current_idx = labels.index(next(k for k, v in provider_options.items() if v == current_code))
            except:
                current_idx = 0
                
            selected_label = st.selectbox(
                "Select Provider", 
                labels,
                index=current_idx
            )
            
            st.session_state["model_provider_code"] = provider_options[selected_label]
            
            # Show model info based on selection
            if st.session_state["model_provider_code"] == "anthropic":
                st.caption("🚀 Fastest for Creative Writing")
                st.progress(90)
            elif st.session_state["model_provider_code"] == "openai":
                st.caption("🧠 Best for Reasoning")
                st.progress(95)
            elif st.session_state["model_provider_code"] == "groq":
                st.caption("⚡ Ultra Fast Inference")
                st.progress(100)
            elif st.session_state["model_provider_code"] == "google":
                st.caption("🌐 Good for Integration")
                st.progress(85)
            
            # API Key Warning
            import os
            from dotenv import load_dotenv
            load_dotenv()
            
            if not os.getenv("ANTHROPIC_API_KEY") and not os.getenv("GROQ_API_KEY") and not os.getenv("OPENAI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
                 st.error("⚠️ No API Keys found! Content generation will fail.")
                 st.info("Create a .env file with ANTHROPIC_API_KEY, GROQ_API_KEY, etc.")

            st.markdown("---")
            # Theme Toggle
            st.markdown("### 🎨 Appearance")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🌙 Dark"):
                    st.session_state["theme"] = "dark"
                    st.rerun()
            with c2:
                if st.button("☀️ Light"):
                    st.session_state["theme"] = "light"
                    st.rerun()

            st.markdown("---")
            if st.button("Logout"):
                st.session_state['authenticated'] = False
                st.rerun()
                

        if page == "Dashboard": dashboard_page()
        elif page == "Create Content": generate_page()
        elif page == "Batch Generation": batch_page()
        elif page == "Library": history_page()
        elif page == "Templates": template_library_page()
        elif page == "Profile": profile_page()
        elif page == "Settings": settings_page()
        elif page == "About": about_page()

if __name__ == "__main__":
    main()
