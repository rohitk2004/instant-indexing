import datetime
from .database import get_db_connection, update_url_status

def get_cached_status(url):
    """
    Checks if we have a recent (<= 24h) status in the DB.
    Returns: status (str) or None
    """
    conn = get_db_connection()
    if conn:
        try:
            # Check if last_checked is within 24 hours
            one_day_ago = datetime.datetime.now() - datetime.timedelta(days=1)
            cur = conn.execute(
                "SELECT status, last_checked FROM submissions WHERE url = ? AND last_checked >= ?", 
                (url, one_day_ago)
            )
            row = cur.fetchone()
            if row:
                return row['status']
        finally:
            conn.close()
    return None

def check_index_status(url, service_wrapper):
    """
    Checks the inspection API.
    service_wrapper: Instance of CredentialRotator to get a fresh service.
    Returns: indexingState (str)
    """
    
    # 1. Check Cache
    cached = get_cached_status(url)
    if cached:
        print(f"[{url}] Using Cached Status: {cached}")
        return cached

    # 2. Call API
    # We need 'searchconsole' v1
    service, key_file = service_wrapper.get_service("searchconsole", "v1")
    if not service:
        return "ERROR_NO_SERVICE"

    try:
        # Note: The User's Service Account must be an owner of the property
        request = {
            "inspectionUrl": url,
            "siteUrl": url, # Ideally this should be the property resource, but for domain properties it's the domain. 
                            # If siteUrl is required, we might need a way to extract the domain property.
                            # For files based auth, usually we assume the URL itself identifies the site if verified.
                            # But inspect() requires 'siteUrl'. 
                            # Hack: For many users, siteUrl=url works if it's a URL-prefix property. 
                            # If it's a Domain property, it must be 'sc-domain:example.com'.
                            # Let's try passing the URL first. 
                            # If this fails, we might need logic to find the property.
        }
        
        # Simple extraction for sc-domain fallback if needed later, but sticking to URL for now.
        
        response = service.urlInspection().index().inspect(body=request).execute()
        
        service_wrapper.mark_usage(key_file) # Track usage
        
        inspection_result = response.get("inspectionResult", {})
        index_status_result = inspection_result.get("indexStatusResult", {})
        status = index_status_result.get("coverageState", "UNKNOWN") 
        # coverageState examples: 'Indexed', 'Discovered - currently not indexed', 'Crawled - currently not indexed'
        
        # Update DB
        update_url_status(url, status, service_account=key_file)
        
        return status

    except Exception as e:
        print(f"[{url}] Inspection API Error: {e}")
        return "API_ERROR"
