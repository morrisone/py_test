from z_zimport import *
from f_record import *
from z_const import *

def pre_start(cfg_dict, dev):
    """
    准备开始工作

    :param cfg_dict: 配置参数
    :return: 录屏对象, 设备对象
    """
    # 获取到手机序列号和APP包名
    phone_serial = cfg_dict[KEY_JSONC_PHONE_SERIAL]  # 手机序列号
    app_pkg = cfg_dict[KEY_JSONC_APP_PKG]  # APP包名
    record_dir = cfg_dict[KEY_JSONC_LOG_RECORD_DIR]  # 录屏文件输出目录

    r = Recorder(phone_serial, record_dir) # 录屏对象

    prints(f"{ll} <prepare> [{phone_serial}] 开始录屏... {ll}")
    r.stop_recording()  # 先停止录屏
    r.start_recording()  # 开始录屏

    prints(f"{ll} <prepare> [{phone_serial}] 开始连接... {ll}")
    if dev is None:
        dev = u2.connect(phone_serial)  # 连接对应的Android设备 (uiautomator2)
        logging.getLogger("uiautomator2").setLevel(logging.CRITICAL)  # 设置uiautomator2日志级别
        # dev = connect_device(f"Android:///{phone_serial}")  # 连接对应的Android设备 (AndroidUiautomationPoco)

    prints(f"{ll} <prepare> [{phone_serial}] 启动APP [{app_pkg}]... {ll}")
    dev.app_stop(app_pkg)  # 先停止app
    dev.app_start(app_pkg)  # 打开app

    return r, dev

def pre_stop_app_record_del_vcd(r, dev, cfg_dict):
    """
    单次执行完毕 (停止app + 停止录屏 + 删除录屏文件)

    :param r: 录屏对象
    :param dev: 设备对象
    :param cfg_dict: 配置参数
    """
    # 获取到手机序列号和APP包名
    phone_serial = cfg_dict[KEY_JSONC_PHONE_SERIAL]  # 手机序列号
    app_pkg = cfg_dict[KEY_JSONC_APP_PKG]  # APP包名

    # 停止app
    prints(f"{ll} <prepare> [{phone_serial}] 本次循环正常结束,正在退出APP [{app_pkg}]... {ll}")
    dev.app_stop(app_pkg)

    # 停止录屏
    prints(f"{ll} <prepare> [{phone_serial}] 本次循环正常结束,正在停止录屏... {ll}")
    r.stop_recording()

    # 删除录屏文件
    prints(f"{ll} <prepare> [{phone_serial}] 本次循环正常结束,正在删除录屏(节省空间)... {ll}")
    r.remove_record()

def pre_stop_app_record_modify_patch_ex(r, dev, cfg_dict, modify_name="脚本异常"):
    """
    脚本异常 (停止app + 停止录屏 + 修改前缀为"脚本异常")

    :param r: 录屏对象
    :param dev: 设备对象
    :param cfg_dict: 配置参数
    :param modify_name: 脚本异常改名
    """
    # 获取到手机序列号和APP包名
    phone_serial = cfg_dict[KEY_JSONC_PHONE_SERIAL]  # 手机序列号
    app_pkg = cfg_dict[KEY_JSONC_APP_PKG]  # APP包名

    # 停止app
    prints(f"{ll} <prepare> [{phone_serial}] {modify_name}退出,正在退出APP [{app_pkg}]... {ll}")
    dev.app_stop(app_pkg)

    # modify_name去除windows的路径不允许的特殊符号
    modify_name = del_special_dot(modify_name)

    # 停止录屏 + 修改前缀为"脚本异常"
    r.error_recording(modify_name)

def pre_stop_app_record_modify_assert_failed(r, dev, cfg_dict, modify_name):
    """
    断言失败 (停止app + 停止录屏 + 修改前缀为"断言自定义名称")

    :param r: 录屏对象
    :param dev: 设备对象
    :param cfg_dict: 配置参数
    :param modify_name: 断言自定义名称
    """
    # 获取到手机序列号和APP包名
    phone_serial = cfg_dict[KEY_JSONC_PHONE_SERIAL]  # 手机序列号
    app_pkg = cfg_dict[KEY_JSONC_APP_PKG]  # APP包名

    # 停止app
    prints(f"{ll} <prepare> [{phone_serial}] APP [{app_pkg}] 执行业务未达到预期断言, 正在记录并退出当次循环... {ll}")
    dev.app_stop(app_pkg)

    # modify_name去除windows的路径不允许的特殊符号
    modify_name = del_special_dot(modify_name)

    # 停止录屏 + 修改前缀为"脚本异常"
    r.error_recording(modify_name)

def pre_stop_app_record(r, dev, cfg_dict):
    """
    正常退出 (停止app + 停止录屏)

    :param r: 录屏对象
    :param dev: 设备对象
    :param cfg_dict: 配置参数
    """
    # 获取到手机序列号和APP包名
    phone_serial = cfg_dict[KEY_JSONC_PHONE_SERIAL]  # 手机序列号
    app_pkg = cfg_dict[KEY_JSONC_APP_PKG]  # APP包名

    # 停止app
    prints(f"{ll} <prepare> [{phone_serial}] 正在退出APP [{app_pkg}]... {ll}")
    dev.app_stop(app_pkg)

    # 停止录屏
    prints(f"{ll} <prepare> [{phone_serial}] 停止录屏... {ll}")
    r.stop_recording()
