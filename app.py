"""
===================================================
  Multithreaded File Processing System
  Streamlit Frontend
===================================================
"""

import streamlit as st
import threading
import time
import psutil
import io
from backend import run_processing,get_system_stats

#  PAGE CONFIG  (must be the very first st call)
st.set_page_config(
    page_title="Multithreaded File Processor",
    page_icon="⚙️",
    layout="centered",
)

#  CUSTOM CSS  — dark-terminal aesthetic
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600&display=swap');

/* ── Root palette ── */
:root {
    --bg:        #0d1117;
    --surface:   #161b22;
    --border:    #30363d;
    --accent:    #58a6ff;
    --accent2:   #3fb950;
    --accent3:   #d29922;
    --danger:    #f85149;
    --muted:     #8b949e;
    --text:      #e6edf3;
    --radius:    10px;
}

/* ── Global reset ── */
html, body, [class*="css"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 820px; }

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #161b22 0%, #0d1117 60%, #0a1628 100%);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 2rem 2rem 1.6rem;
    margin-bottom: 1.8rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 0 40px rgba(88,166,255,0.08);
}
.hero::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 180px; height: 180px;
    background: radial-gradient(circle, rgba(88,166,255,0.12) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.55rem;
    font-weight: 700;
    color: var(--accent);
    letter-spacing: -0.5px;
    margin: 0 0 0.4rem;
}
.hero-sub {
    font-size: 0.88rem;
    color: var(--muted);
    line-height: 1.6;
    margin: 0;
    max-width: 580px;
}

/* ── Section card ── */
.card {
    background: rgba(22, 27, 34, 0.6);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1.4rem;
    transition: 0.3s;
}
.card-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--muted);
    margin-bottom: 1rem;
}
.card:hover {
    border-color: #58a6ff;
    transition: 0.3s;
}

/* ── Metric boxes ── */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.8rem;
    margin-top: 0.6rem;
}
.metric-box {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 0.8rem;
    text-align: center;
}
.metric-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 0.4rem;
}
.metric-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.6rem;
    font-weight: 700;
    color: var(--accent);
}
.metric-value.green  { color: var(--accent2); }
.metric-value.yellow { color: var(--accent3); }

/* ── System row ── */
.sys-row {
    display: flex;
    gap: 0.8rem;
    margin-top: 0.6rem;
}
.sys-box {
    flex: 1;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0.9rem 1rem;
    display: flex;
    align-items: center;
    gap: 0.7rem;
}
.sys-icon { font-size: 1.3rem; }
.sys-info { display: flex; flex-direction: column; }
.sys-name {
    font-size: 0.7rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
    font-family: 'JetBrains Mono', monospace;
}
.sys-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--text);
}

/* ── Thread log ── */
.log-box {
    background: #010409;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.1rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.8;
    color: #7ee787;
    margin-top: 0.6rem;
    max-height: 220px;
    overflow-y: auto;
}
.log-box .dim  { color: var(--muted); }
.log-box .hi   { color: var(--accent); }
.log-box .done { color: var(--accent2); }

/* ── Time badge ── */
.time-badge {
    display: inline-block;
    background: rgba(63,185,80,0.12);
    border: 1px solid rgba(63,185,80,0.35);
    color: var(--accent2);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    margin-top: 0.8rem;
}

/* ── Streamlit widget overrides ── */
.stSlider > div > div { background: var(--accent) !important; }
div[data-testid="stFileUploader"] {
    background: var(--bg);
    border: 1px dashed var(--border);
    border-radius: var(--radius);
    padding: 0.5rem;
}
div[data-testid="stFileUploader"]:hover {
    border-color: var(--accent);
}
.stButton > button {
    width: 100%;
    background: var(--accent) !important;
    color: #0d1117 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 0.88rem !important;
    border: none !important;
    border-radius: var(--radius) !important;
    padding: 0.65rem 1rem !important;
    letter-spacing: 0.5px;
    transition: opacity 0.2s;
}
.stButton > button {
    transition: all 0.2s ease;
}
.stButton > button:hover {
    transform: translateY(-2px);
}
.stButton > button:hover { opacity: 0.85 !important; }
.stProgress > div > div { background: var(--accent) !important; }
label, .stSlider label { color: var(--muted) !important; font-size: 0.82rem !important; }
.stButton > button:active {
    transform: scale(0.97);
}
/* ── Status ── */
.status-processing {
    display: inline-flex; align-items: center; gap: 0.5rem;
    background: rgba(210,153,34,0.12);
    border: 1px solid rgba(210,153,34,0.35);
    color: var(--accent3);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.3rem 0.85rem;
    border-radius: 20px;
}
.status-done {
    display: inline-flex; align-items: center; gap: 0.5rem;
    background: rgba(63,185,80,0.12);
    border: 1px solid rgba(63,185,80,0.35);
    color: var(--accent2);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.3rem 0.85rem;
    border-radius: 20px;
}
</style>
""", unsafe_allow_html=True)


#  UI — HERO BANNER

st.markdown("""
<div class="hero" style="text-align:center;">
  <h1 style="font-size:28px;">⚙️ Multithreaded File Processing System</h1>
  <p style="color:#8b949e;">
    High-performance file processing using threads & synchronization
  </p>
