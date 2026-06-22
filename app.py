import os

import streamlit as st
from google import genai


st.set_page_config(page_title="Gemini Chatbot", page_icon="💬", layout="centered")

st.title("Gemini 챗봇")
st.caption("Gemini 2.5 Flash 기반 스트림릿 챗봇")


def get_api_key() -> str | None:
    return os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")


api_key = get_api_key()

if not api_key:
    st.error("GEMINI_API_KEY 환경 변수를 찾을 수 없습니다.")
    st.stop()

client = genai.Client(api_key=api_key)
model_name = "gemini-2.5-flash"

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "안녕하세요. 무엇을 도와드릴까요?",
        }
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    contents = []
    for message in st.session_state.messages:
        role = "model" if message["role"] == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": message["content"]}]})

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        try:
            stream = client.models.generate_content_stream(
                model=model_name,
                contents=contents,
            )

            for chunk in stream:
                if getattr(chunk, "text", None):
                    full_response += chunk.text
                    placeholder.markdown(full_response)
        except Exception as exc:
            full_response = f"오류가 발생했습니다: {exc}"
            placeholder.error(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})

