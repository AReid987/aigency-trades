import asyncio
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Annotated
from urllib.parse import quote
import logging

try:
    from crawl4ai import AsyncWebCrawler
    CRAWL4AI_AVAILABLE = True
except ImportError:
    CRAWL4AI_AVAILABLE = False
    logging.warning("crawl4ai not available. Install with: pip install crawl4ai")

# Company ticker to name mapping for search queries
ticker_to_company = {
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "GOOGL": "Google",
    "AMZN": "Amazon",
    "TSLA": "Tesla",
    "NVDA": "Nvidia",
    "TSM": "Taiwan Semiconductor Manufacturing Company OR TSMC",
    "JPM": "JPMorgan Chase OR JP Morgan",
    "JNJ": "Johnson & Johnson OR JNJ",
    "V": "Visa",
    "WMT": "Walmart",
    "META": "Meta OR Facebook",
    "AMD": "AMD",
    "INTC": "Intel",
    "QCOM": "Qualcomm",
    "BABA": "Alibaba",
    "ADBE": "Adobe",
    "NFLX": "Netflix",
    "CRM": "Salesforce",
    "PYPL": "PayPal",
    "PLTR": "Palantir",
    "MU": "Micron",
    "SQ": "Block OR Square",
    "ZM": "Zoom",
    "CSCO": "Cisco",
    "SHOP": "Shopify",
    "ORCL": "Oracle",
    "X": "Twitter OR X",
    "SPOT": "Spotify",
    "AVGO": "Broadcom",
    "ASML": "ASML",
    "TWLO": "Twilio",
    "SNAP": "Snap Inc.",
    "TEAM": "Atlassian",
    "SQSP": "Squarespace",
    "UBER": "Uber",
    "ROKU": "Roku",
    "PINS": "Pinterest",
}


