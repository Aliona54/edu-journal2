from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Attendance, Group, Student, User, Teacher

admin.site.register(User, UserAdmin)

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user_profile')
    list_display_links = ('id', 'name')
    search_fields = ('name', 'user_profile__username')

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'course')
    list_display_links = ('id', 'name')
    search_fields = ('name',)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'group')
    list_display_links = ('id', 'name')
    search_fields = ('name',)
    list_filter = ('group',)

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'date', 'present')
    list_display_links = ('id', 'student')
    list_filter = ('present', 'student__group')
    search_fields = ('student__name',)
    ordering = ('-date', '-id')
    autocomplete_fields = ('student',)
    
    # Массовое действие
    actions = ('mark_as_present',)

    @admin.action(
        description='Отметить выбранные как присутствовавшие',
        permissions=['change'],
    )
    def mark_as_present(self, request, queryset):
        count = queryset.update(present=True)
        self.message_user(request, f'Обновлено записей: {count}')

# Красивые заголовки админки
admin.site.site_header = 'Электронный журнал - Администрирование'
admin.site.index_title = 'Административная панель'
admin.site.site_title = 'ЭЖ Админ'