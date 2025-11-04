import pika
from mongoengine import connect, Document, StringField, BooleanField
from bson import ObjectId

# Подключение к MongoDB
connect(
    db='NeFoRMaL',
    host='mongodb+srv://Neformal:2002fikyc2002@cluster0.jkkgrxt.mongodb.net/'
)

# Модель контакта
class Contact(Document):
    fullname = StringField(required=True)
    email = StringField(required=True)
    is_sent = BooleanField(default=False)

def send_email_stub(email, fullname):
    print(f"Письмо отправлено на {email} ({fullname})")

def callback(ch, method, properties, body):
    contact_id = body.decode()
    contact = Contact.objects(id=ObjectId(contact_id)).first()
    if contact and not contact.is_sent:
        send_email_stub(contact.email, contact.fullname)
        contact.is_sent = True
        contact.save()
        print(f"Контакт {contact.fullname} обновлен (is_sent=True)")
    ch.basic_ack(delivery_tag=method.delivery_tag)

# Подключение к RabbitMQ
connection = pika.BlockingConnection(pika.ConnectionParameters('localhost', 5674))
channel = connection.channel()
channel.queue_declare(queue='email_queue')
channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue='email_queue', on_message_callback=callback)

print('Ожидание сообщений. Для выхода нажмите CTRL+C')
channel.start_consuming()