import os
import re
from pathlib import Path
from z_log import *
from z_const import *

def pre_read_cfg():
    """
    预读配置文件(不做任何处理, 只读取配置文件)
    :return: 配置数组(内部)
    """
    # 读取工程目录下的config文件夹下的c_dev.cfg文件
    config_path = os.path.join(os.getcwd(), "config", "c_dev.cfg")
    if not os.path.exists(config_path):
        prints("配置文件不存在，请检查配置文件 <config/c_dev.cfg> 是否存在", is_show_msg_box=True)
        exit(1)

    # 读取配置文件中以 >> 开头的行, 并删除开头的 >> 符号, 同时以 * 分割成列表, 同时去除首尾以及所有空格
    with open(config_path, 'r', encoding='utf-8') as f:
        cfgs = [line[2:].replace(' ', '').strip().split("*") for line in f.readlines() if line.startswith(">>")]
    return cfgs

def is_cfg_pass():
    """
    检查配置文件是否通过(内部)
    :return: 是否通过
    """

    # 手机序列号(0) * 设备名称(1) * 连接到PC的端口号(2) * 设备波特率(3) * 日志录屏报告存放路径(4) * APP包名(5) * APP版本(6) * 设备大包版本(7) * 设备小包版本(8)
    # R5CT92RM7VT * B2500 * COM9.COM10 * 115200.74880 * D:\soft\project\py\test\report * com.hamedata.marstek * CHINA-1.0.0 * MAINBOARD-1.0.0 * MPPT-1.0.0

    cfgs = pre_read_cfg()  # 所有配置集合

    # 检查配置是否为空
    if not cfgs or len(cfgs) == 0:
        prints("配置文件为空，请检查配置文件 <config/c_dev.cfg> 是否已经配置带测试参数", is_show_msg_box=True)
        return False

    # 判断是否带有windows路径中不允许的特殊符号
    for cfg in cfgs:
        # 1个cfg就是一条配置
        for i, e_cfg in enumerate(cfg):
            if i == 4: continue  # 跳过目录路径的特殊符号检查
            if re.search(r'[\\/:*?"<>|]', e_cfg):
                prints(f"配置文件中存在不合法的特殊符号: <{e_cfg}> (不允许包含 \\ / : * ? \" < > |)", is_show_msg_box=True)
                return

    # 检查配置是否至少有前7个参数
    for i, cfg in enumerate(cfgs):
        if len(cfg) < 7:
            prints(f"配置文件中第[{i + 1}]个配置存在错误配置: <{cfg}> (至少需要前6个参数)", is_show_msg_box=True)
            return False
        if any(param is None for param in cfg[:7]):
            prints(f"配置文件中第[{i + 1}]个配置存在错误配置: <{cfg}> (参数不能为空)", is_show_msg_box=True)
            return False
        if any(param == "" for param in cfg[:7]):
            prints(f"配置文件中第[{i + 1}]个配置存在错误配置: <{cfg}> (参数不能为空)", is_show_msg_box=True)
            return False

    # 检查配置是否有重复的手机序列号
    phone_serials = [cfg[0] for cfg in cfgs]
    if len(phone_serials) != len(set(phone_serials)):
        prints("配置文件中存在重复的手机序列号", is_show_msg_box=True)
        return False

    # 检查配置是否有重复的端口
    # 端口可能是以"."连接的, 比如COM9.COM10.COM11, 需要先拆分
    ports = []
    for cfg in cfgs:
        each_port_arr = cfg[2].split('.')
        for each_port in each_port_arr:
            if each_port in ports:
                prints("配置文件中存在重复的端口", is_show_msg_box=True)
                return False
            else:
                ports.append(each_port)

    # 检查波特率是否为整数
    # 端口可能是以"."连接的, 比如115200.74880.9216000, 需要先拆分
    boterates = []
    for cfg in cfgs:
        each_boterate_arr = cfg[3].split('.')
        for each_boterate in each_boterate_arr:
            if not each_boterate.isdigit():
                prints(f"波特率 <{each_boterate}> 不是数字", is_show_msg_box=True)
                return False
            else:
                boterates.append(each_boterate)

    # 检查ports元素个数是否和boterates元素个数一致
    if len(ports) != len(boterates):
        prints("配置文件中端口和波特率数量不一致", is_show_msg_box=True)
        return False

    # 检查目录路径是否合法, 如果不是绝对路径, 则提示错误
    for cfg in cfgs:
        if not os.path.isabs(cfg[4]):
            prints(f"目录路径 <{cfg[4]}> 不是绝对路径", is_show_msg_box=True)
            return False

    # 检查路径是否合法, 比如 D:\\\\\softproject\py\test\report, 会提示路径不合法
    for cfg in cfgs:
        if not re.fullmatch(r'^/.*/.*/.*/.+$', cfg[4]):
            prints(f"目录路径 <{cfg[4]}> 不合法, 请遵守格式 D:\\aa\\bb\\cc")
            return False

    prints("配置文件检查通过")
    return True

