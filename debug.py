import requests, json

token = "5474d47cee18aadf1ea24d4786b540e80382bd56"
username = "kontrol"
host = "www.pythonanywhere.com"

s = requests.Session()
s.headers.update({"Authorization": f"Token {token}"})
base_url = f"https://{host}/api/v0/user/{username}"

content = s.get(f"{base_url}/files/path/home/{username}/.pa_manager_result.json")
print("RESULT STATUS:", content.status_code)
print("RESULT CONTENT:", content.text)

content2 = s.get(f"{base_url}/files/path/home/{username}/.pa_manager_db.py")
print("DB SCRIPT:", content2.text)

