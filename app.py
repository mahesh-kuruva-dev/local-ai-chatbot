
import requests
import streamlit as st

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="ChatGpt",
    page_icon="🤖",
    layout="centered"
)

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>
.block-container { max-width: 850px; padding-top: 2rem; }
.hero-card {
    background: linear-gradient(135deg, #111827, #020617);
    border: 1px solid rgba(34,197,94,0.40);
    border-radius: 24px;
    padding: 26px;
    margin-bottom: 20px;
    box-shadow: 0 12px 40px rgba(0,0,0,0.20);
}
.brand-title { font-size: 34px; font-weight: 800; color: #f8fafc; margin-bottom: 6px; }
.brand-subtitle { font-size: 16px; color: #d1d5db; }
.green { color: #22c55e; }
.small-note { color: #9ca3af; font-size: 13px; margin-top: 8px; }
.stButton button {
    border-radius: 12px;
    background-color: #22c55e;
    color: #052e16;
    font-weight: 700;
    border: none;
}
.stButton button:hover { background-color: #16a34a; color: #052e16; }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Header
# -----------------------------
st.markdown("""
<div class="hero-card">
    <div class="brand-title">mahesh <span class="green">Local AI Chatbot</span></div>
    <div class="brand-subtitle">Build your first Generative AI app using Python, Streamlit and Groq Cloud.</div>
    <div class="small-note">Generative AI Project 1: Chat UI + Memory + Temperature Control</div>
</div>
""", unsafe_allow_html=True)

# -----------------------------
# Groq Configuration
# -----------------------------
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"

# -----------------------------
# Session State
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# Sidebar Settings
# -----------------------------
with st.sidebar:
    st.title("⚙️ Settings")

    temperature = st.slider(
        "Temperature / Creativity",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="0 = focused, 1 = creative"
    )

    system_prompt = st.text_area(
        "System Prompt",
        value="You are a helpful AI assistant. Explain concepts clearly and simply. When useful, respond with examples.",
        height=120
    )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.markdown("### Teaching Notes")
    st.markdown("- Groq runs the model in the cloud")
    st.markdown("- API key is stored in Streamlit Secrets")
    st.markdown("- Temperature controls creativity")
    st.markdown("- LLMs are stateless unless we send history")

# -----------------------------
# Get Groq API Key
# -----------------------------
try:
    groq_api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    st.error(
        "GROQ_API_KEY is missing. "
        "Add it in Streamlit Cloud → App settings → Secrets."
    )
    st.stop()

# -----------------------------
# Display Chat History
# -----------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------
# User Input
# -----------------------------
user_prompt = st.chat_input(
    "Ask anything... Try Telugu also: 'Generative AI ante enti?'"
)

if user_prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.markdown(user_prompt)

    messages_for_api = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    messages_for_api.extend(st.session_state.messages)

    # -----------------------------
    # Groq API Request
    # -----------------------------
    with st.chat_message("assistant"):

        response_placeholder = st.empty()
        full_response = ""

        headers = {
            "Authorization": f"Bearer {groq_api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": GROQ_MODEL,
            "messages": messages_for_api,
            "temperature": temperature,
            "stream": False
        }

        try:
            response = requests.post(
                GROQ_URL,
                headers=headers,
                json=payload,
                timeout=120
            )

            if response.status_code != 200:

                st.error(
                    f"Groq API Error: {response.status_code}"
                )

                st.code(response.text)

                full_response = (
                    f"Groq API Error: {response.status_code}"
                )

            else:
                result = response.json()

                full_response = (
                    result["choices"][0]["message"]["content"]
                )

                response_placeholder.markdown(full_response)

        except requests.exceptions.RequestException as e:

            full_response = f"Network error: {e}"
            response_placeholder.error(full_response)

        except (ValueError, KeyError, IndexError) as e:

            full_response = f"Invalid API response: {e}"
            response_placeholder.error(full_response)

        except Exception as e:

            full_response = f"Unexpected error: {e}"
            response_placeholder.error(full_response)

    # -----------------------------
    # Save Assistant Response
    # -----------------------------
    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response
    })
