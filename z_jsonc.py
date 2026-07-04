from z_zimport import *


from z_log import *
from z_const import *

reg_p = r'[\\/:*?"<>|]'

def pre_read_cfg():
    """
    预读配置文件(不做任何处理, 只读取配置文件)

    :return: 配置数组(内部)
    """
    # 读取工程目录下的config文件夹下的c_dev.cfg文件
    config_path = os.path.join(os.getcwd(), "config", "c_dev.jsonc")
    if not os.path.exists(config_path):
        prints("配置文件不存在，请检查配置文件 <config/c_dev.jsonc> 是否存在", is_show_msg_box=True)
        exit_force()

    # 读取配置文件中以 >> 开头的行, 并删除开头的 >> 符号, 同时以 * 分割成列表, 同时去除首尾以及所有空格
    with open(config_path, "r", encoding="utf8") as f:
        try:
            cfgs = json5.load(f)
            # 提出 "is_enable":False 的配置
            cfgs = [cfg for cfg in cfgs if cfg["is_enable"]]
            return cfgs
        except Exception as e:
            prints(f"配置文件 [{config_path}] 读取失败, 请检查配 c_dev.jsonc 文件是否存在编写问题", is_show_msg_box=True)
            exit_force()

def is_cfg_pass():
    """
    检查配置文件是否通过(内部)

    :return: 是否通过
    """

    # [ // cfgs
    #
    #   { // cfg
    #
    #       "is_enable": true,
    #       "phone_serial": "R5CT92RM7VT",
    #       "dev_name": "ACCP",
    #       "root_log": "D:\\soft\\project\\py\\test\\report",
    #       "app_pkg": "com.hamedata.marstek",
    #       "app_ver": "CHINA-1.0.0",
    #       "dev_big_ver": "MAINBOARD-1.0.0",
    #       "dev_small_ver": "MPPT-1.0.0",
    #       "ports_info": [
    #           {
    #               "dev_port": "COM4",
    #               "dev_baudrate": "921600",
    #               "serial_cmd": ""
    #           },
    #           {
    #               "dev_port": "COM5",
    #               "dev_baudrate": "115200",
    #               "serial_cmd": "debug_fc 1"
    #           }
    #       ]
    #
    #   },
    #
    #   {.....},
    #   {.....},
    #
    # ]

    def is_path_reg(path_text):
        """
        判断路径是否合法

        :param path_text: 路径文本
        :return: 是否合法
        """
        parts = path_text.split("\\")
        is_pass = True
        for i, part in enumerate(parts):
            if i == 0 and re.match(r'^/.*/.*/.*/.+$', part):
                continue
            if re.search(reg_p, part):  # 判断每一级的目录或者文件字符
                print(f"目录 '{part}' 中包含非法字符")
                is_pass = False
        return is_pass

    cfgs = pre_read_cfg()  # 所有配置集合

    # 检查配置是否为空
    if not cfgs or len(cfgs) == 0:
        prints("配置文件为空，请检查配置文件 <config/c_dev.jsonc> 是否已经配置带测试参数", is_show_msg_box=True)
        return False

    # 判断是否带有windows路径中不允许的特殊符号
    for cfg in cfgs:

        required_keys = [KEY_JSONC_IS_ENABLE, KEY_JSONC_PHONE_SERIAL,  #
                         KEY_JSONC_DEV_NAME, KEY_JSONC_LOG_ROOT_DIR,  #
                         KEY_JSONC_APP_PKG, KEY_JSONC_APP_VER, KEY_JSONC_DEV_BIG_VER,  #
                         KEY_JSONC_DEV_SMALL_VER, KEY_JSONC_PORTS_INFO]  #

        # 检查key或者value是否含有非法字符 '[\\/:*?"<>|]'
        for key in cfg:
            if re.search(reg_p, key):  # 针对字段做判断
                prints(f"配置文件中存在不合法的特殊符号: [{key}] (不允许包含 \\ / : * ? \" < > |)", is_show_msg_box=True)
                return False
            if isinstance(cfg[key], str):  # 针对值做判断
                if key == KEY_JSONC_LOG_ROOT_DIR:  # 针对路径值做判断
                    if not is_path_reg(cfg[key]):
                        prints(f"配置文件中存在不合法的特殊符号: [{cfg[key]}] (不允许包含 \\ / : * ? \" < > |)", is_show_msg_box=True)
                elif re.search(reg_p, cfg[key]):  # 针对非路径值做判断
                    prints(f"配置文件中存在不合法的特殊符号: [{cfg[key]}] (不允许包含 \\ / : * ? \" < > |)", is_show_msg_box=True)
                    return False

        # 检查cfg字段是否完整
        if any(key not in cfg for key in required_keys):
            prints("配置文件缺少 is_enable / phone_serial / dev_name / root_log / app_pkg / app_ver / dev_big_ver / dev_small_ver / ports_info 字段", is_show_msg_box=True)
            return False

        # 检查端口字段是否完整
        for port_info in cfg[KEY_JSONC_PORTS_INFO]:
            if KEY_JSONC_DEV_PORT not in port_info or KEY_JSONC_DEV_BAUDRATE not in port_info or KEY_JSONC_DEV_SERIAL_CMD not in port_info:
                prints(f"配置文件缺少 dev_port 或 dev_baudrate 或 serial_cmd 字段", is_show_msg_box=True)
                return False

        # 判断 is_enable 是否为 bool 类型
        if not isinstance(cfg[KEY_JSONC_IS_ENABLE], bool):
            prints(f"配置文件中 is_enable:[{cfg[KEY_JSONC_IS_ENABLE]}] 不是布尔值", is_show_msg_box=True)
            return False

        # 判断 phone_serial 是否为空且是否为字符串
        if not cfg[KEY_JSONC_PHONE_SERIAL] or not isinstance(cfg[KEY_JSONC_PHONE_SERIAL], str):
            prints(f"配置文件中 phone_serial:[{cfg[KEY_JSONC_PHONE_SERIAL]} 为空或不是字符串", is_show_msg_box=True)
            return False

        # 判断 dev_name 是否为空且是否为字符串
        if not cfg[KEY_JSONC_DEV_NAME] or not isinstance(cfg[KEY_JSONC_DEV_NAME], str):
            prints(f"配置文件中 dev_name 为空或不是字符串", is_show_msg_box=True)
            return False

        # 检查路径是否合法, 比如 D:\\\\\softproject\py\test\report, 会提示路径不合法
        if not re.fullmatch(r'^/.*/.*/.*/.+$', cfg[KEY_JSONC_LOG_ROOT_DIR]):
            prints(f"配置文件中 root_log [{cfg[KEY_JSONC_LOG_ROOT_DIR]}] 不合法, 请遵守格式 D:\\aa\\bb\\cc", is_show_msg_box=True)
            return False

        # 检查目录路径是否合法, 如果不是绝对路径, 则提示错误
        if not os.path.isabs(cfg[KEY_JSONC_LOG_ROOT_DIR]):
        # if not re.fullmatch(r'^/.*/.*/.*/.+$', cfg[KEY_JSONC_LOG_ROOT_DIR]):
            prints(f"配置文件中 root_log [{cfg[KEY_JSONC_LOG_ROOT_DIR]}] 不是绝对路径", is_show_msg_box=True)
            return False

        # 判断 app_pkg 是否为空且是否为字符串
        if not cfg[KEY_JSONC_APP_PKG] or not isinstance(cfg[KEY_JSONC_APP_PKG], str):
            prints(f"配置文件中 app_pkg 为空或不是字符串", is_show_msg_box=True)
            return False

        # 判断 app_ver 是否为空且是否为字符串
        if not cfg[KEY_JSONC_APP_VER] or not isinstance(cfg[KEY_JSONC_APP_VER], str):
            prints(f"配置文件中 app_ver 为空或不是字符串", is_show_msg_box=True)
            return False

        # 判断 dev_big_ver 是否为空且是否为字符串
        if not cfg[KEY_JSONC_DEV_BIG_VER] or not isinstance(cfg[KEY_JSONC_DEV_BIG_VER], str):
            prints(f"配置文件中 dev_big_ver 为空或不是字符串", is_show_msg_box=True)
            return False

        # 判断 dev_small_ver 是否为空且是否为字符串
        if not cfg[KEY_JSONC_DEV_SMALL_VER] or not isinstance(cfg[KEY_JSONC_DEV_SMALL_VER], str):
            prints(f"配置文件中 dev_small_ver 为空或不是字符串", is_show_msg_box=True)
            return False

        # 判断 ports_info 是否为列表
        if not cfg[KEY_JSONC_PORTS_INFO]:
            prints(f"配置文件中 ports_info 为空", is_show_msg_box=True)
            return False

        if not isinstance(cfg[KEY_JSONC_PORTS_INFO], list):
            prints(f"配置文件中 ports_info 不是列表", is_show_msg_box=True)
            return False

        # 检查端口配置信息
        ports_info = cfg[KEY_JSONC_PORTS_INFO]
        for port_info in ports_info:

            port_now = port_info[KEY_JSONC_DEV_PORT].translate(str.maketrans('', '', ' '))
            baudrate_now = port_info[KEY_JSONC_DEV_BAUDRATE].translate(str.maketrans('', '', ' '))
            serial_cmd_now = port_info[KEY_JSONC_DEV_SERIAL_CMD]

            # 判断 is_use 是否为 bool 类型
            if KEY_JSONC_DEV_IS_USE not in port_info:
                prints(f"配置文件中 is_use 为空", is_show_msg_box=True)
                return False

            if not isinstance(port_info[KEY_JSONC_DEV_IS_USE], bool):
                prints(f"配置文件中 is_use 不是布尔值", is_show_msg_box=True)
                return False

            # 启用了端口才继续判断
            if  port_info[KEY_JSONC_DEV_IS_USE]:

                # 判断 dev_port 是否为空且是否为字符串
                if not port_now or not isinstance(port_now, str):
                    prints(f"配置文件中 dev_port 为空或不是字符串 (如果不需要连接串口, 请填写COM0)", is_show_msg_box=True)
                    return False

                # 判断 dev_baudrate 是否为空且是否为字符串
                if not baudrate_now or not isinstance(baudrate_now, str):
                    prints(f"配置文件中 dev_baudrate 为空或不是字符串 (如果不需要连接串口, 请填写0)", is_show_msg_box=True)
                    return False

                # 判断 serial_cmd 是否为空且是否为字符串
                if not serial_cmd_now:
                    if not isinstance(serial_cmd_now, list):
                        prints(f"配置文件中 serial_cmd 不是列表类型", is_show_msg_box=True)
                        return False

                # 如果端口是非COM0或非"", 则波特率不允许为0; 如果波特率是非0或非"", 则端口不允许是COM0
                if port_now not in ["COM0", ""] and baudrate_now in ["0", ""]:
                    prints(f"配置文件中端口有效, 但波特率无效, 请检查. (波特率在有效端口情况下不可为0或者空)", is_show_msg_box=True)
                    return False
                if baudrate_now not in ["0", ""] and port_now in ["COM0", ""]:
                    prints(f"配置文件中波特率有效, 但端口无效, 请检查. (端口在有效波特率情况下不可为COM0或者空)", is_show_msg_box=True)
                    return False

    # 检查配置是否有重复的手机序列号
    phone_serials = [cfg[KEY_JSONC_PHONE_SERIAL] for cfg in cfgs]
    if len(phone_serials) != len(set(phone_serials)):
        prints("配置文件中存在重复的手机序列号 (一部手机同时只能测试一个标准用例流程)", is_show_msg_box=True)
        return False

    # 检查配置是否有重复的端口 (如果用户填写的端口是"COM0"或者"", 则跳过)
    ports = [port_info[KEY_JSONC_DEV_PORT] for cfg in cfgs for port_info in cfg[KEY_JSONC_PORTS_INFO] if port_info[KEY_JSONC_DEV_PORT] not in ["COM0", ""] and port_info[KEY_JSONC_DEV_IS_USE]]
    if len(ports) != len(set(ports)):
        prints("配置文件中存在重复的端口号 (一个端口同时只能连接一个芯片)", is_show_msg_box=True)
        return False

    # 检查波特率是否为整数
    boterates = [port_info[KEY_JSONC_DEV_BAUDRATE] for cfg in cfgs for port_info in cfg[KEY_JSONC_PORTS_INFO] if port_info[KEY_JSONC_DEV_BAUDRATE] not in ["0", ""] and port_info[KEY_JSONC_DEV_IS_USE]]
    for boterate in boterates:
        if not boterate.isdigit():
            prints(f"波特率 [{boterate}] 不是数字", is_show_msg_box=True)
            return False

    # 判断端口数量和波特率数量是否一致
    if len(ports) != len(boterates):
        prints("配置文件中端口数量和波特率数量不一致 (要求一个有效的端口[非COM0或空]必须对应一个有效的波特率[非0])", is_show_msg_box=True)
        return False

    # 检查波特率是否存在负数
    if any([int(boterate) < 0 for boterate in boterates]):
        prints("波特率不能为负数", is_show_msg_box=True)
        return False

    # 查看电脑是否存在配置的端口
    get_pc_ports = [port.device for port in serial.tools.list_ports.comports()]
    for port in ports:
        if port not in get_pc_ports:
            prints(f"电脑没有查询到 [{port}] 端口", is_show_msg_box=True)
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
        for cfg in cfgs:
            if not cfg[KEY_JSONC_DEV_BIG_VER].translate(str.maketrans('', '', ' ')):  # 这一步是为了去除字符串的所有空格
                cfg[KEY_JSONC_DEV_BIG_VER] = "UNKNOWN-0.0.0"
            if not cfg[KEY_JSONC_DEV_SMALL_VER].translate(str.maketrans('', '', ' ')):
                cfg[KEY_JSONC_DEV_SMALL_VER] = "UNKNOWN-0.0.0"

        # 目录名拼接规则: 时间_手机序列号_设备名称_设备波特率_APP包名_APP版本_设备大包版本_设备小包版本
        cfg_arrs = []
        for cfg in cfgs:
            # 拼接端口号字符串: COM9.COM10.COM11.COMXXX
            dev_ports_text = ".".join([port_info[KEY_JSONC_DEV_PORT] for port_info in cfg[KEY_JSONC_PORTS_INFO] if port_info.get(KEY_JSONC_DEV_IS_USE, False)])
            dev_ports_text = dev_ports_text if dev_ports_text else "COM0"
            # 拼接波特率字符串: 115200.74880.921600.XXXX
            dev_baudrates_text = ".".join([port_info[KEY_JSONC_DEV_BAUDRATE] for port_info in cfg[KEY_JSONC_PORTS_INFO] if port_info.get(KEY_JSONC_DEV_IS_USE, False)])
            dev_baudrates_text = dev_baudrates_text if dev_baudrates_text else "0"
            # 拼接目录名
            log_dir_name = (f"{nowtime()}"
                            f"_{cfg[KEY_JSONC_PHONE_SERIAL]}"
                            f"_{cfg[KEY_JSONC_DEV_NAME]}"
                            f"_{dev_baudrates_text}"
                            f"_{cfg[KEY_JSONC_APP_PKG]}"
                            f"_{cfg[KEY_JSONC_APP_VER]}"
                            f"_{cfg[KEY_JSONC_DEV_BIG_VER]}"
                            f"_{cfg[KEY_JSONC_DEV_SMALL_VER]}")
            # 组合成新列表
            cfg_arr = [log_dir_name,  #
                       cfg[KEY_JSONC_PHONE_SERIAL],  #
                       cfg[KEY_JSONC_DEV_NAME],  #
                       dev_ports_text,  #
                       dev_baudrates_text,  #
                       cfg[KEY_JSONC_LOG_ROOT_DIR],  #
                       cfg[KEY_JSONC_APP_PKG],  #
                       cfg[KEY_JSONC_APP_VER],  #
                       cfg[KEY_JSONC_DEV_BIG_VER],  #
                       cfg[KEY_JSONC_DEV_SMALL_VER]]  #
            # 添加到列表集合
            cfg_arrs.append(cfg_arr)

        # 最终返回的结合 ==> [
        #   [目录名, 手机序列号, 设备名称, 连接到PC的端口号, 设备波特率, 日志录屏报告存放路径, APP包名, APP版本, 设备大包版本, 设备小包版本],
        #   [目录名, 手机序列号, 设备名称, 连接到PC的端口号, 设备波特率, 日志录屏报告存放路径, APP包名, APP版本, 设备大包版本, 设备小包版本],
        #   ....]
        return cfg_arrs
    else:
        exit_force()

