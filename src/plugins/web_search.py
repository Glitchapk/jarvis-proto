"""
Web Search Plugin for Jarvis AI Agent
Provides web search capabilities with summarization
"""
import logging
from typing import Optional, List
from . import Plugin

# Optional dependencies with graceful fallbacks
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logging.warning("requests not available. Web search will be disabled.")

try:
    from googlesearch import search
    GOOGLE_SEARCH_AVAILABLE = True
except ImportError:
    GOOGLE_SEARCH_AVAILABLE = False
    logging.warning("googlesearch-python not available. Google search will be disabled.")

try:
    from bs4 import BeautifulSoup
    BEAUTIFULSOUP_AVAILABLE = True
except ImportError:
    BEAUTIFULSOUP_AVAILABLE = False
    logging.warning("BeautifulSoup not available. Web scraping will be disabled.")

try:
    import wikipedia
    WIKIPEDIA_AVAILABLE = True
except ImportError:
    WIKIPEDIA_AVAILABLE = False
    logging.warning("wikipedia not available. Wikipedia search will be disabled.")

from config.config import config


class WebSearchPlugin(Plugin):
    """Plugin for web search functionality"""
    
    def __init__(self, summarizer=None):
        super().__init__("WebSearchPlugin")
        self.summarizer = summarizer
        self.max_results = config.get('plugins.web_search.max_results', 3)
        self.timeout = config.get('plugins.web_search.timeout', 5)
        self.enabled = REQUESTS_AVAILABLE and (GOOGLE_SEARCH_AVAILABLE or WIKIPEDIA_AVAILABLE)
        
        if not self.enabled:
            logging.warning("Web search plugin disabled due to missing dependencies")
    
    def process(self, query: str) -> str:
        """
        Process a web search query
        Args:
            query: Search query string
        Returns:
            Search results summary
        """
        if not self.enabled:
            return "Web search is not available due to missing dependencies."
        
        if not query or not query.strip():
            return "Please provide a search query."
        
        query = query.strip()
        logging.info(f"Processing web search for: {query}")
        
        try:
            # Try Google search first
            if GOOGLE_SEARCH_AVAILABLE:
                return self._google_search(query)
            # Fallback to Wikipedia
            elif WIKIPEDIA_AVAILABLE:
                return self._wikipedia_search(query)
            else:
                return "No search engines available."
                
        except Exception as e:
            logging.error(f"Error during web search: {e}")
            return f"Error during web search: {str(e)}"
    
    def _google_search(self, query: str) -> str:
        """Perform Google search"""
        try:
            results = []
            search_results = search(query, num_results=self.max_results)
            
            for i, url in enumerate(search_results):
                if i >= self.max_results:
                    break
                    
                try:
                    content = self._scrape_url(url)
                    if content:
                        if self.summarizer:
                            summary = self.summarizer.process(content)
                        else:
                            # Simple truncation if no summarizer
                            summary = content[:200] + "..." if len(content) > 200 else content
                        
                        results.append(f"From {url}: {summary}")
                        
                except Exception as e:
                    logging.warning(f"Error scraping {url}: {e}")
                    results.append(f"From {url}: (Unable to retrieve content)")
            
            if results:
                return "Search results: " + " | ".join(results)
            else:
                return f"No results found for '{query}'"
                
        except Exception as e:
            logging.error(f"Google search error: {e}")
            return f"Google search error: {str(e)}"
    
    def _wikipedia_search(self, query: str) -> str:
        """Perform Wikipedia search as fallback"""
        try:
            summary = wikipedia.summary(query, sentences=2)
            return f"Wikipedia says: {summary}"
            
        except wikipedia.exceptions.PageError:
            return f"Wikipedia page for '{query}' not found."
            
        except wikipedia.exceptions.DisambiguationError as e:
            options = e.options[:5]  # Show first 5 options
            return f"Wikipedia found multiple results for '{query}': {', '.join(options)}"
            
        except Exception as e:
            logging.error(f"Wikipedia search error: {e}")
            return f"Wikipedia search error: {str(e)}"
    
    def _scrape_url(self, url: str) -> Optional[str]:
        """Scrape content from a URL"""
        if not REQUESTS_AVAILABLE or not BEAUTIFULSOUP_AVAILABLE:
            return None
        
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract text from paragraphs
            paragraphs = soup.find_all('p')
            text = ' '.join([p.get_text().strip() for p in paragraphs[:5]])  # First 5 paragraphs
            
            # Clean up text
            text = ' '.join(text.split())  # Remove extra whitespace
            
            return text if text else None
            
        except requests.exceptions.RequestException as e:
            logging.warning(f"Request error for {url}: {e}")
            return None
            
        except Exception as e:
            logging.warning(f"Scraping error for {url}: {e}")
            return None
    
    def get_info(self) -> dict:
        """Get plugin information"""
        info = super().get_info()
        info.update({
            "description": "Web search with optional summarization",
            "dependencies": {
                "requests": REQUESTS_AVAILABLE,
                "googlesearch": GOOGLE_SEARCH_AVAILABLE,
                "beautifulsoup4": BEAUTIFULSOUP_AVAILABLE,
                "wikipedia": WIKIPEDIA_AVAILABLE
            },
            "max_results": self.max_results,
            "timeout": self.timeout
        })
        return info


class WikipediaPlugin(Plugin):
    """Dedicated Wikipedia search plugin"""
    
    def __init__(self):
        super().__init__("WikipediaPlugin")
        self.enabled = WIKIPEDIA_AVAILABLE
        self.max_sentences = config.get('plugins.wikipedia.max_sentences', 2)
        
        if not self.enabled:
            logging.warning("Wikipedia plugin disabled - wikipedia library not available")
    
    def process(self, query: str) -> str:
        """
        Process a Wikipedia search query
        Args:
            query: Search query string
        Returns:
            Wikipedia summary
        """
        if not self.enabled:
            return "Wikipedia search is not available."
        
        if not query or not query.strip():
            return "Please provide a search term."
        
        query = query.strip()
        
        # Remove common prefixes
        prefixes = ["wikipedia", "wiki", "search wikipedia for", "look up"]
        for prefix in prefixes:
            if query.lower().startswith(prefix.lower()):
                query = query[len(prefix):].strip()
                break
        
        if not query:
            return "Please provide a search term after the command."
        
        logging.info(f"Wikipedia search for: {query}")
        
        try:
            summary = wikipedia.summary(query, sentences=self.max_sentences)
            return f"Wikipedia: {summary}"
            
        except wikipedia.exceptions.PageError:
            # Try to find similar pages
            try:
                suggestions = wikipedia.search(query, results=3)
                if suggestions:
                    return f"Wikipedia page for '{query}' not found. Did you mean: {', '.join(suggestions)}?"
                else:
                    return f"Wikipedia page for '{query}' not found and no suggestions available."
            except:
                return f"Wikipedia page for '{query}' not found."
            
        except wikipedia.exceptions.DisambiguationError as e:
            options = e.options[:5]
            return f"Wikipedia found multiple results for '{query}': {', '.join(options)}. Please be more specific."
            
        except Exception as e:
            logging.error(f"Wikipedia search error: {e}")
            return f"Error accessing Wikipedia: {str(e)}"
    
    def get_info(self) -> dict:
        """Get plugin information"""
        info = super().get_info()
        info.update({
            "description": "Wikipedia search and summary",
            "dependencies": {
                "wikipedia": WIKIPEDIA_AVAILABLE
            },
            "max_sentences": self.max_sentences
        })
        return info