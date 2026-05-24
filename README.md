**Agentic RAG**

- **Description:** Projet RAG (Retrieval-Augmented Generation) basé sur LangChain et LangGraph pour expérimentations d'agents IA.

**Prérequis :**
- **Python:** version 3.13 ou supérieure
- **Environnement virtuel** recommandé

**Installation (locale)**
- 1) Créer et activer un environnement virtuel :

	 - Windows PowerShell:

		 ```powershell
		 python -m venv .venv
		 (Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; .\.venv\Scripts\Activate.ps1
		 ```

- 2) Installer le paquet du projet (utilise `pyproject.toml`) :

	```powershell
	pip install -e .
	```

- 3) Installer la CLI LangGraph (option in-memory recommandée) :

	```powershell
	pip install "langgraph-cli[inmem]"
	```

**Lancer le développement**
- Avec l'environnement activé, démarrez la dev UI / le serveur LangGraph :

	```powershell
	langgraph dev
	```

**Exécution du projet**
- Point d'entrée principal : [main.py](main.py)
- Script utilitaire / logique : [agentic_rag.py](agentic_rag.py)
- Configuration LangGraph : [langgraph.json](langgraph.json)

**Structure du dépôt**
- [agentic_rag.py](agentic_rag.py) : logique principale de RAG/agent
- [main.py](main.py) : point d'exécution
- [langgraph.json](langgraph.json) : configuration LangGraph
- [pyproject.toml](pyproject.toml) : dépendances et métadonnées du projet
- [README.md](README.md) : documentation (ce fichier)

**Conseils / Dépannage**
- Si `langgraph` n'est pas reconnu, vérifiez que l'environnement virtuel est activé et que `langgraph-cli` est installé dans cet environnement.
- Pour exécuter les installations depuis `pyproject.toml`, utilisez `pip install -e .` depuis la racine du projet.

Si vous voulez, j'ajoute une section "Configuration des clés" ou des exemples d'utilisation de `agentic_rag.py`.

**RAF (Flux de Retrieval & Agent)**
- **But :** centraliser la recherche documentaire (retrieval) puis laisser un agent utiliser les résultats pour générer des réponses enrichies.
- **Étapes clés :**
	- Ingestion des documents → découpage en chunks → calcul d'embeddings → indexation dans une vector store
	- Requête utilisateur → récupération des chunks pertinents (retrieval) → passage au modèle/agent pour synthèse ou action

**Découpage en chunks**
- **Pourquoi :** les documents longs doivent être découpés pour obtenir des embeddings cohérents et améliorer la pertinence au niveau local.
- **Paramètres recommandés :**
	- Taille de chunk : ~500 à 1000 tokens (ou 200-1000 mots selon le cas d'usage)
	- Recouvrement (overlap) : 50–200 tokens pour préserver le contexte entre chunks
- **Exemple (conceptuel)** :

```python
# pseudo-code
def chunk_document(text, chunk_size=800, overlap=200):
		# découper en segments avec recouvrement
		return chunks
```

**Retrieval (récupération)**
- **Vector store :** utilisez `chromadb` (déjà en dépendances) ou autre (FAISS, Milvus) pour stocker les embeddings.
- **Embeddings :** calculez avec votre modèle d'embeddings préféré (OpenAI, HuggingFace, etc.).
- **Requête :** fournir le prompt + les chunks récupérés au LLM/agent pour la génération.

**Tools (outils utilisés par l'agent)**
- `langchain`, `langchain-community` : orchestration des chaînes, agents et outils
- `chromadb` : stockage vectoriel local (embeddings + métadonnées)
- `langgraph-cli` / `langgraph` : interface visuelle et orchestration des composants LangGraph
- `langchain-openai` ou autres adaptateurs API d'embed/LLM

**Utilisation de l'agent**
- `agentic_rag.py` contient la logique agent + retrieval. Exemples d'usage :

1) Préparer l'environnement (voir section Installation)

2) Indexer vos documents (exemple conceptuel) :

```python
# ex: charger docs -> chunker -> embeddings -> chroma.add()
from agentic_rag import index_documents
index_documents("./docs")
```

3) Lancer l'agent pour interroger la base :

```python
from agentic_rag import run_agent
run_agent("Quelle est la procédure pour X ?")
```

**Configuration des clés / variables d'environnement**
- Définissez les clés nécessaires (ex: `OPENAI_API_KEY`, autres adaptateurs) dans votre shell ou un fichier `.env` et chargez-les avec `python-dotenv` si utilisé.

**Notes de dépannage rapide**
- Si la récupération renvoie des résultats non pertinents : ajustez la taille des chunks, l'overlap ou changez d'algorithme d'embeddings.
- Sur les problèmes de performances, vérifiez la vector store (index rebuild) et la taille des embeddings/requests.

---

Si vous voulez, j'ajoute maintenant :
- exemples concrets (scripts) pour `index_documents` et `run_agent`, ou
- une section `Configuration avancée` montrant la création d'un pipeline LangChain complet.

**LangSmith (suivi et débogage des runs)**
- **Rôle :** LangSmith permet de tracer les runs, prompts, réponses, appels d'outils et échanges de l'agent pour faciliter le debug et l'analyse des performances.
- **Activation :** définissez `LANGSMITH_API_KEY` dans votre fichier `.env` (ex : `LANGSMITH_API_KEY=...`). Le projet utilise déjà cette variable si vous activez les callbacks/trackers LangSmith dans votre pipeline.
- **Usages courants :** visualiser l'historique des prompts, inspecter les appels aux tools, comparer différentes stratégies de prompt ou d'embeddings.

**Clarification : RAG dans ce projet**
- Ici, le RAG est réalisé via un agent qui s'appuie sur des tools. Le comportement général :
	1. L'utilisateur pose une question à l'agent.
	2. L'agent décide d'utiliser un `retriever` (tool) pour interroger la base vectorielle (Chroma) et obtenir les chunks pertinents.
	3. Les chunks récupérés servent de contexte (context window) au LLM lorsque l'agent construit son prompt final.
	4. L'agent peut ensuite appeler d'autres tools (ex : `get_employee_info`, `send_email`) pour effectuer des actions ou enrichir la réponse.

- **Flux conceptuel :**

	- Input utilisateur → Agent
	- Agent → Retriever tool → Vector DB (Chroma) → retreive chunks
	- Agent construit prompt = prompt_system + retrieved_chunks + user_question
	- LLM génère réponse → Agent retourne la réponse ou appelle d'autres tools

- **Remarque :** conservez la séparation responsabilités : la vector store ne génère pas de texte, elle fournit seulement le contexte; l'agent/LLM effectue la synthèse et les actions.


