# Episodic Intelligence Engine 

A modular AI system designed for vertical storytelling. This engine takes a short story concept and automatically decomposes, analyzes, and optimizes it into a structured, episodic series. Finally, it synthesizes the optimized script into a multi-voice podcast audio file.

#### CLICK HERE FOR [DEMO VIDEO](https://drive.google.com/file/d/1tiIy1CLnTeaA4_l5meTGPxDv4mjmsRoa/view?usp=sharing)

## Features & Architecture

This application consists of a **FastAPI** backend powering the AI analysis and a **Streamlit** frontend dashboard for visualizing the narrative intelligence.

### The 7-Phase Pipeline

1. **Story Decomposer (`story_decomposer.py`)**
   - **What it uses:** OpenAI GPT-4o-mini
   - **What it does:** Ingests the initial story idea and expands it into a structured 5-8 episode arc, generating specific plot summaries and cliffhanger endings for each natural vertical slice.

2. **Emotion Analyzer (`emotion_analyzer.py`)**
   - **What it uses:** HuggingFace `pipeline("sentiment-analysis")`
   - **What it does:** Breaks down each episode into chronological chunks (sentences). It maps the emotional arc over time, detecting confidence variance, and explicitly flags "flat zones" where the emotional pacing stagnates.

3. **Retention Predictor (`retention_predictor.py`)**
   - **What it uses:** `sentence-transformers/all-MiniLM-L6-v2` and `scikit-learn` Cosine Similarity
   - **What it does:** Maps narrative text into 15-second "time blocks" (totaling a simulated 90-second run time per episode). It calculates the semantic variance between chronological chunks to pinpoint the exact time blocks where the audience is at a "High", "Medium", or "Low" risk of losing interest and swiping away.

4. **Cliffhanger Scorer (`cliffhanger_scorer.py`)**
   - **What it uses:** OpenAI GPT-4o-mini
   - **What it does:** Evaluates the closing hook of each episode on a scale of 0 to 5.0, utilizing heuristic rule checks (like punctuation tension) and narrative understanding to judge its strength in driving viewers to the next episode.

5. **AI Optimization Engine (`optimizer.py`)**
   - **What it does:** The decision engine. It cross-references the "Flat Zones" from the Emotion Analyzer and the "High-Risk Time Blocks" from the Retention Predictor. It generates extremely specific, actionable advice (e.g., "Insert conflict at the 45-second mark; pacing has plateaued").

6. **Optimized Story & PDF Generation (`story_documenter.py`)**
   - **What it uses:** OpenAI GPT-4o-mini and Python `fpdf2`
   - **What it does:** Ingests the episodes and the AI optimizations to author a continuous, cohesive "Director's Cut" narrative that organically integrates the improved pacing and heightened cliffhangers. Renders this text directly into a downloadable PDF document.

7. **Podcast Synthesis (`story_compiler.py` & `audio_generator.py`)**
   - **What it uses:** OpenAI GPT-4o-mini and OpenAI `tts-1`
   - **What it does:** Compiles the optimized episode blueprints into a singular continuous narrative script written specifically for 3 character voices (Narrator, Voice A, Voice B). It then maps these characters to 3 distinct OpenAI TTS voices (`onyx`, `nova`, `echo`), synthesizes the audio chunks, and directly concatenates the MP3 bytes into a cohesive, playable podcast file entirely in Python.

---

## 🛠️ Tech Stack
- **Backend Framework:** FastAPI, Uvicorn, Pydantic
- **Frontend Dashboard:** Streamlit, Pandas, Plotly Express
- **AI/ML:** OpenAI API, HuggingFace Transformers, SentenceTransformers, Scikit-learn
- **Document Generation:** Python `fpdf2`
- **Audio Processing:** Native Python byte concatenation (bypassing OS-level FFmpeg dependencies for maximum portability)

---

## 💻 Getting Started

### Prerequisites
- Python 3.9+ 
- A valid OpenAI API Key (The key is currently hardcoded into the backend services for the Hackathon demonstration).

### Running the Application

This project includes a master bootstrap script that will automatically configure your environment, install dependencies, and launch both servers.

```bash
chmod +x run.sh
./run.sh
```

- The **Streamlit UI** will be available at `http://localhost:8501`.
- The **FastAPI Swagger Docs** will be available at `http://localhost:8000/docs`.

### Using the Engine
1. Open the UI in your browser.
2. Enter a narrative concept in the left sidebar configuration panel.
3. Click `Generate & Analyze Series`. The engine will sequentially execute Phases 1 through 5.
4. Review your custom series dashboard, complete with dynamic Plotly charts tracking emotional arcs and retention risk maps over time.
5. In Phase 6, click `Generate Optimized Story & Download PDF` to receive a beautifully formatted continuous narrative of your series.
6. In Phase 7, click `Compile & Synthesize Audio` to generate the finalized 3-speaker podcast audio file directly within your browser.
