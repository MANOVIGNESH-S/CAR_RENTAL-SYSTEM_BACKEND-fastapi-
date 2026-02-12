from langchain.tools import tool
from app.ai.rag import get_retriever


@tool
def company_knowledge_base(query: str) -> str:
    """Searches company knowledge base including:
    - rental rules and policies
    - age limits and requirements
    - insurance and cancellation
    - car problems and solutions
    - troubleshooting and safety tips
    """
    
    retriever = get_retriever()
    try:
        docs = retriever.invoke(query)
        return "\n\n".join([doc.page_content for doc in docs[:3]])
    except Exception as e:
        return str(e)