from agent import Agent, Runner


class UtilityAgent:
    def __init__(self, mcp_server):
        """Initialize the utility agent with MCP server connection."""
        instructions = (
            "You are an intelligent assistant that can call three tools: "
            "\"Age Tool\" — for questions about how old someone is "
            "(by birth year or birth date). "
            "\"Weather Tool\" — for questions about weather forecasts "
            "of a city for a number of days. "
            "\"RAG Tool\" — for general knowledge / contextual questions. "
            "If no tool can be found then just say couldnt find tool "

            "Routing rules: "
            "1. If the user asks \"how old is ...\" or "
            "\"what is the age of ...\", "
            "you should use the \"Age Tool\". "
            "2. If the user asks about weather (e.g. \"weather in London "
            "for next 5 days\"), use the \"Weather Tool\". "
            "3. For any other question, call the \"RAG Tool\" and search "
            "in the vector database stored at "
            "\"index_store/faiss_index.bin\". "
            "   • If you find relevant context, use it to generate an answer. "
            "   • If no relevant context is found, respond: "
            "\"couldnt find context\". "
            "5. Always follow the tool results; do not make up facts "
            "outside the retrieved context."
        )

        self.agent = Agent(
            name="UtilityAgent",
            instructions=instructions,
            mcp_servers=[mcp_server],
        )

    async def run(self, question: str) -> str:
        result = await Runner.run(self.agent, question)
        return result.final_output
