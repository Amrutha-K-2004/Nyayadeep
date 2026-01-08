import streamlit as st
from io import StringIO
import requests
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import re
import nltk
import heapq
from nltk.corpus import stopwords
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Download NLTK resources
nltk.download('punkt')
nltk.download('stopwords')

# Set optimal chunk size for legal documents
CHUNK_SIZE = 500  # Larger chunks for legal texts with detailed context

# Function to chunk the document
def chunk_text(text, chunk_size=CHUNK_SIZE):
    words = text.split()
    chunks = [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
    return chunks

# Function to get embeddings for chunks
def get_embeddings(text_chunks, token, endpoint="https://models.inference.ai.azure.com"):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "input": text_chunks,
        "model": "text-embedding-3-large"
    }
    try:
        response = requests.post(f"{endpoint}/embeddings", json=payload, headers=headers)
        response.raise_for_status()
        embeddings = [item["embedding"] for item in response.json()["data"]]
        return embeddings
    except requests.exceptions.RequestException as e:
        st.error(f"Embedding API request failed: {e}")
        st.write(response.text if response else "No response received")
        return None

# Function to find the most relevant chunks
def find_relevant_chunks(query_embedding, chunk_embeddings, chunks, top_n=2):
    similarities = cosine_similarity([query_embedding], chunk_embeddings)[0]
    top_indices = np.argsort(similarities)[-top_n:][::-1]
    relevant_chunks = [chunks[i] for i in top_indices]
    return relevant_chunks

# Function to truncate context to a maximum token length
def truncate_to_max_length(text, max_tokens=1000):
    tokens = text.split()
    if len(tokens) > max_tokens:
        tokens = tokens[:max_tokens]
    return " ".join(tokens)

# Function to summarize text using custom method
def summarize_text(article_text, num_sentences=7):
    article_text = re.sub(r'\[[0-9]*\]', ' ', article_text)
    article_text = re.sub(r'\s+', ' ', article_text)
    formatted_article_text = re.sub('[^a-zA-Z]', ' ', article_text)
    formatted_article_text = re.sub(r'\s+', ' ', formatted_article_text)
    sentence_list = nltk.sent_tokenize(article_text)
    stopwords_list = stopwords.words('english')
    word_frequencies = {}
    for word in nltk.word_tokenize(formatted_article_text):
        if word.lower() not in stopwords_list:
            word_frequencies[word.lower()] = word_frequencies.get(word.lower(), 0) + 1
    max_frequency = max(word_frequencies.values())
    for word in word_frequencies.keys():
        word_frequencies[word] /= max_frequency
    sentence_scores = {}
    for sent in sentence_list:
        for word in nltk.word_tokenize(sent.lower()):
            if word in word_frequencies.keys():
                if len(sent.split(' ')) < 30:
                    sentence_scores[sent] = sentence_scores.get(sent, 0) + word_frequencies[word]
    summary_sentences = heapq.nlargest(num_sentences, sentence_scores, key=sentence_scores.get)
    return ' '.join(summary_sentences)

# GPT-4 response generator
def generate_refined_response(user_query, relevant_chunks, openai_token):
    context = "\n\n".join(relevant_chunks)
    truncated_context = truncate_to_max_length(context, max_tokens=1000)

    headers = {
        "Authorization": f"Bearer {openai_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "messages": [
            {"role": "system", "content": "You are a helpful legal assistant. Use the provided context to assist with the query."},
            {"role": "system", "content": truncated_context},
            {"role": "user", "content": user_query},
        ],
        "temperature": 0.7,
        "top_p": 1.0,
        "max_tokens": 800,
        "model": "gpt-4o"
    }

    try:
        response = requests.post("https://models.inference.ai.azure.com/chat/completions", json=payload, headers=headers)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        st.error(f"Error during GPT-4 interaction: {e}")
        return None

# Streamlit app
def main():
    st.title("Legal-Specific Chatbot with Refined Responses")

    embedding_token = os.getenv('OPENAI_EMBEDDING_KEY_2')
    openai_token = os.getenv('GITHUB_TOKEN_2')

    if "document_chunks" not in st.session_state:
        st.session_state["document_chunks"] = []
    if "chunk_embeddings" not in st.session_state:
        st.session_state["chunk_embeddings"] = []

    uploaded_file = st.file_uploader("Upload a legal text file", type=["txt"])
    if uploaded_file is not None:
        stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
        text_content = stringio.read()
        st.session_state["document_chunks"] = chunk_text(text_content)
        st.subheader("Uploaded Legal Document")
        st.write(text_content[:1000] + "...")

        if st.button("Generate Embeddings"):
            with st.spinner("Generating embeddings..."):
                st.session_state["chunk_embeddings"] = get_embeddings(
                    st.session_state["document_chunks"], embedding_token
                )
                if st.session_state["chunk_embeddings"]:
                    st.success("Embeddings generated successfully!")

    user_query = st.text_input("Enter your legal query")
    if st.button("Send Query"):
        if "chunk_embeddings" not in st.session_state or not st.session_state["chunk_embeddings"]:
            st.warning("Please generate embeddings first.")
        elif not user_query.strip():
            st.warning("Please enter a query.")
        else:
            query_embedding = get_embeddings([user_query], embedding_token)
            if query_embedding:
                relevant_chunks = find_relevant_chunks(
                    query_embedding[0],
                    st.session_state["chunk_embeddings"],
                    st.session_state["document_chunks"],
                    top_n=2
                )
                refined_response = generate_refined_response(user_query, relevant_chunks, openai_token)
                st.subheader("Refined Response")
                st.write(refined_response)

if __name__ == "__main__":
    main()