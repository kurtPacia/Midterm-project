"""
API Programming Exercise Service Module

This module contains functions that demonstrate API programming concepts
by interacting with various external APIs and internal systems.
Separated from views for better code organization and testability.
"""

import requests
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from django.conf import settings

# Configure logging
logger = logging.getLogger(__name__)

class APIExerciseService:
    """
    Service class for API programming exercises demonstrating
    various API interaction patterns and error handling.
    """
    
    # Base URLs for different API services
    LIBRARY_API_BASE = "https://api.github.com/repos/kurtPacia/my-django-site"
    BOOKS_API_BASE = "https://www.googleapis.com/books/v1/volumes"
    QUOTES_API_BASE = "https://api.quotable.io"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Django-API-Exercise/1.0',
            'Accept': 'application/json',
        })
    
    def fetch_github_repository_info(self) -> Tuple[Dict[str, Any], Optional[str]]:
        """
        Fetch repository information from GitHub API.
        
        Returns:
            Tuple[Dict[str, Any], Optional[str]]: (data, error_message)
        """
        try:
            response = self.session.get(
                self.LIBRARY_API_BASE,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Extract relevant information
            repo_info = {
                'name': data.get('name', 'Unknown'),
                'description': data.get('description', 'No description available'),
                'language': data.get('language', 'Unknown'),
                'stars': data.get('stargazers_count', 0),
                'forks': data.get('forks_count', 0),
                'issues': data.get('open_issues_count', 0),
                'size': data.get('size', 0),
                'created_at': data.get('created_at', ''),
                'updated_at': data.get('updated_at', ''),
                'clone_url': data.get('clone_url', ''),
                'html_url': data.get('html_url', ''),
                'topics': data.get('topics', []),
                'license': data.get('license', {}).get('name', 'No license') if data.get('license') else 'No license',
                'default_branch': data.get('default_branch', 'main'),
                'visibility': data.get('visibility', 'public'),
                'owner': {
                    'login': data.get('owner', {}).get('login', 'Unknown'),
                    'avatar_url': data.get('owner', {}).get('avatar_url', ''),
                    'html_url': data.get('owner', {}).get('html_url', ''),
                }
            }
            
            logger.info(f"Successfully fetched GitHub repo info for {repo_info['name']}")
            return repo_info, None
            
        except requests.exceptions.Timeout:
            error_msg = "Request timed out. Please try again."
            logger.error(f"GitHub API timeout: {error_msg}")
            return {}, error_msg
            
        except requests.exceptions.ConnectionError:
            error_msg = "Connection error. Please check your internet connection."
            logger.error(f"GitHub API connection error: {error_msg}")
            return {}, error_msg
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP error: {e.response.status_code} - {e.response.reason}"
            logger.error(f"GitHub API HTTP error: {error_msg}")
            return {}, error_msg
            
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(f"GitHub API unexpected error: {error_msg}")
            return {}, error_msg
    
    def search_programming_books(self, query: str = "Django REST Framework") -> Tuple[List[Dict[str, Any]], Optional[str]]:
        """
        Search for programming books using Google Books API.
        
        Args:
            query (str): Search query for books
            
        Returns:
            Tuple[List[Dict[str, Any]], Optional[str]]: (books_list, error_message)
        """
        try:
            params = {
                'q': query,
                'maxResults': 5,
                'orderBy': 'relevance',
                'printType': 'books',
                'langRestrict': 'en'
            }
            
            response = self.session.get(
                self.BOOKS_API_BASE,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            books = []
            
            for item in data.get('items', []):
                volume_info = item.get('volumeInfo', {})
                
                book = {
                    'title': volume_info.get('title', 'Unknown Title'),
                    'authors': volume_info.get('authors', ['Unknown Author']),
                    'published_date': volume_info.get('publishedDate', 'Unknown'),
                    'description': volume_info.get('description', 'No description available')[:200] + '...' if volume_info.get('description') and len(volume_info.get('description', '')) > 200 else volume_info.get('description', 'No description available'),
                    'page_count': volume_info.get('pageCount', 0),
                    'categories': volume_info.get('categories', []),
                    'average_rating': volume_info.get('averageRating', 'Not rated'),
                    'ratings_count': volume_info.get('ratingsCount', 0),
                    'thumbnail': volume_info.get('imageLinks', {}).get('thumbnail', ''),
                    'preview_link': volume_info.get('previewLink', ''),
                    'info_link': volume_info.get('infoLink', ''),
                }
                books.append(book)
            
            logger.info(f"Successfully searched books for query: {query}, found {len(books)} results")
            return books, None
            
        except requests.exceptions.Timeout:
            error_msg = "Book search timed out. Please try again."
            logger.error(f"Books API timeout: {error_msg}")
            return [], error_msg
            
        except requests.exceptions.ConnectionError:
            error_msg = "Connection error while searching books. Please check your internet connection."
            logger.error(f"Books API connection error: {error_msg}")
            return [], error_msg
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"Books API error: {e.response.status_code} - {e.response.reason}"
            logger.error(f"Books API HTTP error: {error_msg}")
            return [], error_msg
            
        except Exception as e:
            error_msg = f"Unexpected error while searching books: {str(e)}"
            logger.error(f"Books API unexpected error: {error_msg}")
            return [], error_msg
    
    def fetch_programming_quote(self) -> Tuple[Dict[str, Any], Optional[str]]:
        """
        Fetch a random programming-related quote.
        
        Returns:
            Tuple[Dict[str, Any], Optional[str]]: (quote_data, error_message)
        """
        try:
            # Search for programming/technology related quotes
            params = {
                'tags': 'technology|wisdom|motivational',
                'limit': 1
            }
            
            response = self.session.get(
                f"{self.QUOTES_API_BASE}/quotes/random",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            if isinstance(data, list) and data:
                quote_data = data[0]
            else:
                quote_data = data
            
            quote_info = {
                'content': quote_data.get('content', 'No quote available'),
                'author': quote_data.get('author', 'Unknown Author'),
                'tags': quote_data.get('tags', []),
                'length': quote_data.get('length', 0),
                'date_added': quote_data.get('dateAdded', ''),
                'date_modified': quote_data.get('dateModified', ''),
            }
            
            logger.info(f"Successfully fetched programming quote from {quote_info['author']}")
            return quote_info, None
            
        except requests.exceptions.Timeout:
            error_msg = "Quote fetch timed out. Please try again."
            logger.error(f"Quote API timeout: {error_msg}")
            return {}, error_msg
            
        except requests.exceptions.ConnectionError:
            error_msg = "Connection error while fetching quote. Please check your internet connection."
            logger.error(f"Quote API connection error: {error_msg}")
            return {}, error_msg
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"Quote API error: {e.response.status_code} - {e.response.reason}"
            logger.error(f"Quote API HTTP error: {error_msg}")
            return {}, error_msg
            
        except Exception as e:
            error_msg = f"Unexpected error while fetching quote: {str(e)}"
            logger.error(f"Quote API unexpected error: {error_msg}")
            return {}, error_msg
    
    def run_comprehensive_api_exercise(self, book_query: str = "Django REST Framework") -> Dict[str, Any]:
        """
        Run a comprehensive API exercise that demonstrates multiple API calls,
        error handling, and data aggregation.
        
        Args:
            book_query (str): Query for book search
            
        Returns:
            Dict[str, Any]: Comprehensive results from all API calls
        """
        results = {
            'success': True,
            'timestamp': None,
            'github_repo': {},
            'books': [],
            'quote': {},
            'errors': {},
            'summary': {},
        }
        
        from django.utils import timezone
        results['timestamp'] = timezone.now().isoformat()
        
        # Fetch GitHub repository information
        github_data, github_error = self.fetch_github_repository_info()
        if github_error:
            results['errors']['github'] = github_error
            results['success'] = False
        else:
            results['github_repo'] = github_data
        
        # Search for programming books
        books_data, books_error = self.search_programming_books(book_query)
        if books_error:
            results['errors']['books'] = books_error
            results['success'] = False
        else:
            results['books'] = books_data
        
        # Fetch programming quote
        quote_data, quote_error = self.fetch_programming_quote()
        if quote_error:
            results['errors']['quote'] = quote_error
            results['success'] = False
        else:
            results['quote'] = quote_data
        
        # Generate summary statistics
        results['summary'] = {
            'total_apis_called': 3,
            'successful_calls': 3 - len(results['errors']),
            'failed_calls': len(results['errors']),
            'github_stars': results['github_repo'].get('stars', 0),
            'books_found': len(results['books']),
            'quote_length': results['quote'].get('length', 0),
            'success_rate': ((3 - len(results['errors'])) / 3) * 100,
        }
        
        logger.info(f"Comprehensive API exercise completed: {results['summary']['successful_calls']}/3 successful")
        return results


# Singleton instance for use in views
api_exercise_service = APIExerciseService()