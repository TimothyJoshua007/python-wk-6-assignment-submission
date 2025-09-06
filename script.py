import requests
import os
import hashlib
from urllib.parse import urlparse

# Directory to save images
SAVE_DIR = "Fetched_Images"

def get_file_hash(content):
    """Generate MD5 hash of file content to detect duplicates."""
    return hashlib.md5(content).hexdigest()

def download_image(url, seen_hashes):
    try:
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # --- Check HTTP headers ---
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (not an image): {url}")
            return

        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > 10_000_000:  # 10MB limit
            print(f"✗ Skipped (too large >10MB): {url}")
            return

        # Extract filename or fallback
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = "downloaded_image.jpg"

        filepath = os.path.join(SAVE_DIR, filename)

        # Read content in binary
        content = response.content
        file_hash = get_file_hash(content)

        # Check for duplicates
        if file_hash in seen_hashes:
            print(f"✗ Skipped duplicate: {filename}")
            return
        seen_hashes.add(file_hash)

        # Save image
        with open(filepath, "wb") as f:
            f.write(content)

        print(f"✓ Saved: {filename}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ Error: {e}")

def main():
    print("Welcome to the Multi-Image Fetcher\n")

    # Make directory
    os.makedirs(SAVE_DIR, exist_ok=True)

    # Get multiple URLs (comma-separated)
    urls = input("Enter image URLs (comma-separated): ").split(",")

    # Remove spaces
    urls = [url.strip() for url in urls if url.strip()]

    seen_hashes = set()
    for url in urls:
        download_image(url, seen_hashes)

if __name__ == "__main__":
    main()
