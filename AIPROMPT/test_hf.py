import requests

prompt = "a red apple on a white table"
url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}?width=512&height=512&nologo=true"

print("Sending request...")
response = requests.get(url, timeout=60)

print(f"Status: {response.status_code}")
if response.status_code == 200:
    with open("test_output.png", "wb") as f:
        f.write(response.content)
    print("✅ Saved as test_output.png — open it to check!")
else:
    print(f"❌ Failed: {response.text}")