def create_log_dirs(cfg_arrs):
    """
    创建测试日志目录

    :param cfg_arrs: 配置数组 ==> [目录名(0), 手机序列号(1), 设备名称(2), 连接到PC的端口号(3), 设备波特率(4), 日志录屏报告存放路径(5), APP包名(6), APP版本(7), 设备大包版本(8), 设备小包版本(9)]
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
    for cfg in cfg_arrs:
        # 创建每条配置的小字典 (注意, cfgs 在 read_cfg 时被插入了 目录名在第一位)
        cfg_dict = {KEY_JSONC_PHONE_SERIAL: cfg[1],  #
                    KEY_JSONC_DEV_NAME: cfg[2],  #
                    KEY_JSONC_DEV_PORT: cfg[3],  # COM9.COM10.XXX
                    KEY_JSONC_DEV_BAUDRATE: cfg[4],  # 115200.74880.921600.XXXX
                    KEY_JSONC_APP_PKG: cfg[6],  #
                    KEY_JSONC_APP_VER: cfg[7],  #
                    KEY_JSONC_DEV_BIG_VER: cfg[8],  #
                    KEY_JSONC_DEV_SMALL_VER: cfg[9],  #
                    KEY_JSONC_LOG_ROOT_DIR: cfg[5],  #
                    KEY_JSONC_LOG_TEST_DIR: os.path.join(cfg[5], cfg[0]), }
        # 提取根目录
        log_root_dir = cfg[5]
        # 拼接测试目录名
        test_dir = os.path.join(log_root_dir, cfg[0])
        # 创建测试目录
        os.makedirs(test_dir, exist_ok=True)
        # 创建日志目录
        log_dir_names = [KEY_JSONC_LOG_APP_DIR,  #
                     KEY_JSONC_LOG_DEV_DIR,  #
                     KEY_JSONC_LOG_PATCH_DIR,  #
                     KEY_JSONC_LOG_RECORD_DIR,  #
                     KEY_JSONC_LOG_REPORT_DIR,  #
                     KEY_JSONC_LOG_SHOT_DIR]  #
        for log_name in log_dir_names:
            cl_dir = os.path.join(str(test_dir), log_name)
            os.makedirs(cl_dir, exist_ok=True)
            cfg_dict[log_name] = cl_dir  # 添加到小字典

        # 加入大字典(手机序列号为key, 小字典为value)
        cfg_dicts[cfg[1]] = cfg_dict

    prints("创建测试日志目录完毕")
    return cfg_dicts

# if __name__ == '__main__':
#     create_log_dirs(read_cfg())
