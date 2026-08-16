# import os

# import gradio as gr
# from dotenv import load_dotenv
# from llama_index.core import PromptTemplate
# from llama_index.core import VectorStoreIndex
# from llama_index.core.response_synthesizers import get_response_synthesizer
# from llama_index.core.response_synthesizers import ResponseMode
# from llama_index.embeddings.cohere import CohereEmbedding
# from llama_index.llms.openai import OpenAI
# from llama_index.vector_stores.pinecone import PineconeVectorStore
# from netfree_unstrict_ssl import unstrict_ssl
# from pinecone import Pinecone

# load_dotenv()
# unstrict_ssl()

# PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
# COHERE_API_KEY = os.getenv("COHERE_API_KEY")
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# if not PINECONE_API_KEY:
#     raise ValueError("PINECONE_API_KEY is missing from the environment")
# if not COHERE_API_KEY:
#     raise ValueError("COHERE_API_KEY is missing from the environment")
# if not OPENAI_API_KEY:
#     raise ValueError("OPENAI_API_KEY is missing from the environment")


# TEXT_QA_TEMPLATE = PromptTemplate(
#     """You are a helpful assistant.
#     Answer the user's question using only the context below.
#     If the context does not contain the answer, say that you do not know.

#     Context:
#     {context_str}

#     Question:
#     {query_str}

#     Answer:"""
#     )


# def load_index():
#     pc = Pinecone(api_key=PINECONE_API_KEY)
#     pinecone_index = pc.Index("kiro")

#     vector_store = PineconeVectorStore(
#         pinecone_index=pinecone_index,
#         namespace="agentic-docs",
#     )

#     embed_model = CohereEmbedding(
#         api_key=COHERE_API_KEY,
#         model_name="embed-multilingual-v3.0",
#         input_type="search_query",
#     )

#     return VectorStoreIndex.from_vector_store(
#         vector_store=vector_store,
#         embed_model=embed_model,
#     )

# index = load_index()
# retriever = index.as_retriever(similarity_top_k=5)

# llm = OpenAI(
#     api_key=OPENAI_API_KEY,
#     model="gpt-4o-mini",
#     temperature=0.1,
# )
# response_synthesizer = get_response_synthesizer(
#     llm=llm,
#     text_qa_template=TEXT_QA_TEMPLATE,
#     response_mode=ResponseMode.COMPACT
# )

# def chat(message, history):
#     nodes = retriever.retrieve(message)
#     if not nodes:
#         return "No relevant context found."

#     response = response_synthesizer.synthesize(message, nodes=nodes)
#     return str(response)


# demo = gr.ChatInterface(
#     fn=chat,
#     title="RAG Chat",
#     description="Ask a question about the indexed documents.",
# )


# if __name__ == "__main__":
#     demo.launch()



# import os
# import gradio as gr
# from dotenv import load_dotenv

# load_dotenv()

# from netfree_unstrict_ssl import unstrict_ssl
# unstrict_ssl()

# from pinecone import Pinecone
# from llama_index.core import VectorStoreIndex, PromptTemplate
# from llama_index.vector_stores.pinecone import PineconeVectorStore
# from llama_index.embeddings.cohere import CohereEmbedding
# from llama_index.llms.openai import OpenAI
# from llama_index.core.workflow import (
#     Workflow,
#     step,
#     Event,
#     StartEvent,
#     StopEvent
# )

# PINECONE_API_KEY = os.environ["PINECONE_API_KEY"]
# COHERE_API_KEY = os.getenv("COHERE_API_KEY")
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# # 1. טעינת האינדקס מ-Pinecone
# def load_index():
#     pc = Pinecone(api_key=PINECONE_API_KEY)
#     pinecone_index = pc.Index("kiro")

#     vector_store = PineconeVectorStore(
#         pinecone_index=pinecone_index,
#         namespace="agentic-docs"
#     )

#     embed_model = CohereEmbedding(
#         api_key=COHERE_API_KEY,
#         model_name="embed-multilingual-v3.0",
#         input_type="search_query"
#     )

#     return VectorStoreIndex.from_vector_store(
#         vector_store=vector_store,
#         embed_model=embed_model
#     )

# index = load_index()

# # 2. הגדרת אירועים (Events) בתוך ה-Workflow
# class QueryEvent(Event):
#     query: str

# class RetrieveEvent(Event):
#     query: str
#     nodes: list

