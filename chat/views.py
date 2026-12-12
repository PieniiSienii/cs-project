from django.shortcuts import render, redirect, get_object_or_404
from .models import Message
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.db import connection

def index(request):
    return render(request, 'chat/index.html')

def chat(request):
    if request.method == 'POST' and request.user.is_authenticated:
        content = request.POST.get('content')
        Message.objects.create(user=request.user, content=content)
        return redirect('chat')
    messages = Message.objects.order_by('-timestamp')
    return render(request, 'chat/chat.html', {'messages': messages})

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        #FIX
        # try:
        #     validate_password(password)
        # except ValidationError as e:
        #     return(render(request, 'chat/register.html', {'errors': e.messages}))
        User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'chat/register.html')

@login_required
def delete_message(request, message_id):
    if request.method == 'POST':
        message = get_object_or_404(Message, id=message_id)
        #FIX
        # message = get_object_or_404(Message, id=message_id, user=request.user)
        message.delete()
    return redirect('chat')

@login_required
def edit_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    #FIX
    # message = get_object_or_404(Message, id=message_id, user=request.user)
    if request.method == 'POST':
        message.content = request.POST.get('content')
        message.save()
        return redirect('chat')
    return render(request, 'chat/edit.html', {'message': message})

def search(request):
    q = request.GET.get('q', '')
    results = []
    if q:
        query = f"SELECT content, timestamp FROM chat_message WHERE content LIKE '%{q}%'"
        with connection.cursor() as cursor:
            cursor.execute(query)
            results = cursor.fetchall()
        #FIX
        # query = f"SELECT content, timestamp FROM chat_message WHERE content LIKE %s"
        # with connection.cursor() as cursor:
        #     cursor.execute(query, ['%' + q + '%'])
        #     results = cursor.fetchall()

    return render(request, 'chat/search.html', {'results': results, 'q': q})