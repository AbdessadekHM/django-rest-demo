from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from .models import Post, Comment

class ProjectAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('admin_test', 'admin@example.com', 'pass')
        self.user = User.objects.create_user('user_test', 'user@example.com', 'pass')
        
    def test_admin_can_post(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post('/api/posts/', {'title': 'Admin Post', 'content': 'Content'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 1)
        
    def test_user_cannot_post(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/posts/', {'title': 'User Post', 'content': 'Content'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Post.objects.count(), 0)
        
    def test_user_can_comment(self):
        post = Post.objects.create(title='T', content='C', author=self.admin)
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/comments/', {'post': post.id, 'content': 'Nice'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 1)
        
    def test_unauthenticated_cannot_comment(self):
        post = Post.objects.create(title='T', content='C', author=self.admin)
        response = self.client.post('/api/comments/', {'post': post.id, 'content': 'Nice'})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Comment.objects.count(), 0)
        
    def test_everyone_can_read_posts(self):
        Post.objects.create(title='T', content='C', author=self.admin)
        response = self.client.get('/api/posts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

