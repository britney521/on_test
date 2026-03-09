from datetime import datetime

from django.db import models
from ckeditor.fields import RichTextField
# Create your models here.

class User(models.Model):
    ROLE_CHOICES = [
        (0, '普通'),
        (1, '组长'),
    ]
    username = models.CharField(verbose_name='用户名', max_length=32)
    password = models.CharField(verbose_name='密码', max_length=64)
    avatar = models.ImageField(upload_to='avatar',verbose_name='头像',default='avatar/avatar.jpg')
    score = models.IntegerField(verbose_name='积分', default=0)
    create_time = models.DateTimeField(verbose_name='创建时间',auto_now_add=True)
    role = models.IntegerField(verbose_name='权限', choices=ROLE_CHOICES, default=0)  # 新增的权限字段

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'


class Problem(models.Model):
    DIFFICUTY_CHOICES = (
        ('简单', '简单'),
        ('中等', '中等'),
        ('困难', '困难'),
    )
    title = models.CharField(
        max_length=200,
        verbose_name="题目标题"
    )
    description = models.TextField(verbose_name="题目描述")
    input_description = models.TextField(verbose_name="输入描述")
    output_description = models.TextField(verbose_name="输出描述")
    score = models.IntegerField(verbose_name='获得积分', default=1,help_text='简单1分，中等2分，难3分')
    difficulty = models.CharField(
        max_length=10,
        verbose_name="难度等级",
        choices=DIFFICUTY_CHOICES,
    )
    tags = models.ForeignKey(
        'Tag',
        on_delete=models.CASCADE,
        verbose_name="标签"
    )

    class Meta:
        verbose_name = "题库编程题目"
        verbose_name_plural = "题库编程题目"

    def __str__(self):
        return self.title

# 题库标签
class Tag(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name="题库标签名称")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "题库编程题目标签"
        verbose_name_plural = "题库编程题目标签"

class Blog(models.Model):
    title = models.CharField(max_length=200, verbose_name="博客标题")
    image = models.ImageField(verbose_name="封面",upload_to='Blog/')
    content = RichTextField(verbose_name="博客内容")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    tags = models.ForeignKey('BTag',on_delete=models.CASCADE, verbose_name="标签")  # 使用 ManyToManyField 以支持多个标签
    view_count = models.PositiveIntegerField(default=0, verbose_name="浏览次数")
    author = models.CharField(max_length=100, verbose_name="发布者")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "我的博客"
        verbose_name_plural = "我的博客"

# 博客标签
class BTag(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name="标签名称")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "我的博客标签"
        verbose_name_plural = "我的博客标签"

# 基础知识点
class Points(models.Model):
    title = models.CharField(max_length=200, verbose_name="标题")
    content = RichTextField(verbose_name="内容")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', verbose_name="父级")
    view_count = models.PositiveIntegerField(default=0, verbose_name="浏览次数")
    author = models.CharField(max_length=100, verbose_name="发布者")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "基础知识"
        verbose_name_plural = "基础知识"


# # 知识点标签
# class PTag(models.Model):
#     name = models.CharField(max_length=200, unique=True, verbose_name="标签名称")
#
#     def __str__(self):
#         return self.name
#
#     class Meta:
#         verbose_name = "基础知识标签"
#         verbose_name_plural = "基础知识标签"


# 提交记录
class Submission(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="用户"
    )
    problem = models.ForeignKey(
        Problem,
        on_delete=models.CASCADE,
        verbose_name="题目"
    )
    submission_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name="提交时间",
    )
    code = models.TextField(verbose_name="提交代码")
    result = models.BooleanField(verbose_name="是否正确")

    class Meta:
        verbose_name = "题库编程题目提交记录"
        verbose_name_plural = "题库编程题目提交记录"

    def __str__(self):
        return f"{self.user.username} - {self.problem.id} - {self.result}"

# 公告
class Announcement(models.Model):
    title = models.CharField(max_length=200, verbose_name="公告标题")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="发布时间")
    creator = models.CharField(max_length=100, verbose_name="发布人")
    view_count = models.PositiveIntegerField(default=0, verbose_name="浏览次数")
    content = RichTextField(verbose_name="公告内容")

    class Meta:
        verbose_name = "系统公告"
        verbose_name_plural = "系统公告"

    def __str__(self):
        return self.title

# 测试用例
class TestCase(models.Model):
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name='test_cases',verbose_name="题目")
    input_data = models.TextField(help_text='输入数据，每个参数之间用;隔开')
    expected_output = models.TextField(help_text='预期输出结果')

    class Meta:
        verbose_name = '题库编程题目测试用例'
        verbose_name_plural = '题库编程题目测试用例'

    def __str__(self):
        return f"{self.problem.title} - {self.input_data[:50]}..."


class Exam(models.Model):
    title = models.CharField(max_length=200, verbose_name="考试名称")
    start_time = models.DateTimeField(verbose_name="考试时间")
    duration = models.PositiveIntegerField(verbose_name="考试时长（分钟）")
    deadline = models.DateTimeField(verbose_name="截止做答日期", null=True, blank=True)
    is_open = models.BooleanField(default=False, verbose_name="是否开放")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "考试"
        verbose_name_plural = "考试"

class Question(models.Model):
    QUESTION_TYPE_CHOICES = (
        ('选择题', '选择题'),
        ('填空题', '填空题'),
        ('判断题', '判断题'),
        ('编程题', '编程题'),
    )

    exam = models.ForeignKey('Exam', on_delete=models.CASCADE, related_name='questions', verbose_name="考试")
    title = models.CharField(max_length=200, verbose_name="题目标题")
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPE_CHOICES, verbose_name="题目类型")
    options = models.JSONField(blank=True, null=True, verbose_name="选择题选项")  # 用于存储选择题选项
    # 答案相关字段
    choice_answer = models.CharField(max_length=200, blank=True, null=True, verbose_name="选择题/填空题答案")
    score = models.IntegerField(verbose_name='分值', blank=True, null=True)
    is_true = models.BooleanField(default=False, verbose_name="判断题答案")  # 适用于判断题
    test_input = models.TextField(blank=True, null=True, verbose_name="编程题输入测试")  # 适用于编程题
    expected_output = models.TextField(blank=True, null=True, verbose_name="编程题预期输出")  # 适用于编程题

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "考试题目内容"
        verbose_name_plural = "考试题目内容"

# class Choice(models.Model):
#     question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices', verbose_name="题目")
#     text = models.CharField(max_length=200, verbose_name="选项内容")
#
#     def __str__(self):
#         return f"{self.question.title} - {self.text}"
#
#     class Meta:
#         verbose_name = "选项"
#         verbose_name_plural = "选项"

class ExamScore(models.Model):
    user = models.ForeignKey('User', on_delete=models.CASCADE, verbose_name="用户")
    exam = models.ForeignKey('Exam', on_delete=models.CASCADE, verbose_name="考试")
    score = models.PositiveIntegerField(verbose_name="分数")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    def __str__(self):
        return f"{self.user.username} - {self.exam.title} - {self.score}"

    class Meta:
        verbose_name = "考试成绩"
        verbose_name_plural = "考试成绩"

class QuesCase(models.Model):
    question = models.ForeignKey('Question', on_delete=models.CASCADE, related_name='test_cases', verbose_name="考试问题")
    input_data = models.TextField(help_text='输入数据，每个参数之间用;隔开')
    expected_output = models.TextField(help_text='预期输出结果')

    class Meta:
        verbose_name = '考试编程题用例'
        verbose_name_plural = '考试编程题用例'

    def __str__(self):
        return f"{self.question.title} - {self.input_data[:50]}..."

