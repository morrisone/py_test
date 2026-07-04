from c_ble_conn import BleConn
from z_zimport import *
from f_base import BASE_FUNC, BASE_STATE
from f_pre import *
from z_log import *
from c_ble_bind import *

class BLE_CONN(BASE_FUNC):
    """
    本示例适用于每次流程都需要重启APP的场景
    """

    def __init__(self):
        super().__init__()
        self.need_cmd = {'COM4': [0x64, 0x65, 0x62, 0x75, 0x67, 0x5F, 0x66, 0x63, 0x20, 0x31]}

        self.cmax_count = 1000  # 最大测试次数

        self.ctotal_count = 0  # 总次数
        self.ctest_success = 0  # 成功次数

        self.cfailed_count = 0  # 失败次数
        self.cfailed_time = []  # 失败时间

        self.unfind_count = 0  # 未找到次数
        self.unfind_time = []  # 失败时间

        self.except_count = 0  # 异常次数
        self.except_time = []  # 异常时间

    def start(self, cfg_dict, exec_count, is_retry=False, lw=None):
        super().start(cfg_dict=cfg_dict, exec_count=exec_count, is_retry=is_retry, lw=lw)

    def start_serial_op(self):
        """
        启动串口操作
        """
        # 0.获取串口信息
        prints(f"{ss} <ui> [{self.phone_serial}] 获取到串口信息: {ss}", log_out_path=self.patch_lop)
        prints(f"{ss} <ui> [{self.phone_serial}] {self.get_all_ser_port()} {ss}", log_out_path=self.patch_lop)

        # 0.向COM4写入指令
        for _port, _cmd in self.need_cmd.items(): self.ser_write(_port, _cmd)
        # 0.读取串口日志
        self.ser_read()

    def refresh_report(self,mode:BASE_STATE):
        """
        刷新报告
        """
        # 3.整理描述
        success_des = f"0==蓝牙扫描老化连接成功 ==> {self.ctest_success} 次, 成功率: {self.cal_any_rate2(self.ctest_success, self.ctotal_count)}%"  # 报告描述
        failed_count_des = f"{CASE_BLE_TIP4} ==> {self.cfailed_count} 次, 失败率: {self.cal_any_rate2(self.cfailed_count, self.ctotal_count)}%"  # 报告描述
        failed_time_des = f"1==失败时间: {self.cfailed_time}"  # 报告描述
        unfind_count_des = f"{CASE_BLE_TIP5} ==> {self.unfind_count} 次, 出现率: {self.cal_any_rate2(self.unfind_count, self.ctotal_count)}%"  # 报告描述
        unfind_time_des = f"1==出现时间: {self.unfind_time}"  # 报告描述
        exp_count_des = f"{CASE_BLE_TIP6} ==> {self.except_count} 次, 出现率: {self.cal_any_rate2(self.except_count, self.ctotal_count)}%"  # 报告描述
        exp_time_des = f"1==出现时间: {self.except_time}"  # 报告描述

        # 4.发送断言描述给本体
        self.add_child_report([success_des,  # 成功描述
                               '\n',  #
                               failed_count_des, failed_time_des,  # 失败描述
                               unfind_count_des, unfind_time_des,  # 未找到描述
                               exp_count_des, exp_time_des,  # 异常描述
                               ]  #
                              )

        # 5.修改日志窗口标题
        self.add_child_title("蓝牙老化连接测试")

        # 6.直接在窗口查看实时报告
        self.show_report(show_mode=mode, is_show_message=False)

    def conn_callback(self, ctest_count, conn_success, conn_failed, conn_unfind, conn_except):
        """
        回调函数
        """

        # 更新次数
        self.ctotal_count = ctest_count
        self.ctest_success = conn_success


        if conn_failed > self.cfailed_count:
            self.cfailed_time.append(nowtime('-'))
            self.screen_shot(f"蓝牙未连接")
        self.cfailed_count = conn_failed

        if conn_unfind > self.unfind_count:
            self.unfind_time.append(nowtime('-'))
            self.screen_shot(f"未找到蓝牙图标")
        self.unfind_count = conn_unfind

        if conn_except > self.except_count:
            self.except_time.append(nowtime('-'))
            self.screen_shot(f"查找蓝牙图标异常")
        self.except_count = conn_except

        # 刷新报告
        self.refresh_report(BASE_STATE.LOG_MODE_WINDOW)

    def override_ui_auto(self) -> Tuple[BASE_STATE, str]:
        """
        重写UI自动化函数
        """
        prints(f"{ss} <ui> [{self.phone_serial}] 蓝牙老化连接测试用例启动... {ss}", log_out_path=self.patch_lop)
        sleep(3)

        # 启动串口读取
        # self.start_serial_op()

        # 启动UI自动化脚本
        try:
            case_ble_conn = BleConn(cmax_count=self.cmax_count, dev_u2=self.dev, plog=self.patch_lop)
            case_ble_conn.step_start(self.conn_callback)

            # 全部流程走完且没有任何异常则表示成功
            self.refresh_report(BASE_STATE.LOG_MODE_ALL)
            self.cal_success_tick()
            return BASE_STATE.PATCH_END_THIS_TIME_KEEP_VCD, "UI脚本正常结束"

        except Exception as tipe:
            prints(f"{vv} <ui> [{self.phone_serial}] 检测到未知异常: {tipe} {vv}", log_out_path=self.patch_lop)
            self.refresh_report(BASE_STATE.LOG_MODE_ALL) # 刷新报告
            self.cal_failed_tick()
            return BASE_STATE.PATCH_CANT_FIND_ELEMENT, "未知异常_大概率是找不到元素_"
