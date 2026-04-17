from typing import Any, Dict

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from .config import GEMINI_API_KEY


class LLMNotConfiguredError(Exception):
    pass


def _get_model() -> ChatGoogleGenerativeAI:
    if not GEMINI_API_KEY:
        raise LLMNotConfiguredError(
            "GEMINI_API_KEY is not set. Please configure it in the environment."
        )
    return ChatGoogleGenerativeAI(
        model="gemini-1.5-flash", api_key=GEMINI_API_KEY, temperature=0.3
    )


def build_recipe_prompt() -> PromptTemplate:
    """
    Main prompt that does recipe extraction + generation in one pass.
    The concrete text is also saved separately in prompts/ for submission.
    """
    return PromptTemplate(
        input_variables=["page_text"],
        template=(
            "You are a precise recipe extraction engine.\n"
            "You will be given the full text of a web page that likely contains a recipe.\n"
            "Extract ONLY information that is clearly supported by the page text. "
            "If something is not present, use null instead of hallucinating.\n\n"
            "Return a single JSON object with exactly this structure:\n"
            "{\n"
            '  \"title\": string or null,\n'
            '  \"cuisine\": string or null,\n'
            '  \"prep_time\": string or null,\n'
            '  \"cook_time\": string or null,\n'
            '  \"total_time\": string or null,\n'
            '  \"servings\": integer or null,\n'
            '  \"difficulty\": \"easy\" | \"medium\" | \"hard\" | null,\n'
            '  \"ingredients\": [\n'
            "    { \"quantity\": string, \"unit\": string, \"item\": string }\n"
            "  ],\n"
            '  \"instructions\": [string],\n'
            '  \"nutrition_estimate\": {\n'
            '    \"calories\": integer,\n'
            '    \"protein\": string,\n'
            '    \"carbs\": string,\n'
            '    \"fat\": string\n'
            "  },\n"
            '  \"substitutions\": [string],\n'
            '  \"shopping_list\": {\n'
            '    \"dairy\": [string],\n'
            '    \"produce\": [string],\n'
            '    \"pantry\": [string],\n'
            '    \"bakery\": [string],\n'
            '    \"other\": [string]\n'
            "  },\n"
            '  \"related_recipes\": [string]\n'
            "}\n\n"
            "Use the ingredient list and instructions from the page wherever possible.\n"
            "Derive a reasonable difficulty level based on prep and cooking complexity.\n"
            "Nutrition values are approximate per serving, but keep them realistic for the dish type.\n"
            "For substitutions and related recipes, stay consistent with the cuisine and style of the recipe.\n\n"
            "PAGE TEXT STARTS BELOW:\n"
            "----------------------\n"
            "{page_text}\n"
        ),
    )


def extract_recipe(page_text: str) -> Dict[str, Any]:
    model = _get_model()
    prompt = build_recipe_prompt()
    parser = JsonOutputParser()

    chain = prompt | model | parser
    result = chain.invoke({"page_text": page_text})
    if not isinstance(result, dict):
        raise ValueError("LLM did not return a JSON object")
    return result

