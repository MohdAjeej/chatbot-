"""
Generate a secure monitoring API token
"""
import secrets

print("=" * 80)
print("MONITORING API TOKEN GENERATOR")
print("=" * 80)
print()
print("Generated secure token:")
print()
token = secrets.token_urlsafe(32)
print(token)
print()
print("Add this to your .env file:")
print()
print(f"MONITORING_API_TOKEN={token}")
print()
print("=" * 80)
