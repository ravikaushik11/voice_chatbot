import streamlit as st
import speech_recognition as sr
from perplexity import Perplexity
from gtts import gTTS
import io

# Initialize Perplexity client with API key from Streamlit secrets
client = Perplexity(api_key=st.secrets["PERPLEXITY_API_KEY"])

# Define a system prompt to set the assistant's persona
SYSTEM_PROMPT = (
    "You are a friendly and helpful voice assistant. "
    "Answer the user's personality questions clearly and conversationally."
)

st.set_page_config(page_title="Voice Chatbot", page_icon=":speech_balloon:")

# Initialize session state for conversation history
if "history" not in st.session_state:
    st.session_state.history = []

st.header("Voice Chatbot")
st.write("Ask a question by clicking the button and speaking into your microphone.")

# Display the conversation history so far
for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Voice input widget: record from microphone (16000 Hz default)
audio_data = st.audio_input("Record your question:", sample_rate=16000)

if audio_data is not None:
    recognizer = sr.Recognizer()
    audio_bytes = audio_data.read()
    with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
        recorded_audio = recognizer.record(source)
    try:
        user_text = recognizer.recognize_google(recorded_audio)
    except sr.UnknownValueError:
        user_text = ""
    except sr.RequestError:
        user_text = ""
    if user_text:
        st.session_state.history.append({"role": "user", "content": user_text})
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages += st.session_state.history
        completion = client.chat.completions.create(
            messages=messages,
            model="sonar"
        )
        assistant_text = completion.choices[0].message.content
        st.session_state.history.append({"role": "assistant", "content": assistant_text})
        with st.chat_message("assistant"):
            st.write(assistant_text)
        tts = gTTS(text=assistant_text, lang="en")
        mp3_bytes = io.BytesIO()
        tts.write_to_fp(mp3_bytes)
        mp3_bytes.seek(0)
        st.audio(mp3_bytes.read(), format="audio/mpeg")
