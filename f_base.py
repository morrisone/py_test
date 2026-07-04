import json
from time import sleep
from z_zimport import *

from f_pre import *
from z_const import *
from z_log import *
from f_frame import *
from z_serial import SerialLog
from z_socket_ios import SocketServer

class BASE_STATE(Enum):
    LOG_MODE_CONSOLE = 0  # 控制台输出
    LOG_MODE_WINDOW = 1  # 窗口输出
    LOG_MODE_ALL = 2  # 控制台和窗口都输出

    INNER_PATCH_EX_STILL_TRY = 3  # 脚本执行异常, 但未到达最大尝试次数, 需要继续 (本类使用)
    INNER_PATCH_EX_TRY_MAX = 4  # 脚本执行异常, 已经尝试最大次数, 需要退出 (本类使用)

    PATCH_ASSERT_SUCCESS = 5  # 脚本断言成功
    PATCH_ASSERT_FAILED = 6  # 脚本断言失败
    PATCH_END_THIS_TIME_KEEP_VCD = 7  # 结束本次循环, 并保留视频
    PATCH_END_THIS_TIME_REMOVE_VCD = 8  # 结束本次循环, 不保留视频
    PATCH_CANT_FIND_ELEMENT = 9  # 脚本找不到元素(被异常捕获后会发出 PATCH_EX_STILL_TRY 或者 PATCH_EX_TRY_MAX)

