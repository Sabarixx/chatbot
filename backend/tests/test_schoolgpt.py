import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import config  # noqa: E402


def _load_chat_router_isolated():
    """Import api.chat with heavy LLM/vector dependencies stubbed for unit testing."""
    stubs = [
        "langchain_groq",
        "langchain_classic",
        "langchain_classic.chains",
        "langchain_classic.memory",
        "langchain_core",
        "langchain_core.retrievers",
        "langchain_core.documents",
        "langchain_core.prompts",
        "langchain_core.output_parsers",
        "ingestion",
        "ingestion.embedder",
        "llm",
        "llm.groq_client",
    ]
    saved = {name: sys.modules.get(name) for name in stubs}
    try:
        for name in stubs:
            mod = ModuleType(name)
            mod.ChatGroq = MagicMock()
            mod.ConversationalRetrievalChain = MagicMock()
            mod.ConversationBufferMemory = MagicMock()
            mod.BaseRetriever = object
            mod.Document = object
            mod.PromptTemplate = MagicMock()
            mod.StrOutputParser = MagicMock()
            mod.ChatPromptTemplate = MagicMock()
            mod.search_academic = MagicMock(return_value=[])
            mod.search_school = MagicMock(return_value=[])
            mod.get_collection_stats = MagicMock(return_value={})
            mod.answer_academic_question = MagicMock(return_value=("", []))
            mod.answer_school_question = MagicMock(return_value=("", []))
            mod.ACADEMIC_SYSTEM_PROMPT = ""
            mod.SCHOOL_SYSTEM_PROMPT = ""
            sys.modules[name] = mod

        import importlib
        import api.chat as chat_mod
        importlib.reload(chat_mod)
        return chat_mod
    finally:
        for name, orig in saved.items():
            if orig is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = orig


def test_config_collections_defined():
    assert config.ACADEMIC_COLLECTION == "cbse_textbooks"
    assert config.SCHOOL_COLLECTION == "school_intelligence"
    assert config.EMBEDDING_MODEL == "all-MiniLM-L6-v2"


def test_detect_mode_routes_academic_queries():
    chat_mod = _load_chat_router_isolated()
    assert chat_mod.detect_mode("Explain the process of photosynthesis in biology") == "academic"
    assert chat_mod.detect_mode("What is Newton's second law formula?") == "academic"


def test_detect_mode_routes_school_queries():
    chat_mod = _load_chat_router_isolated()
    assert chat_mod.detect_mode("How many students scored above average marks in school?") == "school"
    assert chat_mod.detect_mode("Check bus transport fees and admission schedule") == "school"
