import pika
from mongoengine import connect, Document, StringField, BooleanField
from bson import ObjectId

connect(
    db='NeFoRMaL',
    host='mongodb+srv://Neformal:2002fikyc2002@cluster0.jkkgrxt.mongodb.net/'
)

class Contact(Document):
    fullname = StringField(required=True)
    email = StringField(required=True)
    phone = StringField(required=True)
    preferred_method = StringField(required=True, choices=['sms', 'email'])
    is_sent = BooleanField(default=False)

def send_sms_stub(phone, fullname):
    print(f"SMS отправлено на {phone} ({fullname})")

def callback(ch, method, properties, body):
    try:
        contact_id = body.decode()
        contact = Contact.objects(id=ObjectId(contact_id)).first()
        if contact and not contact.is_sent and contact.preferred_method == 'sms':
            send_sms_stub(contact.phone, contact.fullname)
            contact.is_sent = True
            contact.save()
            print(f"Контакт {contact.fullname} обновлен (is_sent=True)")
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"Ошибка в callback: {e}")
        ch.basic_ack(delivery_tag=method.delivery_tag)

connection = pika.BlockingConnection(pika.ConnectionParameters('localhost', 5674))
channel = connection.channel()
channel.queue_declare(queue='sms_queue')
channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue='sms_queue', on_message_callback=callback)

print('Ожидание SMS сообщений. Для выхода нажмите CTRL+C')
channel.start_consuming()