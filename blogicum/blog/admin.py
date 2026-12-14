from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group

from .models import Category, Location, Post, Comment, User

admin.site.unregister(User)


@admin.action(description='Скрыть выбранные категории')
def make_categories_unpublished(modeladmin, request, queryset):
    queryset.update(is_published=False)


@admin.action(description='Опубликовать выбранные категории')
def make_categories_published(modeladmin, request, queryset):
    queryset.update(is_published=True)


@admin.action(description='Приостановить публикации (Админ-сокрытие)')
def suspend_posts(modeladmin, request, queryset):
    queryset.update(is_admin_suspended=True, is_published=False)


@admin.action(description='Восстановить публикации (Админ-одобрение)')
def resume_posts(modeladmin, request, queryset):
    queryset.update(is_admin_suspended=False, is_published=True)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('id', 'username', 'email', 'first_name',
                    'last_name', 'posts_count')
    search_fields = ('username', 'email')
    list_filter = ('username', 'email')
    list_display_links = ('username', 'id')
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name')})
    )

    @admin.display(description='Постов у пользователя')
    def posts_count(self, obj):
        return obj.posts.count()


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    search_fields = ('text',)
    list_display = (
        'id', 'title', 'author', 'text', 'category', 'pub_date',
        'location', 'is_published', 'is_admin_suspended', 'created_at'
    )
    list_display_links = ('title',)
    list_editable = (
        'category', 'is_published', 'is_admin_suspended', 'location'
    )
    list_filter = (
        'is_published', 'is_admin_suspended', 'category', 'created_at'
    )
    empty_value_display = '-пусто-'
    actions = [suspend_posts, resume_posts]
    list_per_page = 15  # Пагинация таблиц в админке


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('title',)
    list_display = ('pk', 'title', 'description', 'slug',
                    'is_published', 'created_at')
    list_editable = ('slug', 'is_published')
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'
    actions = [make_categories_unpublished, make_categories_published]
    list_per_page = 20


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    search_fields = ('name',)
    list_display = ('pk', 'name', 'is_published', 'created_at')
    list_editable = ('is_published',)
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'
    list_per_page = 20


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('text', 'post', 'author', 'created_at')
    list_filter = ('author', 'created_at')
    search_fields = ('text', 'author__username', 'post__title')
    list_per_page = 25


admin.site.unregister(Group)
