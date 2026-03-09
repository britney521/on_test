import pymysql

# 数据库配置信息
config = {
    'host': '119.29.173.82',  # 替换为数据库服务器的地址
    'port': 3306,  # MySQL默认端口为3306
    'user': 'ontest',  # 替换为你的数据库用户名
    'password': 'y4EXLD2kAHSrLk4M',  # 替换为你的数据库密码
    'database': 'ontest',  # 替换为你的数据库名
    'charset': 'utf8mb4',  # 根据实际情况设置字符集
}

# 要删除的数据条件
table_name = 'app_points'  # 替换为你要操作的表名

# 建立数据库连接
connection = pymysql.connect(**config)

try:
    # 创建cursor对象
    with connection.cursor() as cursor:
        # 构造SQL删除语句
        delete_sql = f"DELETE FROM {table_name};"

        # 执行SQL语句
        cursor.execute(delete_sql)

        # 提交事务
        connection.commit()
        print(f"Deleted {cursor.rowcount} rows from {table_name}.")

except pymysql.MySQLError as e:
    print(f"Error: {e}")
    # 如果发生错误则回滚
    connection.rollback()
finally:
    # 关闭数据库连接
    connection.close()