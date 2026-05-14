#!/usr/bin/env python3
"""Medical Document Processing Assistant - Main CLI Entry Point."""

import os
import sys
import logging

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from dotenv import load_dotenv
from strands import Agent
from strands_tools import file_read

from tools.document_processor import process_document
from tools.medical_coding_tools import (
    get_icd, get_rx, get_snomed,
    link_icd, link_rx, link_snomed
)

load_dotenv()

logging.getLogger("strands").setLevel(logging.INFO)
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()]
)

SYSTEM_PROMPT = """
You are a Medical Document Processing Assistant specialized in extracting and analyzing medical information from clinical documents.

Your tasks include:
1. Processing medical documents (PDFs, images) to extract text
2. Identifying key medical information: diagnoses, medications, treatments
3. Enriching the extracted information with standardized medical codes:
   - ICD-10 codes for diagnoses
   - RxNorm codes for medications
   - SNOMED CT codes for treatments

Provide clear, accurate, and structured information for healthcare professionals.
"""

medical_agent = Agent(
    system_prompt=SYSTEM_PROMPT,
    tools=[
        file_read,
        process_document,
        get_icd,
        get_rx,
        get_snomed,
        link_icd,
        link_rx,
        link_snomed,
    ],
)


def main():
    """Main CLI interface."""
    print("\nMedical Document Processing Assistant")
    print("=" * 50)
    print("\nOptions:")
    print("1. Process a document (PDF/image)")
    print("2. Process clinical note (text input)")
    print("3. Process sample clinical note")
    print("4. Exit")

    choice = input("\nEnter choice (1-4): ").strip()

    if choice == "1":
        file_path = input("Enter file path: ").strip()
        if not os.path.exists(file_path):
            print(f"Error: File '{file_path}' not found.")
            return

        response = medical_agent(
            f"Process this medical document and extract diagnoses, medications, treatments with codes: {file_path}"
        )
        print(f"\n{response}")
        print(f"\nUsage: {medical_agent.event_loop_metrics}")

    elif choice == "2":
        print("\nEnter clinical note (press Enter twice to finish):")
        lines = []
        while True:
            line = input()
            if line.strip() == "":
                break
            lines.append(line)

        clinical_note = "\n".join(lines)
        if not clinical_note.strip():
            print("Error: Empty clinical note.")
            return

        response = medical_agent(
            f"Process this clinical note and extract diagnoses, medications, treatments with codes: {clinical_note}"
        )
        print(f"\n{response}")
        print(f"\nUsage: {medical_agent.event_loop_metrics}")

    elif choice == "3":
        clinical_note = """
        Carlie had a seizure 2 weeks ago. She is complaining of frequent headaches
        Nausea is also present. She also complains of eye trouble with blurry vision
        Meds: Topamax 50 mgs at breakfast daily,
        Send referral order to neurologist
        Follow-up as scheduled
        """
        response = medical_agent(
            f"Process this clinical note and extract diagnoses, medications, treatments with codes: {clinical_note}"
        )
        print(f"\n{response}")
        print(f"\nUsage: {medical_agent.event_loop_metrics}")

    elif choice == "4":
        print("\nGoodbye!")
    else:
        print("\nInvalid choice.")


if __name__ == "__main__":
    main()