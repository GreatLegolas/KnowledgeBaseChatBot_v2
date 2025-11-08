from app.memory.memory_manager import MemoryManager
from app.utils.logging import logger
import os

# Initialize once (singleton style)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
memory_manager = MemoryManager(openai_api_key=OPENAI_API_KEY)

def continue_dialogue(user_message: str) -> str:
    try:
        logger.info(f"[DIALOGUE] User: {user_message}")
        response = memory_manager.ask(user_message)
        logger.info(f"[DIALOGUE] Bot: {response}")
        return response
    except Exception as e:
        logger.error(f"[DIALOGUE] Error: {e}")
        return "Извините, произошла ошибка при обработке диалога."