import datetime
import os
import re
import ctypes
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PyQt5.QtWidgets import QApplication, QMessageBox
import time
from concurrent.futures import ThreadPoolExecutor
from z_const import LogMode

from z_const import LogMode

ll = "-" * 30
ss = "." * 30
vv = "#" * 50
aa = ">" * 50
bb = "=" * 50

# 创建一个全局线程池（可以放在模块的开头）
thread_pool = ThreadPoolExecutor(max_workers=3)  # 设置最大线程数，比如 5

def nowtime(split=''):
    """
    获取当前时间

    :return: 当前时间
    """
    return datetime.datetime.now().strftime(f'%Y{split}%m{split}%d{split}%H{split}%M{split}%S')

def del_special_dot(input_string):
    """
    删除 Windows 路径中不允许的特殊字符

    :param input_string:
    :return:
    """
    # 正则表达式匹配 Windows 路径中不允许的特殊字符
    forbidden_chars = r'[<>:"/\\|?*]'
    # 使用下划线替换这些特殊字符
    return re.sub(forbidden_chars, '_', input_string)

def turnHMS(seconds):
    """
    将秒转换为时分秒

    :return: 时分秒
    """
    if seconds < 0:
        return "00时00分00秒"
    h = int(seconds / 3600)
    m = int((seconds % 3600) / 60)
    s = int(seconds % 60)
    return '{}时{}分{}秒'.format(h, m, s)

def turnTime(seconds):
    """
    将秒转换为时间

    :return: 时间
    """
    if seconds < 0:
        return "00-00-00 00:00:00"
    return datetime.datetime.fromtimestamp(seconds).strftime('%Y-%m-%d-%H-%M-%S')

def turnKB_MB_GB(size):
    """
    将字节转换为KB/MB/GB

    :return: KB/MB/GB (保留两位小数)
    """
    if size < 0:
        return "0B"

    if size < 1024:
        return f"{size}B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.2f}KB"
    elif size < 1024 * 1024 * 1024:
        return f"{size / 1024 / 1024:.2f}MB"
    else:
        return f"{size / 1024 / 1024 / 1024:.2f}GB"

def filterDigits(text):
    """
    从字符串中提取数字

    :param text:  字符串
    :return:  数字列表
    """
    numbers = re.findall(r'\d+', text)
    return numbers

def is_file_path(path):
    """
    检查路径是否是文件路径

    :param path:  路径
    :return:  是否是文件路径
    """
    # 检查路径是否有文件扩展名
    root, ext = os.path.splitext(path)

    # 如果路径有扩展名且不是以目录分隔符结尾，则可能是文件路径
    return bool(ext) and not path.endswith(os.sep)

def exit_force():
    """
    强制退出
    """

    # 结束 scrcpy.exe 进程
    # try:
    #     subprocess.run(["taskkill", "/f", "/im", "scrcpy.exe"], check=True)
    # except subprocess.CalledProcessError:
    #     pass

    # 强制退出
    os._exit(0)

def show_msgbox(title, content):
    """
    弹窗

    :param title: 标题
    :param content: 内容
    """
    app = QApplication(sys.argv)
    msg_box = QMessageBox()
    msg_box.setWindowTitle("Attention")
    msg_box.setWindowTitle(title)
    msg_box.setText(content)
    msg_box.exec_()
    # return ctypes.windll.user32.MessageBoxW(0, content, title, 0x40)

def show_tmp_window_log(window, content, append_mode=LogMode.OVERRIDE):
    """
    快速显示窗口内容(用于临时显示, 不要全部都用这个函数)

    :param window: 窗口
    :param content:  内容
    :param append_mode:  追加模式
    """
    time.sleep(1) # 必须休眠一下，否则会出现窗口因为子线程问题会不显示
    thread_pool.submit(window.add_log, content, append_mode)

def get_png_path(png_names):
    """
    获取图片路径

    :param png_names: 图片名称
    :return: 图片路径
    """
    cur_path = os.path.abspath(os.path.dirname(__file__))
    png_paths = []
    for png_name in png_names:
        png_paths.append(os.path.join(cur_path, 'envir','png', png_name))
    return png_paths

def prints(*args, is_show_msg_box=None, is_print=True, log_out_path=None):
    """
    打印以及写出日志

    :param args: 内容
    :param is_print: 是否在控制台打印
    :param is_show_msg_box: 是否弹窗
    :param log_out_path: 保存路径(log_out_path)
    :param func: 点击确定后要执行的操作
    """

    # 测试标记, 如果要调试, 可以设置为True, 控制台就不输出这部分日志
    test_run= False
    if test_run:
        return

    # 除了最后一个参数，其他的都作为内容拼接
    # content = " ".join(map(str, args[:-1])) if lop else " ".join(map(str, args))
    content = " ".join(map(str, args))
    prefix = '-' * 30
    if is_print: print(f"{prefix} {nowtime('-')} >> {content}")
    # log_out_path 不为None, 判断 log_out_path 是否为文件, 如果为文件, 则写入文件, 否则提示要求传入文件路径
    if log_out_path:
        if is_file_path(log_out_path):
            with open(log_out_path, 'a') as f:
                f.write(f'{prefix} {datetime.datetime.now()} {content}\n')
        else:
            print(f'{prefix} 请传入文件路径! {log_out_path}')

    # 消息弹窗内容
    if is_show_msg_box:
        # 去除分隔符
        new_content = str(content).replace(ll, '').replace(ss, '').replace(vv, '').replace(aa, '')
        # 去除"<...>"
        new_content = re.sub(r"<.*?>", "", new_content)
        # 弹窗 android
        # ctypes.windll.user32.MessageBoxW(0, new_content, "Attension", 0x30)
        # iOS实现
        app = QApplication(sys.argv)
        msg_box = QMessageBox()
        msg_box.setWindowTitle("Attention")
        msg_box.setText(new_content)
        msg_box.exec_()
