from __future__ import annotations # This import allows for postponed evaluation of type annotations, which can help with forward references and circular imports.

import os
from typing import Optional

from env_loader import load_environment
from prompt_builder import SYSTEM_PROMPT, build_few_shot_prompt, build_user_prompt

load_environment()


class MissingApiKeyError(RuntimeError): # This is a custom exception class that inherits from RuntimeError. It is used to indicate that the required API key for accessing the OpenAI service is missing from the environment variables. When this exception is raised, it typically means that the application cannot proceed with generating SQL queries because it does not have the necessary credentials to interact with the OpenAI API.
    pass


class SqlGenerationError(RuntimeError): #
    pass # This is another custom exception class that inherits from RuntimeError. It is used to indicate that there was an error during the SQL generation process. This could be due to various reasons, such as issues with the OpenAI API response, problems with the input data, or other unexpected conditions that prevent successful SQL generation. When this exception is raised, it signals that something went wrong in the process of converting a natural language request into a SQL query.


def generate_sql_from_request(
    natural_language_request: str, # This parameter is the natural language request that the user wants to convert into SQL. It is expected to be a string.
    model: Optional[str] = None, # This optional parameter allows the caller to specify which language model to use for generating the SQL. If not provided, it will default to the value of the OPENAI_MODEL environment variable or "gpt-5.4" if that variable is not set.
    temperature: float = 0.2,
    system_prompt: Optional[str] = None, # This optional parameter allows the caller to provide a custom system prompt for the language model. If not provided, it will default to a predefined SYSTEM_PROMPT.
    examples_text: str = '',
) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise MissingApiKeyError("OPENAI_API_KEY is not set.")

    try:
        from openai import OpenAI # This import statement attempts to import the OpenAI class from the openai package. The OpenAI class is typically used to interact with the OpenAI API, allowing the application to send requests and receive responses for tasks such as generating SQL queries based on natural language input. If the openai package is not installed, this import will fail, and the code will raise a MissingApiKeyError indicating that the required package is not available.
    except ImportError as exc: # If the import of the OpenAI class fails due to the openai package not being installed, this except block will catch the ImportError and raise a SqlGenerationError instead, with a message indicating that the openai package is not installed. This provides a clearer error message to the user about what went wrong in the context of SQL generation.
        raise SqlGenerationError("The openai package is not installed.") from exc 

    client = OpenAI(api_key=api_key)
    selected_model = model or os.getenv("OPENAI_MODEL", "gpt-5.4")
    system_input = system_prompt or SYSTEM_PROMPT
    system_text = system_input
    if examples_text:
        system_text = f"{system_input}\n\nExamples:\n{examples_text}"

    response = client.responses.create( # This line sends a request to the OpenAI API to create a response based on the provided input. The request includes the selected model, temperature, and a structured input that consists of a system message (which may include the system prompt and examples) and a user message (which contains the natural language request). The API will process this input and generate an output, which is expected to be the SQL query corresponding to the user's natural language request.
        model=selected_model,
        temperature=temperature,
        input=[
            {
                "role": "system",
                "content": [
                    {
                        "type": "input_text",
                        "text": system_text,
                    }
                ],
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": build_user_prompt(natural_language_request),
                    }
                ],
            },
        ],
    )

    output_text = getattr(response, "output_text", "").strip() # This line attempts to retrieve the "output_text" attribute from the response object. If the attribute does not exist, it defaults to an empty string. The retrieved text is then stripped of leading and trailing whitespace.
    if not output_text:
        raise SqlGenerationError("The model returned an empty response.")
    return output_text