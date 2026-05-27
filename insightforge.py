from dotenv import load_dotenv
load_dotenv()

import os
import pickle
import pandas as pd
import numpy as np

# ---------------------------------------------------
# LangChain Imports
# ---------------------------------------------------

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import LanceDB

from langchain_groq import ChatGroq

from langchain_classic.chains import RetrievalQA
from langchain_classic.chains.llm import LLMChain
from langchain_classic.agents import initialize_agent, Tool
from langchain_classic.chains.sequential import SequentialChain

from langchain_core.prompts import PromptTemplate

from langchain_classic.memory import ConversationBufferMemory

from tools import (
    advanced_summary,
    advanced_summary_tool,
    plot_product_category_sales,
    plot_sales_trend,
    plot_regional_sales,
    plot_customer_segmentation
)


# ---------------------------------------------------
# Load Environment Variables
# ---------------------------------------------------

groq_key = os.getenv("GROQ_API_KEY")

if not groq_key:
    raise ValueError("GROQ_API_KEY missing in .env file")

print("GROQ API Key Loaded Successfully")

# ---------------------------------------------------
# Initialize LLM
# ---------------------------------------------------

llm = ChatGroq(
    temperature=0.3,
    model="llama-3.3-70b-versatile",
    api_key=groq_key
)

print("LLM Initialized")

# ===================================================
# PART 1 : STRUCTURED DATA ANALYSIS (CSV)
# ===================================================

print("\nLoading Sales Dataset...")

df = pd.read_csv("sales_data.csv")

print(df.head())

# ---------------------------------------------------
# Generate Advanced Data Summary
# ---------------------------------------------------

def generate_advanced_data_summary(df):

    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.to_period('M')

    total_sales = df['Sales'].sum()
    avg_sale = df['Sales'].mean()
    median_sale = df['Sales'].median()
    sales_std = df['Sales'].std()

    monthly_sales = df.groupby('Month', observed=False)['Sales'].sum()

    best_month = monthly_sales.idxmax()
    worst_month = monthly_sales.idxmin()

    product_stats = df.groupby(
        'Product',
        observed=False
    )['Sales'].agg(['sum', 'count'])

    top_product = product_stats['sum'].idxmax()
    most_freq_product = product_stats['count'].idxmax()

    region_sales = df.groupby(
        'Region',
        observed=False
    )['Sales'].sum()

    best_region = region_sales.idxmax()
    worst_region = region_sales.idxmin()

    age_bins = [0, 25, 35, 45, 55, 100]

    age_labels = [
        '18-25',
        '26-35',
        '36-45',
        '46-55',
        '55+'
    ]

    df['Age_Group'] = pd.cut(
        df['Customer_Age'],
        bins=age_bins,
        labels=age_labels,
        right=False
    )

    best_age_group = df.groupby(
        'Age_Group',
        observed=False
    )['Sales'].mean().idxmax()

    gender_sales = df.groupby(
        'Customer_Gender',
        observed=False
    )['Sales'].mean()

    summary = f"""
Advanced Sales Data Summary

Total Sales: ${total_sales:,.2f}

Average Sale: ${avg_sale:.2f}

Median Sale: ${median_sale:.2f}

Sales Standard Deviation: ${sales_std:.2f}

Best Month: {best_month}

Worst Month: {worst_month}

Top Revenue Product: {top_product}

Most Frequently Sold Product: {most_freq_product}

Best Region: {best_region}

Worst Region: {worst_region}

Average Customer Satisfaction:
{df.Customer_Satisfaction.mean():.2f}

Best Age Group:
{best_age_group}

Average Sale by Gender:
Male ${gender_sales["Male"]:.2f}
Female ${gender_sales["Female"]:.2f}
"""

    return summary


advanced_summary = generate_advanced_data_summary(df)

print("\nAdvanced Summary Generated\n")

print(advanced_summary)

# ===================================================
# PART 2 : PDF KNOWLEDGE BASE (RAG)
# ===================================================

print("\nLoading PDF Documents...")

pdf_folder = "PDF Folder"

documents = []

for file in os.listdir(pdf_folder):

    if file.endswith(".pdf"):

        pdf_path = os.path.join(pdf_folder, file)

        print(f"Loading: {file}")

        loader = PyPDFLoader(pdf_path)

        documents.extend(loader.load())

print(f"\nTotal PDF Pages Loaded: {len(documents)}")

# ---------------------------------------------------
# Chunk Documents
# ---------------------------------------------------

print("\nSplitting Documents into Chunks...")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

texts = splitter.split_documents(documents)

print(f"Total Chunks Created: {len(texts)}")

# Optional cache

with open("processed_texts.pkl", "wb") as f:
    pickle.dump(texts, f)

print("Chunks cached successfully")

