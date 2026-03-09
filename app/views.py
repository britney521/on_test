import ast
import io
import json
import subprocess
import sys
from datetime import datetime

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q, FloatField, Case, When, F, OuterRef, Subquery, Max
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_protect, csrf_exempt

from app.all_form import RegisterForm, LoginForm, UserForm
from app.models import User, Submission, Problem, TestCase, Announcement, Blog, Exam, Points, QuesCase, ExamScore
from utils_.main import *


# Create your views here.
# 登入
def login_(request):
    '''登录'''
    if request.method == 'GET':
        form = LoginForm()
        return render(request, 'login.html', {'form': form})
    form = LoginForm(data=request.POST)
    if form.is_valid():
        username = form.cleaned_data['username']
        user_object = User.objects.filter(
            **form.cleaned_data
        ).first()
        # 普通用户
        if user_object:
            request.session['user'] = {'username': user_object.username,
                                       'id': user_object.id,
                                       'avatar': user_object.avatar.url,
                                       'role': user_object.get_role_display()}  # 写入服务器的session，同时随机数存入了用户的cookie
            messages.success(request, '登录成功')
            return redirect('/index/')
        messages.success(request, '登录失败')
    form.add_error('username', '用户名不存在')
    return render(request, 'login.html', {'form': form})


# 登出
def logout(request):
    '''注销'''
    request.session.clear()  # 清除session
    return redirect('/login/')


# 注册
def register(request):
    '''注册'''
    if request.method == 'GET':
        form = RegisterForm()
        return render(request, 'register.html', {'form': form})
    form = RegisterForm(data=request.POST, files=request.FILES)
    if form.is_valid():
        form.cleaned_data.pop('comfirmpassword')  # pop拿走以后就没有了
        User.objects.create(
            **form.cleaned_data
        )
        messages.success(request, '注册成功')
        print('注册成功')
        return redirect('login')
    print(form.errors)
    return render(request, 'register.html', {'form': form})


# 编辑用户信息
def edit_user(request):
    user = User.objects.get(pk=request.session['user']['id'])
    if request.method == 'POST':
        form = UserForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            user = form.save(commit=False)
            user.password = form.cleaned_data['password']
            user.save()
            return redirect('edit_user')  # 重定向到某个视图
    else:
        form = UserForm(instance=user)
    return render(request, 'edit_user.html', {'form': form})


# 如果你想要获取积分排名
def get_score_rank(user):
    # 使用window函数来计算排名
    rank = User.objects.filter(score__gt=user.score).count() + 1
    return rank


