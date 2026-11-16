import os
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
api_key = os.getenv("AZURE_OPENAI_API_KEY")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

missing_variables = [
    name
    for name, value in {
        "AZURE_OPENAI_ENDPOINT": endpoint,
        "AZURE_OPENAI_API_KEY": api_key,
        "AZURE_OPENAI_DEPLOYMENT": deployment,
    }.items()
    if not value
]

if missing_variables:
    raise ValueError(
        "Trūkst vides mainīgo: " + ", ".join(missing_variables)
    )

client = OpenAI(
    base_url=endpoint,
    api_key=api_key,
)

instructions = (
    "Tu esi izpalīdzīgs mākslīgā intelekta asistents. "
    "Atbildi latviešu valodā, skaidri un strukturēti."
)

previous_response_id = None
turn_number = 1

print("=" * 55)
print(" RSU MI mākoņpakalpojuma demonstrācija")
print(f" Modelis: {deployment}")
print(" Lai beigtu sarunu, ieraksti: exit")
print("=" * 55)

while True:
    user_input = input("\nTu: ").strip()

    if user_input.lower() in {"exit", "quit", "beigt"}:
        print("\nSaruna pabeigta.")
        break

    if not user_input:
        print("Lūdzu, ievadi jautājumu.")
        continue

    request = {
        "model": deployment,
        "instructions": instructions,
        "input": user_input,
    }

    if previous_response_id:
        request["previous_response_id"] = previous_response_id

    try:
        start_time = time.perf_counter()
        response = client.responses.create(**request)
        elapsed_time = time.perf_counter() - start_time

        print(f"\nMI: {response.output_text}")

        if response.usage:
            print(
                f"\n[Pieprasījums #{turn_number} | "
                f"laiks: {elapsed_time:.2f} s | "
                f"ievades tokeni: {response.usage.input_tokens} | "
                f"izvades tokeni: {response.usage.output_tokens} | "
                f"kopā: {response.usage.total_tokens}]"
            )

        previous_response_id = response.id
        turn_number += 1

    except Exception as error:
        print(f"\nRadās kļūda: {error}")