</div>
""", unsafe_allow_html=True)


#  UI — INPUT SECTION
st.markdown('<div class="card"><div class="card-title">⚙️ Execution Settings</div>', unsafe_allow_html=True)
st.markdown("<p style='color:#8b949e; font-size:13px;'>Configure input file and number of threads</p>", unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "📂 Upload a .txt file",
    type=["txt"],
    help="The file will be split into chunks for parallel processing.",
)
num_threads = st.number_input(
    "🧵 Number of Threads",
    min_value=1,
    max_value=8,
    value=4,
    step=1,
    help="Increase or decrease number of threads"
)
st.markdown('</div>', unsafe_allow_html=True)

#  UI — RUN BUTTON
start_btn = st.button("🚀 Start Processing")


#  PROCESSING + OUTPUT
if start_btn:
    if uploaded_file is None:
        st.warning("⚠️  Please upload a `.txt` file first.")
    else:
        # ── Read file ────────────────────────────
        content = uploaded_file.read().decode("utf-8", errors="ignore")
        lines   = content.splitlines(keepends=True)

        if not lines:
            st.error("The uploaded file appears to be empty.")
        else:
            # ── Status + progress bar ────────────
            with st.spinner("⚙ Processing file using multithreading..."):
                results, log, elapsed = run_processing(lines, num_threads)
            progress = st.progress(0)
            for i in range(100):
                time.sleep(0.005)
                progress.progress(i + 1)
                
            cpu, mem = get_system_stats()
            cpu_placeholder = st.empty()
            mem_placeholder = st.empty()

            for i in range(3):  # simulate live updates
                cpu, mem = get_system_stats()
                cpu_placeholder.metric("🖥 CPU Usage", f"{cpu:.1f}%")
                mem_placeholder.metric("💾 Memory Usage", f"{mem:.1f}%")
                time.sleep(0.5)

            # ── Status: done ─────────────────────
            st.markdown('<span class="status-done">✅ Completed</span>',
                        unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # ── Results card ─────────────────────
            st.markdown('<div class="card"><div class="card-title">📊 Processing Results</div>',
                        unsafe_allow_html=True)
            st.markdown(f"""
            <div class="metric-grid">
              <div class="metric-box">
                <div class="metric-label">Total Words</div>
                <div class="metric-value">{results['words']:,}</div>
              </div>
              <div class="metric-box">
                <div class="metric-label">Total Lines</div>
                <div class="metric-value green">{results['lines']:,}</div>
              </div>
              <div class="metric-box">
                <div class="metric-label">Total Characters</div>
                <div class="metric-value yellow">{results['chars']:,}</div>
              </div>
            </div>
            <div class="time-badge">⚡ Execution time: {elapsed:.4f}s</div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── System stats card ─────────────────
            st.markdown('<div class="card"><div class="card-title">🖥 System Monitor</div>',
                        unsafe_allow_html=True)

            cpu_bar  = min(int(cpu),  100)
            mem_bar  = min(int(mem),  100)
            
            import pandas as pd

            cpu_data = []
            time_data = []
            
            for i in range(8):
                cpu_val, _ = get_system_stats()
                cpu_data.append(cpu_val)
                time_data.append(i)  # time step
                time.sleep(0.2)
            
            # Create DataFrame
            df = pd.DataFrame({
                "Time": time_data,
                "CPU Usage": cpu_data
            })
            
            # Set index to Time
            df.set_index("Time", inplace=True)
            
            st.subheader("📊 CPU Usage vs Time")
            st.line_chart(df)

            st.markdown(f"""
            <div class="sys-row">
              <div class="sys-box">
                <div class="sys-icon">🖥</div>
                <div class="sys-info">
                  <span class="sys-name">CPU Usage</span>
                  <span class="sys-val">{cpu:.1f}%</span>
                </div>
              </div>
              <div class="sys-box">
                <div class="sys-icon">💾</div>
                <div class="sys-info">
                  <span class="sys-name">Memory Usage</span>
                  <span class="sys-val">{mem:.1f}%</span>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            # Mini progress bars for CPU / RAM
            col1, col2 = st.columns(2)
            with col1:
                st.progress(cpu_bar, text=f"CPU {cpu:.1f}%")
            with col2:
                st.progress(mem_bar, text=f"RAM {mem:.1f}%")

            st.markdown('</div>', unsafe_allow_html=True)
            # ── Download Results Button ─────────────
            result_text = f"""
            Total Words: {results['words']}
            Total Lines: {results['lines']}
            Total Characters: {results['chars']}
            Execution Time: {elapsed:.4f} seconds
            """

            st.download_button(
                label="📥 Download Results as File",
                data=result_text,
                file_name="results.txt",
                mime="text/plain"
            )

            # ── Thread activity log ───────────────
            st.markdown('<div class="card"><div class="card-title">🧵 Thread Activity Log</div>',
                        unsafe_allow_html=True)
            log_box = st.empty()
            log_content = ""
            for entry in log:
                log_content += entry + "<br>"
                log_box.markdown(f'<div class="log-box">{log_content}</div>', unsafe_allow_html=True)
                time.sleep(0.15)
            st.markdown('</div>', unsafe_allow_html=True)