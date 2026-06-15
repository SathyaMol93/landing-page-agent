# Hybrid Agentic Landing Page Generator

A high-performance landing page agent that leverages a **Hybrid AI Strategy** (Local + Cloud) to generate design-verified, high-converting websites. This project is inspired by the agentic workflow patterns from DeepLearning.AI.

## 🚀 Key Features
*   **Hybrid AI Pipeline**: Uses local models (**Moondream** for vision, **Llama 3.1** for research) to optimize costs, and **Gemini 3.5 Flash** for high-fidelity code generation.
*   **Local Vision Research**: Integrated Moondream model via Ollama to analyze design inspiration images from Pexels without using cloud tokens.
*   **Two-Stage Reflection**: Implements a robust technical audit (Llama 3.1) followed by a high-level refinement (Gemini 3.5 Flash) to ensure error-free, standalone HTML.
*   **Real Asset Integration**: Dynamic searching and injection of high-quality Pexels imagery.
*   **Modern Web Dashboard**: A FastAPI-powered UI with real-time polling to track the agent's progress step-by-step.
*   **Safety & Reliability**: Includes automatic file versioning (v1, v2...) and comprehensive error logging.

## 🛠️ Tech Stack
*   **Backend**: FastAPI, Python
*   **AI Framework**: Google GenAI, AI Suite, Ollama
*   **Models**: Llama 3.1 (Local), Moondream (Local), Gemini 3.5 Flash (Cloud)
*   **Tools**: DuckDuckGo Search, Pexels API
*   **Frontend**: HTML5, Tailwind CSS, JavaScript (Polling)

## 📦 Setup & Installation

1.  **Clone the Repository**:
    ```bash
    git clone [your-repo-link]
    cd landing-page-agent
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Local Models (Ollama)**:
    Ensure Ollama is installed and running, then pull the required models:
    ```bash
    ollama pull llama3.1
    ollama pull moondream
    ```

4.  **Configuration**:
    Create a `.env` file in the root directory:
    ```env
    GEMINI_API_KEY=your_gemini_key
    PEXELS_API_KEY=your_pexels_key
    ```

5.  **Run the Application**:
    ```bash
    python main.py
    ```
    Access the dashboard at `http://localhost:8000`.

## 📂 Project Structure
*   `src/`: Core logic, AI tool wrappers, and pipeline stages.
*   `templates/`: Web dashboard interface.
*   `app.log`: Comprehensive execution logs for debugging.

## 📝 License
MIT License.
