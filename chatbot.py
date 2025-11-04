"""
Simple chatbot using LangGraph and OpenAI.
"""
import os
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv


# Load environment variables
load_dotenv()


class ChatState(TypedDict):
    """State definition for the chatbot."""
    messages: Annotated[list, add_messages]


class Chatbot:
    """Simple chatbot using LangGraph."""

    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        Initialize the chatbot.

        Args:
            api_key: OpenAI API key. If None, will look for OPENAI_API_KEY env var.
            model: OpenAI model to use (default: gpt-4o-mini)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.model = model
        self.llm = ChatOpenAI(api_key=self.api_key, model=self.model)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph conversation graph."""
        workflow = StateGraph(ChatState)

        # Add the chatbot node
        workflow.add_node("chatbot", self._call_model)

        # Set entry point
        workflow.set_entry_point("chatbot")

        # Add edge from chatbot to END
        workflow.add_edge("chatbot", END)

        return workflow.compile()

    def _call_model(self, state: ChatState) -> ChatState:
        """Call the LLM with the current conversation state."""
        response = self.llm.invoke(state["messages"])
        return {"messages": [response]}

    def chat(self, message: str, system_prompt: str = None) -> str:
        """
        Send a message to the chatbot and get a response.

        Args:
            message: User message
            system_prompt: Optional system prompt to set context

        Returns:
            The chatbot's response
        """
        messages = []

        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))

        messages.append(HumanMessage(content=message))

        result = self.graph.invoke({"messages": messages})

        # Extract the last message (the AI's response)
        return result["messages"][-1].content

    def chat_stream(self, messages: list) -> str:
        """
        Continue a conversation with message history.

        Args:
            messages: List of messages (dict with 'role' and 'content' keys)

        Returns:
            The chatbot's response
        """
        # Convert dict messages to LangChain message objects
        langchain_messages = []
        for msg in messages:
            if msg["role"] == "system":
                langchain_messages.append(SystemMessage(content=msg["content"]))
            elif msg["role"] == "user":
                langchain_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                langchain_messages.append(AIMessage(content=msg["content"]))

        result = self.graph.invoke({"messages": langchain_messages})
        return result["messages"][-1].content


def main():
    """Simple CLI interface for the chatbot."""
    print("=" * 60)
    print("LangGraph Chatbot")
    print("=" * 60)
    print("Type 'quit' or 'exit' to end the conversation.")
    print("Type 'clear' to start a new conversation.")
    print("=" * 60)
    print()

    # Initialize chatbot
    try:
        chatbot = Chatbot()
    except ValueError as e:
        print(f"Error: {e}")
        print("\nPlease set your OpenAI API key:")
        print("1. Copy .env.example to .env")
        print("2. Add your OpenAI API key to the .env file")
        return

    # Conversation history
    conversation = []
    system_prompt = "You are a helpful AI assistant. Be concise and friendly."

    while True:
        try:
            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit"]:
                print("\nGoodbye!")
                break

            if user_input.lower() == "clear":
                conversation = []
                print("\nConversation cleared!")
                continue

            # Add user message to conversation
            conversation.append({"role": "user", "content": user_input})

            # Get response
            messages = [{"role": "system", "content": system_prompt}] + conversation
            response = chatbot.chat_stream(messages)

            # Add assistant response to conversation
            conversation.append({"role": "assistant", "content": response})

            print(f"\nAssistant: {response}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()
