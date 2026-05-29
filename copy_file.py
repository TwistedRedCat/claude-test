import shutil
import os
import sys
import anthropic
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the directory where the script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Hardcoded filenames
source_files = [
    "SUBSTATION.docm",
    "TNB2205.xlsx"
]

# Ask user if they want to add additional files
while True:
    add_more = input("Do you want to include additional files? (yes/no): ").strip().lower()
    if add_more in ("yes", "y"):
        while True:
            additional_file = input("Enter filename to add (or press Enter to stop): ").strip()
            if additional_file == "":
                break
            filepath = os.path.join(script_dir, additional_file)
            if not os.path.exists(filepath):
                print(f"Warning: '{additional_file}' not found in the script directory. Skipping.")
            else:
                source_files.append(additional_file)
                print(f"Added: '{additional_file}'")
        break
    elif add_more in ("no", "n"):
        break
    else:
        print("Invalid input. Please enter yes or no.")

# Check if source files exist before proceeding
for filename in source_files:
    filepath = os.path.join(script_dir, filename)
    if not os.path.exists(filepath):
        print(f"Error: '{filename}' not found. Make sure it is in the same folder as this script.")
        sys.exit(1)

# Starting number for folder name
while True:
    try:
        starting_number = int(input("Enter starting folder number: ").strip())
        break
    except ValueError:
        print("Invalid input. Please enter a whole number.")

# Number of folders
while True:
    try:
        num_folders = int(input("How many folders to create? ").strip())
        if num_folders <= 0:
            print("Please enter a number greater than 0.")
        else:
            break
    except ValueError:
        print("Invalid input. Please enter a whole number.")

# Track created folders
created_folders = []

# Create folders and copy files
for i in range(num_folders):

    folder_number = starting_number + i
    new_folder = os.path.join(script_dir, f"{folder_number}.")

    try:
        # Create folder
        os.makedirs(new_folder, exist_ok=True)

        # Copy each file into the new folder
        for filename in source_files:
            source = os.path.join(script_dir, filename)
            destination = os.path.join(new_folder, filename)
            shutil.copy2(source, destination)

        created_folders.append(new_folder)
        print(f"[{i + 1}/{num_folders}] Files copied to: {new_folder}")

    except PermissionError:
        print(f"Error: Permission denied when creating '{new_folder}'. Check your folder permissions.")
        sys.exit(1)

    except shutil.Error as e:
        print(f"Error: Failed to copy files to '{new_folder}'. Details: {e}")
        sys.exit(1)

    except OSError as e:
        print(f"Error: Could not create folder '{new_folder}'. Details: {e}")
        sys.exit(1)

print("\nAll folders created and both files copied successfully.")

# Claude API integration
try:
    print("\nSending summary to Claude API...")

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY not found. Make sure it is set in your .env file.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    summary = (
        f"The following folders were created:\n"
        + "\n".join(f"- {folder}" for folder in created_folders)
        + f"\n\nFiles copied into each folder:\n"
        + "\n".join(f"- {filename}" for filename in source_files)
    )

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"Here is a summary of a file copy operation. Please confirm it and give a brief report:\n\n{summary}"
            }
        ]
    )

    print("\nClaude API Response:")
    print(message.content[0].text)

except anthropic.AuthenticationError:
    print("Error: Invalid API key. Please check your ANTHROPIC_API_KEY in the .env file.")
    sys.exit(1)

except anthropic.APIConnectionError:
    print("Error: Could not connect to Claude API. Check your internet connection.")
    sys.exit(1)

except anthropic.RateLimitError:
    print("Error: API rate limit reached. Please wait before trying again.")
    sys.exit(1)

except anthropic.APIStatusError as e:
    print(f"Error: Claude API returned an error. Status: {e.status_code}, Details: {e.message}")
    sys.exit(1)