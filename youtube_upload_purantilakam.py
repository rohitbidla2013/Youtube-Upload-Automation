import os
import re
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# ==========================
# CONFIGURATION
# ==========================
VIDEO_FOLDER = r"C:\Users\91755\Desktop\python_purantilakam\Videos"  # <-- change this to your folder path
CLIENT_SECRET_FILE = "client_secret_purantilakam.json"          # OAuth credentials file
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# ==========================
# AUTHENTICATION
# ==========================
def get_authenticated_service():
    credentials = None
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            credentials = pickle.load(token)

    if not credentials:
        flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
        credentials = flow.run_local_server(port=0)
        with open("token.pickle", "wb") as token:
            pickle.dump(credentials, token)

    return build("youtube", "v3", credentials=credentials)

# ==========================
# VIDEO UPLOAD FUNCTION
# ==========================
def upload_video(youtube, file_path):
    file_name = os.path.basename(file_path)
    title = os.path.splitext(file_name)[0]

    request_body = {
        "snippet": {
            "title": title,
            "description": "",
            "tags": []
        },
        "status": {
            "privacyStatus": "unlisted",
            "selfDeclaredMadeForKids": False
        }
    }

    media_file = MediaFileUpload(file_path, chunksize=-1, resumable=True)

    request = youtube.videos().insert(
        part="snippet,status",
        body=request_body,
        media_body=media_file
    )
    response = request.execute()

    video_id = response.get("id")
    print(f"✅ Uploaded: {title} → https://youtu.be/{video_id}")
    return response

# ==========================
# NATURAL SORT HELPER
# ==========================
def natural_key(filename):
    # Split filename into numbers and text
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split(r'(\d+)', filename)]

# ==========================
# MAIN
# ==========================
if __name__ == "__main__":
    youtube = get_authenticated_service()

    # Collect and sort video files naturally
    files = sorted(
        [f for f in os.listdir(VIDEO_FOLDER) if f.endswith(".mp4")],
        key=natural_key
    )

    # Upload one by one in correct order
    for file in files:
        full_path = os.path.join(VIDEO_FOLDER, file)
        upload_video(youtube, full_path)
