from django.contrib.auth.backends import BaseBackend
# from django.contrib.auth.models import User
from users.models import CustomUser

class EmailBackEnd(BaseBackend):
    def authenticate(self, request, username = None, password = None, **kwargs):
        try:
            email=username
            user_instance=CustomUser.objects.get(email=email)
            if user_instance.check_password(password):
                return user_instance
            else:
                None
        except:
            return None
    def get_user(self, user_id):
        try:
            user_instance=CustomUser.objects.get(id=user_id)
            return user_instance
        except:
            return None           
