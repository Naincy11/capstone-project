import streamlit as st
import os

from insightforge import ask_insightforge

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="InsightForge AI Assistant",
    page_icon="📊",
    layout="wide"
)

# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# =========================================================
# TITLE
# =========================================================

st.title("📊 InsightForge AI Assistant")

st.markdown("""
AI-powered Business Intelligence Assistant with:

- RAG-based PDF Question Answering
- Business Analytics
- Data Visualizations
- Conversational Memory
- Intelligent Tool Selection
""")

# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose Section",
    [
        "Chat Assistant",
        "Visualizations"
    ]
)

# =========================================================
# CHAT ASSISTANT
# =========================================================

if page == "Chat Assistant":

    st.header("💬 AI Business Chatbot")

    # -----------------------------------------------------
    # DISPLAY CHAT HISTORY
    # -----------------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # -----------------------------------------------------
    # USER INPUT
    # -----------------------------------------------------

    user_prompt = st.chat_input(
        "Ask a business or PDF-related question..."
    )

    if user_prompt:

        # USER MESSAGE

        st.session_state.messages.append({
            "role": "user",
            "content": user_prompt
        })

        with st.chat_message("user"):

            st.markdown(user_prompt)

        # AI RESPONSE

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    response = ask_insightforge(user_prompt)

                    st.markdown(response)

                    # SAVE RESPONSE

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response
                    })

                except Exception as e:

                    st.error(f"Error: {str(e)}")

# =========================================================
# VISUALIZATIONS PAGE
# =========================================================

elif page == "Visualizations":

    st.header("📈 Business Visualizations")

    visualization_files = {

        "Sales Trend":
        "visualizations/sales_trend.png",

        "Product Category Sales":
        "visualizations/product_category_sales.png",

        "Regional Sales":
        "visualizations/regional_sales.png",

        "Customer Segmentation":
        "visualizations/customer_segmentation.png"
    }

    for title, path in visualization_files.items():

        st.subheader(title)

        if os.path.exists(path):

            st.image(path, use_container_width=True)

        else:

            st.warning(
                f"{title} visualization not generated yet."
            )

# =========================================================
# FOOTER
# =========================================================

st.sidebar.markdown("---")

st.sidebar.info(
    "InsightForge Capstone Project\n\n"
    "Built using LangChain + RAG + Streamlit"
)