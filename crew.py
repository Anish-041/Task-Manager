import os
import time
import json
import redis
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)
from dotenv import load_dotenv
load_dotenv()
# print("KEY:", os.getenv("GEMINI_API_KEY"))

# api_key = os.getenv("GEMINI_API_KEY")
# print("Loaded GEMINI_API_KEY:", api_key)          # Should print the full key
# print("Key length:", len(api_key) if api_key else "None/Empty")
# print("Is key set?", bool(api_key))

# if not api_key:
#     raise ValueError("GEMINI_API_KEY is None or empty - check .env file and VS Code settings")


# from langchain_ollama import ChatOllama
# Optional: more debug output from CrewAI internals
# logging.getLogger("crewai").setLevel(logging.DEBUG)
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="app.log",
    filemode="a"
)

logger = logging.getLogger(__name__)
# logging.getLogger("litellm").setLevel(logging.DEBUG)  # uncomment if you want even more LLM call details

def retry_llm_call(func, retries=3, delay=2):
    for attempt in range(retries):
        try:
            return func()
        except Exception as e:
            logger.error(f"Attempt {attempt+1} failed: {e}")
            time.sleep(delay)
    raise Exception("All retries failed")


def get_cached_response(query):
    data = redis_client.get(query)
    if data:
        return json.loads(data)["response"]
    return None

def set_cached_response(query , response):
    redis_client.setex(query, 3600, json.dumps({"response": response})) # Expires in 1 hour


from crewai import Agent, Task, Crew, LLM
from tools import save_task_report, list_saved_tasks
from memory import add_to_memory, query_memory

# ────────────────────────────────────────────────
# Critical fix: CrewAI / LiteLLM requires this dummy key even for local models
# Many 2025–2026 users report "NA" or "sk-no-key-required" works best
# ────────────────────────────────────────────────
# os.environ["GEMINI_API_KEY"] = "NA"  # dummy key – keep this

llm = LLM(
    model="gemini/gemini-2.5-flash",          # ← change here (recommended)
    # or "gemini/gemini-2.5-flash-lite"
    # or "gemini/gemini-2.5-pro"
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.7,
)

ollama_llm = LLM(
    model="ollama/phi3:mini",
    base_url="http://localhost:11434",
    temperature=0.7,
)

def get_llm():
    try:
        logger.info("Trying Gemini...")
        retry_llm_call(lambda: llm.call("Hello"))  # test call
        return llm
    except Exception as e:
        logger.warning(f"Gemini failed: {e}")
        logger.info("Switching to Ollama...")
        return ollama_llm
    
selected_llm = get_llm()
logger.info(f"Using model: {'Gemini' if selected_llm == llm else 'Ollama'}")

# Agents
planner = Agent(
    role="Task Planner",
    goal="Break down any request into clear, actionable steps",
    backstory="You are an expert project manager who creates perfect plans.",
    llm=selected_llm,
    verbose=True
)

executor = Agent(
    role="Task Executor",
    goal="Execute the plan, research if needed, and save results",
    backstory="You are a reliable doer who finishes tasks and documents everything.",
    llm=selected_llm,
    tools=[save_task_report, list_saved_tasks],
    verbose=True
)

def create_crew(user_input: str):
    past_context = query_memory(user_input)
    context_text = "\n".join(past_context[:2]) if past_context else "No past memory also limit entries"
    task = Task(
        description=(
            # f"User request: {user_input}\n"
            # "1. Plan it carefully and break it into clear steps.\n"
            # "2. Execute each step one by one.\n"
            # "3. Use tools when appropriate.\n"
            # "4. Save a final Markdown report with save_task_report tool."
            f"User request: {user_input}\n\n"
            f"Relevant past context (use only if necessary):\n{context_text}\n\n"
            "If a similar plan exists, modify it based on the new request.\n"
            "Do not start from scratch unless necessary.\n"
            "Make only required changes.\n"
            "Use tools when appropriate.\n"
            "Keep output concise.\n"
        ),
        # expected_output="Complete plan + step-by-step execution results + final saved report filename",
        expected_output="Short actionable result",
        agent=executor  # executor runs the task; planner can be called implicitly via reasoning
    )
    
    return Crew(
        agents=[planner, executor],
        tasks=[task],
        verbose=True   # boolean only — True gives good logging
    )

def summarize_text(text):
    try:
        summary_prompt = f"""
        Summarize the following text in 2-3 concise lines.
        Keep only key decisions and important details.

        Text:
        {text}
        """

        summary = retry_llm_call(lambda: selected_llm.call(summary_prompt))
        return summary.strip()

    except Exception as e:
        logger.error(f"Summarization failed: {e}")
        return text[:200]  # fallback (first 200 chars)

def run_crew(crew,user_input):
    query = user_input.lower().strip()

    similar_context = query_memory(query)
    if similar_context:
        logger.info("Using similar memory 🧠")

    
    cached = get_cached_response(query)
    if cached:
        logger.info("Cache hit ⚡")
        return cached
    else:
        logger.info("Cache miss ❌")
    result = None
    try:
        result = retry_llm_call(lambda: crew.kickoff())
        logger.info("Crew execution successful")

        # Saving to memory
        summary = summarize_text(result)
        add_to_memory(
                summary,
                metadata={"query": user_input}
        )

        set_cached_response(user_input,result)

        return result
    except Exception as e:
        logger.critical(f"Crew failed: {e}")

        if result:
            logger.warning("Returning partial result despite error")
            return result
        f"Error occurred: {str(e)}"
    
if __name__ == "__main__":
    # crew = create_crew("Plan a Goa trip for 3 days")
    # result = run_crew(crew)
    # print(result)
    user_input = "Plan a Goa trip for 3 days"
    crew = create_crew(user_input)
    result = run_crew(crew, user_input)
    print(result)