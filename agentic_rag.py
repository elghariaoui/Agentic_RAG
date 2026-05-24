from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from dotenv.ipython import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_core.tools import create_retriever_tool

# Load environment variables from .env file
load_dotenv(override=True)

chunks = [
    "Je m'appelle Mohamed, je suis un employé de l'entreprise depuis 5 ans et mon salaire est de 14000 euros.",
    "J'ai travaillé sur plusieurs projets importants et j'ai acquis une grande expérience dans mon domaine.",
    "Je suis également très motivé pour continuer à apprendre et à évoluer dans ma carrière.",
    "Je maitrise plusieurs compétences techniques et je suis capable de travailler efficacement en équipe.",
    "Je connais les langages de programmation Python, Java et C++, et j'ai une bonne compréhension des bases de données et des systèmes de gestion de contenu.",
    "Je suis disponible pour discuter de toute opportunité de développement professionnel ou de tout projet sur lequel je pourrais contribuer."

]

embeddings_model = OpenAIEmbeddings(model="text-embedding-3-small", dimensions=1024)
vectorstore = Chroma.from_texts(
    texts=chunks,
    embedding=embeddings_model,
    collection_name="my_info")


retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# Create a retriever tool using the create_retriever_tool function
retriever_tool = create_retriever_tool(
    retriever=retriever,
    name="info_retriever",
    description="Retrieve information about me."
)

@tool
def get_employee_info(name: str):
    """Fetch employee information based on the provided name."""
    print(f"get_employee_info invoked : Fetching information for employee: {name}")
    return {"name": name, "salary": 14000, "seniority": 5}



@tool
def send_email(email: str, subject: str, body: str):
    """Send an email with the specified subject and body to the given email address."""
    print(f"send_email invoked : Sending email to {email} with subject '{subject}' and body '{body}'")
    return f"Email sent to {email} with subject '{subject}' and body '{body}'"

# Initialize the language model
llm = ChatOpenAI(model="gpt-4o", temperature=0)
# Create the agent with the specified tools
agent = create_agent(
    model=llm,
    tools=[get_employee_info, send_email, retriever_tool],
    system_prompt="Ansewer questions using the provided tools."
)

# Example usage
resp = agent.invoke(input={
    "messages": [
        HumanMessage(content="Quel est le salaire de Mohamed?")
    ]})


print(resp["messages"][-1].content)