from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.contrib.auth.models import User


class RegistrationView(CreateView):
    model = User
    fields = ['username', 'password']
    template_name = 'registration.html'
    success_url = reverse_lazy('blog:index'),
