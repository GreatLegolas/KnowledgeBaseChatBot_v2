from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI

class MemoryManager:
    def __init__(self, openai_api_key: str, model: str = "gpt-4"):
        # Initialize memory
        self.memory = ConversationBufferMemory(return_messages=True)

        # Initialize LLM
        self.llm = ChatOpenAI(
            openai_api_key=openai_api_key,
            model=model,
            temperature=0.3
        )

        # Conversation chain with memory
        self.conversation = ConversationChain(
            llm=self.llm,
            memory=self.memory,
            verbose=True
        )

    def ask(self, user_input: str) -> str:
        """Send user input into the conversation chain and return response."""
        response = self.conversation.predict(input=user_input)
        return response

    def reset(self):
        """Clear memory if needed."""
        self.memory.clear()