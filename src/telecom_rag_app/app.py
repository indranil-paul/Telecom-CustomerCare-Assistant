import streamlit as st
from dotenv import load_dotenv
from rag_chain import build_chain


load_dotenv()

# -------------------------------------
# APP CONSTANTS 
# -------------------------------------

BOT_ICON = "🤖"
BOT_NAME = "ApexCare"
COMPANY_NAME = "ApexTel"
TELECOM_ICON = "📡"
PAGE_CAPTION = f"Your 24/7 Technical & Billing Assistant of Your Favorite Telecom Service - {TELECOM_ICON} {COMPANY_NAME}" 
SIDEBAR_TITLE = f"{COMPANY_NAME} Customer Care Assistant"
SIDEBAR_CAPTION = "Powered by RAG * Qwen3-32B on Groq"
SAMPLE_QUESTION = [
    "Why are Wi-Fi speeds much lower than my subscribed plan?",
    "My ONT router is showing a solid red LOS light.",
    "eSIM QR code scan is failing with an invalid error.",
    "I was charged twice on my monthly postpaid bill.",
]
WELCOME_STATEMENT = f"Hello! Welcome to {BOT_NAME}. How can I help you?"


# -------------------------------------
# SETUP 
# -------------------------------------

def configure_page():
    '''Page Configuarion'''
    st.set_page_config(page_title=f"{BOT_NAME} - {SIDEBAR_TITLE}", page_icon=TELECOM_ICON, layout="centered")

def initialize_session():
    '''Initialize Application'''
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({"role": "assistant", "content": WELCOME_STATEMENT})

    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None

@st.cache_resource(show_spinner="Please Wait. Application is Loading...")
def get_chain():
    '''Load RAG Chain'''
    return build_chain()


# -------------------------------------
# SIDEBAR 
# -------------------------------------

def render_sidebar():
    with st.sidebar:
        st.title(f"{TELECOM_ICON} {SIDEBAR_TITLE}")
        st.caption(SIDEBAR_CAPTION)

        st.divider()
        render_sample_questions()

        st.divider()
        render_controls()

def render_sample_questions():
    st.subheader("Sample Questions")
    for q in SAMPLE_QUESTION:
        if st.button(q, use_container_width=True):
            st.session_state.pending_prompt = q

def render_controls():
    st.subheader("Controls")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# -------------------------------------
# MAIN PAGE 
# -------------------------------------

def render_page_header():
    '''Load Main Page Heading & Caption'''
    st.title(f"{BOT_ICON} {BOT_NAME}")
    st.caption(PAGE_CAPTION)

def render_chat_history():
    '''Load Chat History into Main Page'''
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

def get_user_prompt():
    '''Return User's Query'''
    prompt = st.chat_input("Ask Question...")

    if st.session_state.pending_prompt:
        prompt = st.session_state.pending_prompt
        st.session_state.pending_prompt = None
    return prompt

def process_user_query(prompt: str, chain: any):
    '''Process User's Query'''
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = st.write_stream(chain.stream(prompt))

    st.session_state.messages.append({"role": "assistant", "content": response})


# -------------------------------------
# MAIN - START
# -------------------------------------

def main():
    '''Start'''
    configure_page()
    initialize_session()
    render_sidebar()
    render_page_header()
    chain = get_chain()
    
    render_chat_history()
    prompt = get_user_prompt()
    if prompt:
        process_user_query(prompt, chain)


if __name__ == "__main__":
    main()