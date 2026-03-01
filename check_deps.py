import warnings
from requests.packages import urllib3
import charset_normalizer
import chardet

print(f"urllib3 version: {urllib3.__version__}")
try:
    print(f"charset_normalizer version: {charset_normalizer.__version__}")
except:
    print("charset_normalizer not found")

try:
    print(f"chardet version: {chardet.__version__}")
except:
    print("chardet not found")

import requests
print(f"requests version: {requests.__version__}")
