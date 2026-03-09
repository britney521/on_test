from django.shortcuts import redirect
from django.urls import reverse



 # 白名单检查
white_list = [
    '/admin/login/'
    '/admin/',
    '/login/',
    '/register/',
    '/static/',  # 添加静态文件URL前缀到白名单
    '/css/',
    '/',
    '/js/',
    '/images/',  # 如果你的静态文件还分布在其他子目录，也添加到白名单
]



class AuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # if request.path.startswith('static/'):
        #     return self.get_response(request)
        # # 白名单检查
        # if request.path in white_list:
        #     print(request.path)
        #     return self.get_response(request)
        # # 检查用户是否已登录
        # if 'user' not in request.session:
        #     # 如果用户未登录，重定向到登录页面
        #     return redirect(reverse('login'))  # 假设你的登录页面的 URL 名称是 'login'

        response = self.get_response(request)
        return response
