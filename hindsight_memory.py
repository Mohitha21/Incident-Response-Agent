
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

BANK_ID = "incident-response-agent"

# Connect to Hindsight
client = Hindsight(
    base_url=os.getenv("HINDSIGHT_BASE_URL"),
    api_key=os.getenv("HINDSIGHT_API_KEY")
)


# RETAIN: Store previous incidents
def store_incident(incident, root_cause, solution, outcome):

    if not all([incident, root_cause, solution, outcome]):
        raise ValueError("All incident details are required.")

    content = f"""
    Incident: {incident}
    Confirmed Root Cause: {root_cause}
    Solution: {solution}
    Outcome: {outcome}
    """

    try:
        client.retain(
            bank_id=BANK_ID,
            content=content
        )
        return "Incident stored successfully!"

    except Exception as error:
        raise RuntimeError(
            f"Unable to store incident: {error}"
        ) from error


# RECALL: Retrieve similar incidents
def retrieve_incidents(query):

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    try:
        result = client.recall(
            bank_id=BANK_ID,
            query=query
        )

        memories = list(dict.fromkeys(
            memory.text
            for memory in result.results
            if memory.text
        ))

        return memories

    except Exception as error:
        raise RuntimeError(
            f"Unable to retrieve incidents: {error}"
        ) from error


# REFLECT: Generate insights
def get_memory_insights(query):

    if not query or not query.strip():
        raise ValueError("Insight query cannot be empty.")

    try:
        response = client.reflect(
            bank_id=BANK_ID,
            query=query
        )

        return response.text

    except Exception as error:
        raise RuntimeError(
            f"Unable to generate insights: {error}"
        ) from error


if __name__ == "__main__":
    print("Hindsight Memory Module Ready!")

