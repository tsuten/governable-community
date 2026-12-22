from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Channel, Message


@login_required
def home(request, pk=None):
    channels = Channel.objects.select_related('organization').order_by(
        'organization__name', 'name'
    )
    members = (
        get_user_model()
        .objects.filter(is_active=True)
        .select_related('profile')
        .order_by('username')
    )

    if pk is None:
        selected = channels.first()
    else:
        selected = get_object_or_404(channels, pk=pk)

    messages = []
    if selected is not None:
        messages = (
            Message.objects.filter(channel=selected)
            .select_related('author__profile')
        )

    return render(
        request,
        'src/home.html',
        {
            'channels': channels,
            'members': members,
            'selected_channel': selected,
            'messages': messages,
        },
    )
