def readme():
    return "这是一个我作为学习RAG基础的验收小项目" \
    "就是写一个很简单的RAG系统，输入一个PDF文件，输出一个可以回答PDF内容问题的系统" 

# 模型搭建
import os
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
model = ChatOpenAI(
    model = "glm-5.1",
    api_key = os.environ['ZHIPUAI_API_KEY'],
    base_url = "https://open.bigmodel.cn/api/paas/v4/",
)

# # 首先验证没有RAG系统的时候的agent不行
# agent = create_agent(
#     model = model,
#     tools = [],
#     system_prompt = "你是一个人工智能助手，协助用户回答问题。"
# )
# query = "北京大学2026年从别的院系转入计算机图灵班的报名条件是什么？"
# res = agent.invoke(
#     {
#         "messages": [
#             {"role": "user", "content": query}
#         ]
#     }
# )
# for content in res['messages']:
#     content.pretty_print()
# # 回答小结：
# # 模型只能获得训练时公开的知识，无法获得2024年之后的知识，所以无法回答这个问题  


# 然后实现一个简单的RAG系统，使用PDF文件作为知识库
# 具体步骤：PDF 文档加载 -> 文本分割 -> 向量化 -> 检索工具 -> 构建RAG agent -> 回答问题
# 1. PDF 文档加载
from langchain_community.document_loaders import PyPDFLoader
file_path = "D:\\桌面\\202604170831108580.pdf"
loader = PyPDFLoader(file_path)
docs = loader.load()
print(f"文档总页数: {len(docs)}") # 48 

# 2. 文本分割
from langchain_text_splitters import RecursiveCharacterTextSplitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size = 1000,
    chunk_overlap = 200,
    add_start_index = True
)
all_splits = text_splitter.split_documents(docs)
print(f"文本分割后块数: {len(all_splits)}") # 59

# 3. 向量化
# 首相先搭建一个向量数据库，同时进行持久化处理
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
# 向量化函数 2048维的向量，使用OpenAI的embedding-3模型
embedding = OpenAIEmbeddings(
    model = "embedding-3",
    api_key = os.environ['ZHIPUAI_API_KEY'],
    base_url = "https://open.bigmodel.cn/api/paas/v4/",
)
persist_directory = "D:\\桌面\\pdf_vector_db"
# 构建向量数据库，并指定持久化目录，这样向量数据就会保存在本地磁盘上，方便后续使用和管理
vector_store = Chroma(
    embedding_function=embedding,
    persist_directory=persist_directory
)
# 将文本块丢进向量数据库进行向量化处理和存储
document_idx = vector_store.add_documents(all_splits)
# 好的，到此为止，我们的向量数据库就构建完成了

# 4. 检索工具
from langchain.tools import tool
@tool("pdf_retriever", response_format="content_and_artifact")
def pdf_retriever(query: str) -> str:
    """数据检索工具，根据用户的输入问题，从向量数据库中检索相关的数据进行返回"""
    retrieved_docs = vector_store.similarity_search(query, k = 2)
    content = "\n\n".join(
        (f"文本元数据：{doc.metadata}\n文本内容：{doc.page_content}") 
        for doc in retrieved_docs
    )
    return content, retrieved_docs

# 5. 构建RAG agent
agent = create_agent(
    model = model,
    tools = [pdf_retriever],
    system_prompt = "你是一个查询PDF文档内容的人工智能助手" \
    "当用户提出问题时，你要根据问题调用pdf_retriever工具从PDF文档中检索相关内容，" \
    "并结合检索到的内容来回答用户的问题" \
    "请注意，pdf_retriever工具会返回两个部分：content和artifacts，其中content是检索到的文本内容，artifacts是包含文本元数据的对象列表。" \
    "省略任何说明性的文字，直接给出最终的答案" \
    "回答要尽量简洁明了，但不要遗漏关键点"  
)

# 6. 回答问题
print("=" * 50)
query = "北京大学2026年从别的院系转入计算机图灵班的报名条件和报名方式是什么？"
print(f"用户问题：{query}")
print("=" * 50)
print("模型回答：")
for step in agent.stream({
    "messages": [
        {"role": "user", "content": query}
    ]
},
    stream_mode = "updates",
    version = "v2",
):
    if step['type'] == "updates":
        for type, messages in step['data'].items():
            messages['messages'][-1].pretty_print()