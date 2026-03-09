from django.contrib import admin

# Register your models here.
from .models import User, Problem, Submission, TestCase, Tag, Announcement, Exam, Question, ExamScore, QuesCase, Points, Blog, BTag


class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'password', 'create_time')
admin.site.register(User, UserAdmin)

class ProblemAdmin(admin.ModelAdmin):
    list_display = ('id', 'title','tags','difficulty')
admin.site.register(Problem, ProblemAdmin)

class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('user','problem','submission_time','result')
admin.site.register(Submission, SubmissionAdmin)

class TestCaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'problem','input_data','expected_output')

admin.site.register(TestCase, TestCaseAdmin)


class QuesCaseAdmin(admin.ModelAdmin):
    list_display = ('question','input_data','expected_output')

admin.site.register(QuesCase, QuesCaseAdmin)

admin.site.register(Tag)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title','view_count','creator','created_at')
admin.site.register(Announcement, AnnouncementAdmin)

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_time', 'duration')
    search_fields = ('title',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('title', 'question_type', 'exam')
    list_filter = ('question_type', 'exam')
    search_fields = ('title',)


@admin.register(ExamScore)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ('user', 'exam', 'score', 'created_at')
    list_filter = ('exam',)
    search_fields = ('user__username',)



class PointsAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'create_time', 'view_count')  # 要显示的字段
    search_fields = ('title', 'author')  # 允许搜索的字段
    list_filter = ('create_time',)  # 过滤器
    ordering = ('-create_time',)  # 默认排序

class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'create_time', 'view_count')  # 要显示的字段
    search_fields = ('title', 'author')  # 允许搜索的字段
    list_filter = ('tags', 'create_time')  # 过滤器
    ordering = ('-create_time',)


class PTagAdmin(admin.ModelAdmin):
    list_display = ('name',)  # 要显示的字段
    search_fields = ('name',)  # 允许搜索的字段

# 注册模型
admin.site.register(Points, PointsAdmin)
admin.site.register(Blog, BlogAdmin)
admin.site.register(BTag)