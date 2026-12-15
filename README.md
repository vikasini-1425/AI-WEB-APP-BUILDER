# AI-WEB-APP-BUILDER
The application accepts natural-language prompts from users and generates HTML and CSS code using an LLM through the Groq API.
# Mini Agentic AI Website Builder

## Project Overview
A beginner-friendly AI-powered web application that converts natural-language prompts into HTML and CSS website code using an LLM-based workflow.

## Technologies Used
- Python
- Streamlit
- LangGraph
- LangChain
- Groq LLM API
- HTML and CSS

## Architecture
The application follows a three-node workflow:

1. **Generator:** Generates HTML and CSS based on user requirements.
2. **Reviewer:** Reviews the generated code and provides feedback.
3. **Refiner:** Improves the generated code based on the review.

## Features
- Natural-language website prompts
- AI-powered HTML/CSS generation
- Automated code review feedback
- Code refinement
- HTML code display and download

## How to Run

1. Install the required packages:

   `pip install -r requirements.txt`

2. Run the application:

   `streamlit run app.py`

3. Enter your Groq API key.
4. Describe the website you want to generate.

## Note
This is a learning prototype demonstrating an LLM-powered workflow using LangGraph. Further improvements are required for reliable website preview and rendering.