# # 3. הגדרת ארכיטקטורת ה-Workflow (Event-Driven)
# class RAGWorkflow(Workflow):
#     def __init__(self, index, **kwargs):
#         super().__init__(**kwargs)
#         self.index = index
#         self.llm = OpenAI(model="gpt-4o-mini", temperature=0)

#     @step
#     async def validate_query(self, ev: StartEvent) -> QueryEvent | StopEvent:
#         user_query = ev.get("query", "").strip()
#         if not user_query:
#             return StopEvent(result="אנא הזיני שאלה תקינה.")
#         return QueryEvent(query=user_query)

#     @step
#     async def retrieve_context(self, ev: QueryEvent) -> RetrieveEvent:
#         retriever = self.index.as_retriever(similarity_top_k=5)
#         nodes = retriever.retrieve(ev.query)
#         return RetrieveEvent(query=ev.query, nodes=nodes)

#     @step
#     async def generate_response(self, ev: RetrieveEvent) -> StopEvent:
#         if not ev.nodes:
#             return StopEvent(result="אני לא יודע (לא נמצא מידע רלוונטי במסמכים).")

#         context_str = "\n\n".join([n.get_content() for n in ev.nodes])

#         qa_prompt = PromptTemplate(
#             "Context information is below.\n"
#             "---------------------\n"
#             "{context_str}\n"
#             "---------------------\n"
#             "Given the context information and not prior knowledge, "
#             "answer the query in the same language it was asked.\n"
#             "Query: {query}\n"
#             "Answer:"
#         )

#         prompt = qa_prompt.format(context_str=context_str, query=ev.query)
#         response = await self.llm.acomplete(prompt)
#         return StopEvent(result=str(response))

# # יצירת מופע של ה-Workflow
# rag_workflow = RAGWorkflow(index=index, timeout=30)

# # 4. פונקציית מעטפת עבור ממשק Gradio
# async def chat_function(message, history):
#     result = await rag_workflow.run(query=message)
#     return str(result)

# # 5. הרצת ממשק Gradio
# demo = gr.ChatInterface(
#     fn=chat_function,
#     title="Agentic Coding Documentation RAG (Event-Driven Workflow)",
#     description="שאלי שאלות על תיעוד Kiro ו-Cursor במסגרת ארכיטקטורת Workflow מבוססת אירועים."
# )

# if __name__ == "__main__":
#     demo.queue().launch()







import os
import gradio as gr
from dotenv import load_dotenv
from typing import List, Optional
from pydantic import BaseModel, Field

load_dotenv()

from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()

from pinecone import Pinecone
from llama_index.core import VectorStoreIndex, PromptTemplate
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.openai import OpenAI
from llama_index.core.workflow import (
    Workflow,
    step,
    Event,
    StartEvent,
    StopEvent
)

PINECONE_API_KEY = os.environ["PINECONE_API_KEY"]
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# 1. טעינת אינדקס מ-Pinecone
def load_index():
    pc = Pinecone(api_key=PINECONE_API_KEY)
    pinecone_index = pc.Index("kiro")

    vector_store = PineconeVectorStore(
        pinecone_index=pinecone_index,
        namespace="agentic-docs"
    )

    embed_model = CohereEmbedding(
        api_key=COHERE_API_KEY,
        model_name="embed-multilingual-v3.0",
        input_type="search_query"
    )

    return VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        embed_model=embed_model
    )

index = load_index()

# 2. הגדרת Pydantic Model לחילוץ נתונים מובנה (Data Extraction)
class DatabaseChangeInfo(BaseModel):
    has_recent_changes: bool = Field(
        default=False, 
        description="האם מצוינים שינויים בחודש האחרון ב-DB"
    )
    added_fields: List[str] = Field(
        default_factory=list, 
        description="רשימת שדות שנוספו"
    )
    removed_fields: List[str] = Field(
        default_factory=list, 
        description="רשימת שדות שהוסרו"
    )
    details: Optional[str] = Field(
        default="לא מופיע פירוט על שינויים במסמכים.", 
        description="סיכום תמציתי על השינויים או המבנה הקיים"
    )

# 3. הגדרת אירועים (Events)
class QueryEvent(Event):
    query: str

class RAGRouteEvent(Event):
    query: str

class ExtractionRouteEvent(Event):
    query: str

class RetrieveEvent(Event):
    query: str
    nodes: list

