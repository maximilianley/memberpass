import json
import sys

sys.path.append('/home/chino/Documents/ideen/membership_site/backend/')
file = open("json_as_text.txt", "r")
mydict = json.load(file)
print(str(mydict))

print("ok")
