from langchain_core.output_parsers import StrOutputParser
from src.prompts.critic_prompt import critic_prompt
from src.models.llm import llm

critic_chain = critic_prompt | llm | StrOutputParser()

