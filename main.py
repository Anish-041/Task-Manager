import streamlit as st
from crew import create_crew, run_crew

st.set_page_config(page_title="AI Task Manager", layout="wide")

st.title("🤖 AI Task Manager")
st.write("Your intelligent task planner with memory 🧠")

# Session state
if "history" not in st.session_state:
    st.session_state.history = []

# Chat input
user_input = st.chat_input("Ask something...")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)

    try:
        with st.chat_message("assistant"):
            with st.spinner("Thinking... 🤔"):
                result = run_crew(create_crew(user_input), user_input)
                st.write(result)

        st.session_state.history.append((user_input, result))

    except Exception as e:
        st.error(f"Error: {e}")

# Display history
st.subheader("📝 Task History")

for i, (inp, res) in enumerate(reversed(st.session_state.history)):
    st.markdown(f"🧑 **You:** {inp}")
    st.markdown(f"🤖 **AI:** {res}")
    st.divider()