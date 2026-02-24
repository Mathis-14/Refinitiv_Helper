#!/usr/bin/env python3
"""
Script to fetch news data 

This script demonstrates how to use the rd.news.get_headlines function to fetch
news headlines and the rd.delivery.endpoint_request.Definition function to fetch
full news stories.
"""

import refinitiv.data as rd
from datetime import datetime, timedelta


def fetch_news_headlines(query, start_date, end_date, count=10):
    """
    Fetch news headlines matching a search expression.
    
    Args:
        query (str): News search expression (RQL).
        start_date (str): Start date for news retrieval.
        end_date (str): End date for news retrieval.
        count (int): Number of headlines to fetch (max 100).
    
    Returns:
        pandas.DataFrame: DataFrame containing the news headlines.
    """
    headlines = rd.news.get_headlines(
        query=query,
        start=start_date,
        end=end_date,
        count=count
    )
    
    return headlines


def fetch_news_story(story_id):
    """
    Fetch the full HTML content of a news story.
    
    Args:
        story_id (str): The story ID from get_news_headlines.
    
    Returns:
        dict: Dictionary containing the news story details.
    """
    baseurl = "/data/news/v1/stories/"
    request_definition = rd.delivery.endpoint_request.Definition(
        url=baseurl + story_id,
        method=rd.delivery.endpoint_request.RequestMethod.GET
    )
    
    response = request_definition.get_data()
    rawr = response.data.raw
    
    return rawr


def main():
    """
    Main function to demonstrate fetching news data.
    """
    # Open a session
    rd.open_session()
    
    try:
        # Example: Fetch news headlines for specific RICs
        print("Fetching news headlines...")
        
        dNow = datetime.now().date()
        maxenddate = dNow - timedelta(days=7)
        riclist = ['VOD.L', 'HD', 'MSFT.O']
        
        for ric in riclist:
            query = "R:" + ric + " AND Language:LEN AND Source:RTRS"
            headlines = fetch_news_headlines(query, str(dNow), str(maxenddate), count=10)
            headlines['cRIC'] = ric
            print(headlines)
            
            # Example: Fetch full news story for the first headline
            if not headlines.empty:
                story_id = headlines['storyId'].iloc[0]
                story = fetch_news_story(story_id)
                
                if 'newsItem' in story.keys():
                    story_text = story['newsItem']['contentSet']['inlineData']['$']
                    topics = story['newsItem']['contentMeta']['subject']
                    rics = [x for x in story['newsItem']['assert'] if x['_qcode'].startswith("R:")]
                    q_codes = [d['_qcode'] for d in topics]
                    pIDs_mentioned = [x for x in q_codes if x.startswith("P:")]
                    RICs_mentioned = [d['_qcode'] for d in rics]
                    urgency = story['newsItem']['contentMeta']['urgency']['$']
                    
                    print(f"\nStory Text: {story_text[:200]}...")
                    print(f"Q Codes: {q_codes}")
                    print(f"pIDs Mentioned: {pIDs_mentioned}")
                    print(f"RICs Mentioned: {RICs_mentioned}")
                    print(f"Urgency: {urgency}")
        
    finally:
        # Close the session
        rd.close_session()


if __name__ == "__main__":
    main()