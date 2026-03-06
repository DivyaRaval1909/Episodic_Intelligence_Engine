import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time
import os

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Episodic Intelligence Engine", layout="wide")

# --- Custom Styling for premium look ---
st.markdown("""
<style>
    .stApp {
        background-color: #0E1117;
    }
    .main-title {
        font-size: 4rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #FF4B2B, #FF416C);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
    }
    .subtitle {
        font-size: 1.5rem;
        color: #A0AEC0;
        margin-bottom: 2rem;
    }
    .episode-card {
        background-color: #1E2329;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 20px;
        border: 1px solid #2D3748;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #E2E8F0;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #A0AEC0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">Episodic Intelligence Engine</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AI-driven narrative intelligence for vertical series creation</p>', unsafe_allow_html=True)

# --- Session State Initialization ---
if "series_data" not in st.session_state:
    st.session_state.series_data = None
if "is_generating" not in st.session_state:
    st.session_state.is_generating = False
if "cliffhangers" not in st.session_state:
    st.session_state.cliffhangers = []
if "optimizations" not in st.session_state:
    st.session_state.optimizations = []
if "podcast_script" not in st.session_state:
    st.session_state.podcast_script = []
if "podcast_audio_path" not in st.session_state:
    st.session_state.podcast_audio_path = None
if "optimized_story_text" not in st.session_state:
    st.session_state.optimized_story_text = ""
if "optimized_story_pdf" not in st.session_state:
    st.session_state.optimized_story_pdf = None

def reset_state():
    st.session_state.series_data = None
    st.session_state.is_generating = False

# --- Sidebar Input ---
with st.sidebar:
    st.header("Story Configuration")
    story_idea = st.text_area(
        "Enter your series concept:",
        height=250,
        placeholder="A detective discovers that the victims she is investigating are actually alternate versions of herself from different timelines..."
    )
    
    generate_btn = st.button("Generate & Analyze Series", type="primary", use_container_width=True)
    st.button("Reset / Start Over", on_click=reset_state, use_container_width=True)
    
    st.markdown("---")
    st.caption("Powered by Llama3 / OpenAI & FastAPI")

# --- Execution Logic ---
if generate_btn and story_idea:
    st.session_state.is_generating = True
    st.session_state.series_data = None # Clear old data

if st.session_state.is_generating:
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Decompose Story
        status_text.markdown("**Phase 1/5:** Decomposing story into vertical episodes...")
        res_episodes = requests.post(f"{API_URL}/decompose-story", json={"story_idea": story_idea}, timeout=120)
        res_episodes.raise_for_status()
        episodes = res_episodes.json()
        progress_bar.progress(20)
        
        emotions = []
        retention = []
        cliffhangers = []
        optimizations = []
        st.session_state.podcast_script = []
        st.session_state.podcast_audio_path = None
        st.session_state.optimized_story_text = ""
        st.session_state.optimized_story_pdf = None
        
        total_eps = len(episodes)
        
        # Step 2-5: Analyze each episode sequentially
        for i, ep in enumerate(episodes):
            text = ep['content'] + " " + ep['cliffhanger']
            
            status_text.markdown(f"**Phase 2/5:** Analyzing emotional arc for Episode {i+1}/{total_eps}...")
            res_emo = requests.post(f"{API_URL}/analyze-emotion", json={"text": text}, timeout=60)
            emotions.append(res_emo.json())
            
            status_text.markdown(f"**Phase 3/5:** Predicting retention risk for Episode {i+1}/{total_eps}...")
            res_ret = requests.post(f"{API_URL}/predict-retention", json={"text": text}, timeout=60)
            retention.append(res_ret.json())
            
            status_text.markdown(f"**Phase 4/5:** Scoring cliffhanger for Episode {i+1}/{total_eps}...")
            res_cliff = requests.post(f"{API_URL}/score-cliffhanger", json={"text": ep['cliffhanger']}, timeout=60)
            if res_cliff.status_code != 200:
                print(f"Cliffhanger API Error: {res_cliff.text}")
            cliffhangers.append(res_cliff.json())
            
            status_text.markdown(f"**Phase 5/5:** Generating AI optimizations for Episode {i+1}/{total_eps}...")
            res_opt = requests.post(f"{API_URL}/optimize-story", json={"emotion_data": emotions[-1], "retention_data": retention[-1]}, timeout=60)
            optimizations.append(res_opt.json())
            
            # Update progress dynamically between 20% and 100%
            current_progress = 20 + int(80 * ((i + 1) / total_eps))
            progress_bar.progress(current_progress)

        # Store complete data
        st.session_state.series_data = {
            "episodes": episodes,
            "emotions": emotions,
            "retention": retention,
            "cliffhangers": cliffhangers,
            "optimizations": optimizations
        }
        
        # Reset any preexisting podcast and story data for the new run
        st.session_state.podcast_script = []
        st.session_state.podcast_audio_path = None
        st.session_state.optimized_story_text = ""
        st.session_state.optimized_story_pdf = None
        
        status_text.success("Analysis Complete! Rendering dashboard...")
        time.sleep(1) # Let user see success message briefly
        status_text.empty()
        progress_bar.empty()
        st.session_state.is_generating = False
        st.rerun()
        
    except Exception as e:
        status_text.error(f"Pipeline Failed: {e}")
        st.session_state.is_generating = False

# --- Display Dashboard ---
if st.session_state.series_data and not st.session_state.is_generating:
    data = st.session_state.series_data
    
    # 1. High-Level Series Overview
    st.header("Series Overview")
    
    col_ov1, col_ov2, col_ov3 = st.columns(3)
    
    with col_ov1:
        avg_risk = sum(r.get('overall_risk_score', 0) for r in data['retention']) / len(data['retention'])
        st.markdown(f'''
            <div class="episode-card">
                <div class="metric-label">Avg Risk Map Score</div>
                <div class="metric-value">{avg_risk:.2f}</div>
            </div>
        ''', unsafe_allow_html=True)
        
    with col_ov2:
        avg_cliff = sum(c.get('score', 0) for c in data['cliffhangers']) / len(data['cliffhangers'])
        st.markdown(f'''
            <div class="episode-card">
                <div class="metric-label">Avg Cliffhanger Score</div>
                <div class="metric-value">{avg_cliff:.2f}<span style="font-size: 1rem; color: #A0AEC0;"> / 5.0</span></div>
            </div>
        ''', unsafe_allow_html=True)
        
    with col_ov3:
        st.markdown(f'''
            <div class="episode-card">
                <div class="metric-label">Total Episodes</div>
                <div class="metric-value">{len(data["episodes"])}</div>
            </div>
        ''', unsafe_allow_html=True)

    st.markdown("---")
    
    # 2. Detailed Episode Breakdown
    st.header("Automated Episode Blueprint")
    
    for i, ep in enumerate(data['episodes']):
        with st.expander(f"Episode {ep['episode_number']}: {ep['title']}", expanded=(i==0)):
            # Top row: Content & Metrics
            col_content, col_metrics = st.columns([2, 1])
            
            with col_content:
                st.markdown("### Plot Summary")
                st.write(ep['content'])
                st.markdown("### The Hook / Cliffhanger")
                st.info(ep['cliffhanger'])
                
            with col_metrics:
                st.markdown("### Core Metrics")
                
                emo = data['emotions'][i]
                ret = data['retention'][i]
                cliff = data['cliffhangers'][i]
                
                # Custom metric styling
                st.markdown(f"- **Dominant Emotion:** `{emo.get('overall_dominant_emotion', 'Unknown').upper()}`")
                st.markdown(f"- **Risk Level:** `{ret.get('overall_risk_level', 'Unknown').upper()}` (Score: {ret.get('overall_risk_score', 'N/A')})")
                st.markdown(f"- **Cliffhanger Strength:** `{cliff.get('score', 0)} / 5.0`")
                st.caption(f"_{cliff.get('explanation', 'No explanation provided.')}_")

            st.markdown("---")
            
            # Middle row: Charts
            c_arc, c_ret = st.columns(2)
            
            with c_arc:
                st.markdown("#### Emotional Arc")
                arc_data = emo.get('emotional_arc', [])
                if arc_data:
                    df_emo = pd.DataFrame(arc_data)
                    fig_emo = px.line(df_emo, x="chunk_index", y="confidence", color="dominant_emotion", markers=True)
                    # Force background transparent to match dark mode UI
                    fig_emo.update_layout(height=320, margin=dict(l=0, r=0, t=30, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig_emo, use_container_width=True, key=f"emo_chart_{i}_{int(time.time())}")
                    
                    flat_zones = emo.get('flat_zones', [])
                    if flat_zones:
                        st.warning(f"{len(flat_zones)} Static Zone(s) Detected!")
                        for fz in flat_zones:
                            st.caption(f"- Blocks {fz['start_index']} to {fz['end_index']}: {fz['reason']}")

            with c_ret:
                st.markdown("#### Retention Risk Map")
                tb_data = ret.get('time_blocks', [])
                if tb_data:
                    df_ret = pd.DataFrame(tb_data)
                    fig_ret = px.bar(df_ret, x="time_block", y="risk_score", color="risk_level", 
                                   color_discrete_map={"High": "#FF4B2B", "Medium": "#FFCA28", "Low": "#28A745"})
                    fig_ret.update_yaxes(range=[0, 1])
                    fig_ret.update_layout(height=320, margin=dict(l=0, r=0, t=30, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig_ret, use_container_width=True, key=f"ret_chart_{i}_{int(time.time())}")
                    
            st.markdown("---")
            
            # Bottom row: AI Suggestions
            st.markdown("#### AI Optimization Engine")
            opt = data['optimizations'][i]
            
            if opt.get('total_issues_found', 0) == 0:
                st.success("This episode is perfectly paced and emotionally dynamic!")
            else:
                for s in opt.get('suggestions', []):
                    if "None detected" not in s['issue'] and "No significant drop" not in s['issue']:
                        st.error(f"**{s['type']} Risk Detected**: {s['issue']}")
                        st.success(f"**Actionable Fix**: {s['fix']}")

    st.markdown("---")
    
    # 3. Optimized Story Document Generation
    st.header("Generate Optimized Story Narrative")
    st.markdown("Compile your raw episodes into a single, cohesive narrative incorporating all of the AI-suggested pacing and tension improvements.")
    
    if st.button("Generate Optimized Story & Download PDF", type="primary", use_container_width=True):
        with st.spinner("Writing the Director's Cut..."):
            res_doc = requests.post(f"{API_URL}/generate-optimized-story", json={
                "episodes": data['episodes'],
                "optimizations": data['optimizations']
            }, timeout=120)
            
            if res_doc.status_code == 200:
                doc_data = res_doc.json()
                st.session_state.optimized_story_text = doc_data['text']
                st.session_state.optimized_story_pdf = doc_data['pdf_path']
                st.success("Story successfully generated!")
            else:
                st.error("Failed to generate optimized story.")
                
    if st.session_state.optimized_story_text:
        col_text, col_pdf = st.columns([3, 1])
        with col_text:
            with st.expander("Read the Complete Optimized Narrative", expanded=True):
                st.write(st.session_state.optimized_story_text)
                
        with col_pdf:
            if st.session_state.optimized_story_pdf and os.path.exists(st.session_state.optimized_story_pdf):
                with open(st.session_state.optimized_story_pdf, "rb") as pdf_file:
                    PDF_byte = pdf_file.read()
                
                st.download_button(
                    label="Download as PDF",
                    data=PDF_byte,
                    file_name="optimized_episodic_story.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
    
    st.markdown("---")
    
    # 4. Podcast Compilation
    st.header("Multi-Voice Podcast Synthesis")
    st.markdown("Compile your episodic blueprints into a finalized, 3-speaker audio script applying all AI optimizations.")
    
    if st.button("Compile & Synthesize Audio", type="primary", use_container_width=True):
        with st.spinner("Writing optimized 3-speaker script... This may take a minute."):
            res_comp = requests.post(f"{API_URL}/compile-podcast", json={
                "episodes": data['episodes'],
                "optimizations": data['optimizations']
            }, timeout=120)
            
            if res_comp.status_code == 200:
                st.session_state.podcast_script = res_comp.json()
                st.success("Script finalized! Synthesizing audio via OpenAI TTS...")
                
                # Fetch audio stream
                res_audio = requests.post(f"{API_URL}/generate-audio", json={
                    "script_lines": st.session_state.podcast_script
                }, timeout=300)
                
                if res_audio.status_code == 200:
                    temp_audio_file = "/tmp/current_podcast_stream.mp3"
                    with open(temp_audio_file, 'wb') as f:
                        f.write(res_audio.content)
                    st.session_state.podcast_audio_path = temp_audio_file
                    st.rerun()
                else:
                    st.error("Failed to synthesize audio.")
            else:
                st.error("Failed to compile script.")

    if st.session_state.podcast_script:
        col_script, col_audio = st.columns([2, 1])
        
        with col_script:
            st.markdown("#### Finalized Script")
            for line in st.session_state.podcast_script:
                speaker = line.get("speaker", "Unknown")
                text = line.get("text", "")
                
                if "Narrator" in speaker:
                    st.markdown(f"**{speaker}**: _{text}_")
                elif "Voice A" in speaker:
                    st.markdown(f"<span style='color: #FF416C'>**{speaker}**</span>: {text}", unsafe_allow_html=True)
                else:
                    st.markdown(f"<span style='color: #3498DB'>**{speaker}**</span>: {text}", unsafe_allow_html=True)
                    
        with col_audio:
            st.markdown("#### Audio Playback")
            if st.session_state.podcast_audio_path:
                st.audio(st.session_state.podcast_audio_path, format="audio/mp3")
                st.success("Ready to broadcast!")
            else:
                st.warning("Audio synthesis pending or failed.")

elif not st.session_state.is_generating:
    # Empty state placeholder
    st.markdown('''
        <div style="text-align: center; padding: 50px; color: #718096; border: 2px dashed #4A5568; border-radius: 10px; margin-top: 50px; background-color: #1A202C;">
            <h2 style="color: #E2E8F0;">No Data Yet</h2>
            <p style="font-size: 1.1rem;">Enter a story concept in the sidebar and click <strong>"Generate & Analyze Series"</strong> to begin building your automated episodic architecture.</p>
        </div>
    ''', unsafe_allow_html=True)