# 首页
def index(request):
    tag = request.GET.get('tag', '')
    # 计算每个用户答对的不同题目数量
    user_rankings = (
        Submission.objects.filter(result=True)  # 过滤出正确的提交
        .values('user', 'problem')  # 按用户和题目分组，确保每道题目只计一次
        .distinct()  # 对 (user, problem) 组合去重
        .values('user')  # 按用户分组
        .annotate(correct_problem_count=Count('problem', distinct=True))  # 统计每个用户答对的题目数量
        .order_by('-correct_problem_count')  # 按答对题目数量降序排序
    )
    # 获取答题正确数排名前十，排除同一题多个正确提交
    top_five_correct = user_rankings[:5]
    top_five_correct_list = []
    # 展示前五名用户的答对题目数量
    for user_stat in top_five_correct:
        user = User.objects.get(id=user_stat['user'])  # 获取用户对象
        top_five_correct_list.append({'user': user, 'correct': user_stat['correct_problem_count']})

    # 获取本月答题排名前十
    first_day_of_month = datetime.now().replace(day=1)
    # 统计本月每个用户答对的不同题目数量，并取前五名
    top_five_correct_this_month = (
        Submission.objects.filter(result=True, submission_time__gte=first_day_of_month)  # 过滤出本月正确的提交
        .values('user', 'problem')  # 按用户和题目分组，确保每道题目只计一次
        .distinct()  # 对 (user, problem) 组合去重
        .values('user')  # 按用户分组
        .annotate(correct_problem_count=Count('problem', distinct=True))  # 统计每个用户答对的题目数量
        .order_by('-correct_problem_count')[:5]  # 按答对题目数量降序排序并取前五名
    )
    top_ten_this_month = []
    for user_stat in top_five_correct_this_month:
        user = User.objects.get(id=user_stat['user'])  # 获取用户对象
        top_ten_this_month.append({'user': user, 'correct': user_stat['correct_problem_count']})

    # 获取今日答题排名前十
    today = datetime.now().date()
    # 统计今天每个用户答对的不同题目数量，并取前五名
    top_five_correct_today = (
        Submission.objects.filter(result=True, submission_time__date=today)  # 过滤出今天正确的提交
        .values('user', 'problem')  # 按用户和题目分组，确保每道题目只计一次
        .distinct()  # 对 (user, problem) 组合去重
        .values('user')  # 按用户分组
        .annotate(correct_problem_count=Count('problem', distinct=True))  # 统计每个用户答对的题目数量
        .order_by('-correct_problem_count')[:5]  # 按答对题目数量降序排序并取前五名
    )

    top_ten_today = []
    # 展示前五名用户今天的答对题目数量
    for user_stat in top_five_correct_today:
        user = User.objects.get(id=user_stat['user'])  # 获取用户对象
        top_ten_today.append({'user': user, 'correct': user_stat['correct_problem_count']})

    current_user_rank = None
    current_user_correct_count = 0

    # 获取当前用户答题数
    user = User.objects.get(id=request.session['user']['id'])
    # current_user_submissions_count = user.submission_set.filter(result=True).values('problem_id').distinct().count()

    # 当前用户排名
    for rank, user_stat in enumerate(user_rankings, start=1):
        if user_stat['user'] == user.id:
            # current_user_rank = rank
            current_user_correct_count = user_stat['correct_problem_count']  # 获取当前用户的答对题目数

    # 如果当前用户没有排名（即没有答对任何题目）
    # if current_user_rank is None:
    #     current_user_rank = len(user_rankings) + 1  # 当前用户排在最后
    #     current_user_correct_count = 0  # 确保答对题目数为 0
    current_user_rank = get_score_rank(user)
    # 获取各难度级别上用户答对题目的数量，排除同一题的重复记录
    difficulty_correct_counts = Submission.objects.filter(
        user=user, result=True
    ).values('problem_id', 'problem__difficulty').distinct()
    difficulty_correct_counts_dict = {'简单': 0, '中等': 0, '难': 0}
    for item in difficulty_correct_counts:
        difficulty_correct_counts_dict[item['problem__difficulty']] += 1

    # 获取对应标签题目
    if tag and tag != '#all':
        # 获取特定标签的题目
        problems = Problem.objects.filter(tags__name__contains=tag.strip('#')).all()
    else:
        # 获取所有题目
        problems = Problem.objects.all().order_by('score')

    # # 计算每个题目的提交用户数和提交正确的用户数
    for problem in problems:
        # 计算提交该题目的不同用户数量
        problem.submit_users_count = Submission.objects.filter(problem=problem).values('user').distinct().count()
        # 计算提交该题目并答对的不同用户数量
        problem.correct_users_count = Submission.objects.filter(problem=problem, result=True).values(
            'user').distinct().count()
        # 检查当前用户是否答对过该题目
        problem.user_is_corret = Submission.objects.filter(problem=problem, result=True, user=user).exists()
        # print(problem.submit_users_count, problem.correct_users_count)
    # 计算正确率并更新每个问题实例
    for problem in problems:
        if problem.submit_users_count == 0:
            problem.correct_rate = 0
        else:
            problem.correct_rate = (problem.correct_users_count / problem.submit_users_count) * 100

    # 统计题目的数量
    all_problems = len(Problem.objects.all())

    # 分页
    paginator = Paginator(problems, 20)  # 10个问题每页
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 获取所有标签
    tags = Problem.objects.values_list('tags__name', flat=True).distinct()

    return render(request, 'index.html', {
        'top_five_correct': top_five_correct_list,
        'top_ten_this_month': top_ten_this_month,
        'top_ten_today': top_ten_today,
        'current_user_rank': current_user_rank,
        'current_user_submissions_count': current_user_correct_count,
        'difficulty_correct_counts': difficulty_correct_counts_dict,
        'all_problems': all_problems,
        'Problems': page_obj,
        'tags': tags,
        'tag': tag.strip('#'),
        'user': user
    })


