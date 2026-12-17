from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username='author')
        cls.other = get_user_model().objects.create_user(username='reader')

    def test_public_empty_state(self):
        self.assertContains(self.client.get(reverse('blogs:home')), 'Публикаций пока нет.')

    def test_public_posts_newest_first(self):
        old = BlogPost.objects.create(owner=self.owner, title='First article', text='First content')
        BlogPost.objects.create(owner=self.other, title='Latest article', text='Latest content')
        response = self.client.get(reverse('blogs:home'))
        self.assertContains(response, 'First content')
        html = response.content.decode()
        self.assertLess(html.index('Latest article'), html.index('First article'))
        self.assertNotContains(response, reverse('blogs:edit', args=[old.pk]))

    def test_guest_cannot_create(self):
        url = reverse('blogs:new')
        for method in (self.client.get, self.client.post):
            self.assertRedirects(method(url), reverse('users:login') + '?next=' + url)

    def test_author_assigned_on_creation_and_preserved_on_edit(self):
        self.client.force_login(self.owner)
        data = {'title': 'Post', 'text': 'Original', 'owner': self.other.pk}
        self.assertRedirects(self.client.post(reverse('blogs:new'), data), reverse('blogs:home'))
        post = BlogPost.objects.get(title='Post')
        self.assertEqual(post.owner, self.owner)
        data['text'] = 'Edited'
        self.assertRedirects(self.client.post(reverse('blogs:edit', args=[post.pk]), data), reverse('blogs:home'))
        post.refresh_from_db()
        self.assertEqual((post.text, post.owner), ('Edited', self.owner))

    def test_foreign_and_missing_edit(self):
        post = BlogPost.objects.create(owner=self.owner, title='Public', text='Original')
        self.client.force_login(self.other)
        edit = reverse('blogs:edit', args=[post.pk])
        self.assertContains(self.client.get(reverse('blogs:home')), 'Original')
        self.assertNotContains(self.client.get(reverse('blogs:home')), edit)
        for url in (edit, reverse('blogs:edit', args=[post.pk + 100])):
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(self.client.post(url, {'title': 'Change', 'text': 'Change'}).status_code, 404)
        post.refresh_from_db()
        self.assertEqual(post.text, 'Original')

    def test_registration_signs_in_and_logout_requires_post(self):
        response = self.client.post(reverse('users:register'), {
            'username': 'new_writer', 'password1': 'writer-Strong-521!', 'password2': 'writer-Strong-521!',
        }, follow=True)
        self.assertContains(response, 'new_writer')
        url = reverse('users:logout')
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
