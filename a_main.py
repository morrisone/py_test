
from c_ble_ota import BleOta
from t_ble_conn import BLE_CONN
from t_ble_ota import BLE_OTA
from t_mqtt_conn import MQTT_CONN
from z_zimport import *
from t_test import *
from t_test2 import *
from t_ble_bind import *
from z_adb import *
from z_jsonc import *
from z_log import *

''' ---------------------------------- 脚本配置 -------------------------------------------'''
patch_fun_dict = {  # 测试人员在这里配置 ==> "手机序列号" : ["脚本函数", 执行次数]
    # "R5CT92RM7VT": [TEST_FUN().start, 8],  # 每次都需要重启APP的场景 (测试断言)
    # "R5CT92RM7VT": [TEST_FUN2().start, 1],  # 仅需重启1次APP的场景 (循环断言)
    # "7t55jn7p9dsoxslv": [BLE_BIND().start, 1],  # 蓝牙扫描连接
    # "R5CRB2Z60HR": [BLE_CONN().start, 1],  # 蓝牙老化
    # "R5CRB2Z60HR": [MQTT_CONN().start, 1],  # MQTT老化
    "00008030-000E5DD91E33802E": [BLE_OTA().start, 1],  # OTA升级
}

''' ---------------------------------- 主流程 -------------------------------------------'''

