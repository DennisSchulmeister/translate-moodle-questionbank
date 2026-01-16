# Translate Moodle Question Banks
# © 2026 Dennis Schulmeister-Zimolong <dennis@wpvs.de>
#
# This source code is licensed under the BSD 3-Clause License found in the
# LICENSE file in the root directory of this source tree.

"""
Low-level LLM API wrapper.

This module encapsulates the direct OpenAI SDK calls and provides small helper
functions used by higher-level analysis code.

Environment variables:
    - `LLM_OPENAI_API_KEY`: API key for the OpenAI-compatible endpoint
    - `LLM_OPENAI_MODEL`: Model identifier
    - `LLM_OPENAI_BASE_URL`: Optional explicit base URL (preferred)
    - `LLM_OPENAI_HOST`: Hostname (legacy)
    - `LLM_OPENAI_PATH`: Optional path (legacy)
"""

import http.client, json, os 

def ai_conversation_available():
    try:
        return True if os.environ["LLM_OPENAI_API_KEY"] else False
    except KeyError:
        return False

def ai_conversation(messages):
    connection = http.client.HTTPSConnection(os.environ["LLM_OPENAI_HOST"])

    connection.request(
        method  = "POST",
        url     = os.environ["LLM_OPENAI_PATH"],
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ['LLM_OPENAI_API_KEY']}",
        },
        body = json.dumps({
            "model": os.environ["LLM_OPENAI_MODEL"],
            "messages": messages,
        }),
    )

    response = connection.getresponse()
    data = response.read()
    connection.close()

    try:
        answer = json.loads(data)["choices"][0]["message"]["content"]
    except KeyError:
        answer = f"Error while calling the OpenAI API: {data}"

    return answer