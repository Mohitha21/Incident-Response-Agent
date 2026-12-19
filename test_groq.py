"""Manual Groq and incident-analysis verification.

Run with: python test_groq.py
This script never prints the API key or secret-bearing response headers.
"""

import os

from dotenv import load_dotenv

from backend.ai_analyzer import (
    AIAnalyzer,
    AIConfigurationError,
    AIProviderError,
)


TEST_INCIDENTS = [
    {
        "title": "Website Deployment Failure",
        "description": "My website stopped working after deployment.",
        "application_name": "E-commerce website",
    },
    {
        "title": "Database Connection Error",
        "description": "My application cannot connect to the database.",
        "application_name": "Business management system",
    },
    {
        "title": "Server Performance Issue",
        "description": "My server is responding very slowly and requests are timing out.",
        "application_name": "Web application",
    },
]


def main() -> int:
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key or not api_key.strip():
        print("FAIL: GROQ_API_KEY is missing")
        return 1
    if api_key == "your_groq_api_key_here":
        print("FAIL: GROQ_API_KEY is still the example placeholder")
        return 1

    print("PASS: GROQ_API_KEY loaded")

    try:
        analyzer = AIAnalyzer()
    except AIConfigurationError as exc:
        print(f"FAIL: Invalid Groq configuration: {exc}")
        return 1

    print("PASS: Groq client initialized")

    try:
        analyzer.verify_connection()
        print("PASS: Groq connection and model availability verified")
    except AIProviderError as exc:
        print(f"FAIL: Groq verification failed: {exc}")
        return 1

    for incident in TEST_INCIDENTS:
        try:
            result = analyzer.analyze(incident)
            if not result.possible_root_causes:
                print(f"FAIL: No root causes generated for {incident['title']}")
                return 1
            if not result.troubleshooting_steps:
                print(f"FAIL: No troubleshooting steps generated for {incident['title']}")
                return 1
            if not result.preventive_measures:
                print(f"FAIL: No preventive measures generated for {incident['title']}")
                return 1
            print(f"PASS: {incident['title']} - {result.severity.value}")
        except AIProviderError as exc:
            print(f"FAIL: {incident['title']} - {exc}")
            return 1

    print("PASS: Structured incident analysis validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
