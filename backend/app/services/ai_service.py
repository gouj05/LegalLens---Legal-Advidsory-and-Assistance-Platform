from langchain_core.prompts import ChatPromptTemplate

from app.ai.llm import llm
from app.ai.prompts import LEGAL_ASSISTANT_PROMPT


def get_legal_assistance(
    user_message: str
):

    prompt = ChatPromptTemplate.from_template(
        LEGAL_ASSISTANT_PROMPT
    )


    chain = prompt | llm


    response = chain.invoke(
        {
            "user_message": user_message
        }
    )


    return response.content