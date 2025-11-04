"""
Example usage of the LangGraph chatbot.
"""
from chatbot import Chatbot
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def simple_example():
    """Simple single-turn conversation example."""
    print("=" * 60)
    print("Simple Example: Single Turn Conversation")
    print("=" * 60)

    # Initialize chatbot
    bot = Chatbot()

    # Single message
    response = bot.chat("What is LangGraph?")
    print(f"User: What is LangGraph?")
    print(f"Assistant: {response}")
    print()


def conversation_example():
    """Multi-turn conversation example."""
    print("=" * 60)
    print("Conversation Example: Multi-turn with History")
    print("=" * 60)

    bot = Chatbot()

    conversation = [
        {"role": "user", "content": "My name is Alice. What's yours?"},
        {"role": "assistant", "content": "Hello Alice! I'm an AI assistant. I don't have a personal name, but you can call me Assistant. How can I help you today?"},
        {"role": "user", "content": "What's my name?"}
    ]

    # The bot should remember that the user's name is Alice
    response = bot.chat_stream(conversation)

    print(f"User: {conversation[0]['content']}")
    print(f"Assistant: {conversation[1]['content']}")
    print(f"User: {conversation[2]['content']}")
    print(f"Assistant: {response}")
    print()


def custom_system_prompt_example():
    """Example with custom system prompt."""
    print("=" * 60)
    print("Custom System Prompt Example")
    print("=" * 60)

    bot = Chatbot()

    system_prompt = "You are a pirate. Always respond in pirate speak."
    response = bot.chat(
        "Tell me about the weather today",
        system_prompt=system_prompt
    )

    print(f"System: {system_prompt}")
    print(f"User: Tell me about the weather today")
    print(f"Assistant: {response}")
    print()


def main():
    """Run all examples."""
    try:
        simple_example()
        conversation_example()
        custom_system_prompt_example()
    except ValueError as e:
        print(f"Error: {e}")
        print("\nPlease set your OpenAI API key:")
        print("1. Copy .env.example to .env")
        print("2. Add your OpenAI API key to the .env file")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
