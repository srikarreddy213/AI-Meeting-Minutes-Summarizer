import streamlit as st
import tensorflow as tf
import numpy as np
from PyPDF2 import PdfReader
from docx import Document
from reportlab.pdfgen import canvas
import tempfile
import os

st.set_page_config(
    page_title="AI Meeting Minutes Summarizer",
    layout="wide"
)

# -----------------------
# Load Model
# -----------------------

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(
        "meeting_minutes_summarizer.keras"
    )

model = load_model()

# -----------------------
# Text Extraction
# -----------------------

def extract_pdf_text(pdf_file):

    pdf = PdfReader(pdf_file)

    text = ""

    for page in pdf.pages:
        text += page.extract_text()

    return text


def extract_docx_text(docx_file):

    doc = Document(docx_file)

    text = "\n".join(
        [para.text for para in doc.paragraphs]
    )

    return text

# -----------------------
# Simple Summary Function
# -----------------------

def generate_summary(text):

    sentences = text.split(".")

    summary = ". ".join(sentences[:3])

    return summary

# -----------------------
# PDF Download
# -----------------------

def create_pdf(summary):

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    )

    c = canvas.Canvas(temp_file.name)

    y = 800

    for line in summary.split("\n"):

        c.drawString(
            50,
            y,
            line[:100]
        )

        y -= 20

    c.save()

    return temp_file.name

# -----------------------
# UI
# -----------------------

st.title("AI Meeting Minutes Summarizer")

st.subheader("Enter Meeting Notes")

meeting_notes = st.text_area(
    "Paste meeting notes here...",
    height=250
)

uploaded_file = st.file_uploader(
    "Upload PDF or DOCX",
    type=["pdf","docx"]
)

if uploaded_file is not None:

    if uploaded_file.name.endswith(".pdf"):
        meeting_notes = extract_pdf_text(
            uploaded_file
        )

    elif uploaded_file.name.endswith(".docx"):
        meeting_notes = extract_docx_text(
            uploaded_file
        )

    st.text_area(
        "Extracted Text",
        meeting_notes,
        height=200
    )

# -----------------------
# Generate Summary
# -----------------------

if st.button("Generate Summary"):

    if meeting_notes.strip() == "":
        st.warning("Please enter meeting notes.")
    else:

        summary = generate_summary(
            meeting_notes
        )

        st.subheader(
            "AI Generated Summary"
        )

        st.success(summary)

        original_words = len(
            meeting_notes.split()
        )

        summary_words = len(
            summary.split()
        )

        compression_ratio = (
            (
                original_words
                - summary_words
            )
            /
            original_words
        ) * 100

        st.subheader("Statistics")

        st.write(
            f"Original Words: {original_words}"
        )

        st.write(
            f"Summary Words: {summary_words}"
        )

        st.write(
            f"Compression Ratio: {compression_ratio:.2f}%"
        )

        pdf_path = create_pdf(summary)

        with open(pdf_path, "rb") as f:

            st.download_button(
                "Download Summary PDF",
                f,
                file_name="summary.pdf",
                mime="application/pdf"
            )
