# AI Personalized Content Generator

## Overview
This is a Milestone-1 level project for an AI System for Personalized Content Creation in Media. It uses Streamlit for the frontend and LangChain with OpenAI/Anthropic LLMs for content generation.

## Project Structure
- `frontend/`: Streamlit UI components
- `backend/`: Logic for content generation and template management
- `models/`: Data models/Schemas
- `utils/`: Helper utilities
- `templates/`: Prompt templates
- `app.py`: Main entry point

## Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd "AI Content Generator"
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   - Copy `.env.example` to `.env`
   - Add your API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY)

5. **Run the application:**
   ```bash
   streamlit run app.py
   ```
