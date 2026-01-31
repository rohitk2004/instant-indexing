import random
import json
import datetime
from .database import update_url_status

def generate_dynamic_content(urls):
    """
    Generates a unique title and content for the blog post.
    """
    date_str = datetime.date.today().isoformat()
    
    titles = [
        f"Daily Index Hub - {date_str}",
        f"New Resources Update - {date_str}",
        f"Fresh Content Digest - {date_str}",
        f"Quick Link Aggregation - {date_str}"
    ]
    
    intros = [
        "Welcome to today's update. We have curated a list of fresh resources that have been recently updated.",
        "Here is a collection of new links and articles added to our network today. Check them out below.",
        "Daily digest of updated content. These pages are now live and ready for viewing.",
    ]
    
    title = random.choice(titles)
    intro = random.choice(intros)
    
    # Build HTML List
    links_html = "<ul>"
    for url in urls:
        links_html += f'<li><a href="{url}">{url}</a></li>'
    links_html += "</ul>"
    
    # JSON-LD Schema Injection (ItemList)
    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "itemListElement": []
    }
    
    for idx, url in enumerate(urls):
        schema["itemListElement"].append({
            "@type": "ListItem",
            "position": idx + 1,
            "url": url
        })
        
    schema_script = f'<script type="application/ld+json">{json.dumps(schema)}</script>'
    
    content = f"""
    <p>{intro}</p>
    {links_html}
    <p>End of batch.</p>
    {schema_script}
    """
    
    return title, content

def create_batched_post(urls, blog_id, service_wrapper):
    """
    Creates a new Blogger post with the given URLs.
    """
    if not urls:
        return None
        
    service, key_file = service_wrapper.get_service("blogger", "v3")
    if not service:
        print("Failed to get Blogger service")
        return None
        
    title, content = generate_dynamic_content(urls)
    
    body = {
        "kind": "blogger#post",
        "blog": {"id": blog_id},
        "title": title,
        "content": content
    }
    
    try:
        posts = service.posts()
        result = posts.insert(blogId=blog_id, body=body).execute()
        service_wrapper.mark_usage(key_file)
        
        post_url = result.get("url")
        print(f"Created Blogger Post: {post_url}")
        
        return post_url
        
    except Exception as e:
        print(f"Blogger Create Post Error: {e}")
        return None