# 4. ארכיטקטורת Workflow מתקדמת (Router + Data Extraction)
class AdvancedAgenticWorkflow(Workflow):
    def __init__(self, index, **kwargs):
        super().__init__(**kwargs)
        self.index = index
        self.llm = OpenAI(model="gpt-4o-mini", temperature=0)

    @step
    async def validate_query(self, ev: StartEvent) -> QueryEvent | StopEvent:
        user_query = ev.get("query", "").strip()
        if not user_query:
            return StopEvent(result="אנא הזיני שאלה תקינה.")
        return QueryEvent(query=user_query)

    @step
    async def route_query(self, ev: QueryEvent) -> RAGRouteEvent | ExtractionRouteEvent:
        """Router: סיווג השאלה למסלול חילוץ מובנה או למסלול RAG רגיל"""
        keywords_extraction = ["db", "database", "טבלאות", "שדות", "מבנה", "שינוי", "מסד נתונים"]
        
        if any(kw in ev.query.lower() for kw in keywords_extraction):
            return ExtractionRouteEvent(query=ev.query)
        return RAGRouteEvent(query=ev.query)

    @step
    async def process_extraction_route(self, ev: ExtractionRouteEvent) -> StopEvent:
        """מסלול Data Extraction מובנה ומוגן מנפילות"""
        retriever = self.index.as_retriever(similarity_top_k=5)
        nodes = retriever.retrieve(ev.query)
        context_str = "\n\n".join([n.get_content() for n in nodes])

        extraction_prompt = PromptTemplate(
            "Context information is below.\n"
            "---------------------\n"
            "{context_str}\n"
            "---------------------\n"
            "Extract database change information for the following query: {query}"
        )

        try:
            # שימוש ב-astructured_predict המובנה ב-LlamaIndex
            extracted: DatabaseChangeInfo = await self.llm.astructured_predict(
                DatabaseChangeInfo,
                prompt=extraction_prompt,
                context_str=context_str,
                query=ev.query
            )
            
            response_text = f"**[מסלול Data Extraction מובנה]**\n\n"
            response_text += f"• **שינויים לאחרונה:** {'כן' if extracted.has_recent_changes else 'לא מצוין/אין'}\n"
            response_text += f"• **שדות שנוספו:** {', '.join(extracted.added_fields) if extracted.added_fields else 'ללא'}\n"
            response_text += f"• **שדות שהוסרו:** {', '.join(extracted.removed_fields) if extracted.removed_fields else 'ללא'}\n"
            details_text = extracted.details if extracted.details else "לא מופיע פירוט במסמכים."
            response_text += f"• **סיכום:** {details_text}"

        except Exception as e:
            # הגנה מפני נפילה במידה וארעה שגיאת פענוח
            response_text = (
                "**[מסלול Data Extraction מובנה]**\n\n"
                "• **שגיאה בחילוץ הנתונים:** לא ניתן היה לחלץ מבנה מובנה מהמידע הקיים.\n"
                "• **סיבה:** במסמכים לא מופיעים פרטים מפורטים על שינויי טבלאות/שדות."
            )

        return StopEvent(result=response_text)

    @step
    async def process_rag_route(self, ev: RAGRouteEvent) -> RetrieveEvent:
        """מסלול RAG רגיל"""
        retriever = self.index.as_retriever(similarity_top_k=5)
        nodes = retriever.retrieve(ev.query)
        return RetrieveEvent(query=ev.query, nodes=nodes)

    @step
    async def generate_response(self, ev: RetrieveEvent) -> StopEvent:
        if not ev.nodes:
            return StopEvent(result="אני לא יודע (לא נמצא מידע רלוונטי במסמכים).")

        context_str = "\n\n".join([n.get_content() for n in ev.nodes])

        qa_prompt = PromptTemplate(
            "Context information is below.\n"
            "---------------------\n"
            "{context_str}\n"
            "---------------------\n"
            "Given the context information and not prior knowledge, "
            "answer the query in the same language it was asked.\n"
            "Query: {query}\n"
            "Answer:"
        )

        prompt = qa_prompt.format(context_str=context_str, query=ev.query)
        response = await self.llm.acomplete(prompt)
        return StopEvent(result=str(response))

# יצירת מופע ה-Workflow
agent_workflow = AdvancedAgenticWorkflow(index=index, timeout=30)

async def chat_function(message, history):
    result = await agent_workflow.run(query=message)
    return str(result)

demo = gr.ChatInterface(
    fn=chat_function,
    title="Agentic Coding Documentation RAG (Step C - Router & Extraction)",
    description="מערכת RAG הכוללת Routing וחילוץ נתונים מובנה באמצעות Pydantic."
)

if __name__ == "__main__":
    demo.queue().launch()