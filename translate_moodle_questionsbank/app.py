# Translate Moodle Question Banks
# © 2026 Dennis Schulmeister-Zimolong <dennis@wpvs.de>
#
# This source code is licensed under the BSD 3-Clause License found in the
# LICENSE file in the root directory of this source tree.

import argparse
import json
import os
from lxml import etree as ET
from dotenv import load_dotenv
from . import ai_llm

# Load environment variables from .env file
load_dotenv()


def _needs_cdata(text: str) -> bool:
    # If the text contains markup or literal angle brackets (e.g. HTML or code),
    # writing via a normal XML serializer would escape it. Wrapping in CDATA keeps
    # the content intact.
    return "<" in text or "]]>" in text


def _as_cdata(text: str):
    # lxml cannot represent "]]>", so fall back to plain text in that rare case.
    if "]]>" in text:
        return text
    return ET.CDATA(text)

def main():
    """
    Main entry point to start the program.
    """
    parser = argparse.ArgumentParser(description="Translate Moodle Question Banks")
    parser.add_argument('-i', '--in', dest='input_file', required=True, help='Input XML file')
    parser.add_argument('-o', '--out', dest='output_file', required=True, help='Output XML file')
    parser.add_argument('-l', '--lang', dest='target_lang', required=True, help='Target language (e.g., en / English)')
    parser.add_argument('-f', '--force', action='store_true', help='Overwrite output file if it exists')

    args = parser.parse_args()

    # Check if output file exists
    if os.path.exists(args.output_file) and not args.force:
        print(f"Error: Output file '{args.output_file}' already exists. Use -f/--force to overwrite.")
        return

    # Check if LLM is available
    if not ai_llm.ai_conversation_available():
        print("Error: LLM API not configured. Please set the required environment variables.")
        return

    # Parse the XML (preserve CDATA so HTML stays HTML)
    try:
        parser = ET.XMLParser(strip_cdata=False, remove_blank_text=False)
        tree = ET.parse(args.input_file, parser)
        root = tree.getroot()
    except ET.XMLSyntaxError as e:
        print(f"Error parsing XML file: {e}")
        return

    # Find all text elements to translate
    text_elements = root.xpath('.//text')

    print(f"Found {len(text_elements)} text elements to translate.")

    for i, text_elem in enumerate(text_elements):
        original_text = text_elem.text
        if original_text and original_text.strip():
            print(f"Translating text {i+1}/{len(text_elements)}: {original_text[:80]}...")
            # Craft the prompt
            messages = [
                {
                    "role": "user",
                    "content": (
                        f"Translate the following content to {args.target_lang}. "
                        "Keep the meaning and tone intact. "
                        "The content may contain raw HTML markup. Preserve all HTML tags and attributes exactly, "
                        "translate only the human-readable text, and do not escape '<' or '>' into entities. "
                        "Respond with a JSON object containing only the key 'translated_text' with the translated content as the value.\n\n"
                        f"CONTENT:\n{original_text}"
                    ),
                }
            ]
            schema = {
                "name": "translation",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "translated_text": {"type": "string"}
                    },
                    "required": ["translated_text"],
                    "additionalProperties": False,
                },
            }
            response = ai_llm.ai_conversation(messages, json_response=True, json_schema=schema)

            # Be defensive: ai_conversation returns a dict on success, otherwise an error string.
            if isinstance(response, str):
                try:
                    response = json.loads(response)
                except json.JSONDecodeError:
                    raise RuntimeError(f"LLM did not return valid JSON. Raw response: {response}")

            if not isinstance(response, dict) or "translated_text" not in response:
                raise RuntimeError(f"LLM response does not match schema. Response: {response}")

            translated_text = response["translated_text"].strip()

            if _needs_cdata(original_text) or _needs_cdata(translated_text):
                text_elem.text = _as_cdata(translated_text)
            else:
                text_elem.text = translated_text
        else:
            print(f"Skipping empty text element {i+1}.")

    # Write the translated XML
    try:
        tree.write(args.output_file, encoding='utf-8', xml_declaration=True, pretty_print=False)
        print(f"Translated XML written to {args.output_file}")
    except Exception as e:
        print(f"Error writing output file: {e}")

if __name__ == "__main__":
    main()