from fastapi import FastAPI
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry.instrumentation.openai_v2 import OpenAIInstrumentor
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    project_endpoint: str = "project_endpoint"
    agent_id: str = "agent_id"

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins='*',
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

project_client = AIProjectClient(
    credential=DefaultAzureCredential(),
    endpoint=settings.project_endpoint
)

connection_string = project_client.telemetry.get_application_insights_connection_string()
configure_azure_monitor(connection_string=connection_string)
OpenAIInstrumentor().instrument()

@app.get("/joke")
async def root():
    agent = project_client.agents.get_agent(settings.agent_id)

    thread = project_client.agents.threads.create()

    message = project_client.agents.messages.create(
        thread_id=thread.id,
        role="assistant",
        content="You are an standup comedian, return back only a joke. The user will like or dislike the joke"
    )

    run = project_client.agents.runs.create_and_process(
        thread_id=thread.id,
        agent_id=agent.id
    )

    if run.status == "failed":
        print(f"Run failed: {run.last_error}")
    else:
        message = project_client.agents.messages.get_last_message_text_by_role(
            thread_id=thread.id,
            role="assistant"
        )

    return {
        "message": message.text.value,
        "threadId": thread.id
    }

@app.get("/feedback")
async def feedback(reaction: str, thread_id: str):
    message = project_client.agents.messages.create(
        thread_id=thread_id,
        role="assistant",
        content=f"The result of the joke was: {reaction}, return another joke based on this information"
    )
    agent = project_client.agents.get_agent("asst_DEuIX2tOOwSqLX2CyOZ1pOmj")
    run = project_client.agents.runs.create_and_process(
        thread_id=thread_id,
        agent_id=agent.id
    )
    if run.status == "failed":
        print(f"Run failed: {run.last_error}")
    else:
        message = project_client.agents.messages.get_last_message_text_by_role(
            thread_id=thread_id,
            role="assistant"
        )

    return {
        "message": message.text.value,
        "threadId": thread_id
    }