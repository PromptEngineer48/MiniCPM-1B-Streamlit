import streamlit as st
import requests
import json

# ==========================================
# CONFIG
# ==========================================
API_URL = "http://127.0.0.1:1234/v1/chat/completions"
MODEL_NAME = "openbmb/MiniCPM5-1B"

# ==========================================
# PAGE
# ==========================================
st.set_page_config(
    page_title="MiniCPM5-1B Chat",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 MiniCPM5-1B Chat")

# ==========================================
# USER INPUT
# ==========================================
prompt = st.chat_input("Type your message...")

if prompt:

    # Show user message ONLY ONCE
    with st.chat_message("user"):
        st.markdown(prompt)

    # ==========================================
    # ASSISTANT RESPONSE
    # ==========================================
    with st.chat_message("assistant"):

        placeholder = st.empty()
        full_response = ""

        payload = {
            "model": MODEL_NAME,

            # ONLY CURRENT MESSAGE
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a concise reasoning assistant. "
                        "Think step by step internally but do not overthink. "
                        "Reach conclusions quickly. "
                        "Avoid looping or repetitive reasoning. "
                        "Give clear final answers."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            "temperature": 0.7,
            "max_tokens": 2048,
            "stream": True
        }

        try:

            response = requests.post(
                API_URL,
                headers={
                    "Content-Type": "application/json"
                },
                json=payload,
                stream=True,
                timeout=600
            )

            if response.status_code != 200:
                st.error(f"API Error: {response.text}")

            else:

                for line in response.iter_lines(decode_unicode=True):

                    if not line:
                        continue

                    if line.startswith("data: "):

                        data = line[6:]

                        if data.strip() == "[DONE]":
                            break

                        try:

                            data_json = json.loads(data)

                            choices = data_json.get("choices", [])

                            if not choices:
                                continue

                            delta = choices[0].get("delta", {})

                            content = delta.get("content", "")

                            if content:
                                full_response += content

                                placeholder.markdown(
                                    full_response + "▌"
                                )

                        except Exception as e:
                            print("STREAM ERROR:", e)

                # Final render
                placeholder.markdown(full_response)

        except requests.exceptions.Timeout:
            st.error("Request timed out.")

        except Exception as e:
            st.error(f"Request Error: {e}")