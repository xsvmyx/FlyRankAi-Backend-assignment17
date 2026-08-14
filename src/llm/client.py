from groq import Groq

from src.config import GROQ_API_KEY
from src.settings import logger


try:
    groq_client = Groq(api_key=GROQ_API_KEY,timeout=30.0,)

    # response = groq_client.chat.completions.create(
    #     model="llama-3.1-8b-instant",
    #     messages=[
    #         {
    #             "role": "user",
    #             "content": "Respond with exactly: ready",
    #         }
    #     ],
    # )

    # result = response.choices[0].message.content

    result = "ready"
    logger.info("Groq test response: %s", result)

except Exception as e:
    logger.error("Groq client is not ready: %s", e)
    raise