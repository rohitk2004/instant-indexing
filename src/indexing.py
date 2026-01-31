import requests

def publish_url(url, service_wrapper):
    """
    Submits a URL to the Google Indexing API (URL_UPDATED).
    """
    service, key_file = service_wrapper.get_service("indexing", "v3")
    if not service:
        return False
        
    try:
        body = {
            "url": url,
            "type": "URL_UPDATED"
        }
        service.urlNotifications().publish(body=body).execute()
        service_wrapper.mark_usage(key_file)
        
        print(f"Successfully Submitted: {url} [Key: {key_file}]")
        return True
        
    except Exception as e:
        print(f"Indexing API Error for {url}: {e}")
        return False

def ping_google_sitemap(sitemap_url):
    """
    Pings Google with the sitemap URL (or the Blogger Post URL).
    """
    if not sitemap_url:
        return
        
    ping_endpoint = f"http://www.google.com/ping?sitemap={sitemap_url}"
    try:
        resp = requests.get(ping_endpoint)
        if resp.status_code == 200:
            print(f"Pinged Google successfully: {ping_endpoint}")
        else:
            print(f"Ping failed: {resp.status_code}")
    except Exception as e:
        print(f"Ping Error: {e}")
