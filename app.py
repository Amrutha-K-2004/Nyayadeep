import os
import streamlit as st
from datetime import datetime
from merged import process_query
from summary import summarize_text, chunk_text, get_embeddings, find_relevant_chunks, truncate_to_max_length, generate_refined_response
import nltk
nltk.download('punkt')
# Set page configuration
st.set_page_config(
    page_title="Legal Case Retrieval",
    page_icon="👨🏼‍⚖️",
    layout="wide",
)

# Sidebar inputs
with st.sidebar:
    st.header("Select the choices from below")

    # State/UT selection
    state = st.selectbox(
        "Select State/UT:",
        [
            "Select State/UT",  # Default placeholder
            "All States/UTs",
            "Andhra Pradesh",
            "Arunachal Pradesh",
            "Assam",
            "Bihar",
            "Chhattisgarh",
            "Goa",
            "Gujarat",
            "Haryana",
            "Himachal Pradesh",
            "Jharkhand",
            "Karnataka",
            "Kerala",
            "Madhya Pradesh",
            "Maharashtra",
            "Manipur",
            "Meghalaya",
            "Mizoram",
            "Nagaland",
            "Odisha",
            "Punjab",
            "Rajasthan",
            "Sikkim",
            "Tamil Nadu",
            "Telangana",
            "Tripura",
            "Uttar Pradesh",
            "Uttarakhand",
            "West Bengal",
            "Delhi",
            "Bangalore (District Court)",
            "India "
        ],
    )

    # Date inputs
    st.subheader("Date of Case")
    cols = st.columns([1, 1, 1])
    cols[0].write("Day")
    cols[1].write("Month*")
    cols[2].write("Year*")
    day = cols[0].number_input("Day", min_value=1, max_value=31, step=1, format="%d", label_visibility="collapsed")
    month = cols[1].number_input("Month", min_value=1, max_value=12, step=1, format="%d", label_visibility="collapsed")
    year = cols[2].number_input("Year", min_value=1900, max_value=2100, step=1, format="%d", label_visibility="collapsed")

# Center search bar
st.title("NyayaDeep - Crack Cases, Not Your Brain!")

typed_query = st.text_input(
    "Give the name of the petitioner/case title:",
    placeholder="Enter about the case here...",
    key="search_bar",
    help="You can search by keywords related to the case or select the options from the left sidebar.",
)

# Helper function to convert month number to name
def get_month_name(month_number):
    try:
        return datetime(1900, month_number, 1).strftime("%B")
    except ValueError:
        return None

# Construct the search query
search_query_parts = []

if typed_query.strip():
    search_query_parts.append(typed_query.strip())
if state and state != "Select State/UT":
    search_query_parts.append(state)
# if day:
#     search_query_parts.append(str(day))
if month:
    month_name = get_month_name(month)

if year:
    search_query_parts.append(str(year))
if month_name:
    search_query_parts.append(month_name)

# Combine parts into a single search query
search_query = " ".join(search_query_parts)

# Search button
if st.button("Search"):
    if state == "Select State/UT":
        st.warning("Please select a State/UT from the sidebar.")
    elif not month or not year:
        st.warning("Please select both the Month and Year.")
    else:
        st.write("### Search Results")
        st.write(f"Searching cases for query: {search_query}")
        try:
            # Call the process_query function
            cleaned_file_path = process_query(search_query)
            if cleaned_file_path:
                st.success("Query processed successfully!")
                st.session_state["cleaned_file"] = cleaned_file_path
                
                with open(cleaned_file_path, "r") as file:
                    st.write("### First Few Lines of the Processed Document")
                    for _ in range(3):
                        st.write(file.readline())
            else:
                st.error("No relevant documents found.")
        except Exception as e:
            st.error(f"An error occurred while processing the query: {e}")

# Summary Section
if "cleaned_file" in st.session_state:
    cleaned_file = st.session_state["cleaned_file"]
    with open(cleaned_file, 'r', encoding='utf-8') as file:
        document_text = file.read()

    if st.button("Generate Summary"):
        with st.spinner("Generating summary..."):
            # Generate the initial summary
            initial_summary = summarize_text(document_text)
            
            # Refine the summary using GPT-4
            refined_summary = generate_refined_response(
                user_query=f"The following summary is regarding a legal case. Refine it for clarity, precision, and conciseness while maintaining legal contexta and in layman terms:\n\n{initial_summary}",
                relevant_chunks=[initial_summary],  # Assuming GPT-4 API accepts this structure
                openai_token=os.getenv('GITHUB_TOKEN_2')  # Replace with your GPT-4 key
            )
            
            st.subheader("Document Summary")
            st.write(refined_summary)
            
    # Embedding Section
    if st.button("Generate Embeddings"):
        with st.spinner("Generating embeddings..."):
            embedding_token = os.getenv('OPENAI_EMBEDDING_KEY_2')
            chunks = chunk_text(document_text)
            st.session_state["document_chunks"] = chunks

            embeddings = get_embeddings(chunks, embedding_token, "https://models.inference.ai.azure.com")
            if embeddings:
                st.session_state["chunk_embeddings"] = embeddings
                st.success("Embeddings generated successfully!")
            else:
                st.error("Failed to generate embeddings.")

# Query Section
user_query = st.text_input("Enter your query", placeholder="Ask a question about the document...")
if st.button("Send Query"):
    if "chunk_embeddings" not in st.session_state or not st.session_state["chunk_embeddings"]:
        st.warning("Please process a document and generate embeddings first.")
    elif not user_query.strip():
        st.warning("Please enter a query.")
    else:
        embedding_token = os.getenv('OPENAI_EMBEDDING_KEY_2')
        openai_token = os.getenv('GITHUB_TOKEN_2')
        query_embedding = get_embeddings([user_query], embedding_token, "https://models.inference.ai.azure.com")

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