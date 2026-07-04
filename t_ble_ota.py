from c_ble_ota import BleOta
from z_zimport import *
from f_base import BASE_FUNC, BASE_STATE
from f_pre import *
from z_log import *
from c_ble_bind import *

class BLE_OTA(BASE_FUNC):
    """
    本示例适用于每次流程都需要重启APP的场景
    """

    def __init__(self):
        super().__init__()
        self.reports = ''  # 报告

    def start(self, cfg_dict, exec_count, is_retry=False, lw=None):
        super().start(cfg_dict=cfg_dict, exec_count=exec_count, is_retry=is_retry, lw=lw)

    def refresh_report(self, mode: BASE_STATE):
        """
        刷新报告
        """
        # 3.发送断言描述给本体
        self.add_child_report([  #
            self.reports,  #
        ]  #
        )

        # 5.修改日志窗口标题
        self.add_child_title("OTA升级测试")

        # 6.直接在窗口查看实时报告
        self.show_report(show_mode=mode, is_show_message=False)

    def ota_callback(self, reports):
        """
        回调函数
        """
        self.reports = reports
        # 刷新报告
        self.refresh_report(BASE_STATE.LOG_MODE_WINDOW)

    def override_ui_auto(self) -> Tuple[BASE_STATE, str]:
        """
        重写UI自动化函数
        """
        prints(f"{ss} <ui> [{self.phone_serial}] OTA升级测试用例启动... {ss}", log_out_path=self.patch_lop)
        sleep(3)

        # 启动UI自动化脚本
        try:
            case_ota_conn = BleOta(ocallback=self.ota_callback, dev_u2=self.dev, plog=self.patch_lop)
            case_ota_conn.step_start()

            # 全部流程走完且没有任何异常则表示成功
            self.refresh_report(BASE_STATE.LOG_MODE_ALL)
            self.cal_success_tick()
            return BASE_STATE.PATCH_END_THIS_TIME_REMOVE_VCD, "UI脚本正常结束"

        except Exception as tipe:
            prints(f"{vv} <ui> [{self.phone_serial}] 检测到未知异常: {tipe} {vv}", log_out_path=self.patch_lop)
            self.refresh_report(BASE_STATE.LOG_MODE_ALL)  # 刷新报告
            self.cal_failed_tick()
            return BASE_STATE.PATCH_CANT_FIND_ELEMENT, "未知异常_大概率是找不到元素_"
