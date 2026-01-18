"""
Firebase Admin SDK initialization for the backend
"""
import firebase_admin
from firebase_admin import credentials, firestore, storage
import os

def initialize_firebase():
    """Initialize Firebase Admin SDK"""
    try:
        # Try to get the default app
        firebase_admin.get_app()
        print("Firebase Admin SDK already initialized")
    except ValueError:
        # Initialize if not already initialized
        try:
            # Try to use service account key if available
            service_account_path = os.getenv('FIREBASE_SERVICE_ACCOUNT_PATH')
            if service_account_path and os.path.exists(service_account_path):
                cred = credentials.Certificate(service_account_path)
                firebase_admin.initialize_app(cred)
                print("Firebase Admin SDK initialized with service account")
            else:
                # Try to use environment variables for credentials
                project_id = os.getenv('FIREBASE_PROJECT_ID', 'vibe-trail-18d35')
                firebase_admin.initialize_app(options={
                    'projectId': project_id
                })
                print(f"Firebase Admin SDK initialized with project ID: {project_id}")
        except Exception as e:
            print(f"Error initializing Firebase Admin SDK: {e}")
            print("Falling back to in-memory storage only")
            return None

def get_firestore_client():
    """Get Firestore client"""
    try:
        initialize_firebase()
        return firestore.client()
    except Exception as e:
        print(f"Could not initialize Firestore: {e}")
        return None

def get_storage_bucket():
    """
    Return a firebase_admin Storage bucket object.
    - Uses FIREBASE_STORAGE_BUCKET if provided.
    - Otherwise derives '<project_id>.appspot.com'.
    """
    try:
        initialize_firebase()

        bucket_name = os.getenv("FIREBASE_STORAGE_BUCKET")
        if not bucket_name:
            # Derive project_id
            project_id = None
            sa_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_PATH") or os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            if sa_path and os.path.exists(sa_path):
                try:
                    project_id = credentials.Certificate(sa_path).project_id
                except Exception:
                    pass
            if not project_id:
                project_id = os.getenv("FIREBASE_PROJECT_ID", "vibe-trail-18d35")

            # Admin SDK uses the GCS bucket name ending with .appspot.com
            bucket_name = f"{project_id}.appspot.com"

        return storage.bucket(bucket_name)
    except Exception as e:
        print(f"Could not get Storage bucket: {e}")
        return None