# 题目详情页
def problem_detail(request, problem_id):
    # 获取特定的题目实例
    problem = get_object_or_404(Problem, pk=problem_id)
    # 获取该用户是否答对过此题
    user = User.objects.get(id=request.session['user']['id'])
    submission = Submission.objects.filter(
        user=user, problem=problem, result=True
    ).first()

    # ��染详情页面
    return render(request, 'detail.html', {'problem': problem, 'submission': submission})


# 提交代码
@csrf_exempt
def submit_code(request):
    if request.method == 'POST':
        # 获取当前用户答题数
        user = User.objects.get(id=request.session['user']['id'])
        code = request.POST.get('code', '')
        id = request.POST.get('id', '')
        problem = Problem.objects.get(id=id)
        # 获取该问题的测试用例
        test_cases = TestCase.objects.filter(problem=problem).all()
        test_results = []
        test_data = []
        # 校验每个测试数据
        for case in test_cases:
            try:
                res = evaluate_python_code(code, case)
            except Exception as e:
                print('error:', e)
                res = False
            if not res:
                test_data.append({'input': case.input_data, 'output': case.expected_output})
            test_results.append(res)
            # 根据测试结果设置提交结果

        # 检查当前用户是否答对过该题目
        user_is_corret = Submission.objects.filter(problem=problem, result=True, user=user).exists()
        if not user_is_corret:

            # 保存提交记录
            submission = Submission(
                user=user,
                problem=problem,  # 假设只有一个问题
                code=code,
            )
            if all(test_results):
                submission.result = True
                user.score += problem.score
                user.save()
                messages.success(request, '测试成功')
            else:
                submission.result = False
                messages.success(request, '测试失败')
            submission.save()
            # test_data 测试信息  result 测试结果
            return JsonResponse({'test_data': test_data, 'result': submission.result})
        else:
            if all(test_results):
                result = True
                messages.success(request, '测试成功')
            else:
                result = False
                messages.success(request, '测试失败')
            return JsonResponse({'test_data': test_data, 'result': result})
    return render(request, 'detail.html')


