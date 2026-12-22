from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Channel, Message, Organization, Profile


class EmailLoginTests(TestCase):
    def test_login_page_asks_for_email_and_password(self):
        response = self.client.get(reverse('account_login'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="login"')
        self.assertContains(response, 'name="password"')
        self.assertNotContains(response, 'name="username"')

    def test_login_with_email_and_password(self):
        user = get_user_model().objects.create_user(
            username='member', email='member@example.com', password='Sup3r-secret!'
        )

        response = self.client.post(
            reverse('account_login'),
            {'login': 'member@example.com', 'password': 'Sup3r-secret!'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)


class ProfileTests(TestCase):
    def test_profile_is_created_with_new_user(self):
        user = get_user_model().objects.create_user(username='newbie', password='x')

        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(user.profile.display_name, '')


class ChannelPageTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='member', email='member@example.com', password='Sup3r-secret!'
        )
        organization = Organization.objects.create(name='Gov')
        self.general = Channel.objects.create(organization=organization, name='general')
        self.random = Channel.objects.create(organization=organization, name='random')
        Message.objects.create(channel=self.general, author=self.user, content='general-msg')
        Message.objects.create(channel=self.random, author=self.user, content='random-msg')

    def test_requires_login(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('account_login'), response['Location'])

    def test_shows_only_messages_of_selected_channel(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('channel_detail', args=[self.random.pk]))

        self.assertContains(response, 'random-msg')
        self.assertNotContains(response, 'general-msg')
        self.assertContains(response, reverse('channel_detail', args=[self.general.pk]))

    def test_message_author_shows_display_name(self):
        self.user.profile.display_name = 'つてん'
        self.user.profile.save()
        self.client.force_login(self.user)

        response = self.client.get(reverse('channel_detail', args=[self.general.pk]))

        self.assertContains(response, '<strong>つてん</strong>')

    def test_sidebar_shows_current_user_at_bottom(self):
        self.user.profile.display_name = 'サイドバー太郎'
        self.user.profile.save()
        self.client.force_login(self.user)

        response = self.client.get(reverse('home'))

        self.assertContains(response, '<span class="user-name">サイドバー太郎</span>')

    def test_posting_creates_message_in_selected_channel(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('channel_detail', args=[self.random.pk]), {'content': 'new-msg'}
        )

        self.assertRedirects(response, reverse('channel_detail', args=[self.random.pk]))
        self.assertTrue(Message.objects.filter(channel=self.random, author=self.user, content='new-msg').exists())

    def test_posting_blank_content_is_ignored(self):
        self.client.force_login(self.user)

        self.client.post(reverse('channel_detail', args=[self.random.pk]), {'content': '   '})

        self.assertEqual(Message.objects.filter(channel=self.random).count(), 1)

    def test_profile_settings_updates_profile(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('home'), {'form': 'profile', 'display_name': '新しい名前', 'bio': '自己紹介'}
        )

        self.assertRedirects(response, reverse('home'))
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.display_name, '新しい名前')
        self.assertEqual(self.user.profile.bio, '自己紹介')

    def test_invalid_profile_settings_keeps_modal_open(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('home'), {'form': 'profile', 'display_name': 'x' * 51})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="settings-modal" >')
        self.assertTrue(response.context['show_settings'])

    def test_home_selects_first_channel(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('home'))

        self.assertEqual(response.context['selected_channel'], self.general)

    def test_lists_members_in_right_panel(self):
        get_user_model().objects.create_user(username='hanako', password='x')
        get_user_model().objects.create_user(username='ghost', password='x', is_active=False)
        self.client.force_login(self.user)

        response = self.client.get(reverse('home'))

        self.assertContains(response, 'hanako')
        self.assertContains(response, 'class="members"')
        self.assertNotContains(response, 'ghost')

    def test_shows_author_avatar(self):
        self.user.profile.avatar = 'avatars/member.png'
        self.user.profile.save()
        self.client.force_login(self.user)

        response = self.client.get(reverse('channel_detail', args=[self.general.pk]))

        self.assertContains(response, '<img class="avatar" src="/media/avatars/member.png"')
