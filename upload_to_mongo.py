import json
from mongoengine import connect, Document, StringField, ListField, ReferenceField

# Подключение к базе (вставь свой URI сюда)
connect(
    db='NeFoRMaL',
    host='mongodb+srv://Neformal:2002fikyc2002@cluster0.jkkgrxt.mongodb.net/'
)
# Модель автора
class Author(Document):
    fullname = StringField(required=True, unique=True)
    born_date = StringField()
    born_location = StringField()
    description = StringField()

# Модель цитаты
class Quote(Document):
    text = StringField()
    author = ReferenceField(Author)
    tags = ListField(StringField())

# Загрузка авторов с защитой от дублей (в JSON и в базе)
with open('authors.json', encoding='utf-8') as f:
    authors_data = json.load(f)
    seen = set()
    for entry in authors_data:
        name = entry['fullname']
        if name in seen:
            continue
        seen.add(name)
        if not Author.objects(fullname=name).first():
            Author(**entry).save()

# Загрузка цитат с проверкой, чтобы не было дублей
with open('quotes.json', encoding='utf-8') as f:
    quotes_data = json.load(f)
    for entry in quotes_data:
        author = Author.objects(fullname=entry['author']).first()
        if author and not Quote.objects(text=entry['text'], author=author).first():
            Quote(text=entry['text'], author=author, tags=entry['tags']).save()