# 公告
def announcement_detail(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    announcement.view_count = announcement.view_count + 1
    announcement.save()
    return render(request, 'ann_detail.html', {'announcement': announcement})


# 博客
def blog_list(request):
    query = request.GET.get('q')  # 获取搜索关键字
    if query:
        # 根据标题和内容搜索
        blogs = Blog.objects.filter(title__icontains=query) | Blog.objects.filter(content__icontains=query)
    else:
        # 如果没有搜索关键字，显示所有博客
        blogs = Blog.objects.all().order_by('id')

    # 分页
    paginator = Paginator(blogs, 5)  # 每页显示 5 篇博客
    page_number = request.GET.get('page')  # 获取当前页码
    page_obj = paginator.get_page(page_number)  # 获取当前页的博客列表

    # 获取最新文章
    latest_articles = Blog.objects.order_by('-create_time')[:5]  # 获取最新的 5 篇文章
    # 获取热门文章（可以根据逻辑选择热门文章，比如基于评论数等）
    popular_articles = Blog.objects.order_by('-view_count')[:5]  # 获取热门的 5 篇文章（需要在 Blog 模型中定义 total_score）

    return render(request, 'blog_list.html', {
        'page_obj': page_obj,
        'latest_articles': latest_articles,
        'popular_articles': popular_articles,
    })


# 博客详情
def blog_detail(request, blog_id):
    # 获取特定博客文章
    blog = get_object_or_404(Blog, id=blog_id)

    # 增加浏览次数
    blog.view_count += 1
    blog.save()

    return render(request, 'blog_detail.html', {'blog': blog})


from django.utils import timezone


# 考试列表
def exam_list(request):
    # 获取当前时间
    now = timezone.now()
    # 获取搜索关键词
    query = request.GET.get('q', '')
    # 查询考试列表，支持搜索 并且截止日期还没过
    exams = Exam.objects.filter(title__icontains=query, is_open=True, deadline__gt=now).order_by('start_time')

    # 分页设置
    paginator = Paginator(exams, 6)  # 每页显示 6 个考试
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 渲染模板，传递上下文
    context = {
        'page_obj': page_obj,
        'request': request,  # 传递请求以便在模板中使用
    }
    return render(request, 'exam_list.html', context)


from django.db import models


# 考试详情
def exam_detail(request, exam_id):
    # 获取指定 ID 的考试
    exam = get_object_or_404(Exam, id=exam_id)
    # 获取该考试的所有题目
    questions = exam.questions.all()
    # 将分钟转换为秒数
    duration_in_seconds = exam.duration * 60

    # 按题目类型分类并排序
    ordered_questions = questions.order_by(
        Case(
            When(question_type='选择题', then=1),
            When(question_type='填空题', then=2),
            When(question_type='判断题', then=3),
            When(question_type='编程题', then=4),
            output_field=models.IntegerField(),
        )
    )

    # 按题目类型分类
    choice_questions = questions.filter(question_type='选择题')
    fill_blank_questions = questions.filter(question_type='填空题')
    true_false_questions = questions.filter(question_type='判断题')
    programming_questions = questions.filter(question_type='编程题')
    # 渲染模板，传递上下文
    context = {
        'exam': exam,
        'questions': ordered_questions,
        'duration_in_seconds': duration_in_seconds,
        'choice_questions': choice_questions,
        'fill_blank_questions': fill_blank_questions,
        'true_false_questions': true_false_questions,
        'programming_questions': programming_questions,
    }
    return render(request, 'exam_detail.html', context)


# 检查编程题
def check_programming_question(code, id):
    # 假设使用 Python 3 编写的 evaluate_python_code() 函数来检查代码
    # 获取该问题的测试用例
    test_cases = QuesCase.objects.filter(question_id=id).all()
    test_results = []
    test_data = []
    # 校验每个测试数据
    for case in test_cases:
        try:
            res = evaluate_python_code(code, case)
        except Exception as e:
            print('error:', e)
            res = False
        if not res:
            test_data.append({'input': case.input_data, 'output': case.expected_output})
        test_results.append(res)

    return test_results


# 提交考试
@csrf_exempt  # 视情况添加 CSRF 保护
def submit_exam(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)  # 解析 JSON 数据
            examid = data.pop('examid')
            # 获取指定 ID的考试
            exam = get_object_or_404(Exam, id=examid)
            # 获取该考试的所有题目
            questions = exam.questions.all()

            # 按题目类型分类并排序
            ordered_questions = questions.order_by(
                Case(
                    When(question_type='选择题', then=1),
                    When(question_type='填空题', then=2),
                    When(question_type='判断题', then=3),
                    When(question_type='编程题', then=4),
                    output_field=models.IntegerField(),
                )
            )
            # 处理答案数据
            total_score = 0  # 用于累计总分数
            for index, question in enumerate(ordered_questions):
                question_id = 'question_' + str(index + 1)  # 转换为字符串以便与 data 中的键匹配
                if question_id in data:
                    user_answer = data[question_id]

                    # 根据题目类型判断答案是否正确，并累加得分
                    if question.question_type == '选择题' or question.question_type == '填空题':
                        if user_answer == question.choice_answer:  # 假设 choice_answer 存储正确答案
                            total_score += question.score
                    elif question.question_type == '判断题':
                        answer_dict = {'false': False, 'true': True}
                        user_answer = answer_dict[user_answer]
                        if user_answer == question.is_true:
                            total_score += question.score
                    elif question.question_type == '编程题':
                        # 假设编程题的答案是存储的 expected_output 字段（简单示例）
                        tests = check_programming_question(user_answer, question.id)
                        if all(tests):
                            total_score += question.score

                    print(
                        f"题目 ID: {question_id}, 用户答案: {user_answer},答案:{question.choice_answer}, 累计得分: {total_score}")

            # 保存考试成绩
            user = User.objects.get(id=request.session['user']['id'])
            ExamScore.objects.create(user=user, exam=exam, score=total_score)

            return JsonResponse({'status': 'success', 'message': f'答案已提交您的总分{total_score}'})
        except Exception as e:
            print(e)
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': '无效请求'}, status=400)


def build_tree():
    # 获取所有基础知识点，包括它们的id
    points_list = Points.objects.all().order_by('id')

    # 初始化一个列表来存储树结构
    tree = []

    # 遍历所有基础知识点
    for point in points_list:
        # 如果是一级标题（没有父级）
        if point.parent is None:
            # 创建一个字典来存储一级标题及其子标题
            primary = {
                'id': point.id,
                'title': point.title,
                'children': []
            }
            # 找到所有子标题
            for child in point.children.all():
                child_dict = {
                    'id': child.id,
                    'title': child.title
                }
                primary['children'].append(child_dict)
            # 将一级标题添加到树结构中
            tree.append(primary)

    return tree


# 基础知识
def point_list(request):
    # 构建树状结构
    tree = build_tree()
    print('tree: %s' % tree)
    return render(request, 'point_list.html', {'tree': tree})


# 博客详情
def point_detail(request, blog_id):
    # 获取特定博客文章
    blog = get_object_or_404(Points, id=blog_id)

    # 增加浏览次数
    blog.view_count += 1
    blog.save()

    # 获取上一篇和下一篇文章
    try:
        prev_blog = Points.objects.filter(id__lt=blog.id).order_by('-id').first()
    except Points.DoesNotExist:
        prev_blog = None
    try:
        next_blog = Points.objects.filter(id__gt=blog.id).order_by('id').first()
    except Points.DoesNotExist:
        prev_blog = None

    # 准备返回的数据
    data = {
        'title': blog.title,
        'content': blog.content,
        'view_count': blog.view_count,
        'author': blog.author,
        'create_time': blog.create_time.strftime('%Y-%m-%d %H:%M:%S'),  # 格式化时间
    }

    # 如果存在上一篇文章，添加到返回的数据中
    if prev_blog:
        data['prev_blog'] = {
            'id': prev_blog.id,
            'title': prev_blog.title,
        }

    # 如果存在下一篇文章，添加到返回的数据中
    if next_blog:
        data['next_blog'] = {
            'id': next_blog.id,
            'title': next_blog.title,
        }

    return JsonResponse(data)


# 查看成绩
def score_view(request, examid):
    # 创建一个子查询，用于获取每个用户的最高分数和对应的创建时间
    max_score_subquery = ExamScore.objects.filter(
        exam_id=examid
    ).order_by('-score').values('user').annotate(
        max_score=Max('score'),
        created_at=Max('created_at')
    ).values('max_score', 'created_at')

    # 使用子查询来获取每个用户的最高分数和对应的创建时间
    scores = ExamScore.objects.filter(
        exam_id=examid,
        score=Subquery(max_score_subquery.filter(user=OuterRef('user')).values('max_score')[:1])
    ).select_related('user', 'exam').order_by('-user__username', '-created_at')
    print(scores)
    return render(request, 'exam_score.html', {'scores': scores})


#404页面
def page_not_found(request, exception):
    return render(request, '404.html', status=404)

