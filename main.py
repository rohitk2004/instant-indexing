import argparse
import sys
import time
from src.database import init_db, add_url, get_pending_urls, update_url_status
from src.auth import CredentialRotator
from src.search_console import check_index_status
from src.blogger import create_batched_post
from src.indexing import publish_url, ping_google_sitemap

BATCH_SIZE = 10 # Recommended 10-15

def main():
    parser = argparse.ArgumentParser(description="Apex-Style SEO Indexing Bot")
    parser.add_argument("--add", help="Add a single URL to the database")
    parser.add_argument("--file", help="Add URLs from a text file (one per line)")
    parser.add_argument("--run", action="store_true", help="Run the Apex Indexing Process")
    parser.add_argument("--blog-id", help="Blogger Blog ID (Required for --run)")
    parser.add_argument("--test-auth", action="store_true", help="Test Service Account Connection")

    args = parser.parse_args()
    
    # Initialize DB
    init_db()
    
    if args.add:
        add_url(args.add)
        print(f"Added: {args.add}")
        
    if args.file:
        try:
            with open(args.file, 'r') as f:
                for line in f:
                    url = line.strip()
                    if url:
                        add_url(url)
            print(f"Imported URLs from {args.file}")
        except FileNotFoundError:
            print("File not found.")

    rotator = CredentialRotator()

    if args.test_auth:
        print("Testing Service Account Permissions...")
        try:
            # Try to get indexing service - if this works, at least one key is valid
            service, key = rotator.get_service("indexing", "v3")
            if service:
                print(f"PASS: Successfully authenticated with {key}")
            else:
                print("FAIL: Could not authenticate.")
        except Exception as e:
            print(f"FAIL: Error {e}")

    if args.run:
        if not args.blog_id:
            print("Error: --blog-id is required for running the indexing process.")
            sys.exit(1)
            
        print("Starting Apex Indexing Process...")
        
        # 1. Fetch Pending URLs
        urls = get_pending_urls(limit=50) 
        if not urls:
            print("No pending URLs found in database.")
            return

        batch_candidates = []
        
        # 2. Pre-Index Check
        print(f"Checking {len(urls)} URLs against Search Console...")
        for url in urls:
            status = check_index_status(url, rotator)
            print(f"[{url}] Status: {status}")
            
            if status == "INDEXED":
                # Already good
                continue
            
            # If "Crawled - currently not indexed", "Discovered...", or "URL is not on Google"
            # We add to batch
            batch_candidates.append(url)
            
            # Rate limiting slightly to be nice to local checks if any
            time.sleep(0.5)

        print(f"URLs qualified for submission: {len(batch_candidates)}")
        
        # 3. Batching
        # Process in chunks of BATCH_SIZE
        for i in range(0, len(batch_candidates), BATCH_SIZE):
            batch = batch_candidates[i : i + BATCH_SIZE]
            print(f"Processing Batch {i // BATCH_SIZE + 1} (Size: {len(batch)})...")
            
            # 4. Bridge Strategy (Create Blogger Post)
            print("Creating Bridge Post...")
            post_url = create_batched_post(batch, args.blog_id, rotator)
            
            if post_url:
                # 5. Priority Submission (Submit Blogger URL)
                print(f"Submitting Bridge URL: {post_url}")
                publish_success = publish_url(post_url, rotator)
                
                # 6. Ping Layer
                print("Pinging Google Sitemap...")
                ping_google_sitemap(post_url) # Using post_url as sitemap param is a common hack, or use actual sitemap if known
                
                # Update status of original URLs?
                # The user guide implies we mark them as SUBMITTED once handled
                if publish_success:
                    for url in batch:
                        update_url_status(url, "SUBMITTED")
            else:
                print("Failed to create Bridge Post. Skipping batch submission.")

if __name__ == "__main__":
    main()
