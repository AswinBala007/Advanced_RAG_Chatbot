from typing import TypedDict, List, Annotated
import operator


class AgentState(TypedDict):
    # Using Annotated with operator.add ensures that messages are appended to the history rather than replaced.
    
    messages: Annotated[List[dict], operator.add] #AI,Human,System,Tool msgs
    current_query: str #query 
    documents: List[str] #top docs fetched
    plan: List[str] #Planner node(classify whether the query is conversational/technical)
    status: str #current node status (e.g., "Planner","Retriever", "Responder")
    final_answer: str