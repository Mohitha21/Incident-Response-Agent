
from hindsight_memory import (
    client,
    store_incident,
    retrieve_incidents,
    get_memory_insights
)

try:
    # TEST 1: DATABASE INCIDENT
    print("\n--- TEST 1: DATABASE INCIDENT ---")

    print(store_incident(
        incident="Database connection failed",
        root_cause="Connection limit reached",
        solution="Adjust connection pool settings",
        outcome="Database working successfully"
    ))

    print("\nSearching database incidents...")

    memories = retrieve_incidents("Database connection failure")

    for memory in memories:
        print(memory)

    print("\nGenerating database insights...")

    insights = get_memory_insights(
        "What can we learn from previous database connection failures?"
    )

    print(insights)

    # TEST 2: SERVER INCIDENT
    print("\n--- TEST 2: SERVER INCIDENT ---")

    print(store_incident(
        incident="Server response is slow",
        root_cause="High CPU usage",
        solution="Optimize resource-intensive processes",
        outcome="Server response improved"
    ))

    print("\nSearching server incidents...")

    memories = retrieve_incidents(
        "Why is the server responding slowly?"
    )

    for memory in memories:
        print(memory)

    # TEST 3: LOGIN INCIDENT
    print("\n--- TEST 3: LOGIN INCIDENT ---")

    print(store_incident(
        incident="Repeated login failures",
        root_cause="Expired authentication token",
        solution="Renew the authentication token",
        outcome="User authentication restored"
    ))

    print("\nSearching login incidents...")

    memories = retrieve_incidents(
        "Why are users unable to log in?"
    )

    for memory in memories:
        print(memory)

    print("\n--- ALL THREE INCIDENT TESTS COMPLETED ---")

finally:
    client.close()


