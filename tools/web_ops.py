from googlesearch import search
import webbrowser

def web_search_and_open(query: str) -> str:
    """
    Searches the web for the query, retrieves a brief summary via searching, and opens the top result in the default web browser.
    """
    try:
        # Get the first URL
        results = list(search(query, num_results=3))
        if not results:
            return f"No results found for {query}."
            
        top_url = results[0]
        
        # Open in default web browser
        webbrowser.open(top_url)
        
        return f"Opened top result for '{query}': {top_url}"
    except Exception as e:
        return f"Failed to perform web search: {str(e)}"
