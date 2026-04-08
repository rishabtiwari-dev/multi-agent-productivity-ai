import streamlit as st
import requests
import time

# ---------------- CONFIG ----------------
st.set_page_config(page_title="AI Assistant", layout="wide")

# ---------------- STYLE ----------------
st.markdown("""
<style>
.main {
    background: linear-gradient(135deg, #020617, #0f172a);
}

.glass {
    background: rgba(255,255,255,0.05);
    padding: 15px;
    border-radius: 16px;
    margin: 10px 0;
    border: 1px solid rgba(255,255,255,0.1);
}

.agent {
    color: #a78bfa;
    font-weight: bold;
}

.timeline {
    border-left: 3px solid #7c3aed;
    padding-left: 12px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.title("🤖 AI Multi-Agent System")
st.caption("Not a chatbot. A system that thinks.")

# ---------------- SESSION ----------------
if "chat" not in st.session_state:
    st.session_state.chat = []

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.header("⚙️ Controls")

    if st.button("🧹 Clear Chat"):
        st.session_state.chat = []

    show_json = st.toggle("Show JSON")

    st.divider()

    st.subheader("⚡ Quick Actions")
    if st.button("Plan My Day"):
        st.session_state.prompt = "Plan my day"

# ---------------- INPUT ----------------
col1, col2 = st.columns([4,1])
user_input = col1.chat_input("Type your request...")

if "prompt" in st.session_state:
    user_input = st.session_state.prompt
    del st.session_state.prompt

# ---------------- DISPLAY CHAT ----------------
for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"], unsafe_allow_html=True)

# ---------------- MAIN ----------------
if user_input:
    st.session_state.chat.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):

        thinking = st.empty()

        steps = [
            "🧠 Understanding...",
            "🔍 Classifying...",
            "⚙️ Selecting agent...",
            "🚀 Executing..."
        ]

        for step in steps:
            thinking.write(step)
            time.sleep(0.5)

        try:
            response = requests.post(
    "https://productivity-ai-425513069766.asia-south1.run.app/process",
    json={"text": user_input},
    headers={"Content-Type": "application/json"}
)

            if response.status_code != 200:
                st.error(f"Server Error:\n{response.text}")
                st.stop()

            if not response.text.strip():
                st.error("Empty response from backend")
                st.stop()

            try:
                data = response.json()
            except:
                st.error(f"Invalid JSON:\n{response.text}")
                st.stop()

            if data.get("status") == "error":
                st.error(f"Backend Error:\n{data.get('error')}")
                st.stop()

        except Exception as e:
            st.error(f"API Error: {e}")
            st.stop()

        thinking.empty()

        agent = data.get("agent_used", "workflow")
        response_data = data.get("data", {})

        agent_map = {
            "workflow": "🤖 Workflow Agent",
            "task": "📝 Task Agent",
            "scheduler": "📅 Scheduler Agent"
        }

        st.markdown(f"<div class='agent'>🧠 {agent_map.get(agent)}</div>", unsafe_allow_html=True)

        st.markdown("### 🔄 Agent Flow")
        st.markdown(f"📥 Input → 🧠 Primary → ⚙️ {agent_map.get(agent)} → ✅ Output")

        # ✅ FIXED STRUCTURE HERE
        if agent == "workflow":
            tasks = response_data.get("tasks", [])
            schedule = response_data.get("schedule", [])

            if not tasks:
                st.warning("⚠️ No tasks generated")

            if not schedule:
                st.warning("⚠️ No schedule generated")

            st.markdown("### 📋 Tasks")
            for t in tasks:
                st.markdown(f"<div class='glass'>✅ {t}</div>", unsafe_allow_html=True)

            st.markdown("### 📅 Daily Timeline")
            for s in schedule:
                st.markdown(
                    f"<div class='glass timeline'>🕒 {s.get('time','')} → {s.get('task','')}</div>",
                    unsafe_allow_html=True
                )

        elif agent == "task":
            st.markdown(f"<div class='glass'>📝 {response_data}</div>", unsafe_allow_html=True)

        elif agent == "scheduler":
            st.markdown(f"<div class='glass'>📅 {response_data}</div>", unsafe_allow_html=True)

        if show_json:
            st.json(data)

    st.session_state.chat.append({
        "role": "assistant",
        "content": str(data)
    })