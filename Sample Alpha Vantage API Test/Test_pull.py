import requests
from os import getenv

apikey = getenv('FIRST_API_KEY')
response = requests.get(f'https://alphavantage.co/query?function=TIME_SERIES_DAILY&symbol=AAPL&outputsize=compact&apikey={apikey}')
data = response.json()

with open('Sample API Test/Apple_data.json', 'w') as f:
    f.write(response.text)