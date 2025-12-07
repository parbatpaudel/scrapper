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

# Initialize dark mode in session state
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

from scraper import SmartWebScraper, ScrapedPage, AIChat, is_groq_configured

# Enhanced Modern UI with Improved Aesthetics

# Dark mode toggle styles
st.markdown("""
<style>
    .dark-mode-toggle {
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.3);
        border-radius: 50%;
        width: 40px;
        height: 40px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .dark-mode-toggle:hover {
        background: rgba(255, 255, 255, 0.3);
        transform: scale(1.1);
    }
    
    .dark-mode .dark-mode-toggle {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .dark-mode .dark-mode-toggle:hover {
        background: rgba(255, 255, 255, 0.2);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    
    /* Loading animations */
    @keyframes pulse {
        0% { opacity: 0.5; }
        50% { opacity: 1; }
        100% { opacity: 0.5; }
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .pulse {
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    
    .bounce {
        animation: bounce 1s infinite;
    }
    
    .spin {
        animation: spin 1s linear infinite;
    }
    
    /* Modern gradient background */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4edf9 100%);
        min-height: 100vh;
    }
    
    /* Dark mode background */
    .stApp.dark-mode {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        min-height: 100vh;
    }
    
    /* Main content container */
    .main .block-container {
        padding: 2rem 3rem;
        max-width: 1400px;
        margin: 0 auto;
    }
    
    /* Section spacing */
    .section {
        margin-bottom: 2.5rem;
    }
    
    .section-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 1.5rem;
        padding-bottom: 0.75rem;
        border-bottom: 2px solid rgba(226, 232, 240, 0.8);
    }
    
    /* Enhanced top navigation bar */
    .top-nav {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-bottom: 1px solid rgba(0, 0, 0, 0.08);
        padding: 1rem 3rem;
        margin: -2rem -3rem 2rem -3rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 15px rgba(0, 0, 0, 0.05);
        position: sticky;
        top: 0;
        z-index: 100;
    }
    
    .top-nav.dark-mode {
        background: rgba(15, 23, 42, 0.95);
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 2px 15px rgba(0, 0, 0, 0.2);
    }
    
    /* Spacing utilities */
    .mb-1 { margin-bottom: 1rem; }
    .mb-2 { margin-bottom: 2rem; }
    .mb-3 { margin-bottom: 3rem; }
    .mt-1 { margin-top: 1rem; }
    .mt-2 { margin-top: 2rem; }
    .p-1 { padding: 1rem; }
    .p-2 { padding: 2rem; }
    
    /* Responsive utility classes */
    @media (max-width: 768px) {
        .mb-1 { margin-bottom: 0.75rem; }
        .mb-2 { margin-bottom: 1.5rem; }
        .mb-3 { margin-bottom: 2rem; }
        .mt-1 { margin-top: 0.75rem; }
        .mt-2 { margin-top: 1.5rem; }
        .p-1 { padding: 0.75rem; }
        .p-2 { padding: 1.5rem; }
    }
    
    @media (max-width: 576px) {
        .mb-1 { margin-bottom: 0.5rem; }
        .mb-2 { margin-bottom: 1rem; }
        .mb-3 { margin-bottom: 1.5rem; }
        .mt-1 { margin-top: 0.5rem; }
        .mt-2 { margin-top: 1rem; }
        .p-1 { padding: 0.5rem; }
        .p-2 { padding: 1rem; }
    }
    
    .logo-section {
        display: flex;
        align-items: center;
        gap: 15px;
    }
    
    .logo-icon {
        width: 45px;
        height: 45px;
        background: linear-gradient(135deg, #ff9566 0%, #ff6b6b 100%);
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        box-shadow: 0 4px 12px rgba(255, 107, 107, 0.25);
    }
    
    .logo-text {
        font-size: 1.75rem;
        font-weight: 800;
        background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: -0.5px;
    }
    
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        padding: 8px 20px;
        background: rgba(34, 197, 94, 0.1);
        border: 1px solid rgba(34, 197, 94, 0.3);
        border-radius: 50px;
        font-size: 0.9rem;
        font-weight: 600;
        color: #16a34a;
        backdrop-filter: blur(5px);
        transition: all 0.3s ease;
    }
    
    .status-pill.offline {
        background: rgba(239, 68, 68, 0.1);
        border-color: rgba(239, 68, 68, 0.3);
        color: #dc2626;
    }
    
    /* Hero section with enhanced visuals */
    .hero {
        text-align: center;
        padding: 3rem 2rem;
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        border: 1px solid rgba(0, 0, 0, 0.05);
        margin-bottom: 2.5rem;
        position: relative;
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
    }
    
    .hero::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255, 107, 107, 0.05) 0%, transparent 70%);
        animation: rotate 25s linear infinite;
        z-index: 0;
    }
    
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .hero h1 {
        font-size: 3.5rem !important;
        font-weight: 900 !important;
        color: #1e293b !important;
        margin-bottom: 1rem !important;
        margin-top: 0 !important;
        position: relative;
        z-index: 1;
        letter-spacing: -1px;
    }
    
    .hero h1 .highlight {
        background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .hero p {
        font-size: 1.3rem !important;
        color: #64748b !important;
        font-weight: 400 !important;
        position: relative;
        z-index: 1;
        margin-bottom: 0 !important;
        margin-top: 0 !important;
        max-width: 700px;
        margin-left: auto;
        margin-right: auto;
    }
    
    /* Card components with enhanced shadows */
    .glass-card {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        border: 1px solid rgba(0, 0, 0, 0.05);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.05);
        padding: 1.75rem;
        margin-bottom: 1.75rem;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .glass-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #ff6b6b, #ff9566);
    }
    
    .glass-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.1);
    }
    
    /* Input fields with enhanced styling */
    .stTextInput input, .stTextArea textarea {
        background: rgba(255, 255, 255, 0.9) !important;
        backdrop-filter: blur(10px) !important;
        border: 2px solid rgba(226, 232, 240, 0.8) !important;
        border-radius: 14px !important;
        color: #1e293b !important;
        font-size: 1.1rem !important;
        padding: 18px 20px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.02) !important;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #ff6b6b !important;
        box-shadow: 0 0 0 3px rgba(255, 107, 107, 0.2) !important;
        background: white !important;
    }
    
    /* Enhanced form elements */
    .form-element {
        margin-bottom: 1.5rem;
    }
    
    .form-label {
        display: block;
        margin-bottom: 0.5rem;
        font-weight: 600;
        color: #475569;
    }
    
    .form-hint {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-top: 0.25rem;
    }
    
    /* Interactive component enhancements */
    .interactive-component {
        transition: all 0.2s ease;
    }
    
    .interactive-component:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
    }
    
    .interactive-component:active {
        transform: translateY(0);
    }
    
    /* Enhanced selectbox */
    .stSelectbox > div {
        background: rgba(255, 255, 255, 0.9) !important;
        border: 2px solid rgba(226, 232, 240, 0.8) !important;
        border-radius: 14px !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.02) !important;
        padding: 8px 12px !important;
    }
    
    .stSelectbox > div:focus-within {
        border-color: #ff6b6b !important;
        box-shadow: 0 0 0 3px rgba(255, 107, 107, 0.2) !important;
    }
    
    /* Enhanced checkbox */
    .stCheckbox {
        margin-bottom: 1rem;
    }
    
    .stCheckbox label {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-weight: 500;
        cursor: pointer;
    }
    
    .stCheckbox input[type="checkbox"] {
        width: 1.25rem;
        height: 1.25rem;
        border-radius: 6px;
        border: 2px solid #cbd5e1;
        appearance: none;
        position: relative;
        cursor: pointer;
    }
    
    .stCheckbox input[type="checkbox"]:checked {
        background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%);
        border-color: #ff6b6b;
    }
    
    .stCheckbox input[type="checkbox"]:checked::before {
        content: "✓";
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        color: white;
        font-size: 0.75rem;
        font-weight: bold;
    }
    
    /* Enhanced slider */
    .stSlider {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 14px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    
    .stSlider > div {
        background: rgba(226, 232, 240, 0.5);
        border-radius: 10px;
        height: 10px;
    }
    
    .stSlider > div > div {
        background: linear-gradient(90deg, #ff6b6b, #ff9566);
        border-radius: 10px;
    }
    
    .stSlider input[type="range"] {
        height: 10px;
    }
    
    .stSlider input[type="range"]::-webkit-slider-thumb {
        appearance: none;
        width: 20px;
        height: 20px;
        border-radius: 50%;
        background: white;
        border: 2px solid #ff6b6b;
        cursor: pointer;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
    }
    
    /* Enhanced buttons */
    .stButton button {
        background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 18px 30px !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        width: 100% !important;
        box-shadow: 0 8px 25px rgba(255, 107, 107, 0.3) !important;
        transition: all 0.3s ease !important;
        position: relative;
        overflow: hidden;
        letter-spacing: 0.5px;
    }
    
    .stButton button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 12px 30px rgba(255, 107, 107, 0.4) !important;
    }
    
    .stButton button:active {
        transform: translateY(-1px) !important;
    }
    
    /* Enhanced stat cards */
    .stat-card {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        border-radius: 18px;
        border: 1px solid rgba(0, 0, 0, 0.05);
        padding: 1.75rem 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.03);
        position: relative;
        overflow: hidden;
    }
    
    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.08);
        border-color: rgba(255, 107, 107, 0.3);
    }
    
    .stat-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 3px;
        background: linear-gradient(90deg, #ff6b6b, #ff9566);
    }
    
    .stat-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: #1e293b;
        margin-bottom: 0.5rem;
        line-height: 1;
    }
    
    .stat-label {
        font-size: 0.95rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Enhanced chat interface */
    .chat-box {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        border-radius: 18px;
        border: 1px solid rgba(0, 0, 0, 0.05);
        overflow: hidden;
        margin-bottom: 2rem;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.03);
        display: flex;
        flex-direction: column;
        height: 600px;
    }
    
    .chat-header {
        background: rgba(248, 250, 252, 0.9);
        padding: 1.5rem;
        border-bottom: 1px solid rgba(0, 0, 0, 0.05);
        display: flex;
        align-items: center;
        gap: 15px;
    }
    
    .chat-header h3 {
        color: #1e293b !important;
        font-weight: 700 !important;
        margin: 0 !important;
        font-size: 1.25rem !important;
    }
    
    .chat-messages {
        flex: 1;
        overflow-y: auto;
        padding: 1.5rem;
        display: flex;
        flex-direction: column;
        gap: 1.25rem;
        background: rgba(248, 250, 252, 0.5);
    }
    
    .message {
        display: flex;
        gap: 1rem;
        animation: fadeIn 0.3s ease;
        max-width: 100%;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .message.user {
        flex-direction: row-reverse;
    }
    
    .message-avatar {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        overflow: hidden;
        flex-shrink: 0;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
        align-self: flex-end;
    }
    
    .message-avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    
    .message-bubble {
        background: white;
        border: 1px solid rgba(0, 0, 0, 0.05);
        border-radius: 18px;
        padding: 1.1rem 1.4rem;
        color: #334155;
        font-size: 1rem;
        line-height: 1.6;
        max-width: 80%;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.03);
        position: relative;
        word-wrap: break-word;
    }
    
    .message.user .message-bubble {
        background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%);
        color: white;
        border: none;
        border-bottom-right-radius: 6px;
    }
    
    .message.ai .message-bubble {
        background: white;
        border-bottom-left-radius: 6px;
    }
    
    /* Enhanced chat input area */
    .chat-input-area {
        background: rgba(248, 250, 252, 0.9);
        padding: 1.25rem 1.5rem;
        border-top: 1px solid rgba(0, 0, 0, 0.05);
    }
    
    .chat-input-container {
        display: flex;
        gap: 0.75rem;
        align-items: flex-end;
    }
    
    .chat-input-field {
        flex: 1;
    }
    
    .chat-send-button {
        height: fit-content;
        align-self: flex-end;
    }
    
    /* Typing indicator */
    .typing-indicator {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 1rem 1.4rem;
        background: white;
        border: 1px solid rgba(0, 0, 0, 0.05);
        border-radius: 18px;
        border-bottom-left-radius: 6px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.03);
        width: fit-content;
        margin-bottom: 1.25rem;
    }
    
    .typing-dot {
        width: 8px;
        height: 8px;
        background: #94a3b8;
        border-radius: 50%;
        animation: typing 1.4s infinite ease-in-out;
    }
    
    .typing-dot:nth-child(1) { animation-delay: 0s; }
    .typing-dot:nth-child(2) { animation-delay: 0.2s; }
    .typing-dot:nth-child(3) { animation-delay: 0.4s; }
    
    @keyframes typing {
        0%, 60%, 100% { transform: translateY(0); }
        30% { transform: translateY(-5px); }
    }
    
    /* Enhanced tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: transparent;
        border-radius: 0;
        padding: 0;
        gap: 25px;
        border: none;
        border-bottom: 2px solid rgba(226, 232, 240, 0.8);
        margin-bottom: 25px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 0;
        padding: 12px 0;
        color: #94a3b8;
        font-weight: 600;
        border: none;
        margin: 0;
        transition: all 0.2s ease;
        position: relative;
    }
    
    .stTabs [aria-selected="true"] {
        background: transparent;
        color: #ff6b6b;
        border-bottom: 3px solid #ff6b6b;
        box-shadow: none;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #1e293b;
    }
    
    /* Enhanced slider */
    .stSlider {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 14px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    
    /* Grid system */
    .grid-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 1.5rem;
        margin-bottom: 2rem;
    }
    
    .grid-item {
        min-width: 0;
    }
    
    /* Labels */
    label {
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        margin-bottom: 0.75rem !important;
    }
    
    /* Responsive adjustments */
    @media (max-width: 1200px) {
        .main .block-container {
            padding: 1.5rem;
        }
        
        .top-nav {
            padding: 1rem;
            margin: -1.5rem -1.5rem 1.5rem -1.5rem;
        }
        
        .hero h1 {
            font-size: 3rem !important;
        }
        
        .hero p {
            font-size: 1.2rem !important;
        }
        
        .stat-card {
            padding: 1.5rem 1.25rem;
        }
        
        .stat-value {
            font-size: 2.25rem;
        }
        
        .grid-container {
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        }
    }
    
    @media (max-width: 992px) {
        .main .block-container {
            padding: 1.25rem;
        }
        
        .top-nav {
            flex-direction: column;
            gap: 1rem;
            text-align: center;
        }
        
        .hero h1 {
            font-size: 2.5rem !important;
        }
        
        .hero p {
            font-size: 1.1rem !important;
        }
        
        .input-form .stColumn {
            flex: 0 0 100% !important;
            width: 100% !important;
        }
        
        .grid-container {
            grid-template-columns: repeat(2, 1fr);
        }
    }
    
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem;
        }
        
        .top-nav {
            padding: 1rem;
            margin: -1rem -1rem 1rem -1rem;
        }
        
        .logo-icon {
            width: 40px;
            height: 40px;
        }
        
        .logo-text {
            font-size: 1.5rem !important;
        }
        
        .hero {
            padding: 2rem 1rem;
        }
        
        .hero h1 {
            font-size: 2rem !important;
        }
        
        .hero p {
            font-size: 1rem !important;
        }
        
        .glass-card {
            padding: 1.25rem;
        }
        
        .stat-card {
            padding: 1.25rem 1rem;
        }
        
        .stat-value {
            font-size: 2rem;
        }
        
        .chat-messages {
            height: 400px;
        }
        
        .message-bubble {
            max-width: 90%;
        }
        
        .grid-container {
            grid-template-columns: 1fr;
        }
        
        .stTextInput input, .stTextArea textarea {
            padding: 14px 16px !important;
            font-size: 1rem !important;
        }
        
        .stButton button {
            padding: 16px 24px !important;
            font-size: 1rem !important;
        }
    }
    
    @media (max-width: 576px) {
        .hero h1 {
            font-size: 1.75rem !important;
        }
        
        .hero p {
            font-size: 0.9rem !important;
        }
        
        .stat-value {
            font-size: 1.75rem;
        }
        
        .stat-label {
            font-size: 0.85rem;
        }
        
        .chat-messages {
            height: 350px;
            padding: 1rem;
        }
        
        .message {
            gap: 0.75rem;
        }
        
        .message-avatar {
            width: 36px;
            height: 36px;
        }
        
        .message-bubble {
            padding: 0.9rem 1.2rem;
            font-size: 0.9rem;
        }
    }
    
    /* Loading spinner enhancement */
    .stSpinner > div {
        color: #ff6b6b !important;
        font-weight: 700 !important;
    }
    
    /* Custom loading indicator */
    .loading-indicator {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 15px;
        padding: 2rem;
        background: rgba(255, 255, 255, 0.8);
        border-radius: 14px;
        margin: 1rem 0;
    }
    
    .loading-dot {
        width: 12px;
        height: 12px;
        background: #ff6b6b;
        border-radius: 50%;
        animation: pulse 1.5s infinite;
    }
    
    .loading-dot:nth-child(2) {
        animation-delay: 0.2s;
    }
    
    .loading-dot:nth-child(3) {
        animation-delay: 0.4s;
    }
    
    /* Progress bar enhancement */
    .progress-container {
        background: rgba(226, 232, 240, 0.5);
        border-radius: 10px;
        height: 12px;
        overflow: hidden;
        margin: 1rem 0;
    }
    
    .progress-bar {
        height: 100%;
        background: linear-gradient(90deg, #ff6b6b, #ff9566);
        border-radius: 10px;
        transition: width 0.3s ease;
    }
    
    /* Success and error messages */
    .stAlert {
        border-radius: 14px !important;
        border: none !important;
        backdrop-filter: blur(10px) !important;
        animation: fadeIn 0.5s ease;
    }
    
    .stSuccess {
        background: rgba(34, 197, 94, 0.1) !important;
        color: #16a34a !important;
        border-left: 4px solid #22c55e !important;
    }
    
    .stError {
        background: rgba(239, 68, 68, 0.1) !important;
        color: #dc2626 !important;
        border-left: 4px solid #ef4444 !important;
    }
    
    .stWarning {
        background: rgba(251, 191, 36, 0.1) !important;
        color: #d97706 !important;
        border-left: 4px solid #fbbf24 !important;
    }
    
    /* Progress bar enhancement */
    .stProgress > div {
        background: linear-gradient(90deg, #ff6b6b, #ff9566) !important;
        border-radius: 10px !important;
    }
    
    /* Dark mode elements */
    .dark-mode .glass-card,
    .dark-mode .chat-box,
    .dark-mode .stat-card,
    .dark-mode .stTextInput input,
    .dark-mode .stTextArea textarea,
    .dark-mode .stSelectbox > div,
    .dark-mode .stSlider,
    .dark-mode .chat-input-area,
    .dark-mode .chat-header {
        background: rgba(30, 41, 59, 0.9) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #e2e8f0 !important;
    }
    
    .dark-mode .hero,
    .dark-mode .loading-indicator {
        background: rgba(30, 41, 59, 0.85) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    
    .dark-mode .stTextInput input:focus,
    .dark-mode .stTextArea textarea:focus,
    .dark-mode .stSelectbox > div:focus-within {
        border-color: #ff6b6b !important;
        box-shadow: 0 0 0 3px rgba(255, 107, 107, 0.3) !important;
        background: rgba(15, 23, 42, 1) !important;
    }
    
    .dark-mode label,
    .dark-mode .form-label,
    .dark-mode h1,
    .dark-mode h2,
    .dark-mode h3,
    .dark-mode .stat-value,
    .dark-mode .chat-header h3 {
        color: #f1f5f9 !important;
    }
    
    .dark-mode .form-hint,
    .dark-mode .hero p,
    .dark-mode .stat-label,
    .dark-mode .message-bubble {
        color: #94a3b8 !important;
    }
    
    .dark-mode .message.ai .message-bubble {
        background: rgba(30, 41, 59, 0.9) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
    }
    
    .dark-mode .chat-messages {
        background: rgba(15, 23, 42, 0.5) !important;
    }
    
    .dark-mode .stCheckbox label {
        color: #e2e8f0 !important;
    }
    
    .dark-mode .stCheckbox input[type="checkbox"] {
        border: 2px solid #475569;
    }
    
    .dark-mode .stCheckbox input[type="checkbox"]:checked {
        background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%);
        border-color: #ff6b6b;
    }
    
    .dark-mode .section-title {
        border-bottom: 2px solid rgba(255, 255, 255, 0.1);
        color: #f1f5f9 !important;
    }
    
    .dark-mode .progress-container {
        background: rgba(71, 85, 105, 0.5);
    }
    
    .dark-mode .stAlert {
        background: rgba(30, 41, 59, 0.9) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
    }
    
    .dark-mode .stSuccess {
        border-left: 4px solid #22c55e !important;
    }
    
    .dark-mode .stError {
        border-left: 4px solid #ef4444 !important;
    }
    
    .dark-mode .stWarning {
        border-left: 4px solid #fbbf24 !important;
    }
</style>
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
status_avatar = "https://api.dicebear.com/7.x/thumbs/svg?seed=Success&backgroundColor=22c55e" if groq_ok else "https://api.dicebear.com/7.x/thumbs/svg?seed=Error&backgroundColor=ef4444"
status_text = "AI Online" if groq_ok else "AI Offline"
status_class = "" if groq_ok else "offline"

# Dark mode toggle button
mode_toggle = st.button("🌙" if not st.session_state.dark_mode else "☀️", key="dark_mode_toggle")

if mode_toggle:
    st.session_state.dark_mode = not st.session_state.dark_mode
    st.rerun()

st.markdown(f'''
<div class="top-nav {'dark-mode' if st.session_state.dark_mode else ''}">
    <div class="logo-section">
        <div class="logo-icon">🔥</div>
        <div class="logo-text">AI Web Scraper</div>
    </div>
    <div style="display: flex; align-items: center; gap: 15px;">
        <div class="status-pill {status_class}">
            <img src="{status_avatar}" style="width: 22px; height: 22px; border-radius: 50%;" />
            <span>{status_text}</span>
        </div>
        <div class="dark-mode-toggle">
            {'🌙' if not st.session_state.dark_mode else '☀️'}
        </div>
    </div>
</div>
''', unsafe_allow_html=True)

# Hero Section
st.markdown('''
<div class="hero">
    <h1>Extract. Analyze. <span class="highlight">Chat.</span></h1>
    <p>Scrape any website and chat with the content using advanced AI</p>
</div>
''', unsafe_allow_html=True)

# Main Input Section
st.markdown('<div class="glass-card mb-3">', unsafe_allow_html=True)

# Input form with improved layout
input_col1, input_col2 = st.columns([2.5, 1])

with input_col1:
    mode = st.session_state.get('mode_select', "Single Page")
    
    if mode == "Multiple URLs":
        urls_input = st.text_area(
            "Enter URLs (one per line)",
            placeholder="https://example.com/page1\nhttps://example.com/page2",
            height=150
        )
    else:
        url = st.text_input("Enter Target URL", placeholder="https://example.com")

with input_col2:
    st.markdown('<p style="color: #475569; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Extraction Mode</p>', unsafe_allow_html=True)
    mode = st.selectbox(
        "mode_label",
        ["Single Page", "Full Website", "Multiple URLs"],
        key="mode_select",
        label_visibility="collapsed"
    )
    # Display selected value prominently
    st.markdown(f'<div style="background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%); color: white; padding: 14px 18px; border-radius: 14px; text-align: center; font-weight: 700; font-size: 1.1rem; margin-top: 12px; box-shadow: 0 4px 15px rgba(255, 107, 107, 0.3);">{mode}</div>', unsafe_allow_html=True)

# Additional options
if mode == "Full Website":
    st.markdown('<div class="mt-2">', unsafe_allow_html=True)
    max_pages = st.slider("Maximum Pages to Scrape", 5, 50, 10)
    st.markdown('</div>', unsafe_allow_html=True)

# Action Button
st.markdown('<div class="mt-2">', unsafe_allow_html=True)
if st.button("Start Extraction", use_container_width=True):
    if mode != "Multiple URLs" and not url:
        st.error("Please enter a valid URL")
    elif mode == "Multiple URLs" and not urls_input:
        st.error("Please enter at least one URL")
    else:
        # Custom loading indicator
        loading_placeholder = st.empty()
        loading_placeholder.markdown('''
        <div class="loading-indicator">
            <div class="loading-dot"></div>
            <div class="loading-dot"></div>
            <div class="loading-dot"></div>
            <span style="color: #64748b; font-weight: 600;">Processing your request...</span>
        </div>
        ''', unsafe_allow_html=True)
                    
        try:
            scraper = SmartWebScraper()
                        
            if mode == "Single Page":
                page = scraper.scrape_single_page(url)
                if page:
                    st.session_state.pages = {url: page}
                    st.session_state.content = page.content
                    if groq_ok:
                        st.session_state.ai = AIChat(page.content)
                    loading_placeholder.empty()
                    st.success("Extraction Complete!")
                    st.rerun()
                        
            elif mode == "Full Website":
                progress_container = st.empty()
                status_text = st.empty()
                            
                def on_progress(curr_url, count, queue_size, max_p):
                    progress = count / max_p
                    progress_container.markdown(f'''
                    <div class="progress-container">
                        <div class="progress-bar" style="width: {progress*100}%"></div>
                    </div>
                    ''', unsafe_allow_html=True)
                    status_text.info(f"Processing: {curr_url} ({count}/{max_p})")
                            
                pages = scraper.scrape_website(url, max_pages, on_progress)
                st.session_state.pages = pages
                st.session_state.content = scraper.get_all_content()
                if groq_ok:
                    st.session_state.ai = AIChat(st.session_state.content)
                loading_placeholder.empty()
                progress_container.empty()
                status_text.empty()
                st.success(f"Extracted {len(pages)} pages!")
                st.rerun()
                        
            elif mode == "Multiple URLs":
                target_urls = [u.strip() for u in urls_input.split('\n') if u.strip()]
                progress_container = st.empty()
                status_text = st.empty()
                            
                st.session_state.pages = {}
                for i, target_url in enumerate(target_urls):
                    progress = (i + 1) / len(target_urls)
                    progress_container.markdown(f'''
                    <div class="progress-container">
                        <div class="progress-bar" style="width: {progress*100}%"></div>
                    </div>
                    ''', unsafe_allow_html=True)
                    status_text.info(f"Processing: {target_url}")
                    page = scraper.scrape_single_page(target_url)
                    if page:
                        st.session_state.pages[target_url] = page
                            
                all_content = [p.content for p in st.session_state.pages.values()]
                st.session_state.content = "\n\n".join(all_content)
                if groq_ok:
                    st.session_state.ai = AIChat(st.session_state.content)
                loading_placeholder.empty()
                progress_container.empty()
                status_text.empty()
                st.success(f"Extracted {len(st.session_state.pages)} pages!")
                st.rerun()
                            
        except Exception as e:
            loading_placeholder.empty()
            st.error(f"Error: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Results Section
if st.session_state.pages:
    pages = list(st.session_state.pages.values())
    
    # Stats Dashboard
    st.markdown('<div class="glass-card mb-3">', unsafe_allow_html=True)
    st.markdown("<h3 class='section-title'>Extraction Statistics</h3>", unsafe_allow_html=True)
    
    # Grid layout for stats
    st.markdown('<div class="grid-container">', unsafe_allow_html=True)
    
    stat_cards = [
        {"value": len(pages), "label": "Pages", "icon": "📄"},
        {"value": f"{sum(p.word_count for p in pages):,}", "label": "Words", "icon": "📝"},
        {"value": sum(p.links_found for p in pages), "label": "Links", "icon": "🔗"},
        {"value": len(set(p.content_type for p in pages)), "label": "Types", "icon": "🏷️"}
    ]
    
    stat_cols = st.columns(4)
    for i, (col, card) in enumerate(zip(stat_cols, stat_cards)):
        with col:
            st.markdown(f'''
            <div class="stat-card">
                <div class="stat-value">{card["value"]}</div>
                <div class="stat-label">{card["label"]}</div>
            </div>
            ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Tabbed Interface
    st.markdown("<h3 class='section-title mb-2'>Data Analysis</h3>", unsafe_allow_html=True)
    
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
                    <img src="https://api.dicebear.com/7.x/bottts/svg?seed=AI&backgroundColor=ff6b6b" alt="AI" />
                </div>
                <h3>AI Assistant (RAG Enabled)</h3>
            </div>
            ''', unsafe_allow_html=True)
            
            # Chat Messages
            import html as html_module
            msgs_html = ""
            if st.session_state.chat:
                for m in st.session_state.chat:
                    avatar_url = "https://api.dicebear.com/7.x/avataaars/svg?seed=User&backgroundColor=ff6b6b" if m["role"] == "user" else "https://api.dicebear.com/7.x/bottts/svg?seed=AI&backgroundColor=ff6b6b"
                    cls = "user" if m["role"] == "user" else "ai"
                    # Only escape the message content, not the HTML structure
                    safe_content = html_module.escape(m["content"]).replace('\n', '<br>')
                    msgs_html += f'<div class="message {cls}"><div class="message-avatar"><img src="{avatar_url}" alt="Avatar" /></div><div class="message-bubble">{safe_content}</div></div>'
            else:
                msgs_html = f'''
                <div style="text-align: center; padding: 4rem;">
                    <div style="width: 100px; height: 100px; margin: 0 auto 1.5rem; border-radius: 20px; overflow: hidden; border: 3px solid #ff6b6b;">
                        <img src="https://api.dicebear.com/7.x/bottts/svg?seed=AI&backgroundColor=ff6b6b" style="width: 100%; height: 100%;" alt="AI" />
                    </div>
                    <h3 style="color: #ff6b6b;">AI Assistant Ready</h3>
                    <p style="color: #64748b;">Ask me anything about the extracted content</p>
                </div>
                '''
            
            st.markdown(f'<div class="chat-messages">{msgs_html}</div>', unsafe_allow_html=True)
            
            # Enhanced Chat Input Area
            st.markdown('<div class="chat-input-area">', unsafe_allow_html=True)
            
            # Options
            col_opt1, col_opt2 = st.columns([4, 2])
            with col_opt2:
                bypass_llm = st.checkbox("Bypass LLM (Raw Extraction)", help="Return extracted RAG chunks directly without AI processing")
            
            # Input and Send Button
            col1, col2 = st.columns([5, 1])
            with col1:
                msg = st.text_input("Your message", placeholder="Ask a question...", label_visibility="collapsed", key="chat_input")
            with col2:
                send = st.button("Send", use_container_width=True)
            
            if send and msg:
                if not st.session_state.ai:
                    st.session_state.ai = AIChat(st.session_state.content)
                
                st.session_state.chat.append({"role": "user", "content": msg})
                st.rerun()
            
            # Process AI response after rerun
            if st.session_state.chat and st.session_state.chat[-1]["role"] == "user":
                with st.spinner("Processing..."):
                    response = st.session_state.ai.chat(st.session_state.chat[-1]["content"], bypass_llm=bypass_llm)
                    st.session_state.chat.append({"role": "assistant", "content": response})
                st.rerun()
            
            if st.button("Clear Chat", use_container_width=True):
                st.session_state.chat = []
                if st.session_state.ai:
                    st.session_state.ai.clear()
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("Configure GROQ_API_KEY to enable AI features")
    
    with tab2:
        # Page selector with selectbox
        if len(pages) > 1:
            page_options = [f"{p.title} ({p.word_count} words)" for p in pages]
            st.markdown('<p style="color: #475569; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Select Page to View</p>', unsafe_allow_html=True)
            selected_page_label = st.selectbox(
                "page_label",
                page_options,
                key="page_selector",
                label_visibility="collapsed"
            )
            # Display selected page prominently
            st.markdown(f'<div style="background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%); color: white; padding: 16px 20px; border-radius: 14px; font-weight: 700; font-size: 1.1rem; margin-top: 12px; margin-bottom: 20px; box-shadow: 0 4px 15px rgba(255, 107, 107, 0.3); border-left: 4px solid #ff9566;">📄 {selected_page_label}</div>', unsafe_allow_html=True)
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
        # Export tab header
        st.markdown("### Export Data")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<p style="color: #475569; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Export Format</p>', unsafe_allow_html=True)
            fmt = st.selectbox("format_label", ["JSON", "Markdown", "Text"], label_visibility="collapsed")
            # Display selected value prominently
            st.markdown(f'<div style="background: linear-gradient(135deg, #ff6b6b 0%, #ff9566 100%); color: white; padding: 12px 16px; border-radius: 12px; text-align: center; font-weight: 700; font-size: 1.05rem; margin-top: 12px; box-shadow: 0 4px 15px rgba(255, 107, 107, 0.3);">{fmt}</div>', unsafe_allow_html=True)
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