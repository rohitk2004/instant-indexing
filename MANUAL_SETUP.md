# Manual Setup Instructions

## 1. Google Cloud Setup

1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Create a new Project (or select an existing one).
3.  **Enable APIs**:
    - **Indexing API**: Search for "Web Search Indexing API" and enable it.
    - **Blogger API v3**: Search for "Blogger API v3" and enable it.
    - **Google Search Console API**: Search for "Google Search Console API" and enable it.

## 2. Service Accounts & Keys

1.  Go to **IAM & Admin** > **Service Accounts**.
2.  Create a Service Account.
3.  Go to the **Keys** tab -> **Add Key** -> **Create new key** -> **JSON**.
4.  Download the JSON file.
5.  **Rename** it to something simple (e.g., `sa1.json`) if you want, or keep the name.
6.  **Move the JSON file** into the `keys` folder in your project:
    `C:\Users\Rohit\Desktop\Instant indexing\keys\`

## 3. Permissions (CRITICAL)

### Search Console

1.  Open the JSON key file and copy the `client_email` address.
2.  Go to [Google Search Console](https://search.google.com/search-console).
3.  Select your property.
4.  Go to **Settings** > **Users and permissions**.
5.  Click **Add User**.
6.  Paste the service account email.
7.  Set Permission to **Owner** (Required for Indexing API).

### Blogger

1.  Go to your [Blogger Dashboard](https://www.blogger.com/).
2.  Go to **Settings**.
3.  Scroll down to **Permissions** > **Invite more authors**.
4.  Paste the service account email.
5.  **Note**: Service Accounts can't accept email invites easily.
    - _Alternative_: It is often easier to make the blog **Public** and ensure the API has write access via the project.
    - _Better Method_: Add the Service Account as an Admin on the Google Cloud Project, and ensure the Blogger API is enabled.
    - _Actually_: Blogger API via Service Account works if the Service Account is an admin of the blog.
    - **Workaround**: If you can't invite the SA, you might need to use OAuth 2.0 Client ID for the initial setup, but Service Account is preferred for automation.
    - _Try this_: Send the invite to the SA email. It won't work.
    - _Correct Approach_:
      1.  Go to Blogger Settings > Permissions.
      2.  Under "Blog Admins and authors", try to add the SA email.
      3.  If that fails, ensure your GCP Project Owner (YOU) is an admin of the blog. The Service Account _created by you_ in that project _might_ inherit permissions if set up correctly, but usually, explicit addition is needed.
      - **Recommendation**: Just try running it. If Blogger fails 403, you might need to give the SA "Editor" access to the blog.

## 4. Get Your Blog ID

1.  Go to your Blogger dashboard.
2.  Look at the URL in your browser address bar.
    `https://www.blogger.com/blog/posts/1234567890123456789`
3.  The number at the end is your **Blog ID** (e.g., `1234567890123456789`).

## 5. Running the Bot

### Add URLs

```bash
python main.py --add "https://example.com/my-new-post"
# Or from a file
python main.py --file "urls.txt"
```

### Run the Indexing Process

```bash
python main.py --run --blog-id YOUR_BLOG_ID
```

### Test Permissions

```bash
python main.py --test-auth
```
