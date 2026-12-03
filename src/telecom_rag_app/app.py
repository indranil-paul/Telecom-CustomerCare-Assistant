import streamlit as st
from dotenv import load_dotenv
from rag_chain import build_chain

load_dotenv()

ICON = "📡"
TITLE = "Telecom Customer Care Assistant"
CAPTION = "Powered by RAG * Qwen3-32B on Groq"

SAMPLE_QUESTION = [
    "Why are Wi-Fi speeds much lower than my subscribed plan?",
    "My ONT router is showing a solid red LOS light.",
    "eSIM QR code scan is failing with an invalid error.",
    "I was charged twice on my monthly postpaid bill.",
]


@st.cache_resource(show_spinner="Loading. Please wait ...")
def get_chain():
    return build_chain()


chain = get_chain()

## - Sidebar --
with st.sidebar:
    st.title(f"{TITLE}")
    st.caption(CAPTION)

    st.divider()
    st.subheader("Sample Questions")
    st.caption("Click one to send it instantly")
    for q in SAMPLE_QUESTION:
        if st.button(q, use_container_width=True):
            st.session_state.pending_prompt = q

    st.divider()
    st.subheader("Controls")
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

## -- Main --
st.set_page_config(page_title=f"{TITLE}", page_icon=ICON, layout="centered")
st.title(f"{ICON} ApexCare")
st.caption("Your 24/7 ApexTel Technical & Billing Assistant...")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle either chat input or a clicked sample button
prompt = st.chat_input("Ask question...")
if "pending_prompt" in st.session_state:
    prompt = st.session_state.pop("pending_prompt")

if prompt:
    # Display & save user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Stream & save assistant response
    with st.chat_message("assistant"):
        response = st.write_stream(chain.stream(prompt))

    st.session_state.messages.append({"role": "assistant", "content": response})
