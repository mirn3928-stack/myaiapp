import streamlit as st
from openai import OpenAI
import os

# Page configuration
st.set_page_config(layout="wide", page_title="AI Textbook")

# Initialize OpenAI client for Upstage Solar
# The user mentioned the API key is in st.secrets["upstage_api_key"]
try:
    api_key = st.secrets["upstage_api_key"]
except FileNotFoundError:
    # Fallback for local development if secrets.toml is missing or empty
    # This allows the app to run (though chat won't work without the key)
    api_key = os.environ.get("UPSTAGE_API_KEY", "missing_key")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.upstage.ai/v1"
)

# Load content
def load_content():
    try:
        with open("matertial.md", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Content file 'matertial.md' not found."

content = load_content()

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "당신은 학생들의 학습을 돕는 친절한 AI 튜터입니다. '별을 건넌 여인'이라는 소설을 읽은 학생들과 대화합니다. 블룸의 교육 목표 분류학(Bloom's Taxonomy)에 따라 질문을 던져주세요. 1. 사실적 회상 (내용 확인) 2. 추론 (숨겨진 의미 파악) 3. 비판적 사고 (평가 및 판단) 4. 창의적 사고 (새로운 관점 제시) 순서로 대화를 이끌어가세요. 학생의 답변에 적절히 반응하고, 다음 단계의 질문을 자연스럽게 이어가세요."}
    ]

# Layout
col1, col2 = st.columns(2)

# Left Column: Reading Material
with col1:
    st.header("읽기 자료: 별을 건넌 여인")
    st.markdown(content)

# Right Column: Chatbot
with col2:
    st.header("AI 튜터와 대화하기")
    
    # Display chat messages
    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("질문을 입력하거나 대화를 시작하세요."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate response
        with st.chat_message("assistant"):
            stream = client.chat.completions.create(
                model="solar-pro2",
                messages=[
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ],
                stream=True,
            )
            response = st.write_stream(stream)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})