class RedditCrawler:
    """Reddit scraper using crawl4ai for when API access is not available."""
    
    def __init__(self):
        if not CRAWL4AI_AVAILABLE:
            raise ImportError("crawl4ai is required but not installed. Install with: pip install crawl4ai")
    
    async def scrape_reddit_search(self, query: str, time_filter: str = "week", limit: int = 25) -> List[Dict]:
        """Scrape Reddit search results for a given query.
        
        Args:
            query: Search query
            time_filter: Time filter (hour, day, week, month, year, all)
            limit: Maximum number of posts to return
            
        Returns:
            List of dictionaries containing post data
        """
        if not CRAWL4AI_AVAILABLE:
            return []
            
        # Construct Reddit search URL
        encoded_query = quote(query)
        url = f"https://www.reddit.com/search/?q={encoded_query}&type=link&sort=top&t={time_filter}"
        
        posts = []
        
        try:
            async with AsyncWebCrawler(verbose=False) as crawler:
                result = await crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    extraction_strategy="LLMExtractionStrategy",
                    extraction_schema={
                        "type": "object",
                        "properties": {
                            "posts": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "content": {"type": "string"},
                                        "url": {"type": "string"},
                                        "upvotes": {"type": "integer"},
                                        "comments": {"type": "integer"},
                                        "subreddit": {"type": "string"},
                                        "author": {"type": "string"},
                                        "posted_time": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    instruction="Extract Reddit posts from this search results page. For each post, extract the title, content (if available), URL, upvotes, number of comments, subreddit, author, and posting time."
                )
                
                if result.success and result.extracted_content:
                    import json
                    try:
                        extracted_data = json.loads(result.extracted_content)
                        posts = extracted_data.get("posts", [])[:limit]
                    except json.JSONDecodeError:
                        logging.error("Failed to parse extracted Reddit data")
                        
        except Exception as e:
            logging.error(f"Error scraping Reddit: {e}")
            
        return posts
    
    async def scrape_subreddit_posts(self, subreddit: str, time_filter: str = "week", limit: int = 25) -> List[Dict]:
        """Scrape top posts from a specific subreddit.
        
        Args:
            subreddit: Subreddit name (without r/)
            time_filter: Time filter (hour, day, week, month, year, all)
            limit: Maximum number of posts to return
            
        Returns:
            List of dictionaries containing post data
        """
        if not CRAWL4AI_AVAILABLE:
            return []
            
        url = f"https://www.reddit.com/r/{subreddit}/top/?t={time_filter}"
        
        posts = []
        
        try:
            async with AsyncWebCrawler(verbose=False) as crawler:
                result = await crawler.arun(
                    url=url,
                    word_count_threshold=10,
                    extraction_strategy="LLMExtractionStrategy",
                    extraction_schema={
                        "type": "object",
                        "properties": {
                            "posts": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "content": {"type": "string"},
                                        "url": {"type": "string"},
                                        "upvotes": {"type": "integer"},
                                        "comments": {"type": "integer"},
                                        "author": {"type": "string"},
                                        "posted_time": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    instruction=f"Extract the top posts from r/{subreddit}. For each post, extract the title, content (if available), URL, upvotes, number of comments, author, and posting time."
                )
                
                if result.success and result.extracted_content:
                    import json
                    try:
                        extracted_data = json.loads(result.extracted_content)
                        posts = extracted_data.get("posts", [])[:limit]
                    except json.JSONDecodeError:
                        logging.error("Failed to parse extracted subreddit data")
                        
        except Exception as e:
            logging.error(f"Error scraping subreddit r/{subreddit}: {e}")
            
        return posts


def get_search_terms_for_ticker(ticker: str) -> List[str]:
    """Get search terms for a given ticker symbol."""
    if ticker not in ticker_to_company:
        return [ticker]
    
    company_info = ticker_to_company[ticker]
    search_terms = [ticker]
    
    if "OR" in company_info:
        search_terms.extend([term.strip() for term in company_info.split(" OR ")])
    else:
        search_terms.append(company_info)
    
    return search_terms


async def fetch_reddit_company_news_crawl4ai(
    ticker: str,
    date: str,
    look_back_days: int = 7,
    max_limit: int = 25
) -> List[Dict]:
    """Fetch company news from Reddit using crawl4ai.
    
    Args:
        ticker: Company ticker symbol
        date: Target date (YYYY-MM-DD)
        look_back_days: How many days to look back
        max_limit: Maximum number of posts to return
        
    Returns:
        List of post dictionaries
    """
    if not CRAWL4AI_AVAILABLE:
        logging.warning("crawl4ai not available, cannot scrape Reddit")
        return []
    
    crawler = RedditCrawler()
    search_terms = get_search_terms_for_ticker(ticker)
    
    all_posts = []
    
    # Search for each term
    for term in search_terms:
        try:
            posts = await crawler.scrape_reddit_search(
                query=term,
                time_filter="week",  # Approximate time filter
                limit=max_limit // len(search_terms)
            )
            
            # Filter posts by relevance and date if possible
            for post in posts:
                # Basic relevance check
                title_lower = post.get("title", "").lower()
                content_lower = post.get("content", "").lower()
                
                # Check if any search term appears in title or content
                relevant = any(
                    term.lower() in title_lower or term.lower() in content_lower
                    for term in search_terms
                )
                
                if relevant:
                    # Standardize the post format
                    standardized_post = {
                        "title": post.get("title", ""),
                        "content": post.get("content", ""),
                        "url": post.get("url", ""),
                        "upvotes": post.get("upvotes", 0),
                        "posted_date": date,  # Use the target date as approximation
                    }
                    all_posts.append(standardized_post)
                    
        except Exception as e:
            logging.error(f"Error searching for {term}: {e}")
            continue
    
    # Sort by upvotes and limit results
    all_posts.sort(key=lambda x: x.get("upvotes", 0), reverse=True)
    return all_posts[:max_limit]


async def fetch_reddit_global_news_crawl4ai(
    date: str,
    look_back_days: int = 7,
    max_limit: int = 25
) -> List[Dict]:
    """Fetch global news from Reddit using crawl4ai.
    
    Args:
        date: Target date (YYYY-MM-DD)
        look_back_days: How many days to look back
        max_limit: Maximum number of posts to return
        
    Returns:
        List of post dictionaries
    """
    if not CRAWL4AI_AVAILABLE:
        logging.warning("crawl4ai not available, cannot scrape Reddit")
        return []
    
    crawler = RedditCrawler()
    
    # Popular news and finance subreddits
    news_subreddits = [
        "worldnews",
        "news",
        "investing",
        "stocks",
        "SecurityAnalysis",
        "ValueInvesting"
    ]
    
    all_posts = []
    posts_per_subreddit = max_limit // len(news_subreddits)
    
    for subreddit in news_subreddits:
        try:
            posts = await crawler.scrape_subreddit_posts(
                subreddit=subreddit,
                time_filter="week",
                limit=posts_per_subreddit
            )
            
            for post in posts:
                standardized_post = {
                    "title": post.get("title", ""),
                    "content": post.get("content", ""),
                    "url": post.get("url", ""),
                    "upvotes": post.get("upvotes", 0),
                    "posted_date": date,  # Use the target date as approximation
                }
                all_posts.append(standardized_post)
                
        except Exception as e:
            logging.error(f"Error scraping r/{subreddit}: {e}")
            continue
    
    # Sort by upvotes and limit results
    all_posts.sort(key=lambda x: x.get("upvotes", 0), reverse=True)
    return all_posts[:max_limit]


# Synchronous wrapper functions
def fetch_company_news_crawl4ai_sync(
    ticker: str,
    date: str,
    look_back_days: int = 7,
    max_limit: int = 25
) -> List[Dict]:
    """Synchronous wrapper for fetching company news."""
    try:
        return asyncio.run(fetch_reddit_company_news_crawl4ai(
            ticker, date, look_back_days, max_limit
        ))
    except Exception as e:
        logging.error(f"Error in sync company news fetch: {e}")
        return []


def fetch_global_news_crawl4ai_sync(
    date: str,
    look_back_days: int = 7,
    max_limit: int = 25
) -> List[Dict]:
    """Synchronous wrapper for fetching global news."""
    try:
        return asyncio.run(fetch_reddit_global_news_crawl4ai(
            date, look_back_days, max_limit
        ))
    except Exception as e:
        logging.error(f"Error in sync global news fetch: {e}")
        return []