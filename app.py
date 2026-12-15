
import streamlit as st
import streamlit.components.v1 as components
import re

from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Mini Agentic AI Website Builder",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Mini Agentic AI Website Builder")

st.write(
    "Generate beautiful websites using natural-language "
    "prompts with an AI-powered workflow."
)

st.divider()


# ==========================================
# 2. DEFINE WORKFLOW STATE
# ==========================================

class BuilderState(TypedDict):
    prompt: str
    html: str
    review: str
    final_html: str


# ==========================================
# 3. HTML CLEANING FUNCTION
# ==========================================

def clean_html(raw_html):

    html = raw_html.strip()

    # Remove Markdown code fences
    html = re.sub(
        r"^```(?:html)?\s*",
        "",
        html,
        flags=re.IGNORECASE
    )

    html = re.sub(
        r"\s*```$",
        "",
        html
    )

    html = html.strip()

    # Extract complete HTML document
    match = re.search(
        r"<html\b[^>]*>.*?</html\s*>",
        html,
        flags=re.IGNORECASE | re.DOTALL
    )

    if match:
        return match.group(0)

    # Handle output without HTML document wrapper
    if "<body" in html.lower():
        return (
            "<!DOCTYPE html><html><head>"
            "<meta charset='UTF-8'>"
            "<meta name='viewport' "
            "content='width=device-width, initial-scale=1.0'>"
            "</head>" + html + "</html>"
        )

    # Handle HTML fragments
    if "<" in html and ">" in html:
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport"
            content="width=device-width, initial-scale=1.0">
            <title>Generated Website</title>
        </head>
        <body>
            {html}
        </body>
        </html>
        """

    return ""


# ==========================================
# 4. CREATE LANGGRAPH WORKFLOW
# ==========================================

def create_workflow(api_key):

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=api_key,
        temperature=0.2
    )

    # NODE 1: GENERATOR

    def generate_code(state):

        prompt = f"""
        You are an expert frontend web developer.

        Create a complete, beautiful and responsive website.

        USER REQUIREMENT:
        {state['prompt']}

        REQUIREMENTS:
        1. Use HTML, CSS and simple JavaScript only.
        2. Include all CSS inside a style tag.
        3. Create a complete HTML document.
        4. Include DOCTYPE, html, head and body tags.
        5. Use attractive colors and modern design.
        6. Make the website responsive.
        7. Do not use React or JSX.
        8. Avoid external JavaScript dependencies.
        9. Return only the complete HTML code.
        10. Do not include Markdown code fences.
        """

        response = llm.invoke(prompt)

        generated_html = str(response.content)

        return {
            "html": generated_html
        }

    # NODE 2: REVIEWER

    def review_code(state):

        prompt = f"""
        You are an experienced HTML and CSS code reviewer.

        Review the following generated website code.

        Check:
        1. HTML structure.
        2. Missing tags.
        3. CSS styling issues.
        4. Responsive design.
        5. Missing sections.

        GENERATED CODE:
        {state['html']}

        Give short and useful review feedback.
        Do not generate the complete website again.
        """

        response = llm.invoke(prompt)

        return {
            "review": str(response.content)
        }

    # NODE 3: REFINER

    def refine_code(state):

        prompt = f"""
        You are an expert frontend developer.

        Improve the following HTML website using the
        code review feedback.

        ORIGINAL HTML:
        {state['html']}

        REVIEW FEEDBACK:
        {state['review']}

        REQUIREMENTS:
        1. Return a complete HTML document.
        2. Include DOCTYPE, html, head and body.
        3. Include all CSS inside a style tag.
        4. Use HTML, CSS and simple JavaScript only.
        5. Do not use React or JSX.
        6. Preserve the user's original requirements.
        7. Make the website visually attractive.
        8. Return only HTML code.
        9. Do not include Markdown code fences.
        """

        response = llm.invoke(prompt)

        return {
            "final_html": str(response.content)
        }

    # BUILD GRAPH

    graph = StateGraph(BuilderState)

    graph.add_node("generator", generate_code)
    graph.add_node("reviewer", review_code)
    graph.add_node("refiner", refine_code)

    graph.add_edge(START, "generator")
    graph.add_edge("generator", "reviewer")
    graph.add_edge("reviewer", "refiner")
    graph.add_edge("refiner", END)

    workflow = graph.compile()

    return workflow


# ==========================================
# 5. USER INPUT INTERFACE
# ==========================================

st.subheader("✨ Create Your Website")

api_key = st.text_input(
    "Enter your Groq API Key",
    type="password",
    help="Your API key is used to connect to Groq."
)

user_prompt = st.text_area(
    "Describe the website you want",
    placeholder=(
        "Example: Create a portfolio website for a "
        "Python developer with Home, About, Skills, "
        "Projects and Contact sections."
    ),
    height=130
)

generate_button = st.button(
    "✨ Generate Website",
    type="primary",
    use_container_width=False
)


# ==========================================
# 6. EXECUTE AGENTIC WORKFLOW
# ==========================================

if generate_button:

    if not api_key.strip():

        st.warning("Please enter your Groq API key.")

    elif not user_prompt.strip():

        st.warning("Please describe the website.")

    else:

        try:

            workflow = create_workflow(api_key)

            initial_state = {
                "prompt": user_prompt,
                "html": "",
                "review": "",
                "final_html": ""
            }

            with st.status(
                "AI agents are working...",
                expanded=True
            ) as status:

                st.write("🧠 Generator: Creating website code...")

                st.write("🔍 Reviewer: Checking generated code...")

                st.write("🛠️ Refiner: Improving the website...")

                result = workflow.invoke(initial_state)

                status.update(
                    label="AI workflow completed!",
                    state="complete"
                )

            cleaned_html = clean_html(result["final_html"])

            if not cleaned_html:

                st.error(
                    "The AI returned invalid HTML. "
                    "Please try generating again."
                )

            else:

                st.session_state["result"] = {
                    "html": cleaned_html,
                    "review": result["review"],
                    "original": result["html"]
                }

                st.success("Your website has been generated!")

        except Exception as e:

            st.error(f"Generation failed: {str(e)}")


# ==========================================
# 7. DISPLAY GENERATED WEBSITE
# ==========================================

if "result" in st.session_state:

    result = st.session_state["result"]

    final_html = result["html"]

    st.divider()

    # CODE REVIEW

    st.subheader("🔍 AI Code Review")

    with st.expander("View review feedback", expanded=True):

        st.write(result["review"])

    # WEBSITE PREVIEW

    st.subheader("🌐 Live Website Preview")

    st.caption(
        "Your AI-generated website appears below."
    )

    components.html(
        final_html,
        height=750,
        scrolling=True
    )

    # HTML CODE

    st.subheader("💻 Generated HTML Code")

    with st.expander("View complete HTML code"):

        st.code(
            final_html,
            language="html"
        )

    # DOWNLOAD BUTTON

    st.download_button(
        label="⬇️ Download Website HTML",
        data=final_html,
        file_name="generated_website.html",
        mime="text/html",
        use_container_width=True
    )

    # ORIGINAL GENERATED CODE

    with st.expander("View original generated code"):
        st.code(
        result.get("original", "Original code not available."),
        language="html"
        )

    st.success(
        "Your website is ready to preview and download!"
    )