# ---------------------------------------------------
# Embeddings
# ---------------------------------------------------

print("\nLoading Embedding Model...")

embeddings = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

print("Embedding Model Loaded")

# ---------------------------------------------------
# Vector Database
# ---------------------------------------------------

print("\nCreating Lance Vector Database...")

vectorstore = LanceDB.from_documents(
    documents=texts,
    embedding=embeddings,
    uri="/tmp/lancedb"
)

print("Vector Database Created")

# ---------------------------------------------------
# Retriever
# ---------------------------------------------------

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)

print("Retriever Ready")

# ---------------------------------------------------
# Retrieval QA Chain
# ---------------------------------------------------

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=retriever,
    chain_type="stuff",
    return_source_documents=True
)

print("RetrievalQA Chain Ready")

# =========================================================
# BUSINESS ANALYSIS CHAIN
# =========================================================

analysis_prompt = PromptTemplate(
    input_variables=[
        "advanced_summary",
        "question"
    ],
    template="""
You are an expert AI business analyst.

Analyze the business data below carefully.

Business Summary:
{advanced_summary}

Question:
{question}

Provide:
1. Key insights
2. Root causes
3. Business risks
4. Recommendations
5. Strategic opportunities
"""
)

analysis_chain = LLMChain(
    llm=llm,
    prompt=analysis_prompt
)

print("Business analysis chain initialized")

# =========================================================
# BUSINESS TOOL
# =========================================================

def business_insight_tool(question):

    response = analysis_chain.run(
        advanced_summary=advanced_summary,
        question=question
    )

    return response


# =========================================================
# PDF RAG TOOL
# =========================================================

def pdf_rag_tool(question):

    response = qa_chain.invoke({
        "query": question
    })

    return response["result"]

# =========================================================
# TOOL DEFINITIONS
# =========================================================

tools = [

    # =====================================================
    # BUSINESS INSIGHT TOOL
    # =====================================================

    Tool(
    name="BusinessInsights",
    func=business_insight_tool,
    description="""
Useful First for:
- sales analytics
- KPI analysis
- trends
- recommendations
- business performance
- customer segmentation
- regional analysis
"""
),

    # =====================================================
    # PDF KNOWLEDGE BASE TOOL
    # =====================================================

    Tool(
    name="PDFKnowledgeBase",
    func=pdf_rag_tool,
    description="""
Useful First for:
- business intelligence concepts
- theoretical concepts
- business approaches
- PDF question answering
- academic concepts
- internal documents
- policies
- company knowledge
- definitions from uploaded PDFs
"""
),
    

    # =====================================================
    # VISUALIZATION TOOLS
    # =====================================================

    Tool(
        name="ProductCategorySalesPlot",
        func=lambda x: plot_product_category_sales(),
        description="""
Generates a plot of sales distribution
by product category.
"""
    ),

    Tool(
        name="SalesTrendPlot",
        func=lambda x: plot_sales_trend(),
        description="""
Generates a sales trend visualization.
"""
    ),

    Tool(
        name="RegionalSalesPlot",
        func=lambda x: plot_regional_sales(),
        description="""
Generates a regional sales comparison plot.
"""
    ),

    Tool(
        name="CustomerSegmentationPlot",
        func=lambda x: plot_customer_segmentation(),
        description="""
Generates a customer segmentation chart.
"""
    ),

    # =====================================================
    # ADVANCED SUMMARY TOOL
    # =====================================================

    Tool(
        name="AdvancedSummary",
        func=lambda x: advanced_summary,
        description="""
Provides advanced business summary
including KPIs and statistics.
"""
    ),
    
Tool(
    name="AdvancedBusinessAnalytics",
    func=advanced_summary_tool,
    description="""
Useful for:
- year-wise sales analysis
- monthly sales
- regional analysis
- product analysis
- customer segmentation
- KPIs
- statistics
- business metrics
- sales trends
- performance analysis
"""
)
]

print("All tools initialized successfully")


# =========================================================
# MEMORY
# =========================================================

memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

print("Conversation memory initialized")

# =========================================================
# AGENT
# =========================================================

agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent="zero-shot-react-description",
    memory=memory,
    verbose=True,
    handle_parsing_errors=True
)

print("AI Agent initialized successfully")

def ask_insightforge(question):

    response = agent.run(question)

    return response


# =========================================================
# TESTING
# =========================================================

if __name__ == "__main__":

    print("\n===================================")
    print("INSIGHTFORGE AI ASSISTANT READY")
    print("===================================\n")

    while True:

        user_question = input("\nAsk a question (or type exit): ")

        if user_question.lower() == "exit":
            break

        response = ask_insightforge(user_question)

        print("\n===================================")
        print("AI RESPONSE")
        print("===================================\n")

        print(response)

