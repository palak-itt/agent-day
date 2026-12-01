import asyncio
from langgraph.checkpoint.memory import InMemorySaver
from app.clients import chat_model
from app.agent.tools import make_tools
from app.agent.memory import make_memory_tools
from app.agent.graph import build_agent, run, SYSTEM

MEM_SYSTEM = SYSTEM + """
- At the start of a conversation or in continuation of a conversation, call recall if personal context might matter.
- When the user states a durable preference or fact about themselves, call remember. Don't save trivia."""

async def main():
    user = "user_1"
    tools = make_tools() + make_memory_tools(user)
    print(tools)
    agent = build_agent(chat_model(), tools, checkpointer=InMemorySaver(), system=MEM_SYSTEM)
        # SHORT-TERM: same thread, the follow-up only makes sense with the previous turn
    await run(agent, "How do validators work in these docs? One paragraph.", "session-A-3")
    await run(agent, "Now give me that as 3 bullet points.", "session-A-3") 

        # LONG-TERM: save a durable fact, then a brand-new thread recalls it
    await run(agent, "FYI I'm a data engineer who prefers answers with code examples.", "session-A-3")
    await run(agent, "Explain how embeddings are stored in a vector DB.", "session-B-3")  

asyncio.run(main())
