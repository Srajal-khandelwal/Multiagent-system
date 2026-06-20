from langchain_core.output_parsers import StrOutputParser
from src.prompts.writer_prompt import writer_prompt
from src.models.llm import llm

writer_chain = writer_prompt | llm | StrOutputParser()
