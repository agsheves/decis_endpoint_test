import gradio as gr
import dotenv
import os
import requests

# Load .env once at top-level
dotenv.load_dotenv()
LOCAL_HOST = "localhost"
LOCAL_PORT = 7860
history = []
log = []


def get_session_creds():
    username = os.getenv("anvil_user")
    log.append(f"LOG: Using username: {username}")
    password = os.getenv("anvil_password")
    if not username or not password:
        raise ValueError("USERNAME and PASSWORD must be set in .env")
    url = "https://workspace.decis.ai/_/api/sessionInit"
    response = requests.get(url, auth=(username, password))
    response.raise_for_status()
    data = response.json()
    print(data)
    session_id = data.get("session_id")
    session_token = data.get("access_token")
    if not session_id or not session_token:
        error = ValueError("Missing session_id or session_token in response.")
        raise error
        log + error
    log.append("LOG : ✅ Session created")
    return session_id, session_token


# Get credentials at launch
SESSION_ID, SESSION_TOKEN = get_session_creds()


def chat_with_decis(user_input, history):
    history = history + [{"role": "user", "content": user_input}]
    response = requests.post(
        "https://workspace.decis.ai/_/api/sessions",
        params={
            "session_id": SESSION_ID,
            "access_token": SESSION_TOKEN,
            "tool": "none",
            "query": user_input,
        },
        headers={"Content-Type": "application/json"},
    )
    try:
        response.raise_for_status()
    except requests.HTTPError:
        print("Error response:", response.text)
        log.append(f"LOG: ❌ Error response: {response.text}\n")
        raise
    data = response.json()
    reply = data.get("response", "❌ No response returned.")
    log.append(f"LOG: ✅ Response received")

    recent_logs = "\n".join(log[-5:])  # Show last 5 log entries
    combined_response = f"**Log:**\n{recent_logs}---\n**Reply:**\n{reply}\n"

    return combined_response


with gr.Blocks() as logging_interface:
    with gr.Row():
        with gr.Column(scale=7):
            chat = gr.ChatInterface(
                fn=chat_with_decis,
                title="Decis Chat Tester",
                textbox=gr.Textbox(placeholder="Ask Decis something..."),
            )

if __name__ == "__main__":
    logging_interface.launch(server_name=LOCAL_HOST, server_port=LOCAL_PORT)
