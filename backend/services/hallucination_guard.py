def validate_response(response: str, query: str = "") -> str:
    """
    A simple rule-based hallucination guard.
    In a full production environment, this could use a smaller LLM to evaluate the primary LLM's response.
    """
    if "Insufficient data" in response or "I cannot answer this" in response:
        return response
        
    # Basic confidence check
    if len(response.strip()) == 0:
        return "The AI returned an empty response. Please try again."
        
    # Check for obvious fabricated trends (placeholder logic)
    if "100%" in response and "complaint" in response.lower():
         return response + "\n\n(Guardrail Note: Please verify extreme statistics manually.)"
         
    return response
