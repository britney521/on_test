import ast


# 执行python 代码
def evaluate_python_code(code, item):
    input_data = item.input_data.split(';') if item.input_data else ''
    input_data = [ast.literal_eval(i) for i in input_data]

    # # 保存原始的标准输出
    # original_stdout = sys.stdout
    #
    #
    # # 使用 StringIO 对象替换标准输出
    # sys.stdout = io.StringIO()

    # 定义全局变量和局部变量
    globals_vars = {}
    locals_vars = {'__output__': None}

    # 执行代码块
    exec(code, globals_vars, locals_vars)

    # # 恢复原始的标准输出
    # sys.stdout = original_stdout

    # 获取所有定义的函数
    functions = {name: func for name, func in locals_vars.items() if callable(func)}
    # 获取第一个函数名
    first_function_name = next((name for name in functions), None)
    print("first_function_name: ", first_function_name)
    if first_function_name:
        print('input_data', *input_data)
        # 获取输出结果
        output_result = functions[first_function_name](*input_data)

        # ��较输出与预期结果
    print('output', output_result)
    if output_result == eval(item.expected_output.strip()):
        return True
    else:
        return False