from backend.services.llm_service import get_llm
from backend.prompts.system_prompts import REVIEW_ANALYSIS_PROMPT
from langchain_core.prompts import PromptTemplate

def analyze_reviews(reviews_text: str) -> str:
    try:
        llm = get_llm()
        
        prompt = PromptTemplate(
            template=REVIEW_ANALYSIS_PROMPT,
            input_variables=["reviews_text"]
        )
        
        chain = prompt | llm
        
        response = chain.invoke({"reviews_text": reviews_text})
        
        return response.content
    except Exception as e:
        return f"Error analyzing reviews: {str(e)}"
