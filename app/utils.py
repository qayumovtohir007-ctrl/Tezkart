import random
from django.core.mail import send_mail

def generate_code():
    return random.randint(100000, 999999)

def send_register_email(to_email, code):
    subject = "Tasdiqlash kodi"
    message = f"Sizning kodingiz: {code}"
    from_email = "admin@novamarket.uz"

    send_mail(subject, message, from_email, [to_email])

def send_reset_email(email, code):
    send_mail(
        subject="Parolni tiklash kodi",
        message=f"Sizning kod: {code}",
        from_email="your@email.com",
        recipient_list=[email],
        fail_silently=False,
    )