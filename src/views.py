from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm
from .models import Channel, Message

EMOJIS = ['😀', '😂', '😊', '😍', '🥳', '👍', '🙏', '🎉', '🔥', '✅', '❤️', '🤔', '👀', '🙌', '💡', '🚀', '😅', '🍣', '🍵', '✨', '📌', '🗓️', '💬', '😢']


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

    profile_form = ProfileForm(instance=request.user.profile)
    show_settings = False
    if request.method == 'POST' and request.POST.get('form') == 'profile':
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if profile_form.is_valid():
            profile_form.save()
            return redirect(request.path)
        show_settings = True
    elif request.method == 'POST' and selected is not None:
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(channel=selected, author=request.user, content=content)
        return redirect('channel_detail', pk=selected.pk)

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
            'emojis': EMOJIS,
            'profile_form': profile_form,
            'show_settings': show_settings,
        },
    )
