from c_ble_bind_ios import BleBindIos
from z_zimport import *
from f_base import BASE_FUNC, BASE_STATE
from f_pre import *
from z_log import *
from c_ble_bind import *

class BLE_BIND(BASE_FUNC):
    """
    本示例适用于每次流程都需要重启APP的场景
    """

    def __init__(self):
        super().__init__()
        self.need_cmd = {'/dev/cu.usbserial-B001OVVW': [0x64, 0x65, 0x62, 0x75, 0x67, 0x5F, 0x66, 0x63, 0x20, 0x31]}

        self.test_success = 0

        self.failed_count1 = 0
        self.failed_time1 = []

        self.failed_count2 = 0
        self.failed_time2 = []

        self.failed_count3 = 0
        self.failed_time3 = []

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

    def refresh_report(self):
        """
        刷新报告
        """
        # 3.整理描述
        success_des = f"0==蓝牙扫描连接成功 ==> {self.test_success} 次, 成功率: {self.cal_any_rate(self.test_success)}%"  # 报告描述
        failed_count1_des = f"{CASE_BLE_TIP1} ==> {self.failed_count1} 次, 失败率: {self.cal_any_rate(self.failed_count1)}%"  # 报告描述
        failed_time1_des = f"1==失败时间: {self.failed_time1}"  # 报告描述

        failed_count2_des = f"{CASE_BLE_TIP2} ==> {self.failed_count2} 次, 失败率: {self.cal_any_rate(self.failed_count2)}%"  # 报告描述
        failed_time2_des = f"2==失败时间: {self.failed_time2}"

        failed_count3_des = f"{CASE_BLE_TIP3} ==> {self.failed_count3} 次, 失败率: {self.cal_any_rate(self.failed_count3)}%"
        failed_time3_des = f"3==失败时间: {self.failed_time3}"

        # 4.发送断言描述给本体
        self.add_child_report([success_des,  #
                               '\n',  #
                               failed_count1_des, failed_time1_des,  #
                               '\n',  #
                               failed_count2_des, failed_time2_des,  #
                               '\n',  #
                               failed_count3_des, failed_time3_des]  #
                              )

        # 5.修改日志窗口标题
        self.add_child_title("蓝牙扫描连接测试")

    def override_ui_auto(self) -> Tuple[BASE_STATE, str]:
        """
        重写UI自动化函数
        """
        prints(f"{ss} <ui> [{self.phone_serial}] 蓝牙扫描连接测试用例启动... {ss}", log_out_path=self.patch_lop)
        sleep(3)

        # 启动串口读取
        # self.start_serial_op()

        # 启动UI自动化脚本
        try:
            case_ble_bind = BleBindIos(dev_u2=self.dev, plog=self.patch_lop)
            case_ble_bind.step_start()

            # 全部流程走完且没有任何异常则表示成功
            self.test_success += 1
            self.refresh_report()
            return BASE_STATE.PATCH_ASSERT_SUCCESS, "UI脚本正常结束"

        except Exception as tipe:
            if CASE_BLE_TIP1 in str(tipe):
                self.failed_count1 += 1
                self.failed_time1.append(nowtime('-'))
                self.refresh_report()
                return BASE_STATE.PATCH_ASSERT_FAILED, str(tipe)

            elif CASE_BLE_TIP2 in str(tipe):
                self.failed_count2 += 1
                self.failed_time2.append(nowtime('-'))
                self.refresh_report()
                return BASE_STATE.PATCH_ASSERT_FAILED, str(tipe)

            elif CASE_BLE_TIP3 in str(tipe):
                self.failed_count3 += 1
                self.failed_time3.append(nowtime('-'))
                self.refresh_report()
                return BASE_STATE.PATCH_ASSERT_FAILED, str(tipe)

            else:
                prints(f"{vv} <ui> [{self.phone_serial}] 检测到未知异常: {tipe} {vv}", log_out_path=self.patch_lop)
                self.refresh_report()  # 刷新报告
                return BASE_STATE.PATCH_CANT_FIND_ELEMENT, "未知异常_大概率是找不到元素_"