class BASE_FUNC:
    def __init__(self):
        super().__init__()
        self.method_name = None  # 方法名
        self.r = None  # 录屏对象
        self.dev = None  # 设备对象
        self.cfg_dict = None  # 配置参数
        self.phone_serial = None  # 手机序列号
        self.prepare_error_count = 0  # 准备阶段(record, phone)异常次数
        self.patch_error_count = 0  # 脚本执行异常次数
        self.prepare_or_patch_errors = set()  # 准备阶段(record, phone)或脚本执行阶段的错误集合

        self.ble_disable_times = set()  # 记录蓝牙不可用时间点
        self.ble_off_state_times = set()  # 记录蓝牙状态断连时间点
        self.ble_addresss = {}  # 记录一共出现的蓝牙地址 {"00:00.." : "20211010110"}
        self.ble_time_since_enabled = ""  # 蓝牙已开启至今的时间

        self.wifi_ssids = {}  # 记录一共出现的wifi名称 {"aaa" : "20211010110"}
        self.wifi_bssids = {}  # 记录一共接入的wifi mac地址 {"00:00.." : "20211010110"}
        self.wifi_macs = {}  # 记录一共出现的当前设备的WIFI MAC地址 {"00:00.." : "20211010110"}
        self.wifi_supplicant_states_no_complet = set()  # 非COMPLETE状态的时间点
        self.wifi_worse_rssis = set()  # 记录出现的较差WIFI信号强度时的时间点 {"-75" : "20211010110"}
        self.wifi_worse_link_speeds = set()  # 记录一共出现较差的WIFI连接速度时间点
        self.wifi_worse_tx_speeds = set()  # 记录一共出现较差的WIFI发送速度时间点
        self.wifi_worse_rx_speeds = set()  # 记录一共出现较差的WIFI接收速度时间点
        self.wifi_worse_scores = set()  # 记录一共出现较差的WIFI分数时间点
        self.wifi_retry_tx_pks = set()  # 记录一共出现的WIFI重试发送包数时间点
        self.wifi_lost_tx_pks = set()  # 记录一共出现的WIFI丢失发送包数时间点

        self.start_time = None  # 开始时间
        self.end_time = None  # 结束时间
        self.duration = 0  # 脚本执行时间
        self.remain_count = 0  # 剩余次数
        self.total_count = 0  # 执行次数
        self.increased_count = 0  # 已累加的次数
        self.success_count = 0  # 成功次数
        self.max_patch_error_count = 5  # 最大脚本执行异常次数 (脚本导致, 如无法识别)
        self.max_prepare_error_count = 5  # 最大准备阶段异常次数 (录屏/手机连接等)
        self.report_childs = []  # 提供给子类添加的报告行列表

        self.had_generate_finally = False  # 是否已经生成报告 (用于全体结束时, 避免递归调用导致多次执行finally)
        self.log_window = None  # 日志窗口
        self.log_thread = None  # 日志线程
        self.log_title = "自动化测试"  # 日志标题
        self.patch_lop = None  # 日志输出路径

        self.serial_log = None  # 串口日志

    def start(self, cfg_dict, exec_count, is_retry=False, lw=None):
        self.log_window = lw
        prints(f"{ll} 检测到外部传入的窗口: {self.log_window} {ll}")
        self.log_thread = threading.Thread(target=self._do_run, args=(cfg_dict, exec_count, is_retry), daemon=True)
        prints(f"{ll} 启动用例子线程... {ll}")
        self.log_thread.start()
        show_tmp_window_log(self.log_window, f"[{nowtime('-')}] ==> 启动用例子线程", append_mode=LogMode.APPEND)

    def override_ui_auto(self) -> Tuple[BASE_STATE, str]:
        # toat 按照业务重写该方法
        prints(f"{vv} [{self.method_name}] [{self.phone_serial}] 按照业务重写该方法 {vv}", log_out_path=self.patch_lop)
        return BASE_STATE.PATCH_ASSERT_SUCCESS, ""

    def cal_success_tick(self):
        """
        脚本断言成功后的计次
        """
        self.success_count += 1
        if self.increased_count >= self.total_count:
            self.increased_count = self.total_count
        else:
            self.increased_count += 1
        self.remain_count -= 1

    def cal_failed_tick(self):
        """
        脚本断言失败后的计次
        """
        if self.increased_count >= self.total_count:
            self.increased_count = self.total_count
        else:
            self.increased_count += 1
        self.remain_count -= 1

    def cal_remain_count(self):
        """
        脚本正常执行, 不断言情况下的自由计次
        """
        if self.increased_count >= self.total_count:
            self.increased_count = self.total_count
        else:
            self.increased_count += 1

        self.remain_count -= 1

    def add_child_title(self, log_title):
        """
        添加子类报告标题

        :param log_title: 标题
        """
        self.log_title = log_title

    def add_child_report(self, contents: []):
        """
        添加子类报告行

        :param contents: 内容
        """
        self.report_childs.clear() or self.report_childs.extend(contents)

    def cal_any_rate(self, child_count):
        """
        计算子类任意状态的当前出现概率

        :param child_count: 子类统计的某些状态的出现次数
        :return: 概率
        """
        if not type(child_count) == int:
            prints(f"{vv} [{self.method_name}] [{self.phone_serial}] cal_any_rate() 参数类型错误(需传入int) {vv}", log_out_path=self.patch_lop)
            return None
        return round(child_count / (self.increased_count + 1) * 100, 2)

    def cal_any_rate2(self, molecule, denominator):
        """
        计算子类任意状态的当前出现概率

        :param molecule: 分子
        :param denominator: 分母
        :return: 概率
        """

        if not type(molecule) == int or not type(denominator) == int:
            prints(f"{vv} [{self.method_name}] [{self.phone_serial}] cal_any_rate2() 参数类型错误(需传入int) {vv}", log_out_path=self.patch_lop)
            return None

        if molecule > denominator:
            return 100

        return round(molecule / denominator * 100, 2)

    def screen_shot(self, prefix):
        """
        截图功能

        :param prefix: 前缀
        """
        prints(f"{ll} [{self.method_name}] [{self.phone_serial}] 正在保存截图... {ll}", log_out_path=self.patch_lop)
        shot_log_dir = self.cfg_dict[KEY_JSONC_LOG_SHOT_DIR]  # 截图目录
        png_name = del_special_dot(f"{prefix}_{self.phone_serial}_{turnTime(time.time())}.png")
        adbusb.screen_shot(p_serial=self.phone_serial, png_name=png_name, pc_dir=shot_log_dir)
        prints(f"{ll} [{self.method_name}] [{self.phone_serial}] 截图保存完毕: {png_name} {ll}", log_out_path=self.patch_lop)

    def ser_write(self, port, command: List[int]):
        """
        串口写入(指令)

        :param port: 待写入串口
        :param command: 待写入指令
        :return:
        """
        if self.serial_log:
            for i in range(5):
                self.serial_log.write(port, command)
                time.sleep(1)

    def ser_read(self):
        """
        读取所有串口
        """
        if self.serial_log:
            self.serial_log.read()

    def get_all_ser_port(self):
        """
        获取所有串口信息

        :return: 串口信息字典
        """
        if self.serial_log:
            return self.serial_log.get_all_ports()

    """ ----------------------------------------------- 以下为内部方法 ----------------------------------------------- """

    def _do_run(self, cfg_dict, exec_count, is_retry=False):
        """
        脚本功能: 蓝牙连接

        :param cfg_dict: 配置参数
        :param exec_count: 外部指定的执行次数
        :param is_retry: 是否为重试
        """
        self.method_name = inspect.currentframe().f_code.co_name
        if not is_retry:  # 如果是第一次, 更新本地变量
            # 获取到手机序列号和APP包名
            self.cfg_dict = cfg_dict
            self.phone_serial = self.cfg_dict[KEY_JSONC_PHONE_SERIAL]  # 手机序列号
            self.dev_name = self.cfg_dict[KEY_JSONC_DEV_NAME]  # 设备名称
            self.remain_count = exec_count  # 剩余次数
            self.total_count = exec_count  # 执行次数
            self.start_time = time.time()  # 开始时间
            self.patch_lop = f"{cfg_dict[KEY_JSONC_LOG_PATCH_DIR]}\\{self.phone_serial}_{nowtime()}.txt"

            show_tmp_window_log(self.log_window, f"[{nowtime('-')}] ==> 初始化串口配置... ", append_mode=LogMode.APPEND)
            self._start_serial()  # 启动串口
        try:
            show_tmp_window_log(self.log_window, f"[{nowtime('-')}] ==> 开始执行用例... ", append_mode=LogMode.APPEND)
            # while循环直到 self.remain_count 次数为0
            while self.remain_count > 0:
                prints(f"{vv} <start> [{self.phone_serial}] 开始执行第[{self.increased_count + 1}]次脚本 (共需{self.total_count}次)... {vv}", log_out_path=self.patch_lop)

                self.r, self.dev = pre_start(self.cfg_dict, self.dev)  # 准备开始工作

                # 执行脚本时获取BLE和WIFI的状态
                self._get_bt_wifi()

                # 每循环1次, 就输出一次临时报告到日志窗口
                self.show_report(show_mode=BASE_STATE.LOG_MODE_WINDOW)

                # 执行脚本并接收脚本返回的状态
                patch_state = self._do_patch()

                # 脚本执行异常但未达最大尝试次数 | 脚本断言失败 ==> 均继续循环
                if patch_state == BASE_STATE.INNER_PATCH_EX_STILL_TRY:
                    sleep(2)
                    continue

                # 脚本已经尝试最大次数 ==> 退出循环(因为再循环已经没有已经, 业务无法正常做断言)
                elif patch_state == BASE_STATE.INNER_PATCH_EX_TRY_MAX:
                    return

                sleep(2)  # 休眠3秒

            # 补充显示, 如果只有一次的话, 也要显示一次
            self.show_report(show_mode=BASE_STATE.LOG_MODE_WINDOW)


        except Exception as e:
            # traceback.print_exc()
            self._when_r_dev_error(e)

        finally:
            self._when_r_dev_finally()

    def _start_serial(self):
        # 串口号组 / 波特率组
        o_ser_ports = self.cfg_dict[KEY_JSONC_DEV_PORT].split(".")
        print(f"传入的字典12: {self.cfg_dict[KEY_JSONC_DEV_PORT]}")
        del o_ser_ports[0]
        del o_ser_ports[1]
        ser_ports = list(map(lambda x: '/dev/cu.' + x , o_ser_ports))

        ser_baudrates = self.cfg_dict[KEY_JSONC_DEV_BAUDRATE].split(".")
        # 确保 ser_ports 和 ser_baudrates 的长度相同
        if len(ser_ports) != len(ser_baudrates):
            print(self.cfg_dict[KEY_JSONC_DEV_PORT])
            print(ser_ports)
            print(ser_baudrates)
            raise ValueError("串口号和波特率的数量不匹配，请检查配置。")
        # 循环创建字典 serial_dict, 以[端口号]为key, [波特率, 日志路径] 为value
        # 示例：
        # serial_dict:{
        #    'COM9':[boundrate1, log_path1],
        #    'COM10':[boundrate2, log_path2],
        # }

        time.sleep(2)
        self.serial_log = SerialLog(self.patch_lop)
        self._close_serial()  # 先关闭所有串口
        serial_dict = {ser_ports[i]: [ser_baudrates[i], f"{self.cfg_dict[KEY_JSONC_LOG_DEV_DIR]}/{self.phone_serial}/{o_ser_ports[i]}/{nowtime()}.txt"] for i in range(len(ser_ports))}
        for element in o_ser_ports:
            directory = f"{self.cfg_dict[KEY_JSONC_LOG_DEV_DIR]}/{self.phone_serial}/{element}"
            if not os.path.exists(directory):
                os.makedirs(directory)
        self.serial_log.open(serial_dict)

    def _close_serial(self):

        # if self.serial_log:
        print("close all serial port")
        self.serial_log.close_alls()
        # self.serial_log = None

    def _when_r_dev_error(self, e):
        """
        当录屏/手机异常时 ==> (添加脚本错误 + 计算成功率 + 退出app + 停止录屏 + 修改前缀为"脚本异常")

        :param e: 异常
        """
        # 添加到错误集合
        self.prepare_or_patch_errors.add(str(e))
        prints(f"{vv} <error-r/dev> [{self.phone_serial}] 录屏/设备异常:{e} {vv}", log_out_path=self.patch_lop)
        prints(f"{ll} "
               f"当前已进行得到的成功率: {0 if self.increased_count == 0 else self.success_count / self.increased_count * 100:.2f}%, "
               f"剩余次数: {self.remain_count - 1 if self.remain_count > 1 else 1} "
               f"{ll}", log_out_path=self.patch_lop)

        # 当前结束时间 + 总时长
        self._cal_end_time_and_duration()
        # 退出app + 停止录屏 + 修改前缀为"脚本异常"
        pre_stop_app_record_modify_patch_ex(self.r, self.dev, self.cfg_dict)
        if self.prepare_error_count < self.max_prepare_error_count:
            self.prepare_error_count += 1
            prints(f"{vv} <retry-r/dev> [{self.phone_serial}] 正在重新尝试第{self.prepare_error_count}次 {vv}", log_out_path=self.patch_lop)
            prints("\n", log_out_path=self.patch_lop)
            # 递归: 重新执行脚本
            self._do_run(self.cfg_dict, self.remain_count, is_retry=True)
        else:
            prints(f"{vv} <all-failed> [{self.phone_serial}] 录屏/设备异常尝试{self.max_prepare_error_count}次依然失败, 准备全局退出... {vv}", log_out_path=self.patch_lop)

    def _when_r_dev_finally(self):
        """
        所有测试工作完成后(不管是异常还是正常结束while) ==> (得到最终end_time + 计算总用时 + 退出app + 停止录屏 + 输出报告)
        """

        if not self.had_generate_finally:
            prints(f"{vv} <all-end> [{self.phone_serial}] 脚本结束... {vv}", log_out_path=self.patch_lop)
            # 结束时间 + 时长
            self._cal_end_time_and_duration()
            # 关闭串口
            self._close_serial()
            # 退出app + 停止录屏
            pre_stop_app_record(self.r, self.dev, self.cfg_dict)
            # 标记已经生成报告(这个要放在show_report之前, 因为窗口会阻塞)
            self.had_generate_finally = True
            # 导出手机的日志
            prints(f"{vv} <all-end> 正在导出 [{self.phone_serial}] 的日志... {vv}", log_out_path=self.patch_lop)
            adbusb.export_files(  #
                p_serial=self.cfg_dict[KEY_JSONC_PHONE_SERIAL],  #
                p_pkgname=self.cfg_dict[KEY_JSONC_APP_PKG],  #
                p_outdir=self.cfg_dict[KEY_JSONC_LOG_APP_DIR],  #
                p_phonedir="applog")  #

            # 展示报告并输出到报告文件夹
            prints(f"{vv} <all-end> [{self.phone_serial}] 正在输出当前已产生的报告... {vv}", log_out_path=self.patch_lop)
            t = threading.Thread(target=self.show_report, args=(BASE_STATE.LOG_MODE_ALL, True, True), daemon=False)
            t.setDaemon(True)
            t.start()

    def _cal_end_time_and_duration(self):
        """
        计算结束时间 + 总用时
        """
        # 全局结束时间
        self.end_time = time.time()
        # 计算全局总用时
        self.duration = self.end_time - self.start_time

    def _do_patch(self):
        """
        UI自动化逻辑

        :return: do_state 状态
        """
        # 记录起始时间
        start_now = time.time()
        try:
            # 执行外部实现
            state_patch_business, modify_name = self.override_ui_auto()
            # 子类断言成功
            if state_patch_business == BASE_STATE.PATCH_ASSERT_SUCCESS:
                # 退出app + 停止录屏 + 删除录屏文件
                pre_stop_app_record_del_vcd(self.r, self.dev, self.cfg_dict)
                prints(f"{aa} <assert-success> [{self.phone_serial}] 脚本执行第[{self.increased_count}]次, 断言成功... {aa}", log_out_path=self.patch_lop)
                prints("\n", log_out_path=self.patch_lop)
                self.cal_success_tick()  # 计次
                return BASE_STATE.PATCH_ASSERT_SUCCESS

            # 子类断言失败
            elif state_patch_business == BASE_STATE.PATCH_ASSERT_FAILED:
                # 退出app + 停止录屏 + 修改前缀为"断言自定义名称"
                pre_stop_app_record_modify_assert_failed(self.r, self.dev, self.cfg_dict, modify_name)
                prints(f"{aa} <assert-failed> [{self.phone_serial}] 脚本执行第[{self.increased_count}]次, 断言失败... {aa}", log_out_path=self.patch_lop)
                prints("\n", log_out_path=self.patch_lop)
                self.cal_failed_tick()  # 计次
                return BASE_STATE.PATCH_ASSERT_FAILED

            # 子类找不到元素
            elif state_patch_business == BASE_STATE.PATCH_CANT_FIND_ELEMENT:
                # 退出app + 停止录屏 + 修改前缀为"找不到元素"
                pre_stop_app_record_modify_patch_ex(self.r, self.dev, self.cfg_dict, modify_name)
                prints(f"{aa} <findele-failed> [{self.phone_serial}] 脚本执行第[{self.increased_count}]次, 找不到元素... {aa}", log_out_path=self.patch_lop)
                prints("\n", log_out_path=self.patch_lop)
                raise Exception(modify_name)  # 走try...catch...

            elif state_patch_business == BASE_STATE.PATCH_END_THIS_TIME_KEEP_VCD:
                # 退出app + 停止录屏 + 保留视屏
                pre_stop_app_record(self.r, self.dev, self.cfg_dict)
                prints(f"{aa} <success> [{self.phone_serial}] 脚本执行第[{self.increased_count}]次, 结束并保留视频... {aa}", log_out_path=self.patch_lop)
                prints("\n", log_out_path=self.patch_lop)
                self.cal_remain_count()  # 计次
                return BASE_STATE.PATCH_END_THIS_TIME_KEEP_VCD

            elif state_patch_business == BASE_STATE.PATCH_END_THIS_TIME_REMOVE_VCD:
                # 退出app + 停止录屏 + 不保留视屏
                pre_stop_app_record_del_vcd(self.r, self.dev, self.cfg_dict)
                prints(f"{aa} <success> [{self.phone_serial}] 脚本执行第[{self.increased_count}]次, 结束但不保留视频... {aa}", log_out_path=self.patch_lop)
                prints("\n", log_out_path=self.patch_lop)
                self.cal_remain_count()  # 计次
                return BASE_STATE.PATCH_END_THIS_TIME_REMOVE_VCD

        except Exception as e:  # 得到最终end_time + 计算总用时 + 计算成功率 + 退出app + 停止录屏 + 修改前缀为"脚本异常" + 输出报告
            prints(f"{ss} <error-patch> [{self.phone_serial}] 脚本执行第[{self.increased_count}]次异常 {ss}", log_out_path=self.patch_lop)
            prints(f"{ss} <error-patch> [{self.phone_serial}] 异常信息: {e} {ss}", log_out_path=self.patch_lop)
            # 结束时间 + 时长
            self._cal_end_time_and_duration()
            # 添加到错误集合
            self.prepare_or_patch_errors.add(str(e))
            # 退出app + 停止录屏 + 修改前缀为"脚本异常"

            pre_stop_app_record_modify_patch_ex(self.r, self.dev, self.cfg_dict)
            # 重试
            if self.patch_error_count < self.max_patch_error_count:
                self.patch_error_count += 1
                prints(f"{ss} <retry-patch> [{self.phone_serial}] 正在重新尝试第{self.patch_error_count + 1}次 {ss}", log_out_path=self.patch_lop)
                prints("\n", log_out_path=self.patch_lop)
                return BASE_STATE.INNER_PATCH_EX_STILL_TRY
            else:
                prints(f"{ss} <all-failed> [{self.phone_serial}] 脚本尝试{self.max_patch_error_count}次依然失败, 准备全局退出... {ss}", log_out_path=self.patch_lop)
                return BASE_STATE.INNER_PATCH_EX_TRY_MAX

        finally:
            # 计算总用时
            self._cal_end_time_and_duration()
            # 计算本次脚本用时 + 计算成功率 + 预估时间
            duration_now = time.time() - start_now
            prints(f"{ll} <doFunc2> [{self.phone_serial}] 本次脚本执行耗时: {turnHMS(duration_now)} {ll}", log_out_path=self.patch_lop)
            prints(f"{ll} "
                   f"当前成功率: {0 if self.increased_count == 0 else self.success_count / self.increased_count * 100:.2f}%, "
                   f"剩余次数: {self.remain_count - 1 if self.remain_count > 1 else 1}, "
                   f"预估还需要: {turnHMS((self.remain_count - 1 if self.remain_count > 0 else 0) * duration_now)} "
                   f"{ll} ", log_out_path=self.patch_lop)
    def worker_function(self):
        server = SocketServer()
        server.set_callback(self.callback_function)
        server.run()

    def callback_function(self, result):
        print(f"Callback function called with result: {result}")
        if result:
            json_obj = json.loads(result)
            print(f"解析json {json_obj}")
            # 蓝牙不可用 (记录时间点)
            # if str(json_obj[BLE_INFO_ENABLED]).lower() is "false":
            #     self.ble_disable_times.add(turnTime(time.time()))

            # 蓝牙状态断连 (记录时间点)
            if str(json_obj[BLE_INFO_STATE]).lower() is "OFF":
                self.ble_off_state_times.add(turnTime(time.time()))

            # 记录蓝牙地址 (不同MAC时的时间点, 理论上是一致) {'00:...' : '20241010101010'}
            if str(json_obj[BLE_INFO_ADDRESS]) not in self.ble_addresss.keys():
                self.ble_addresss.setdefault(json_obj[BLE_INFO_ADDRESS], []).append(turnTime(time.time()))

            # 记录蓝牙已开启至今的时间
            self.ble_time_since_enabled = turnTime(time.time())

    def _get_bt_wifi(self):
        # 创建子线程
        thread = threading.Thread(target=self.worker_function)
        # # 启动子线程
        thread.start()
        print("主线程继续执行其他任务。")

        return
        # 获取蓝牙和WIFI信息
        ble_des, ble_infos = adbusb.get_bt_info(self.phone_serial)
        wifi_des, wifi_infos = adbusb.get_wifi_info(self.phone_serial)

        prints(f"{ll} {ble_des} {ll}", log_out_path=self.patch_lop)
        if ble_infos is not None:
            # 蓝牙不可用 (记录时间点)
            if str(ble_infos[BLE_INFO_ENABLED]).lower() is "false":
                self.ble_disable_times.add(turnTime(time.time()))

            # 蓝牙状态断连 (记录时间点)
            if str(ble_infos[BLE_INFO_STATE]).lower() is "OFF":
                self.ble_off_state_times.add(turnTime(time.time()))

            # 记录蓝牙地址 (不同MAC时的时间点, 理论上是一致) {'00:...' : '20241010101010'}
            if str(ble_infos[BLE_INFO_ADDRESS]) not in self.ble_addresss.keys():
                self.ble_addresss.setdefault(ble_infos[BLE_INFO_ADDRESS], []).append(turnTime(time.time()))

            # 记录蓝牙已开启至今的时间
            self.ble_time_since_enabled = ble_infos[BLE_INFO_TIME_SINCE_ENABLED]

        prints(f"{ll} {wifi_des} {ll}", log_out_path=self.patch_lop)
        if wifi_infos is not None:
            # 记录WIFI名称 (不同名称时的时间点, 理论上是一致) {'aaa' : '20241010101010'}
            if str(wifi_infos[WIFI_SSID]) not in self.wifi_ssids.keys():
                self.wifi_ssids.setdefault(str(wifi_infos[WIFI_SSID]), []).append(turnTime(time.time()))

            # 记录WIFI BSSID (不同BSSID时的时间点, 理论上是一致) {'00:...' : '20241010101010'}
            if str(wifi_infos[WIFI_BSSID]) not in self.wifi_bssids.keys():
                self.wifi_bssids.setdefault(str(wifi_infos[WIFI_BSSID]), []).append(turnTime(time.time()))

            # 记录WIFI MAC (不同MAC时的时间点, 理论上是一致) {'00:...' : '20241010101010'}
            if str(wifi_infos[WIFI_MAC]) not in self.wifi_macs.keys():
                self.wifi_macs.setdefault(str(wifi_infos[WIFI_MAC]), []).append(turnTime(time.time()))

            # 记录WIFI supplicant state 不是COMPLETED的时间点
            if not str(wifi_infos[WIFI_SUPPLICANT_STATE]) is "COMPLETED":
                self.wifi_supplicant_states_no_complet.add(turnTime(time.time()))

            # 记录WIFI RSSI较差的时间点
            if int(filterDigits(str(wifi_infos[WIFI_RSSI]))[0]) < -70:
                self.wifi_worse_rssis.add(turnTime(time.time()))

            # 记录WIFI连接速度较差的时间点
            if int(filterDigits(str(wifi_infos[WIFI_LINK_SPEED]))[0]) < 50:
                self.wifi_worse_link_speeds.add(turnTime(time.time()))

            # 记录WIFI tx speed 较差的时间点
            if int(filterDigits(str(wifi_infos[WIFI_TX_LINK_SPEED]))[0]) < 50:
                self.wifi_worse_tx_speeds.add(turnTime(time.time()))

            # 记录WIFI rx speed 较差的时间点
            if int(filterDigits(str(wifi_infos[WIFI_RX_LINK_SPEED]))[0]) < 50:
                self.wifi_worse_rx_speeds.add(turnTime(time.time()))

            # 记录WIFI score 较差的时间点 (低于55分)
            if int(filterDigits(str(wifi_infos[WIFI_SCORE]))[0]) < 55:
                self.wifi_worse_scores.add(turnTime(time.time()))

            # 记录WIFI retry tx pks 不为0的时间点
            wifi_retry_tx_pks = int(filterDigits(str(wifi_infos[WIFI_RETRIED_TX_PACKETS]))[0])
            if wifi_retry_tx_pks != 0:
                self.wifi_retry_tx_pks.add(f"{turnTime(time.time())}({wifi_retry_tx_pks})")

            # 记录WIFI lost tx pks 不为0的时间点
            wifi_lost_tx_pks = int(filterDigits(str(wifi_infos[WIFI_LOST_TX_PACKETS]))[0])
            if wifi_lost_tx_pks != 0:
                self.wifi_lost_tx_pks.add(f"{turnTime(time.time())}({wifi_lost_tx_pks})")

    def show_report(self, show_mode: BASE_STATE = BASE_STATE.LOG_MODE_CONSOLE, is_show_message=False, is_out_report=False):
        """
        输出报告

        :param show_mode 显示模式
        :param is_show_message 是否显示弹窗(一般最后用例全部测试完毕后弹出)
        :param is_out_report  是否输出报告到文件(默认不输出)
        """

        DEFAULT_V = "无记录"

        def safe_get(func, default=DEFAULT_V):
            try:
                return func()
            except Exception as es:
                prints(f"日志异常捕获: {es}", log_out_path=self.patch_lop)
                traceback.print_exc()
                return default

        try:
            v1 = safe_get(lambda: "\n")
            v2 = safe_get(lambda: f"{vv} <report> [{self.phone_serial}] 脚本执行报告 {vv}")
            v3 = safe_get(lambda: f"版本信息 ==> APP包名={self.cfg_dict[KEY_JSONC_APP_PKG]}, APP版本={self.cfg_dict[KEY_JSONC_APP_VER]}, 设备大包版本={self.cfg_dict[KEY_JSONC_DEV_BIG_VER]}, 设备小包版本={self.cfg_dict[KEY_JSONC_DEV_SMALL_VER]}")
            v4 = safe_get(lambda: f"手机信息 ==> {adbusb.get_phone_info(self.phone_serial)}")
            v5 = safe_get(lambda: f"设备信息 ==> 名称={self.cfg_dict[KEY_JSONC_DEV_NAME]}, 波特率={self.cfg_dict[KEY_JSONC_DEV_BAUDRATE]}")
            v5_1 = safe_get(lambda: "\n")
            v6 = safe_get(lambda: f"开始时间 ==> {turnTime(self.start_time) if not self.start_time is None else '计算中...'}")
            v7 = safe_get(lambda: f"结束时间 ==> {turnTime(self.end_time) if not self.end_time is None else '计算中...'}")
            v8 = safe_get(lambda: f"总用时 ==> {turnHMS(self.duration) if not self.duration is None else '计算中...'}")
            v9 = safe_get(lambda: f"业务设定总次数 ==> {self.total_count}")
            v10 = safe_get(lambda: f"业务实际执行次数 ==> {self.increased_count}")
            v11 = safe_get(lambda: f"业务成功次数 ==> {self.success_count}")
            v12 = safe_get(lambda: f"业务成功率 ==> {0 if self.increased_count == 0 else self.success_count / self.increased_count * 100:.2f}%")
            v12_1 = safe_get(lambda: "\n")
            v13 = safe_get(lambda: f"蓝牙出现不可用的时间点 ==> {self.ble_disable_times if len(self.ble_disable_times) > 0 else '无记录'}")
            v14 = safe_get(lambda: f"蓝牙出现断连/关闭的时间点 ==> {self.ble_off_state_times if len(self.ble_off_state_times) else '无记录'}")
            v15 = safe_get(lambda: f"蓝牙出现的地址 ==> {self.ble_addresss if len(self.ble_addresss) else '无记录'}")
            v16 = safe_get(lambda: f"蓝牙已开启时长(小时) ==> {self.ble_time_since_enabled if not self.ble_time_since_enabled is '' else '无记录'}")
            v16_1 = safe_get(lambda: "\n")
            v17 = safe_get(lambda: f"WIFI出现的名称 ==> {self.wifi_ssids if len(self.wifi_ssids) else '无记录'}")
            v18 = safe_get(lambda: f"WIFI出现的BSSID ==> {self.wifi_bssids if len(self.wifi_bssids) else '无记录'}")
            v19 = safe_get(lambda: f"WIFI出现的MAC ==> {self.wifi_macs if len(self.wifi_macs) else '无记录'}")
            v20 = safe_get(lambda: f"WIFI未连接到网络的时间点 ==> {self.wifi_supplicant_states_no_complet if len(self.wifi_supplicant_states_no_complet) else '无记录'}")
            v21 = safe_get(lambda: f"WIFI出现RSSI较差强度(低于-55dbm)的时间点 ==> {self.wifi_worse_rssis if len(self.wifi_worse_rssis) else '无记录'}")
            v22 = safe_get(lambda: f"WIFI出现连接速度较差(低于50Mbps)的时间点 ==> {self.wifi_worse_link_speeds if len(self.wifi_worse_link_speeds) else '无记录'}")
            v23 = safe_get(lambda: f"WIFI出现TX速度较差(低于50Mbps)的时间点 ==> {self.wifi_worse_tx_speeds if len(self.wifi_worse_tx_speeds) else '无记录'}")
            v24 = safe_get(lambda: f"WIFI出现RX速度较差(低于50Mbps)的时间点 ==> {self.wifi_worse_rx_speeds if len(self.wifi_worse_rx_speeds) else '无记录'}")
            v25 = safe_get(lambda: f"WIFI出现环境评估分数较差(低于55分)的时间点 ==> {self.wifi_worse_scores if len(self.wifi_worse_scores) else '无记录'}")
            v26 = safe_get(lambda: f"WIFI出现重试发送的时间点 ==> {self.wifi_retry_tx_pks if len(self.wifi_retry_tx_pks) else '无记录'}")
            v27 = safe_get(lambda: f"WIFI出现丢包发送的时间点 ==> {self.wifi_lost_tx_pks if len(self.wifi_lost_tx_pks) else '无记录'}")
            v27_1 = safe_get(lambda: "\n")
            v28 = safe_get(lambda: f"脚本执行完整率 ==> {0 if self.total_count == 0 else self.increased_count / self.total_count * 100:.2f}%")
            v29 = safe_get(lambda: f"录屏/设备异常次数 ==> {self.prepare_error_count}")
            v30 = safe_get(lambda: f"脚本执行异常次数 ==> {self.patch_error_count}")
            v31 = safe_get(lambda: f"脚本错误集合 ==> {self.prepare_or_patch_errors if len(self.prepare_or_patch_errors) > 0 else '无记录'}")
            v31_1 = safe_get(lambda: "\n")

            # 把v1~v32全部加入到[]中
            report_lists = [  #
                v1, v2, v3, v4, v5, v5_1, v6, v7, v8, v9, v10, v11, v12, v12_1, v13,  #
                v14, v15, v16, v16_1, v17, v18, v19, v20, v21, v22, v23, v24,  #
                v25, v26, v27, v27_1, v28, v29, v30, v31, v31_1,  #
            ]  #

            # 添加子类报告行
            if self.report_childs is not None and len(self.report_childs) > 0:
                report_lists.extend(self.report_childs)

            all_report_lines = ""
            if show_mode == BASE_STATE.LOG_MODE_WINDOW or show_mode == BASE_STATE.LOG_MODE_ALL:
                # 打印报告行
                for report_line in report_lists:
                    # 拼接报告行 (显示到窗口)
                    all_report_lines += f"{report_line}\n"

            # 线程1: 输出到控制台
            thread1 = threading.Thread(target=lambda: [prints(console_line, log_out_path=self.patch_lop) for console_line in report_lists] if show_mode == BASE_STATE.LOG_MODE_CONSOLE or show_mode == BASE_STATE.LOG_MODE_ALL else None)

            # 线程2: 输出到报告文件
            thread2 = threading.Thread(target=lambda: [open(os.path.join(self.cfg_dict[KEY_JSONC_LOG_REPORT_DIR], f"final_report_{self.phone_serial}_{nowtime()}.txt"), "w", encoding="utf-8").write(all_report_lines)] if is_out_report else None)

            # 线程3: 输出到日志窗口
            thread3 = threading.Thread(target=lambda: self.log_window.add_log(all_report_lines, mode=LogMode.OVERRIDE, is_last_msgbox=is_show_message, window_title=self.log_title) if self.log_window is not None else None)

            # 启动线程
            thread1.setDaemon(True)
            thread1.start()
            thread2.setDaemon(True)
            thread2.start()
            thread3.setDaemon(True)
            thread3.start()

            # 等待线程结束(注意: 窗口线程不join, 因为窗口线程会一直等待)
            thread1.join()
            thread2.join()
            thread3.join()
        except Exception as e:
            prints(f"{vv} [{self.method_name}] [{self.phone_serial}] 输出报告异常:{e} {vv}", log_out_path=self.patch_lop)
            traceback.print_exc()
