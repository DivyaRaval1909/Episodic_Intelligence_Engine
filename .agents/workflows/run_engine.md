---
description: Run the Episodic Intelligence Engine (FastAPI & Streamlit)
---
# Running the Episodic Intelligence Engine

This workflow starts the backend AI APIs and the frontend Streamlit dashboard natively. 

// turbo-all
1. Start the complete application stack
   ```bash
   bash run.sh
   ```

2. Access the Application
   - **Frontend UI:** Open your browser to `http://localhost:8501`
   - **Backend API Docs:** Open your browser to `http://localhost:8000/docs`

> **Note:** The `run.sh` script automatically handles setting up the Python virtual environment, installing dependencies from `requirements.txt`, cleaning up any zombie ports, and starting both the FastAPI server and Streamlit UI in the background.