class MainProcess:

    def __init__(self):
        super().__init__()
        # 设置airtest的日志级别
        logging.getLogger("airtest").setLevel(logging.ERROR)
        self.cfg_dicts = None  # 配置大字典
        self.thread_list = []  # 线程列表
        self.is_init_finish = False  # 初始化是否完成

        # 检查 patch_fun_dict 的映射是否存在重复的key
        if len(patch_fun_dict) != len(set(patch_fun_dict.keys())):
            prints(f"{ll} <main> 脚本配置存在重复的手机序列号 (一个手机序列号每次只能对应一个脚本执行功能) {ll}", is_show_msg_box=True)
            exit_force()
        prints(f"{ll} <main> <序列号:脚本功能> 映射检查完毕 {ll}")

        # 检查 patch_fun_dict 的次数是否为大于1的整数
        for k, v in patch_fun_dict.items():
            if not isinstance(v[1], int) or v[1] < 1:
                prints(f"{ll} <main> 脚本配置[{k}]的执行次数必须为大于1的整数 {ll}", is_show_msg_box=True)
                exit_force()

        # 查看usb是否有设备连接
        if not adbusb.has_devices():
            prints(f"{ll} <main> 请至少连接1台设备 {ll}", is_show_msg_box=True)
            exit_force()
        prints(f"{ll} <main> 设备连接检查完毕 {ll}")

        # 读取配置文件
        # [目录名, 手机序列号, 设备名称, 连接到PC的端口号, 设备波特率, 日志录屏报告存放路径, APP包名, APP版本, 设备大包版本, 设备小包版本]
        cfgs = read_cfg()
        prints(f"{ll} <main> 配置读取完毕, 共读取到{len(cfgs)}条有效配置 {ll}")
        for cfg in cfgs:
            print(cfg)
            # 删除对应手机序列号中的applog
            pass
        # 检查 patch_fun_dict 中的手机序列号 与 配置文件中的序列号是否一一对应
        cfgs_serial = [cfg[1] for cfg in cfgs]
        patch_fun_dict_serial = list(patch_fun_dict.keys())
        # 检查 patch_fun_dict 中的手机序列号 是否在配置文件中
        for serial_pf in patch_fun_dict_serial:
            if serial_pf not in cfgs_serial:
                prints(f"{ll} <main> patch_fun_dict中的 [{serial_pf}] 不在配置文件中 {ll}", is_show_msg_box=True)
                exit_force()
        # 检查 配置文件中的手机序列号 是否在 patch_fun_dict 中
        for serial_cs in cfgs_serial:
            if serial_cs not in patch_fun_dict_serial:
                prints(f"{ll} <main> 配置文件中的 [{serial_cs}] 不在patch_fun_dict中 {ll}", is_show_msg_box=True)
                exit_force()

        # 创建设备日志目录 (返回配置大字典) 详见: z_cfg:create_log_dirs() 注释
        self.cfg_dicts = create_log_dirs(cfgs)
        prints(f"{ll} <main> 日志目录创建完毕, 共创建{len(self.cfg_dicts)}个日志目录 {ll}")

        # 清空每部手机的日志
        for t_cfg_dict in self.cfg_dicts.values():
            prints(f"{ll} <main> 正在清空[{t_cfg_dict[KEY_JSONC_PHONE_SERIAL]}]的applog... {ll}")
            t_phone_serial = t_cfg_dict[KEY_JSONC_PHONE_SERIAL]
            t_pkgname = t_cfg_dict[KEY_JSONC_APP_PKG]
            adbusb.del_dir(p_serial=t_phone_serial, p_pkgname=t_pkgname, p_phonedir="applog")
            sleep(3)

        # 创建主窗体
        self.root = tk.Tk()  # 创建主 Tk 实例
        self.root.withdraw()  # 隐藏主 Tk 窗口
        self.windows = []  # 存储所有 LogWindow 实例

        self.is_init_finish = True

    def patch_exec(self, cfg_dict, patch_func, exec_count, lw):
        """
        执行脚本

        :param cfg_dict: 配置参数字典 (需传递给脚本函数)
        :param patch_func: 脚本函数
        :param exec_count: 脚本执行次数
        :param lw: 窗口
        """
        phone_serial = cfg_dict[KEY_JSONC_PHONE_SERIAL]

        prints(f"{ll} <main> [{phone_serial}] 测试开始 {ll}")
        prints("\n")
        patch_func(cfg_dict=cfg_dict, exec_count=exec_count, is_retry=False, lw=lw)  # 执行脚本功能 (由不同的py文件导入)

    def start(self):

        """
        cfg_dicts 形式 ↓↓↓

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

        while not self.is_init_finish:
            time.sleep(1)

        # 启动多线程运行脚本
        for phone_serial, cfg_dict in self.cfg_dicts.items():
            # 判断 patch_fun_dict 数量是否 和 cfg_dicts 数量一致
            if phone_serial not in patch_fun_dict.keys():
                prints(f"{ll} <main> 你还没在patch_fun_dict中配置[{phone_serial}]的对应的脚本 {ll}", is_show_msg_box=True)
                exit_force()
            # 在 patch_fun_dict 中找到对应的脚本函数和执行次数
            class_method = patch_fun_dict[phone_serial][0]
            class_name = class_method.__self__.__class__.__name__
            method_name = class_method.__name__
            class_name = f"{class_name}.{method_name}"
            # 按配置数创建窗口
            title = f'{class_name}_{phone_serial}_{cfg_dict[KEY_JSONC_DEV_NAME]}_{cfg_dict[KEY_JSONC_APP_VER]}_{cfg_dict[KEY_JSONC_DEV_BIG_VER]}_{cfg_dict[KEY_JSONC_DEV_SMALL_VER]}'
            log_window = LogWindow(title=title, root=self.root)
            self.windows.append(log_window)
            show_tmp_window_log(log_window, f"\n[{nowtime('-')}] ==> 开始执行脚本... \n[{nowtime('-')}] ==> 正在读取设备/手机信息... ")
            # 在字典中找到要执行的 脚本函数 / 次数 / 窗口, 传递给线程
            [patch_func, exec_count] = patch_fun_dict[phone_serial]
            t = threading.Thread(target=self.patch_exec, args=(cfg_dict, patch_func, exec_count, log_window))
            t.daemon = True
            t.start()
            self.thread_list.append(t)

        # 启动主窗体
        try:
            self.root.mainloop()
        except:
            pass

    def stop(self):
        # 关闭窗口
        for w in self.windows:
            w.stop()
        # 销毁主窗体
        self.root.destroy()

        # 等待线程结束
        for t in self.thread_list:
            t.join()

if __name__ == '__main__':
    mproc = MainProcess()
    mproc.start()
    pass
