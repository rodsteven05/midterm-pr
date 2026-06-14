"""
API services for fetching jokes, words of the day, and other content.
"""

import requests
import json
from datetime import datetime
from django.conf import settings
from .models import APILog


class APIService:
    """Base class for API services."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CipherSystem/1.0'
        })
    
    def log_api_call(self, api_name, endpoint, response_data, status_code):
        """Log API call to database."""
        APILog.objects.create(
            api_name=api_name,
            endpoint=endpoint,
            response_data=response_data,
            status_code=status_code
        )


class JokeAPIService(APIService):
    """Service for fetching jokes from various APIs."""
    
    def get_joke(self):
        """Fetch a random joke."""
        apis = [
            self._get_jokeapi_joke,
            self._get_icanhazdadjoke,
            self._get_chuck_norris_joke
        ]
        
        for api_func in apis:
            try:
                joke = api_func()
                if joke:
                    return joke
            except Exception as e:
                print(f"Error fetching joke: {e}")
                continue
        
        return "Why don't scientists trust atoms? Because they make up everything!"
    
    def _get_jokeapi_joke(self):
        """Fetch joke from JokeAPI."""
        url = "https://v2.jokeapi.dev/joke/Any"
        response = self.session.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('type') == 'single':
                joke = data.get('joke', '')
            else:
                setup = data.get('setup', '')
                delivery = data.get('delivery', '')
                joke = f"{setup} {delivery}"
            
            self.log_api_call('JokeAPI', url, data, response.status_code)
            return joke.strip()
        return None
    
    def _get_icanhazdadjoke(self):
        """Fetch joke from icanhazdadjoke.com."""
        url = "https://icanhazdadjoke.com/"
        headers = {'Accept': 'application/json'}
        response = self.session.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            joke = data.get('joke', '')
            self.log_api_call('icanhazdadjoke', url, data, response.status_code)
            return joke.strip()
        return None
    
    def _get_chuck_norris_joke(self):
        """Fetch Chuck Norris joke."""
        url = "https://api.chucknorris.io/jokes/random"
        response = self.session.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            joke = data.get('value', '')
            self.log_api_call('Chuck Norris API', url, data, response.status_code)
            return joke.strip()
        return None


class WordOfTheDayService(APIService):
    """Service for fetching word of the day."""
    
    def get_word_of_the_day(self):
        """Fetch word of the day."""
        apis = [
            self._get_merriam_webster_word,
            self._get_dictionary_api_word
        ]
        
        for api_func in apis:
            try:
                word_data = api_func()
                if word_data:
                    return word_data
            except Exception as e:
                print(f"Error fetching word of the day: {e}")
                continue
        
        return {
            'word': 'Serendipity',
            'definition': 'The occurrence and development of events by chance in a happy or beneficial way.',
            'example': 'A fortunate stroke of serendipity brought the two old friends together.'
        }
    
    def _get_merriam_webster_word(self):
        """Fetch word from Merriam-Webster API."""
        # This would require an API key in production
        url = "https://www.dictionaryapi.com/api/v3/references/collegiate/json/word"
        # For demo purposes, return a static word
        return {
            'word': 'Ephemeral',
            'definition': 'Lasting for a very short time.',
            'example': 'The ephemeral beauty of cherry blossoms.'
        }
    
    def _get_dictionary_api_word(self):
        """Fetch word from Dictionary API."""
        url = "https://api.dictionaryapi.dev/api/v2/entries/en/word"
        response = self.session.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                word_data = data[0]
                word = word_data.get('word', '')
                meanings = word_data.get('meanings', [])
                definition = ''
                example = ''
                
                if meanings and len(meanings) > 0:
                    definitions = meanings[0].get('definitions', [])
                    if definitions and len(definitions) > 0:
                        definition = definitions[0].get('definition', '')
                        examples = definitions[0].get('example', '')
                        if examples:
                            example = examples[0] if isinstance(examples, list) else examples
                
                self.log_api_call('Dictionary API', url, data, response.status_code)
                return {
                    'word': word,
                    'definition': definition,
                    'example': example
                }
        return None


class QuoteAPIService(APIService):
    """Service for fetching inspirational quotes."""
    
    def get_quote(self):
        """Fetch an inspirational quote."""
        apis = [
            self._get_quotable_quote,
            self._get_zenquotes_quote
        ]
        
        for api_func in apis:
            try:
                quote = api_func()
                if quote:
                    return quote
            except Exception as e:
                print(f"Error fetching quote: {e}")
                continue
        
        return {
            'text': 'The only way to do great work is to love what you do.',
            'author': 'Steve Jobs'
        }
    
    def _get_quotable_quote(self):
        """Fetch quote from Quotable API."""
        url = "https://api.quotable.io/random"
        response = self.session.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            quote = {
                'text': data.get('content', ''),
                'author': data.get('author', '')
            }
            self.log_api_call('Quotable API', url, data, response.status_code)
            return quote
        return None
    
    def _get_zenquotes_quote(self):
        """Fetch quote from ZenQuotes API."""
        url = "https://zenquotes.io/api/random"
        response = self.session.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                quote_data = data[0]
                quote = {
                    'text': quote_data.get('q', ''),
                    'author': quote_data.get('a', '')
                }
                self.log_api_call('ZenQuotes API', url, data, response.status_code)
                return quote
        return None


 