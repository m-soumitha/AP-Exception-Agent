import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

API_KEY = os.getenv("HINDSIGHT_API_KEY")
BASE_URL = os.getenv("HINDSIGHT_BASE_URL")
BANK_ID = os.getenv("HINDSIGHT_BANK_ID")

if not API_KEY or not BASE_URL or not BANK_ID:
    raise ValueError(
        "Missing Hindsight configuration. Check your .env file."
    )

client = Hindsight(
    base_url=BASE_URL,
    api_key=API_KEY
)


def store_memory(content):

    client.retain(
        bank_id=BANK_ID,
        content=content,
        context="Accounts Payable human approval decision"
    )

    print("Memory successfully stored in Hindsight!")


def recall_memory(query, vendor_name=None):

    result = client.recall(
        bank_id=BANK_ID,
        query=query
    )

    memories = []

    for memory in result.results:
        memory_text = memory.text

        # Keep only memories mentioning the requested vendor
        if vendor_name:
            if vendor_name.lower() not in memory_text.lower():
                continue

        memories.append(memory_text)

    return memories


def close_client():

    client.close()
    print("Hindsight client closed successfully.")


if __name__ == "__main__":

    try:
        store_memory(
            "Northwind Logistics allows fuel surcharges up to 10%. "
            "A 9% invoice variance was approved by the human approver."
        )

        print("\nRecalled Memories:")

        memories = recall_memory(
            "What fuel surcharge percentage is allowed for Northwind Logistics?",
            vendor_name="Northwind Logistics"
        )

        for memory in memories:
            print(memory)

    finally:
        close_client()