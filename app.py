import streamlit as st
from pypdf import PdfReader
from groq import Groq
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from fpdf import FPDF
import re

# ---------------- page title ----------------

st.set_page_config(page_title="AI PDF Assistant", layout="wide")

# ---------------- ui ----------------

st.markdown("""
<style>

.stApp{
background:#1e2023;
color:white;
}

section[data-testid="stSidebar"]{
background:#1e1f22;
}

[data-testid="stChatMessage"]{
background:#1e1f22;
border:1px solid #47484c;
border-radius:10px;
padding:10px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- groq api ----------------



# ---------------- session state  ----------------

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "pages" not in st.session_state:
    st.session_state.pages = []

if "full_text" not in st.session_state:
    st.session_state.full_text = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_uploaded" not in st.session_state:
    st.session_state.pdf_uploaded = False

if "topics" not in st.session_state:
    st.session_state.topics = []

# ---------------- sidebar ----------------

with st.sidebar:

    st.title("MENU")

    if st.button("Home"):
        st.session_state.page = "Home"

    if st.button("Upload PDF"):
        st.session_state.page = "Upload"

    if st.button("Chat With Document"):
        st.session_state.page = "Chat"

    if st.button("PDF Summary"):
        st.session_state.page = "Summary"

    if st.button("Word Visualization"):
        st.session_state.page = "Word"

    if st.button("Download Chat History"):
        st.session_state.page = "Download"


# ---------------- text clean ----------------

def clean_text(text):

    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)

    return text


# ---------------- extract main topics ----------------

def extract_main_topics(text):

    prompt = f"""
Identify the main concepts or topics discussed in this document.

Return only the topic names as a clean bullet list.

Document:
{text[:4000]}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role":"user","content":prompt}]
    )

    topics = response.choices[0].message.content

    return topics


# ---------------- context search ---------------

def retrieve_context(question):

    text = st.session_state.full_text

    paragraphs = text.split(". ")

    scored = []

    for para in paragraphs:

        score = 0

        for word in question.lower().split():

            if word in para.lower():
                score += 1

        scored.append((score, para))

    scored.sort(reverse=True)

    best = [p for s, p in scored[:8]]

    context = ". ".join(best)

    return context


# ---------------- home page ----------------

if st.session_state.page == "Home":

    st.title("AI-Powered PDF Question Answering System")

    st.markdown("""
    ### Project Overview
    
    The **AI PDF Question Answering System** is an intelligent document analysis application that allows users to upload PDF documents and interact with their contents using Artificial Intelligence.
    
    Traditional document reading requires manually searching through large amounts of text to find specific information. This project solves that problem by enabling users to **ask questions directly to the document** and receive accurate answers extracted from the uploaded PDF.
    
    The system processes the PDF, extracts its textual content, and uses a **Large Language Model (LLM)** to understand the context of the document and generate meaningful responses.
    
    ---
    
    ### Solution Approach
    
    The system follows a structured pipeline:
    
    1. **PDF Upload** – Users upload a document.
    2. **Text Extraction** – The system extracts text from each page.
    3. **Context Processing** – Relevant sections of the document are identified.
    4. **AI Question Answering** – A Large Language Model generates answers based on the document context.
    5. **Interactive Chat Interface** – Users can ask multiple questions like a chatbot.
    
    ---
    
    ### Key Features
    
    - Intelligent **PDF content extraction**
    - **AI chatbot** for document interaction
    - **Context-based question answering**
    - **Full document summarization**
    - **Word frequency visualization**
    - **Downloadable chat history**
                
    ---        
                
                 
    ### Technologies Used
    
    - **Streamlit** – Interactive web interface
    - **Python** – Core programming language
    - **PyPDF** – PDF text extraction
    - **Groq API (LLM)** – AI-powered responses
    - **Matplotlib & WordCloud** – Data visualization
    
    ---
    
    ### Real-World Applications
    
    - Academic research paper analysis  
    - Automated document understanding  
    - Legal and policy document exploration  
    - Educational study assistants  
    - Enterprise knowledge retrieval systems  
    
    ---
    
    ### How to Use
    
    1. Upload a PDF document.
    2. Navigate to **Chat With Document**.
    3. Ask questions about the content.
    4. Generate summaries or visualize key terms.
    
    The system will automatically analyze the document and provide intelligent responses.
    """)

