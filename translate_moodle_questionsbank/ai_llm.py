# Translate Moodle Question Banks
# © 2026 Dennis Schulmeister-Zimolong <dennis@wpvs.de>
#
# This source code is licensed under the BSD 3-Clause License found in the
# LICENSE file in the root directory of this source tree.

"""translate_moodle_questionsbank.ai_llm

Low-level LLM API wrapper.

This module encapsulates direct OpenAI-compatible HTTP calls and provides small
helper functions used by higher-level code.
"""

import http.client
import json
import os
from urllib.parse import urljoin, urlparse

def ai_conversation_available():
    """
    Check if the required environment fields to call the LLM are set.
    """
    try:
        return True if os.environ["LLM_OPENAI_API_KEY"] else False
    except KeyError:
        return False

def ai_conversation(messages, json_response=False, json_schema=None):
    """
    Sends messages to the LLM and returns the response.

    Parameters:

    - messages: List of message dictionaries (e.g., [{"role": "user", "content": "..."}])
    - json_response: If True, expects and parses a JSON response
    - json_schema: Optional JSON schema dict for structured output (requires json_response=True)

    Environment variables:

    - `LLM_OPENAI_API_KEY`: API key for the OpenAI-compatible endpoint
    - `LLM_OPENAI_MODEL`: Model identifier
    - `LLM_OPENAI_BASE_URL`: Optional explicit base URL (preferred)
    - `LLM_OPENAI_HOST`: Hostname (legacy)
    - `LLM_OPENAI_PATH`: Optional path (legacy)
    """
    # Endpoint selection
    # Prefer LLM_OPENAI_BASE_URL if set; otherwise fall back to legacy host/path.
    base_url = os.environ.get("LLM_OPENAI_BASE_URL")
    if base_url:
        parsed = urlparse(base_url)
        if parsed.scheme not in {"https", "http"}:
            raise ValueError("LLM_OPENAI_BASE_URL must start with http:// or https://")

        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        connection = conn_cls(parsed.netloc)

        # If LLM_OPENAI_PATH is set, join it with the base path from BASE_URL.
        # Otherwise treat BASE_URL's path as the full endpoint path, or default to
        # the standard chat completions path.
        base_path = parsed.path or ""
        explicit_path = os.environ.get("LLM_OPENAI_PATH")
        if explicit_path:
            url = urljoin(base_path.rstrip("/") + "/", explicit_path.lstrip("/"))
            url = "/" + url.lstrip("/")
        else:
            url = base_path if base_path else "/v1/chat/completions"
    else:
        connection = http.client.HTTPSConnection(os.environ["LLM_OPENAI_HOST"])
        url = os.environ["LLM_OPENAI_PATH"]

    body_dict = {
        "model": os.environ["LLM_OPENAI_MODEL"],
        "messages": messages,
    }

    if json_response:
        if json_schema:
            # Modern OpenAI-compatible structured outputs expect:
            # {"type":"json_schema","json_schema":{"name":...,"schema":{...},"strict":true}}
            if isinstance(json_schema, dict) and ("schema" in json_schema or "name" in json_schema or "strict" in json_schema):
                structured_schema = dict(json_schema)
                structured_schema.setdefault("name", "response")
                structured_schema.setdefault("strict", True)
                if "schema" not in structured_schema:
                    raise ValueError("json_schema must include a 'schema' field when using the expanded format")
            else:
                structured_schema = {"name": "response", "schema": json_schema, "strict": True}

            body_dict["response_format"] = {"type": "json_schema", "json_schema": structured_schema}
        else:
            body_dict["response_format"] = {"type": "json_object"}

    connection.request(
        method  = "POST",
        url     = url,
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ['LLM_OPENAI_API_KEY']}",
        },
        body = json.dumps(body_dict),
    )

    response = connection.getresponse()
    data = response.read()
    connection.close()

    data_text = data.decode("utf-8", errors="replace")

    try:
        response_json = json.loads(data_text)
    except json.JSONDecodeError:
        return f"Error while calling the OpenAI API (non-JSON response): {data_text}"

    if json_response:
        try:
            content = response_json["choices"][0]["message"]["content"]
            if isinstance(content, dict):
                return content
            if isinstance(content, str):
                return json.loads(content)
            return f"Error while parsing JSON response content: unexpected content type {type(content)}"
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            return f"Error while calling the OpenAI API or parsing JSON: {e}; response={data_text}"
    else:
        try:
            return response_json["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return f"Error while calling the OpenAI API: {data_text}"

    