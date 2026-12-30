from django.contrib import admin

from .models import Comment, Like, Notification, Post, SavedPost, Story


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'caption', 'created_at']
    search_fields = ['caption', 'author__username']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'post', 'parent', 'created_at']


admin.site.register([Like, SavedPost, Story, Notification])
