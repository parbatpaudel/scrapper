import streamlit as st
import time
import json
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI Web Scraper Studio",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

from scraper import SmartWebScraper, ScrapedPage, AIChat, is_groq_configured

# DiceBear Avatar URLs
USER_AVATAR = "https://api.dicebear.com/7.x/avataaars/svg?seed=User&backgroundColor=ff9f1c"
AI_AVATAR = "https://api.dicebear.com/7.x/bottts/svg?seed=AI&backgroundColor=ff9f1c"
SYSTEM_AVATAR = "https://api.dicebear.com/7.x/shapes/svg?seed=System&backgroundColor=ff9f1c"
SUCCESS_AVATAR = "https://api.dicebear.com/7.x/thumbs/svg?seed=Success&backgroundColor=22c55e"
ERROR_AVATAR = "https://api.dicebear.com/7.x/thumbs/svg?seed=Error&backgroundColor=ef4444"
STATS_AVATAR = "https://api.dicebear.com/7.x/icons/svg?seed=Stats&backgroundColor=ff9f1c"
NEW_SESSION_AVATAR = "https://api.dicebear.com/7.x/icons/svg?seed=Refresh&backgroundColor=ff9f1c"
CHAT_AVATAR = "https://api.dicebear.com/7.x/icons/svg?seed=Chat&backgroundColor=ff9f1c"
CONTENT_AVATAR = "https://api.dicebear.com/7.x/icons/svg?seed=Document&backgroundColor=ff9f1c"
EXPORT_AVATAR = "https://api.dicebear.com/7.x/icons/svg?seed=Download&backgroundColor=ff9f1c"

