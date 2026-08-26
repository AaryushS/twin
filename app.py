from google import genai
from google.genai import types

from context import TWIN_SYSTEM_PROMPT
from tools import tools, handle_tool_calls
from styles import CSS, JS, EXAMPLES

from dotenv import load_dotenv
import gradio as gr
import os


load_dotenv(override=True)

MODEL_NAME = "gemini-3.6-flash"

client = genai.Client(
    api_key=os.environ["GOOGLE_API_KEY"]
)


config = types.GenerateContentConfig(
    system_instruction=TWIN_SYSTEM_PROMPT,
    tools=[
        types.Tool(
            function_declarations=tools
        )
    ],
)


def chat(message, history):

    contents = []

    # -----------------------------
    # Convert Gradio history
    # -----------------------------

    for item in history:

        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        # Pyrefly-safe type check
        if not isinstance(content, str):
            continue

        if role == "user":

            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(
                            text=str(content)
                        )
                    ],
                )
            )

        elif role == "assistant":

            contents.append(
                types.Content(
                    role="model",
                    parts=[
                        types.Part.from_text(
                            text=str(content)
                        )
                    ],
                )
            )


    # -----------------------------
    # Current user message
    # -----------------------------

    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=str(message)
                )
            ],
        )
    )


    # -----------------------------
    # Gemini conversation loop
    # -----------------------------

    while True:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=config,
        )


        # -----------------------------
        # Check Gemini response
        # -----------------------------

        candidates = response.candidates

        if candidates is None or len(candidates) == 0:
            return "Sorry, I couldn't generate a response."


        candidate = candidates[0]

        candidate_content = candidate.content

        if candidate_content is None:
            return "Sorry, I couldn't generate a response."


        # Save Gemini response
        contents.append(candidate_content)


        # -----------------------------
        # Check for function calls
        # -----------------------------

        parts = candidate_content.parts

        if parts is None:
            return "Sorry, I couldn't generate a response."


        function_calls = []

        for part in parts:

            function_call = part.function_call

            if function_call is not None:
                function_calls.append(function_call)


        # -----------------------------
        # No tool call
        # -----------------------------

        if len(function_calls) == 0:

            answer = response.text

            if answer is None:
                return "Sorry, I couldn't generate a response."

            return answer


        # -----------------------------
        # Execute tools
        # -----------------------------

        function_responses = []

        for function_call in function_calls:

            tool_name = function_call.name

            if tool_name is None:
                continue


            arguments = function_call.args

            if arguments is None:
                arguments = {}


            print(
                f"Tool called: {tool_name}",
                flush=True
            )

            print(
                f"Arguments: {arguments}",
                flush=True
            )


            result = handle_tool_calls(
                tool_name,
                dict(arguments)
            )


            function_responses.append(
                types.Part.from_function_response(
                    name=tool_name,
                    response={
                        "result": result
                    },
                )
            )


        # -----------------------------
        # Send tool results to Gemini
        # -----------------------------

        if len(function_responses) > 0:

            contents.append(
                types.Content(
                    role="user",
                    parts=function_responses,
                )
            )


# -------------------------------------
# Launch Gradio
# -------------------------------------

if __name__ == "__main__":

    gr.ChatInterface(
        chat,
        examples=EXAMPLES,
        title="Digital Twin",
        description="Talk to my AI twin about my career",
        chatbot=gr.Chatbot(
            show_label=False
        ),
    ).launch(
        css=CSS,
        js=JS,
        theme=gr.themes.Base()
    )