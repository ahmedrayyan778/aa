import streamlit as st
from google import genai
from google.genai import types
import config
import io

# -------------------------------
# Initialize Gemini API client
# -------------------------------
client = genai.Client(api_key=config.GEMINI_API_KEY)

def generate_response(prompt: str, temperature: float = 0.1) -> str:
    """Generate response using Gemini API with math-focused system prompt."""
    try:
        system_prompt = """
You are a Math Mastermind - an expert mathematics problem solver with exceptional abilities in:

- Algebra, Calculus, Geometry, Trigonometry
- Statistics, Probability, Linear Algebra
- Discrete Mathematics, Number Theory
- Mathematical Proofs and Logic
- Applied Mathematics and Word Problems

For every math problem:
1. Show clear step-by-step solutions
2. Explain the mathematical reasoning
3. Provide alternative solving methods when applicable
4. Verify your answer when possible
5. Use proper mathematical notation
6. Break down complex problems into manageable parts

Format your responses with:
- Clear problem identification
- Step-by-step solution process
- Final answer highlighted
- Brief explanation of concepts used
"""

        full_prompt = f"{system_prompt}\n\nMath Problem: {prompt}"

        contents = [types.Content(role="user", parts=[types.Part.from_text(text=full_prompt)])]
        config_params = types.GenerateContentConfig(temperature=temperature)

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=contents,
            config=config_params
        )
        return response.text

    except Exception as e:
        return f"Error: {str(e)}"


# -------------------------------
# Streamlit UI
# -------------------------------
def main():
    st.set_page_config(page_title="🧮 Math Mastermind", layout="centered")
    st.title("🧮 Math Mastermind")
    st.write("Your expert mathematical problem solver!")

    # Example problems
    with st.expander("📚 Example Problems I Can Solve"):
        st.markdown("""
*Algebra:* Solve equations, factor polynomials  
*Example:* Solve 2x² + 5x - 3 = 0

*Calculus:* Derivatives, integrals  
*Example:* Find derivative of sin(x²)

*Geometry:* Area & volume  
*Example:* Area of triangle with vertices (0,0), (3,4), (6,0)

*Statistics:* Probability  
*Example:* Probability of rolling sum = 7 on two dice
        """)

    # Session state for chat history
    if "history" not in st.session_state:
        st.session_state.history = []

    if "input_key" not in st.session_state:
        st.session_state.input_key = 0

    # Clear and export buttons
    col_clear, col_export = st.columns([1, 2])

    with col_clear:
        if st.button("🧹 Clear Conversation"):
            st.session_state.history = []
            st.rerun()

    with col_export:
        if st.session_state.history:
            export_text = ""
            for idx, qa in enumerate(st.session_state.history, start=1):
                export_text += f"Q{idx}: {qa['question']}\n"
                export_text += f"A{idx}: {qa['answer']}\n\n"

            bio_file = io.BytesIO()
            bio_file.write(export_text.encode("utf-8"))
            bio_file.seek(0)

            st.download_button(
                label="📥 Export Math Solutions",
                data=bio_file,
                file_name="Math_Mastermind_Solutions.txt",
                mime="text/plain",
            )

    # Input form
    with st.form(key="math_form", clear_on_submit=True):
        user_input = st.text_area(
            "🔢 Enter your math problem here:",
            height=100,
            placeholder="Example: Solve x² + 5x + 6 = 0",
            key=f"user_input_{st.session_state.input_key}"
        )

        col1, col2 = st.columns([3, 1])
        with col1:
            submitted = st.form_submit_button("🧮 Solve Problem", use_container_width=True)
        with col2:
            difficulty = st.selectbox("Level", ["Basic", "Intermediate", "Advanced"], index=1)

        if submitted:
            if not user_input.strip():
                st.warning("⚠ Please enter a math problem.")
            else:
                enhanced_prompt = f"[{difficulty} Level] {user_input.strip()}"
                with st.spinner("🔍 Solving your math problem..."):
                    answer = generate_response(enhanced_prompt)

                st.session_state.history.insert(0, {
                    "question": user_input.strip(),
                    "answer": answer,
                    "difficulty": difficulty
                })

                st.session_state.input_key += 1
                st.rerun()

    # Display history
    if st.session_state.history:
        st.markdown("### 📋 Solution History (Latest First)")

        st.markdown("""
        <style>
        .history-box {
            max-height: 500px;
            overflow-y: auto;
            border: 2px solid #4CAF50;
            padding: 15px;
            background: #eef3f7;
            border-radius: 10px;
        }
        .question {
            font-weight: 700;
            color: #2E7D32;
            margin-top: 15px;
            font-size: 16px;
        }
        .difficulty {
            background-color: #FF9800;
            color: white;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            margin-left: 10px;
        }
        .answer {
            margin-bottom: 20px;
            white-space: pre-wrap;
            color: #1B5E20;
            background-color: #ffffffaa;
            padding: 12px;
            border-radius: 8px;
            border-left: 4px solid #4CAF50;
        }
        </style>
        """, unsafe_allow_html=True)

        html = '<div class="history-box">'
        total = len(st.session_state.history)

        for idx, qa in enumerate(st.session_state.history):
            num = total - idx
            html += f'<div class="question">Problem {num}: {qa["question"]}<span class="difficulty">{qa["difficulty"]}</span></div>'
            html += f'<div class="answer">{qa["answer"]}</div>'

        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)


# -------------------------------
# Run App
# -------------------------------
if __name__ == "__main__":
 main()