# PRODUCTION-LEVEL MODERN UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    
    /* Modern Clean Background */
    .stApp {
        background: #fafafa;
    }
    
    .main .block-container {
        padding: 2rem 4rem;
        max-width: 1400px;
        margin: 0 auto;
    }
    
    /* Top Navigation Bar */
    .top-nav {
        background: white;
        border-bottom: 1px solid #e5e7eb;
        padding: 1rem 4rem;
        margin: -2rem -4rem 2rem -4rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .logo-section {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .logo-icon {
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, #ff9f1c 0%, #ff8c00 100%);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
    }
    
    .logo-text {
        font-size: 1.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #ff9f1c 0%, #ff8c00 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 16px;
        background: #f0fdf4;
        border: 1px solid #86efac;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 600;
        color: #16a34a;
    }
    
    .status-pill.offline {
        background: #fef2f2;
        border-color: #fca5a5;
        color: #dc2626;
    }
    
    /* Typography - ALL TEXT MUST BE VISIBLE */
    h1 {
        color: #111827 !important;
        font-weight: 800 !important;
        font-size: 2.5rem !important;
    }
    
    h2 {
        color: #1f2937 !important;
        font-weight: 700 !important;
        font-size: 1.875rem !important;
    }
    
    h3 {
        color: #374151 !important;
        font-weight: 600 !important;
        font-size: 1.5rem !important;
    }
    
    /* All body text dark and visible */
    p, span, div:not(.logo-text):not(.gradient-text), label {
        color: #4b5563 !important;
    }
    
    /* Streamlit specific text */
    .stMarkdown, .stMarkdown p, .stMarkdown span {
        color: #4b5563 !important;
    }
    
    /* Metrics */
    [data-testid="stMetricLabel"] {
        color: #6b7280 !important;
        font-size: 0.875rem !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #111827 !important;
        font-weight: 700 !important;
        font-size: 1.875rem !important;
    }
    
    /* Ensure spinner text is visible */
    .stSpinner > div {
        color: #ff9f1c !important;
        font-weight: 600 !important;
    }
    
    /* Hide Streamlit Branding and Keyboard Shortcuts */
    #MainMenu, footer, header { visibility: hidden !important; display: none !important; }
    
    /* Hide keyboard shortcut hints - COMPREHENSIVE */
    [data-testid="stDecoration"] { display: none !important; visibility: hidden !important; }
    .stDeployButton { display: none !important; visibility: hidden !important; }
    [data-testid="stToolbar"] { display: none !important; visibility: hidden !important; }
    [data-testid="stStatusWidget"] { display: none !important; visibility: hidden !important; }
    [data-testid="stToolbarActions"] { display: none !important; visibility: hidden !important; }
    
    /* Hide any keyboard shortcut text */
    kbd { display: none !important; visibility: hidden !important; }
    .shortcut { display: none !important; visibility: hidden !important; }
    
    /* Hide "Press Enter to apply" and similar messages */
    .stTextInput small, .stTextArea small, .stSelectbox small { 
        display: none !important; 
        visibility: hidden !important; 
    }
    
    /* Hide all instruction text */
    [data-testid="stCaptionContainer"] { display: none !important; }
    .caption { display: none !important; }
    
    /* NUCLEAR OPTION: Remove keyboard_double_arrow_left text */
    
    /* Hide ALL Material Icons */
    .material-icons, 
    .material-icons-outlined, 
    .material-icons-round, 
    .material-icons-sharp, 
    .material-icons-two-tone,
    span[class*="material"],
    i[class*="material"] {
        display: none !important;
        visibility: hidden !important;
        font-size: 0 !important;
        width: 0 !important;
        height: 0 !important;
        opacity: 0 !important;
        position: absolute !important;
        left: -9999px !important;
        pointer-events: none !important;
    }
    
    /* CRITICAL: Hide sidebar collapse button - ALL VARIATIONS */
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapse"],
    [data-testid="stSidebarCollapseButton"],
    button[aria-label*="collapse"],
    button[aria-label*="Collapse"],
    button[title*="collapse"],
    button[title*="Collapse"] {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        width: 0 !important;
        height: 0 !important;
        position: absolute !important;
        left: -9999px !important;
        pointer-events: none !important;
        z-index: -9999 !important;
    }
    
    /* Hide on hover too */
    [data-testid="collapsedControl"]:hover,
    [data-testid="stSidebarCollapse"]:hover {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
    }
    
    /* Remove all pseudo-elements */
    [data-testid="collapsedControl"]::before,
    [data-testid="collapsedControl"]::after,
    [data-testid="stSidebarCollapse"]::before,
    [data-testid="stSidebarCollapse"]::after {
        content: "" !important;
        display: none !important;
    }
    
    /* Hide all children */
    [data-testid="collapsedControl"] *,
    [data-testid="stSidebarCollapse"] * {
        display: none !important;
        visibility: hidden !important;
        font-size: 0 !important;
        opacity: 0 !important;
    }
    
    /* Hide any element with keyboard in class or id */
    [class*="keyboard"],
    [class*="Keyboard"],
    [class*="KEYBOARD"],
    [id*="keyboard"],
    [id*="Keyboard"] {
        display: none !important;
        visibility: hidden !important;
        font-size: 0 !important;
        opacity: 0 !important;
        position: absolute !important;
        left: -9999px !important;
    }
    
    /* Hide sidebar toggle buttons */
    button[kind="header"],
    button[kind="headerNoPadding"],
    [data-testid="stSidebarNav"] button,
    header button,
    .css-1dp5vir button,
    .css-1avcm0n button {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }
    
    /* Hide any button at top-left corner */
    button[style*="position: fixed"],
    button[style*="position:fixed"] {
        display: none !important;
    }
    
    /* Target the specific area where button appears */
    .main > div:first-child > button,
    .stApp > div:first-child > button {
        display: none !important;
        visibility: hidden !important;
    }
    
    /* Disable pointer events on top-left area */
    .main::before {
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 60px;
        height: 60px;
        pointer-events: none;
        z-index: 9999;
    }
    
    /* CRITICAL: Make ALL text visible with dark color */
    .main * {
        color: #1a1a1a !important;
    }
    
    /* Spinner text - ORANGE and BOLD */
    .stSpinner, .stSpinner *, [data-testid="stSpinner"], [data-testid="stSpinner"] * {
        color: #ff9f1c !important;
        font-weight: 700 !important;
        font-size: 1.2rem !important;
    }
    
    /* Progress text - DARK and BOLD */
    .stProgress, .stProgress *, [data-testid="stProgress"], [data-testid="stProgress"] * {
        color: #1a1a1a !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
    }
    
    /* Status messages */
    .stSuccess *, .stError *, .stWarning *, .stInfo * {
        color: #1a1a1a !important;
        font-weight: 600 !important;
    }
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        border: 2px solid #ff9f1c;
        box-shadow: 0 8px 32px rgba(255, 159, 28, 0.2);
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        transition: all 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 48px rgba(255, 159, 28, 0.3);
    }
    
    /* Hero Section */
    .hero {
        text-align: center;
        padding: 2rem 2rem 1.5rem 2rem;
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(30px);
        border-radius: 32px;
        border: 3px solid #ff9f1c;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
    }
    
    .hero::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255, 159, 28, 0.1) 0%, transparent 70%);
        animation: rotate 20s linear infinite;
    }
    
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .hero h1 {
        font-size: 4rem !important;
        font-weight: 900 !important;
        color: #ff9f1c !important;
        margin-bottom: 0.5rem !important;
        margin-top: 0 !important;
        position: relative;
        z-index: 1;
        text-shadow: 0 0 40px rgba(255, 159, 28, 0.3);
    }
    
    .hero p {
        font-size: 1.3rem !important;
        color: #333 !important;
        font-weight: 400 !important;
        position: relative;
        z-index: 1;
        margin-bottom: 0 !important;
        margin-top: 0 !important;
    }
    
    /* Status Badge */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 15px;
        padding: 12px 24px;
        background: rgba(255, 159, 28, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 50px;
        border: 2px solid #ff9f1c;
        margin-bottom: 1rem;
        font-weight: 600;
        color: #ff9f1c;
    }
    
    .status-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        overflow: hidden;
    }
    
    .status-avatar img {
        width: 100%;
        height: 100%;
    }
    
    /* Input Fields */
    .stTextInput input, .stTextArea textarea {
        background: white !important;
        backdrop-filter: blur(10px) !important;
        border: 2px solid #ff9f1c !important;
        border-radius: 16px !important;
        color: #333 !important;
        font-size: 1.1rem !important;
        padding: 18px 20px !important;
        transition: all 0.3s ease !important;
    }
    
    .stTextInput input::placeholder, .stTextArea textarea::placeholder {
        color: rgba(0, 0, 0, 0.4) !important;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #ff9f1c !important;
        box-shadow: 0 0 30px rgba(255, 159, 28, 0.3) !important;
        background: white !important;
    }
    
    /* Selectbox - Clean minimal style */
    .stSelectbox {
        background: transparent !important;
    }
    
    .stSelectbox > div {
        background: white !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 8px !important;
        box-shadow: none !important;
    }
    
    .stSelectbox > div > div {
        color: #666 !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        padding: 8px 12px !important;
        background: white !important;
    }
    
    /* CRITICAL: Force selectbox SELECTED VALUE to be BLACK */
    .stSelectbox [data-baseweb="select"] {
        background: white !important;
        color: #000000 !important;
    }
    
    .stSelectbox [data-baseweb="select"] * {
        background: white !important;
        color: #000000 !important;
        font-weight: 900 !important;
        font-size: 1.2rem !important;
        text-shadow: none !important;
        -webkit-text-fill-color: #000000 !important;
    }
    
    .stSelectbox [data-baseweb="select"] > div {
        background: white !important;
        color: #000000 !important;
        font-weight: 900 !important;
    }
    
    .stSelectbox [data-baseweb="select"] > div > div {
        background: white !important;
        color: #000000 !important;
        font-weight: 900 !important;
    }
    
    .stSelectbox [data-baseweb="select"] span {
        color: #000000 !important;
        font-weight: 900 !important;
        background: white !important;
        -webkit-text-fill-color: #000000 !important;
    }
    
    .stSelectbox [data-baseweb="select"] div {
        background: white !important;
        color: #000000 !important;
        font-weight: 900 !important;
    }
    
    /* Target the value container specifically */
    .stSelectbox [data-baseweb="select"] [class*="ValueContainer"],
    .stSelectbox [data-baseweb="select"] [class*="singleValue"],
    .stSelectbox [data-baseweb="select"] [class*="placeholder"] {
        color: #000000 !important;
        background: white !important;
        font-weight: 900 !important;
        font-size: 1.2rem !important;
        -webkit-text-fill-color: #000000 !important;
    }
    
    /* Dropdown menu */
    [data-baseweb="popover"] {
        background: white !important;
        z-index: 9999 !important;
    }
    
    [data-baseweb="popover"] * {
        background: white !important;
        color: #000000 !important;
    }
    
    [data-baseweb="select"] ul {
        background: white !important;
        border: 2px solid #ff9f1c !important;
        border-radius: 12px !important;
    }
    
    [data-baseweb="select"] li {
        background: white !important;
        color: #000000 !important;
        font-weight: 800 !important;
        padding: 12px 20px !important;
    }
    
    [data-baseweb="select"] li:hover {
        background: rgba(255, 159, 28, 0.3) !important;
        color: #ff9f1c !important;
    }
    
    [data-baseweb="select"] [aria-selected="true"] {
        background: rgba(255, 159, 28, 0.4) !important;
        color: #ff9f1c !important;
        font-weight: 900 !important;
    }
    
    .stSelectbox svg {
        fill: #ff9f1c !important;
    }
    
    /* Override any inherited styles */
    .stSelectbox input {
        color: #000000 !important;
        font-weight: 900 !important;
    }
    
    /* Force all text in selectbox to be black */
    .stSelectbox [role="button"] {
        color: #000000 !important;
        background: white !important;
    }
    
    .stSelectbox [role="button"] * {
        color: #000000 !important;
        background: white !important;
        -webkit-text-fill-color: #000000 !important;
    }
    
    /* Target Streamlit's internal classes */
    [class*="st-emotion-cache"] [data-baseweb="select"] {
        color: #000000 !important;
    }
    
    [class*="st-emotion-cache"] [data-baseweb="select"] * {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        background: white !important;
    }
    
    /* Override emotion cache styles */
    div[class*="st-emotion-cache"] div[data-baseweb="select"] > div {
        color: #000000 !important;
        background: white !important;
    }
    
    div[class*="st-emotion-cache"] div[data-baseweb="select"] > div > div {
        color: #000000 !important;
        background: white !important;
    }
    
    /* Force visibility on the actual text node */
    [data-baseweb="select"] [class*="css"] {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
    }
    
    /* NUCLEAR OPTION - Force EVERYTHING in selectbox to be black text */
    .stSelectbox * {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        text-fill-color: #000000 !important;
    }
    
    /* Target the actual displayed value text */
    [data-baseweb="select"] [id*="react-select"],
    [data-baseweb="select"] [class*="Input"],
    [data-baseweb="select"] [class*="Value"] {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
    }
    
    /* Force text shadow to make it visible */
    .stSelectbox [data-baseweb="select"] {
        text-shadow: 0 0 1px #000000 !important;
    }
    
    /* ALTERNATIVE: Add orange background to selected value area */
    .stSelectbox [data-baseweb="select"] > div:first-child {
        background: rgba(255, 159, 28, 0.15) !important;
    }
    
    /* Make the control container have background */
    [data-baseweb="select"] [class*="control"] {
        background: rgba(255, 159, 28, 0.1) !important;
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #ff9f1c 0%, #ff8c00 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 16px !important;
        padding: 20px 40px !important;
        font-size: 1.2rem !important;
        font-weight: 700 !important;
        width: 100% !important;
        box-shadow: 0 10px 40px rgba(255, 159, 28, 0.4) !important;
        transition: all 0.3s ease !important;
        position: relative;
        overflow: hidden;
    }
    
    .stButton button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        transition: 0.5s;
    }
    
    .stButton button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 15px 50px rgba(255, 159, 28, 0.6) !important;
    }
    
    .stButton button:hover::before {
        left: 100%;
    }
    
    /* Modern Stats Cards */
    .stat-card {
        background: white;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-color: #ff9f1c;
    }
    
    .stat-value {
        font-size: 2.25rem;
        font-weight: 800;
        color: #111827;
        margin-bottom: 0.5rem;
        line-height: 1;
    }
    
    .stat-label {
        font-size: 0.875rem;
        font-weight: 600;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stat-icon {
        width: 48px;
        height: 48px;
        margin: 0 auto 1rem;
        border-radius: 12px;
        background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        border: 1px solid #fed7aa;
    }
    
    .stat-icon img {
        width: 28px;
        height: 28px;
    }
    
    /* Modern Chat Container */
    .chat-box {
        background: white;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        overflow: hidden;
        margin-bottom: 2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .chat-header {
        background: #f9fafb;
        padding: 1.25rem 1.5rem;
        border-bottom: 1px solid #e5e7eb;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .chat-header h3 {
        color: #111827 !important;
        font-weight: 700 !important;
        margin: 0 !important;
        font-size: 1.125rem !important;
    }
    
    .chat-messages {
        height: 500px;
        overflow-y: auto;
        padding: 1.5rem;
        display: flex;
        flex-direction: column;
        gap: 1rem;
        background: #fafafa;
    }
    
    .message {
        display: flex;
        gap: 0.75rem;
        animation: slideIn 0.3s ease;
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .message.user {
        flex-direction: row-reverse;
    }
    
    .message-avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        overflow: hidden;
        flex-shrink: 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .message-avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    
    .message-bubble {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 0.875rem 1.125rem;
        color: #374151;
        font-size: 0.9375rem;
        line-height: 1.6;
        max-width: 70%;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    .message.user .message-bubble {
        background: linear-gradient(135deg, #ff9f1c 0%, #ff8c00 100%);
        color: white;
        border: none;
        border-bottom-right-radius: 4px;
    }
    
    .message.ai .message-bubble {
        background: white;
        border-bottom-left-radius: 4px;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: white;
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 8px;
        gap: 8px;
        border: 2px solid #ff9f1c;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        padding: 12px 24px;
        color: #666;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: #ff9f1c;
        color: white;
        box-shadow: 0 5px 20px rgba(255, 159, 28, 0.3);
    }
    
    /* Expander */
    .streamlit-expander {
        background: white !important;
        backdrop-filter: blur(10px) !important;
        border: 2px solid #ff9f1c !important;
        border-radius: 16px !important;
        margin-bottom: 1rem !important;
    }
    
    .streamlit-expanderHeader {
        color: #ff9f1c !important;
        font-weight: 600 !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 159, 28, 0.1);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #ff9f1c;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #ff8c00;
    }
    
    /* Labels */
    label {
        color: #ff9f1c !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    /* Remove extra spacing */
    .stTextInput, .stTextArea, .stSelectbox {
        margin-bottom: 1rem !important;
    }
    
    .stTextInput > label, .stTextArea > label, .stSelectbox > label {
        margin-bottom: 0.3rem !important;
    }
    
    /* Reduce spacing in columns */
    .stColumn {
        padding: 0 0.5rem !important;
    }
    
    /* Reduce spacing between elements */
    .element-container {
        margin-bottom: 0.5rem !important;
    }
    
    /* Sidebar - FORCE VISIBILITY */
    section[data-testid="stSidebar"] {
        background: white !important;
        border-right: 3px solid #ff9f1c !important;
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        position: relative !important;
        left: 0 !important;
        transform: translateX(0) !important;
        width: 21rem !important;
        min-width: 21rem !important;
        z-index: 999 !important;
    }
    
    section[data-testid="stSidebar"] > div {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }
    
    section[data-testid="stSidebar"] * {
        color: #1a1a1a !important;
    }
    
    section[data-testid="stSidebar"] h3 {
        color: #ff9f1c !important;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: #1a1a1a !important;
    }
    
    section[data-testid="stSidebar"] .stMarkdown * {
        color: #1a1a1a !important;
    }
    
    /* Prevent sidebar from being hidden */
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    
    /* Make buttons smaller */
    .stButton button {
        padding: 14px 28px !important;
        font-size: 1rem !important;
    }
    
    /* Hide keyboard text in text areas */
    .stTextArea small {
        display: none !important;
        visibility: hidden !important;
    }
    
    .stTextArea [data-testid="stCaptionContainer"] {
        display: none !important;
    }
    
    /* Make expander titles orange */
    .streamlit-expanderHeader {
        color: #ff9f1c !important;
        font-weight: 700 !important;
    }
    
    .streamlit-expanderHeader p {
        color: #ff9f1c !important;
        font-weight: 700 !important;
    }
</style>

<script>
    // ULTRA AGGRESSIVE: Force dropdown selected value to be visible
    function forceDropdownVisible() {
        // Find all selectbox elements
        const selectboxes = document.querySelectorAll('[data-baseweb="select"]');
        selectboxes.forEach(select => {
            // Force all text to be black with maximum specificity
            const allElements = select.querySelectorAll('*');
            allElements.forEach(el => {
                el.style.color = '#000000';
                el.style.setProperty('color', '#000000', 'important');
                el.style.setProperty('-webkit-text-fill-color', '#000000', 'important');
                el.style.setProperty('text-fill-color', '#000000', 'important');
                el.style.setProperty('background-color', 'white', 'important');
                el.style.setProperty('background', 'white', 'important');
                el.style.setProperty('font-weight', '900', 'important');
                el.style.setProperty('opacity', '1', 'important');
                el.style.setProperty('visibility', 'visible', 'important');
                el.style.setProperty('text-shadow', '0 0 1px #000000', 'important');
                
                // If it's a text node parent, force it
                if (el.childNodes.length > 0) {
                    for (let node of el.childNodes) {
                        if (node.nodeType === 3 && node.textContent.trim()) { // Text node
                            el.style.setProperty('color', '#000000', 'important');
                            el.style.setProperty('-webkit-text-fill-color', '#000000', 'important');
                            el.style.setProperty('text-shadow', '0 0 1px #000000', 'important');
                        }
                    }
                }
            });
            
            // Force the select itself
            select.style.setProperty('color', '#000000', 'important');
            select.style.setProperty('-webkit-text-fill-color', '#000000', 'important');
            select.style.setProperty('text-shadow', '0 0 1px #000000', 'important');
        });
        
        // Target value containers with all possible class names
        const selectors = [
            '[class*="singleValue"]',
            '[class*="ValueContainer"]', 
            '[class*="Input"]',
            '[class*="Value"]',
            '[class*="css-"]',
            '[data-baseweb="select"] > div',
            '[data-baseweb="select"] > div > div',
            '[data-baseweb="select"] span',
            '[data-baseweb="select"] div',
            '[id*="react-select"]',
            '.stSelectbox *'
        ];
        
        selectors.forEach(selector => {
            document.querySelectorAll(selector).forEach(el => {
                el.style.setProperty('color', '#000000', 'important');
                el.style.setProperty('-webkit-text-fill-color', '#000000', 'important');
                el.style.setProperty('text-fill-color', '#000000', 'important');
                el.style.setProperty('font-weight', '900', 'important');
                el.style.setProperty('font-size', '1.1rem', 'important');
                el.style.setProperty('opacity', '1', 'important');
                el.style.setProperty('text-shadow', '0 0 1px #000000', 'important');
            });
        });
        
        // EXTRA: Force all stSelectbox children
        document.querySelectorAll('.stSelectbox').forEach(box => {
            const allInBox = box.querySelectorAll('*');
            allInBox.forEach(el => {
                el.style.setProperty('color', '#000000', 'important');
                el.style.setProperty('-webkit-text-fill-color', '#000000', 'important');
            });
        });
        
        // LAST RESORT: Add background color to make text visible by contrast
        document.querySelectorAll('[data-baseweb="select"]').forEach(select => {
            const firstDiv = select.querySelector('div');
            if (firstDiv) {
                firstDiv.style.setProperty('background', 'rgba(255, 159, 28, 0.15)', 'important');
            }
        });
        
        // Target control containers
        document.querySelectorAll('[class*="control"]').forEach(ctrl => {
            ctrl.style.setProperty('background', 'rgba(255, 159, 28, 0.1)', 'important');
        });
    }
    
    // Run VERY aggressively
    setInterval(forceDropdownVisible, 50);
    document.addEventListener('click', forceDropdownVisible);
    document.addEventListener('change', forceDropdownVisible);
    document.addEventListener('input', forceDropdownVisible);
    document.addEventListener('focus', forceDropdownVisible, true);
    new MutationObserver(forceDropdownVisible).observe(document.body, {
        childList: true, 
        subtree: true, 
        attributes: true,
        characterData: true
    });
    
    // Run on page load
    window.addEventListener('load', () => {
        setTimeout(forceDropdownVisible, 100);
        setTimeout(forceDropdownVisible, 500);
        setTimeout(forceDropdownVisible, 1000);
    });
    
    // ULTRA AGGRESSIVE: Disable typing in selectbox - make it selection only
    function disableSelectboxTyping() {
        const selectInputs = document.querySelectorAll('[data-testid="stSelectbox"] input, [data-baseweb="select"] input');
        selectInputs.forEach(input => {
            // Set readonly
            input.setAttribute('readonly', 'true');
            input.setAttribute('disabled', 'false'); // Keep it enabled but readonly
            input.readOnly = true;
            
            // Visual changes
            input.style.caretColor = 'transparent';
            input.style.cursor = 'pointer';
            input.style.userSelect = 'none';
            input.style.pointerEvents = 'none';
            
            // Remove all event listeners by cloning
            const newInput = input.cloneNode(true);
            input.parentNode.replaceChild(newInput, input);
            
            // Add only allowed events
            newInput.addEventListener('keydown', (e) => {
                // Only allow navigation keys
                const allowedKeys = ['ArrowDown', 'ArrowUp', 'Enter', 'Escape', 'Tab'];
                if (!allowedKeys.includes(e.key)) {
                    e.preventDefault();
                    e.stopPropagation();
                    e.stopImmediatePropagation();
                    return false;
                }
            }, true);
            
            newInput.addEventListener('keypress', (e) => {
                e.preventDefault();
                e.stopPropagation();
                e.stopImmediatePropagation();
                return false;
            }, true);
            
            newInput.addEventListener('input', (e) => {
                e.preventDefault();
                e.stopPropagation();
                e.stopImmediatePropagation();
                return false;
            }, true);
            
            newInput.addEventListener('paste', (e) => {
                e.preventDefault();
                e.stopPropagation();
                return false;
            }, true);
            
            newInput.addEventListener('cut', (e) => {
                e.preventDefault();
                e.stopPropagation();
                return false;
            }, true);
        });
        
        // Make the entire select clickable
        const selects = document.querySelectorAll('[data-baseweb="select"]');
        selects.forEach(select => {
            select.style.cursor = 'pointer';
            const button = select.querySelector('[role="button"]');
            if (button) {
                button.style.pointerEvents = 'auto';
                button.style.cursor = 'pointer';
            }
        });
    }
    
    // Run VERY aggressively
    setInterval(disableSelectboxTyping, 50);
    document.addEventListener('focus', disableSelectboxTyping, true);
    document.addEventListener('click', disableSelectboxTyping, true);
    new MutationObserver(disableSelectboxTyping).observe(document.body, {childList: true, subtree: true, attributes: true});
    
    // FORCE RADIO BUTTONS TO BE HORIZONTAL
    function forceRadioHorizontal() {
        const radioGroups = document.querySelectorAll('[data-testid="stRadio"]');
        radioGroups.forEach(radio => {
            // Force all nested divs to be flex row
            const allDivs = radio.querySelectorAll('div');
            allDivs.forEach(div => {
                div.style.setProperty('display', 'flex', 'important');
                div.style.setProperty('flex-direction', 'row', 'important');
                div.style.setProperty('flex-wrap', 'wrap', 'important');
                div.style.setProperty('gap', '8px', 'important');
            });
            
            // Force labels to be inline
            const labels = radio.querySelectorAll('label');
            labels.forEach(label => {
                label.style.setProperty('display', 'inline-flex', 'important');
                label.style.setProperty('flex', '0 0 auto', 'important');
                label.style.setProperty('width', 'auto', 'important');
                label.style.setProperty('margin', '0', 'important');
            });
        });
    }
    
    // Run aggressively
    setInterval(forceRadioHorizontal, 50);
    document.addEventListener('DOMContentLoaded', forceRadioHorizontal);
    new MutationObserver(forceRadioHorizontal).observe(document.body, {childList: true, subtree: true});
    setTimeout(forceRadioHorizontal, 100);
    setTimeout(forceRadioHorizontal, 500);
    setTimeout(forceRadioHorizontal, 1000);
</script>
""", unsafe_allow_html=True)

# Session State
if "pages" not in st.session_state:
    st.session_state.pages = {}
if "content" not in st.session_state:
    st.session_state.content = ""
if "chat" not in st.session_state:
    st.session_state.chat = []
if "ai" not in st.session_state:
    st.session_state.ai = None

groq_ok = is_groq_configured()

# Top Navigation Bar
status_avatar = SUCCESS_AVATAR if groq_ok else ERROR_AVATAR
status_text = "AI Online" if groq_ok else "AI Offline"
status_class = "" if groq_ok else "offline"

st.markdown(f'''
<div class="top-nav">
    <div class="logo-section">
        <div class="logo-icon">🔥</div>
        <div class="logo-text">AI Web Scraper</div>
    </div>
    <div class="status-pill {status_class}">
        <img src="{status_avatar}" style="width: 20px; height: 20px; border-radius: 50%;" />
        <span>{status_text}</span>
    </div>
</div>
''', unsafe_allow_html=True)

# Hero Section
st.markdown('''
<div class="hero-section">
    <h1>Extract. Analyze. <span class="gradient-text">Chat.</span></h1>
    <p>Scrape any website and chat with the content using advanced AI</p>
</div>
''', unsafe_allow_html=True)

# Main Input Section - NO WRAPPER
col1, col2 = st.columns([2.5, 1])

with col1:
    mode = st.session_state.get('mode_select', "Single Page")
    
    if mode == "Multiple URLs":
        urls_input = st.text_area(
            "Enter URLs (one per line)",
            placeholder="https://example.com/page1\nhttps://example.com/page2",
            height=150
        )
    else:
        url = st.text_input("Enter Target URL", placeholder="https://example.com")

with col2:
    st.markdown('<p style="color: #666; font-size: 0.85rem; font-weight: 600; margin-bottom: 0.25rem;">Extraction Mode</p>', unsafe_allow_html=True)
    mode = st.selectbox(
        "mode_label",
        ["Single Page", "Full Website", "Multiple URLs"],
        key="mode_select",
        label_visibility="collapsed"
    )
    # Display selected value prominently
    st.markdown(f'<div style="background: linear-gradient(135deg, #ff9f1c 0%, #ff8c00 100%); color: white; padding: 12px 16px; border-radius: 12px; text-align: center; font-weight: 700; font-size: 1.05rem; margin-top: 8px; box-shadow: 0 4px 12px rgba(255, 159, 28, 0.3);">{mode}</div>', unsafe_allow_html=True)

if mode == "Full Website":
    max_pages = st.slider("Maximum Pages to Scrape", 5, 50, 10)

# Action Button
if st.button("Start Extraction", use_container_width=True):
    if mode != "Multiple URLs" and not url:
        st.error("Please enter a valid URL")
    elif mode == "Multiple URLs" and not urls_input:
        st.error("Please enter at least one URL")
    else:
        with st.spinner("Processing..."):
            try:
                scraper = SmartWebScraper()
                
                if mode == "Single Page":
                    page = scraper.scrape_single_page(url)
                    if page:
                        st.session_state.pages = {url: page}
                        st.session_state.content = page.content
                        if groq_ok:
                            st.session_state.ai = AIChat(page.content)
                        st.success("Extraction Complete!")
                        st.rerun()
                
                elif mode == "Full Website":
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    def on_progress(curr_url, count, queue_size, max_p):
                        progress = count / max_p
                        progress_bar.progress(progress)
                        status_text.text(f"Processing: {curr_url} ({count}/{max_p})")
                    
                    pages = scraper.scrape_website(url, max_pages, on_progress)
                    st.session_state.pages = pages
                    st.session_state.content = scraper.get_all_content()
                    if groq_ok:
                        st.session_state.ai = AIChat(st.session_state.content)
                    st.success(f"Extracted {len(pages)} pages!")
                    st.rerun()
                
                elif mode == "Multiple URLs":
                    target_urls = [u.strip() for u in urls_input.split('\n') if u.strip()]
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    st.session_state.pages = {}
                    for i, target_url in enumerate(target_urls):
                        progress_bar.progress((i + 1) / len(target_urls))
                        status_text.text(f"Processing: {target_url}")
                        page = scraper.scrape_single_page(target_url)
                        if page:
                            st.session_state.pages[target_url] = page
                    
                    all_content = [p.content for p in st.session_state.pages.values()]
                    st.session_state.content = "\n\n".join(all_content)
                    if groq_ok:
                        st.session_state.ai = AIChat(st.session_state.content)
                    st.success(f"Extracted {len(st.session_state.pages)} pages!")
                    st.rerun()
                
                else:  # Quick Scan
                    import requests
                    from bs4 import BeautifulSoup
                    r = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                    soup = BeautifulSoup(r.text, 'html.parser')
                    for tag in soup(['script', 'style']):
                        tag.decompose()
                    title = soup.find('title').get_text().strip() if soup.find('title') else "Page"
                    content = soup.get_text("\n", strip=True)
                    page = ScrapedPage(
                        url=url,
                        title=title,
                        content=content,
                        content_type="page",
                        word_count=len(content.split()),
                        links_found=0,
                        scraped_at=str(datetime.now()),
                        value_score=1.0
                    )
                    st.session_state.pages = {url: page}
                    st.session_state.content = content
                    if groq_ok:
                        st.session_state.ai = AIChat(content)
                    st.success("Quick Scan Complete!")
                    st.rerun()
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Results Section
if st.session_state.pages:
    pages = list(st.session_state.pages.values())
    
    # Stats Dashboard with Avatar
    col_stat_h1, col_stat_h2 = st.columns([1, 10])
    with col_stat_h1:
        st.markdown(f'<div style="width: 40px; height: 40px; border-radius: 50%; overflow: hidden; border: 2px solid #ff9f1c; margin-top: 5px;"><img src="{STATS_AVATAR}" style="width: 100%; height: 100%;" /></div>', unsafe_allow_html=True)
    with col_stat_h2:
        st.markdown("### Extraction Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'''
        <div class="stat-card">
            <div style="width: 60px; height: 60px; margin: 0 auto 1rem; border-radius: 50%; overflow: hidden;">
                <img src="{STATS_AVATAR}" style="width: 100%; height: 100%;" alt="Pages" />
            </div>
            <div class="stat-value">{len(pages)}</div>
            <div class="stat-label">Pages</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="stat-card">
            <div style="width: 60px; height: 60px; margin: 0 auto 1rem; border-radius: 50%; overflow: hidden;">
                <img src="https://api.dicebear.com/7.x/icons/svg?seed=Words&backgroundColor=ff9f1c" style="width: 100%; height: 100%;" alt="Words" />
            </div>
            <div class="stat-value">{sum(p.word_count for p in pages):,}</div>
            <div class="stat-label">Words</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="stat-card">
            <div style="width: 60px; height: 60px; margin: 0 auto 1rem; border-radius: 50%; overflow: hidden;">
                <img src="https://api.dicebear.com/7.x/icons/svg?seed=Links&backgroundColor=ff9f1c" style="width: 100%; height: 100%;" alt="Links" />
            </div>
            <div class="stat-value">{sum(p.links_found for p in pages)}</div>
            <div class="stat-label">Links</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'''
        <div class="stat-card">
            <div style="width: 60px; height: 60px; margin: 0 auto 1rem; border-radius: 50%; overflow: hidden;">
                <img src="https://api.dicebear.com/7.x/icons/svg?seed=Types&backgroundColor=ff9f1c" style="width: 100%; height: 100%;" alt="Types" />
            </div>
            <div class="stat-value">{len(set(p.content_type for p in pages))}</div>
            <div class="stat-label">Types</div>
        </div>
        ''', unsafe_allow_html=True)
    
    # Tabbed Interface with Avatars
    st.markdown("### Data Analysis")
    
    # Create tabs with custom styling
    tab1, tab2, tab3 = st.tabs(["AI Chat", "Content", "Export"])
    
    with tab1:
        if groq_ok:
            # Show RAG stats if AI is initialized
            if st.session_state.ai:
                stats = st.session_state.ai.get_stats()
                col_s1, col_s2, col_s3, col_s4 = st.columns(4)
                with col_s1:
                    st.metric("Content Chunks", stats['total_chunks'])
                with col_s2:
                    val = stats['total_chars']
                    # only format if it's a number
                    if isinstance(val, (int, float)):
                        st.metric("Total Chars", f"{val:,}")
                    else:
                        st.metric("Total Chars", str(val))
                with col_s3:
                    st.metric("RAG Mode", f"✅ {stats.get('rag_type', 'Active')}" if stats['using_rag'] else "❌ Off")
                with col_s4:
                    st.metric("Chat History", f"{stats['history_length']} msgs")
            
            st.markdown('<div class="chat-box">', unsafe_allow_html=True)
            
            st.markdown(f'''
            <div class="chat-header">
                <div class="message-avatar">
                    <img src="{AI_AVATAR}" alt="AI" />
                </div>
                <h3>AI Assistant (RAG Enabled)</h3>
            </div>
            ''', unsafe_allow_html=True)
            
            # Chat Messages
            import html as html_module
            msgs_html = ""
            if st.session_state.chat:
                for m in st.session_state.chat:
                    avatar_url = USER_AVATAR if m["role"] == "user" else AI_AVATAR
                    cls = "user" if m["role"] == "user" else "ai"
                    # Only escape the message content, not the HTML structure
                    safe_content = html_module.escape(m["content"]).replace('\n', '<br>')
                    msgs_html += f'<div class="message {cls}"><div class="message-avatar"><img src="{avatar_url}" alt="Avatar" /></div><div class="message-bubble">{safe_content}</div></div>'
            else:
                msgs_html = f'''
                <div style="text-align: center; padding: 4rem;">
                    <div style="width: 100px; height: 100px; margin: 0 auto 1.5rem; border-radius: 50%; overflow: hidden; border: 3px solid #ff9f1c;">
                        <img src="{AI_AVATAR}" style="width: 100%; height: 100%;" alt="AI" />
                    </div>
                    <h3 style="color: #ff9f1c;">AI Assistant Ready</h3>
                    <p style="color: #666;">Ask me anything about the extracted content</p>
                </div>
                '''
            
            st.markdown(f'<div class="chat-messages">{msgs_html}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Chat Input
            col_opt1, col_opt2 = st.columns([4, 2])
            with col_opt2:
                bypass_llm = st.checkbox("Bypass LLM (Raw Extraction)", help="Return extracted RAG chunks directly without AI processing")
            
            col1, col2 = st.columns([5, 1])
            with col1:
                msg = st.text_input("Your message", placeholder="Ask a question...", label_visibility="collapsed")
            with col2:
                send = st.button("Send", use_container_width=True)
            
            if send and msg:
                if not st.session_state.ai:
                    st.session_state.ai = AIChat(st.session_state.content)
                
                # Check for RAG init errors and warn user
                if hasattr(st.session_state.ai, 'rag') and hasattr(st.session_state.ai.rag, 'init_error') and st.session_state.ai.rag.init_error:
                     st.warning(f"Semantic RAG failed to load ({st.session_state.ai.rag.init_error}). Falling back to simple keyword search.")
                     
                     # Simple logic to send test event to Inngest for debugging
                     if st.button("🛠️ Send Debug Event to Inngest", help="Triggers a 'scrape-and-embed' event in the background for debugging logs"):
                         try:
                             import requests
                             from datetime import datetime
                             # Trigger via generic Inngest event (locally) or via API
                             # Since we are local, we can try to use the client directly if possible, or simple "mock" trigger message
                             st.info(f"Triggering Inngest debug event for current content...")
                             
                             # We use the Inngest client to send an event
                             from scraper.inngest_client import inngest_client
                             
                             # Mock scraping event of a sample URL
                             inngest_client.send(
                                 inngest.Event(
                                     name="app/scrape_url",
                                     data={"url": "https://example.com/debug_test"},
                                 )
                             )
                             st.success("Event sent! Check Inngest Dev Server logs.")
                         except Exception as e:
                             st.error(f"Failed to trigger Inngest: {e}")
                
                st.session_state.chat.append({"role": "user", "content": msg})
                with st.spinner("Processing..."):
                    response = st.session_state.ai.chat(msg, bypass_llm=bypass_llm)
                    st.session_state.chat.append({"role": "assistant", "content": response})
                st.rerun()
            
            if st.button("Clear Chat", use_container_width=True):
                st.session_state.chat = []
                if st.session_state.ai:
                    st.session_state.ai.clear()
                st.rerun()
        else:
            st.warning("Configure GROQ_API_KEY to enable AI features")
    
    with tab2:
        # Page selector with selectbox
        if len(pages) > 1:
            page_options = [f"{p.title} ({p.word_count} words)" for p in pages]
            st.markdown('<p style="color: #666; font-size: 0.85rem; font-weight: 600; margin-bottom: 0.25rem;">Select Page to View</p>', unsafe_allow_html=True)
            selected_page_label = st.selectbox(
                "page_label",
                page_options,
                key="page_selector",
                label_visibility="collapsed"
            )
            # Display selected page prominently
            st.markdown(f'<div style="background: linear-gradient(135deg, #ff9f1c 0%, #ff8c00 100%); color: white; padding: 14px 18px; border-radius: 12px; font-weight: 700; font-size: 1.05rem; margin-top: 8px; margin-bottom: 16px; box-shadow: 0 4px 12px rgba(255, 159, 28, 0.3); border-left: 4px solid #ff8c00;">📄 {selected_page_label}</div>', unsafe_allow_html=True)
            # Find the selected page
            selected_idx = page_options.index(selected_page_label)
            selected_page = pages[selected_idx]
        else:
            selected_page = pages[0]
        
        # Display content directly without any heading
        st.text_area(
            "content_area",
            selected_page.content,
            height=500,
            label_visibility="collapsed",
            key=f"content_display_{selected_page.url}"
        )
    
    with tab3:
        # Export tab header with avatar
        col_h1, col_h2 = st.columns([1, 10])
        with col_h1:
            st.markdown(f'<div style="width: 40px; height: 40px; border-radius: 50%; overflow: hidden; border: 2px solid #ff9f1c;"><img src="{EXPORT_AVATAR}" style="width: 100%; height: 100%;" /></div>', unsafe_allow_html=True)
        with col_h2:
            st.markdown("### Export Data")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<p style="color: #666; font-size: 0.85rem; font-weight: 600; margin-bottom: 0.25rem;">Export Format</p>', unsafe_allow_html=True)
            fmt = st.selectbox("format_label", ["JSON", "Markdown", "Text"], label_visibility="collapsed")
            # Display selected value prominently
            st.markdown(f'<div style="background: linear-gradient(135deg, #ff9f1c 0%, #ff8c00 100%); color: white; padding: 10px 14px; border-radius: 10px; text-align: center; font-weight: 700; font-size: 1rem; margin-top: 8px; box-shadow: 0 4px 12px rgba(255, 159, 28, 0.3);">{fmt}</div>', unsafe_allow_html=True)
        with col2:
            fname = st.text_input("Filename", "export")
        
        if st.button("Download", use_container_width=True):
            if fmt == "JSON":
                data = {"pages": [{"url": p.url, "title": p.title, "content": p.content} for p in pages]}
                st.download_button(
                    "Save JSON",
                    json.dumps(data, indent=2),
                    f"{fname}.json",
                    "application/json",
                    use_container_width=True
                )
            elif fmt == "Markdown":
                md = "\n\n---\n\n".join([f"# {p.title}\n\n{p.content}" for p in pages])
                st.download_button(
                    "Save Markdown",
                    md,
                    f"{fname}.md",
                    "text/markdown",
                    use_container_width=True
                )
            else:
                st.download_button(
                    "Save Text",
                    st.session_state.content,
                    f"{fname}.txt",
                    "text/plain",
                    use_container_width=True
                )
