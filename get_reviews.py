# This Python 3 environment comes with many helpful analytics libraries installed
# It is defined by the kaggle/python Docker image: https://github.com/kaggle/docker-python
# For example, here's several helpful packages to load

import numpy as np # linear algebra
import pandas as pd # data processing, CSV file I/O (e.g. pd.read_csv)



from google_play_scraper import reviews, Sort
# Scraping Duolingo reviews
result, continuation_token = reviews(
    'com.freshmenu', 
      # App package name
    lang='eng',       # Language (e.g., 'en' for English, 'id' for Indonesian)
    country='in',    # Country (e.g., 'us' for the United States, 'id' for Indonesia)
    sort=Sort.NEWEST, # Sort order: NEWEST, RATING, or HELPFUL
    count=1000000         # Number of reviews to fetch
)

# Convert the result into a DataFrame
df = pd.DataFrame(result)

# Display the first few rows
# df.head()

# Save to CSV
df.to_csv('google__play_reviews_freshmenu.csv', index=False)

# Check the saved file
print("File saved successfully!")
