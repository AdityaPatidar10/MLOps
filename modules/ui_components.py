"""
Modern UI Components and Styling for Streamlit EDA App
"""
import streamlit as st
import plotly.io as pio

# Custom Modern Color Palettes
PALETTES = {
    "Cyber Indigo": ["#6366F1", "#EC4899", "#8B5CF6", "#10B981", "#F59E0B", "#3B82F6", "#14B8A6"],
    "Emerald Ocean": ["#10B981", "#06B6D4", "#3B82F6", "#6366F1", "#84CC16", "#F59E0B"],
    "Sunset Neon": ["#F43F5E", "#FB923C", "#FBBF24", "#A855F7", "#3B82F6", "#10B981"],
    "Vibrant Dark": ["#00F2FE", "#4FACFE", "#FA709A", "#FEE140", "#30CFD0", "#330867"],
    "Minimal Slate": ["#334155", "#475569", "#64748B", "#94A3B8", "#CBD5E1", "#0EA5E9"]
}

def apply_custom_css():
    """Inject modern styling into the Streamlit app."""
    custom_css = """
    <style>
    /* Global modern typography & accents */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Top Banner Gradient */
    .hero-container {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(236, 72, 153, 0.15) 50%, rgba(59, 130, 246, 0.15) 100%);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 16px;
        padding: 24px 30px;
        margin-bottom: 25px;
        backdrop-filter: blur(10px);
    }
    
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #6366F1, #EC4899, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 6px;
    }
    
    .hero-subtitle {
        font-size: 1.05rem;
        color: #94A3B8;
        font-weight: 500;
    }
    
    /* Modern Metric Cards */
    .kpi-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 16px 20px;
        text-align: left;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.05);
    }
    
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: rgba(99, 102, 241, 0.4);
        box-shadow: 0 8px 30px -4px rgba(99, 102, 241, 0.15);
    }
    
    .kpi-title {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
        margin-bottom: 4px;
    }
    
    .kpi-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #F8FAFC;
        line-height: 1.2;
    }
    
    .kpi-subtext {
        font-size: 0.75rem;
        color: #64748B;
        margin-top: 4px;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 1.3rem;
        font-weight: 700;
        color: #F1F5F9;
        margin-top: 15px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    /* Badge styling */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        font-size: 0.75rem;
        font-weight: 600;
        border-radius: 9999px;
        margin-right: 6px;
    }
    .badge-blue { background: rgba(59, 130, 246, 0.15); color: #60A5FA; border: 1px solid rgba(59, 130, 246, 0.3); }
    .badge-green { background: rgba(16, 185, 129, 0.15); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.3); }
    .badge-amber { background: rgba(245, 158, 11, 0.15); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .badge-rose { background: rgba(244, 63, 94, 0.15); color: #FB7185; border: 1px solid rgba(244, 63, 94, 0.3); }
    
    /* Clean Tab Styling */
    div[data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        padding-bottom: 4px;
    }
    div[data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
    }
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)

def render_hero_banner():
    """Renders the top sleek banner."""
    html = """
    <div class="hero-container">
        <div class="hero-title">⚡ NexusEDA • Next-Gen Data Studio</div>
        <div class="hero-subtitle">High-fidelity visual exploratory data analysis, automated health insights & dynamic charting</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def render_kpi_card(title: str, value: str, subtext: str = "", badge: str = "badge-blue"):
    """Renders a modern metric card."""
    subtext_html = f'<div class="kpi-subtext">{subtext}</div>' if subtext else ''
    html = f"""
    <div class="kpi-card">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        {subtext_html}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def get_plotly_layout_defaults(palette_name: str = "Cyber Indigo"):
    """Returns a modernized standard Plotly layout configuration."""
    colors = PALETTES.get(palette_name, PALETTES["Cyber Indigo"])
    return {
        "colorway": colors,
        "template": "plotly_dark",
        "margin": dict(l=40, r=40, t=50, b=40),
        "font": dict(family="Plus Jakarta Sans, sans-serif", size=12),
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "hoverlabel": dict(
            bgcolor="rgba(15, 23, 42, 0.9)",
            font_size=12,
            font_family="Plus Jakarta Sans, sans-serif"
        )
    }

def show_dataframe(data, **kwargs):
    """Renders a dataframe stretched to full width without deprecation warnings."""
    try:
        st.dataframe(data, width="stretch", **kwargs)
    except TypeError:
        st.dataframe(data, use_container_width=True, **kwargs)

def show_plotly(fig, **kwargs):
    """Renders a plotly figure stretched to full width without deprecation warnings."""
    try:
        st.plotly_chart(fig, width="stretch", **kwargs)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, **kwargs)

