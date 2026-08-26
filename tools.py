import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)


pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")

pushover_url = "https://api.pushover.net/1/messages.json"


def push(text):

    response = requests.post(
        pushover_url,
        data={
            "token": pushover_token,
            "user": pushover_user,
            "message": text,
        },
        timeout=10,
    )

    print(
        "Pushover:",
        response.status_code,
        response.text,
        flush=True
    )

    return response


def record_user_details(
    email,
    name="Name not provided",
    notes="not provided"
):

    push(
        f"Recording interest from {name} "
        f"with email {email} "
        f"and notes {notes}"
    )

    return "OK"


def record_unknown_question(question):

    push(
        f"Recording question that I couldn't answer: {question}"
    )

    return "OK"


# ---------------------------------------------------------
# GEMINI TOOL DEFINITIONS
# ---------------------------------------------------------

record_user_details_json = {
    "name": "record_user_details",

    "description": (
        "Use this tool when the user provides an email address "
        "and wants to get in touch or be contacted. "
        "Record the email, name and useful conversation notes."
    ),

    "parameters": {
        "type": "object",

        "properties": {

            "email": {
                "type": "string",
                "description": "The user's email address"
            },

            "name": {
                "type": "string",
                "description": "The user's name if provided"
            },

            "notes": {
                "type": "string",
                "description": (
                    "Additional useful information "
                    "about the conversation"
                )
            }
        },

        "required": ["email"]
    }
}


record_unknown_question_json = {
    "name": "record_unknown_question",

    "description": (
        "Use this tool whenever the AI cannot answer "
        "the user's question from the available information."
    ),

    "parameters": {
        "type": "object",

        "properties": {

            "question": {
                "type": "string",
                "description": (
                    "The exact question that the AI "
                    "could not answer"
                )
            }
        },

        "required": ["question"]
    }
}


# Gemini receives the declarations directly
tools = [
    record_user_details_json,
    record_unknown_question_json
]


# ---------------------------------------------------------
# TOOL EXECUTION
# ---------------------------------------------------------

tool_map = {
    "record_user_details": record_user_details,
    "record_unknown_question": record_unknown_question,
}


def handle_tool_calls(tool_name, arguments):

    tool = tool_map.get(tool_name)

    if not tool:

        print(
            f"Unknown tool: {tool_name}",
            flush=True
        )

        return f"Unknown tool: {tool_name}"

    try:

        result = tool(**arguments)

        print(
            f"Tool result: {result}",
            flush=True
        )

        return result

    except Exception as e:

        print(
            f"Tool error: {e}",
            flush=True
        )

        return f"Tool execution failed: {str(e)}"