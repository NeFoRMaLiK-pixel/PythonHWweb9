import redis
from mongoengine import connect, Document, StringField, ListField, ReferenceField
import json
import re

connect(
    db='NeFoRMaL',
    host='mongodb+srv://Neformal:2002fikyc2002@cluster0.jkkgrxt.mongodb.net/'
)
cache = redis.Redis()

class Author(Document):
    fullname = StringField()

class Quote(Document):
    text = StringField()
    author = ReferenceField(Author)
    tags = ListField(StringField())

def search_quotes(query_type, value):
    cache_key = f'{query_type}:{value}'
    if (cached := cache.get(cache_key)):
        return json.loads(cached.decode())

    if query_type == 'name':
        regex = re.compile(f'^{value}', re.IGNORECASE)
        authors = Author.objects(fullname=regex)
        quotes = Quote.objects(author__in=authors)
    elif query_type == 'tag':
        regex = re.compile(f'^{value}', re.IGNORECASE)
        quotes = Quote.objects(tags__icontains=regex)
    elif query_type == 'tags':
        tags = value.split(',')
        quotes = Quote.objects(tags__in=tags)
    else:
        return []

    results = [q.text for q in quotes]
    cache.set(cache_key, json.dumps(results))
    return results

while True:
    command = input('>>> ')
    if command == 'exit': break
    if ':' not in command: continue

    key, val = command.split(':', 1)
    result = search_quotes(key.strip(), val.strip())
    print('\n'.join(result))
