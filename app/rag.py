from pathlib import Path  # file path
from threading import Lock  # ek samaye ek kaam mate
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex  # read ane index
from llama_index.core.node_parser import SentenceSplitter  # chunk karva
from llama_index.embeddings.huggingface import HuggingFaceEmbedding  # embedding model
from llama_index.vector_stores.postgres import PGVectorStore  # pgvector
from app.config import DB  # database settings

embed_model = HuggingFaceEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)  # text mathi numbers
store = PGVectorStore.from_params(
    **DB, table_name="documents_pro", embed_dim=384
)  # database jodo
index = VectorStoreIndex.from_vector_store(  # index banavo
    store,  # kya save karvu
    embed_model=embed_model,  # kayu model
    transformations=[SentenceSplitter(chunk_size=512, chunk_overlap=50)],  # chunk size
)
lock = Lock()  # lock banavo


def ingest_file(path: Path) -> int:  # file load karva nu function
    documents = SimpleDirectoryReader(
        input_files=[str(path)]
    ).load_data()  # file vaancho
    documents = [d for d in documents if d.text.strip()]  # khali page kadho
    with lock:  # bijo upload raah jue
        for number, document in enumerate(documents):  # darek bhaag
            document.id_ = f"{path.name}:{number}"  # fixed id
            index.delete_ref_doc(document.id_)  # juni copy kadho
            index.insert(document)  # chunk, embed, save
    return len(documents)  # ketla bhaag thaya


def search(query: str, top_k: int) -> list[dict]:  # search nu function
    results = index.as_retriever(similarity_top_k=top_k).retrieve(query)  # top-K shodho
    return [  # list pachhi aapo
        {
            "text": r.node.get_content(),
            "score": r.score,  # lakhan ane score
            "file": r.node.metadata.get("file_name"),
        }  # file nu naam
        for r in results  # darek result mate
    ]