# ---------------- upload page ----------------

elif st.session_state.page == "Upload":

    st.title("Upload PDF")

    if not st.session_state.pdf_uploaded:

        uploaded_file = st.file_uploader("Upload PDF", type="pdf")

        if uploaded_file:

            reader = PdfReader(uploaded_file)

            pages = []
            full_text = ""

            for page in reader.pages:

                text = page.extract_text()

                if text:

                    text = clean_text(text)

                    pages.append(text)

                    full_text += text + " "

            st.session_state.pages = pages
            st.session_state.full_text = full_text
            st.session_state.pdf_uploaded = True

            # -------- main topic extraction --------
            st.session_state.topics = extract_main_topics(full_text)

            st.success("PDF uploaded successfully")

    else:

        st.success("PDF already uploaded")

        if st.button("Remove PDF"):

            st.session_state.pages = []
            st.session_state.full_text = ""
            st.session_state.pdf_uploaded = False
            st.session_state.messages = []
            st.session_state.topics = ""

            st.rerun()

        page_number = st.selectbox(
            "Select Page",
            range(len(st.session_state.pages))
        )

        st.markdown("### Extracted Page Content")

        st.write(st.session_state.pages[page_number])

        # -------- display the main topics --------

        st.markdown("---")
        st.markdown("### Main Topics in this Document")

        st.markdown(st.session_state.topics)


# ---------------- chat ---------------

elif st.session_state.page == "Chat":

    st.title("Chat With Document")

    if not st.session_state.pdf_uploaded:

        st.warning("Upload a PDF first")

    else:

        for msg in st.session_state.messages:

            with st.chat_message(msg["role"]):
                st.write(msg["content"])

        question = st.chat_input("Ask something about the document")

        if question:

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.write(question)

            context = retrieve_context(question)

            prompt = f"""
You must answer ONLY using the document.

Document Context:
{context}

Question:
{question}

Rules:
1. If the question asks for explanation give detailed explanation.
2. If question asks for 10 marks give long answer.
3. Do NOT say the document does not contain information unless absolutely missing.
"""

            try:

                response = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[{"role":"user","content":prompt}]
                )

                answer = response.choices[0].message.content

            except Exception as e:

                answer = str(e)

            st.session_state.messages.append({
                "role":"assistant",
                "content":answer
            })

            with st.chat_message("assistant"):
                st.write(answer)


# ---------------- summary ----------------

elif st.session_state.page == "Summary":

    st.title("PDF Summary")

    if not st.session_state.pdf_uploaded:

        st.warning("Upload PDF first")

    else:

        if st.button("Generate Summary"):

            prompt = f"""
Summarize the core concepts of this entire document.

Document:
{st.session_state.full_text[:5000]}
"""

            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role":"user","content":prompt}]
            )

            st.write(response.choices[0].message.content)


# ---------------- word cloud ----------------

elif st.session_state.page == "Word":

    st.title("Word Frequency Visualization")

    if not st.session_state.pdf_uploaded:

        st.warning("Upload PDF first")

    else:

        wc = WordCloud(
            width=900,
            height=400,
            background_color="#1e2023"
        ).generate(st.session_state.full_text)

        fig, ax = plt.subplots()

        ax.imshow(wc)
        ax.axis("off")

        st.pyplot(fig)


# ---------------- chat download ----------------

elif st.session_state.page == "Download":

    st.title("Download Chat History")

    pdf = FPDF()

    pdf.add_page()
    pdf.set_font("Arial", size=12)

    text = ""

    for msg in st.session_state.messages:

        text += f"{msg['role']}: {msg['content']}\n\n"

    pdf.multi_cell(0,10,text)

    pdf.output("chat_history.pdf")

    with open("chat_history.pdf","rb") as f:

        st.download_button(
            "Download Chat PDF",
            f,
            "chat_history.pdf"
        )