def read_cfg():
    """
    读取配置文件(对外)
    :return: 配置数组
    """
    cfgs = pre_read_cfg()
    if is_cfg_pass():

        # 如果没有大包小包, 则填充为 UNKNOWN-0.0.0
        for i, cfg in enumerate(cfgs):
            # 把大包小包版本填充为 UNKNOWN-0.0.0
            if len(cfg) == 7:
                prints(f"第{i + 1}条配置缺少大包小包版本, 自动填充为 <UNKNOWN-0.0.0>")
                cfg.append("UNKNOWN-0.0.0")  # 大包版本
                cfg.append("UNKNOWN-0.0.0")  # 小包版本
            if len(cfg) == 8:
                prints(f"第{i + 1}条配置缺少小包版本, 自动填充为 <UNKNOWN-0.0.0>")
                cfg.append("UNKNOWN-0.0.0")  # 小包版本

        # 手机序列号(0) * 设备名称(1) * 连接到PC的端口号(2) * 设备波特率(3) * 日志录屏报告存放路径(4) * APP包名(5) * APP版本(6) * 设备大包版本(7) * 设备小包版本(8)
        # R5CT92RM7VT * B2500 * COM9.COM10 * 115200.74880 * D:\soft\project\py\test\report * com.hamedata.marstek * CHINA-1.0.0 * MAINBOARD-1.0.0 * MPPT-1.0.0
        # 拿索引为 0,1,3,5,6,7 的元素拼接位目录名字符串, 并插入到cfg的第一个元素
        for cfg in cfgs:
            cfg.insert(0, f"{nowtime()}_{cfg[0]}_{cfg[1]}_{cfg[3]}_{cfg[5]}_{cfg[6]}_{cfg[7]}_{cfg[8]}")
        # 最终返回的结合 ==> [目录名, 手机序列号, 设备名称, 连接到PC的端口号, 设备波特率, 日志录屏报告存放路径, APP包名, APP版本, 设备大包版本, 设备小包版本]
        return cfgs
    else:
        exit(1)

def create_log_dirs(cfgs):
    """
    创建测试日志目录
    :param cfgs: 配置数组 ==> [目录名(0), 手机序列号(1), 设备名称(2), 连接到PC的端口号(3), 设备波特率(4), 日志录屏报告存放路径(5), APP包名(6), APP版本(7), 设备大包版本(8), 设备小包版本(9)]
    :return: 配置大字典 (手机序列号: 小字典)
    :arg:
        {
            "R5CT92RM7VT": {
                "phone_serial": "R5CT92RM7VT",
                "dev_name": "B2500",
                "dev_port": "COM9.COM10",
                "dev_baudrate": "115200.74880",
                "app_pkg": "com.hamedata.marstek",
                "app_ver": "CHINA-1.0.0",
                "dev_big_ver": "MAINBOARD-1.0.0",
                "dev_small_ver": "MPPT-1.0.0",
                "root_log": "D:\\aa",
                "test_log": "D:\\aa\\20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0",
                "app_log": "D:\\aa\\20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0\\app_log",
                "dev_log": "D:\\aa\\20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0\\dev_log",
                "patch_log": "D:\\aa\\20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0\\patch_log",
                "record_log": "D:\\aa\\20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0\\record_log",
                "report_log": "D:\\aa\\20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0\\report_log",
                "shot_log": "D:\\aa\\20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0\\shot_log",
            },
        }
    """
    # 配置大字典
    cfg_dicts = {}
    # [目录名(0), 手机序列号(1), 设备名称(2), 连接到PC的端口号(3), 设备波特率(4), 日志录屏报告存放路径(5), APP包名(6), APP版本(7), 设备大包版本(8), 设备小包版本(9)]
    # ['20241017150032_R5CT92RM7VT_B2500_115200.74880_com.hamedata.marstek_CHINA-1.0.0_MAINBOARD-1.0.0_MPPT-1.0.0', 'R5CT92RM7VT', 'B2500', 'COM9', '115200', 'D:\\soft\\project\\py\\test\\report', 'com.hamedata.marstek', 'CHINA-1.0.0', 'MAINBOARD-1.0.0', 'MPPT-1.0.0']
    for cfg in cfgs:
        # 创建每条配置的小字典 (注意, cfgs 在 read_cfg 时被插入了 目录名在第一位)
        cfg_dict = {
            KEY_PHONE_SERIAL: cfg[1],
            KEY_DEV_NAME: cfg[2],
            KEY_DEV_PORT: cfg[3], # COM9.COM10.XXX
            KEY_DEV_BAUDRATE: cfg[4], # 115200.74880.921600.XXXX
            KEY_APP_PKG: cfg[6],
            KEY_APP_VER: cfg[7],
            KEY_DEV_BIG_VER: cfg[8],
            KEY_DEV_SMALL_VER: cfg[9],
            KEY_LOG_ROOT_DIR: cfg[5],
            KEY_LOG_TEST_DIR: os.path.join(cfg[5], cfg[0]),
        }
        # 提取根目录
        log_root_dir = cfg[5]
        # 拼接测试目录名
        test_dir = os.path.join(log_root_dir, cfg[0])
        # 创建测试目录
        os.makedirs(test_dir, exist_ok=True)
        # 创建日志目录
        log_names = [KEY_LOG_APP_DIR, KEY_LOG_DEV_DIR, KEY_LOG_PATCH_DIR, KEY_LOG_RECORD_DIR, KEY_LOG_REPORT_DIR, KEY_LOG_SHOT_DIR]
        for log_name in log_names:
            cl_dir = os.path.join(str(test_dir), log_name)
            os.makedirs(cl_dir, exist_ok=True)
            cfg_dict[log_name] = cl_dir # 添加到小字典

        # 加入大字典(手机序列号为key, 小字典为value)
        cfg_dicts[cfg[1]] = cfg_dict

    prints("创建测试日志目录完毕")
    return cfg_dicts



