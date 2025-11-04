import pika
from faker import Faker
from mongoengine import connect, Document, StringField, BooleanField
import random

# Подключение к MongoDB
connect(
    db='NeFoRMaL',
    host='mongodb+srv://Neformal:2002fikyc2002@cluster0.jkkgrxt.mongodb.net/'
)

# Модель контакта
class Contact(Document):
    fullname = StringField(required=True)
    email = StringField(required=True)
    phone = StringField(required=True)
    preferred_method = StringField(required=True, choices=['sms', 'email'])
    is_sent = BooleanField(default=False)

try:
    # Подключение к RabbitMQ
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost', 5674))
    channel = connection.channel()
    channel.queue_declare(queue='email_queue')
    channel.queue_declare(queue='sms_queue')

    fake = Faker()
    num_contacts = 10  # Количество фейковых контактов

    for _ in range(num_contacts):
        preferred = random.choice(['sms', 'email'])
        contact = Contact(
            fullname=fake.name(),
            email=fake.email(),
            phone=fake.phone_number(),
            preferred_method=preferred
        ).save()
        queue = 'sms_queue' if preferred == 'sms' else 'email_queue'
        channel.basic_publish(
            exchange='',
            routing_key=queue,
            body=str(contact.id)
        )
        print(f'Контакт {contact.fullname} добавлен и отправлен в очередь {queue}')

    connection.close()
except Exception as e:
    print(f"Ошибка: {e}")