from z_zimport import *
from f_base import BASE_FUNC, BASE_STATE
from f_pre import *
from z_log import *

class TEST_FUN(BASE_FUNC):
    """
    本示例适用于每次流程都需要重启APP的场景
    """

    def __init__(self):
        super().__init__()
        self.need_cmd = {'/dev/cu.usbserial-B001OVVW': [0x64, 0x65, 0x62, 0x75, 0x67, 0x5F, 0x66, 0x63, 0x20, 0x31]}
        self.test_success = 0
        self.test_failed = 0
        self.failed_time = []

    def start(self, cfg_dict, exec_count, is_retry=False, lw=None):
        """
        启动(直接super父类即可)

        :param cfg_dict: 配置字典
        :param exec_count: 执行次数
        :param is_retry: 当前是否重试
        :param lw: 日志窗口log_window
        """
        super().start(cfg_dict=cfg_dict, exec_count=exec_count, is_retry=is_retry, lw=lw)

    def override_ui_auto(self) -> Tuple[BASE_STATE, str]:
        """
        重写父类的业务逻辑
        """
        prints(f"{ss} <ui> [{self.phone_serial}] 子类实现的业务逻辑(1)... {ss}", log_out_path=self.patch_lop)
        sleep(3)

        # 0.获取串口信息
        prints(f"{ss} <ui> [{self.phone_serial}] 获取到串口信息: {ss}", log_out_path=self.patch_lop)
        prints(f"{ss} <ui> [{self.phone_serial}] {self.get_all_ser_port()} {ss}", log_out_path=self.patch_lop)

        # 0.向COM5写入指令
        for _port, _cmd in self.need_cmd.items(): self.ser_write(_port, _cmd)
        # 0.读取串口日志
        self.ser_read()

        # 1.初始化断言状态
        assert_state = None
        success_des = ""
        failed_des = ""

        # 2.随机模拟断言成功或失败
        random_num = Random().randint(1, 100)
        state_int = random_num % 3
        if state_int == 0:
            prints(f"{ss} <ui> [{self.phone_serial}] 模拟测试断言成功 {ss}", log_out_path=self.patch_lop)
            assert_state = BASE_STATE.PATCH_ASSERT_SUCCESS  # 断言状态
            self.test_success += 1  # 自定义的成功次数

        else:
            prints(f"{ss} <ui> [{self.phone_serial}] 模拟测试断言失败 {ss}", log_out_path=self.patch_lop)
            assert_state = BASE_STATE.PATCH_ASSERT_FAILED  # 断言状态
            self.test_failed += 1  # 自定义的失败次数
            self.failed_time.append(nowtime('-'))  # 添加失败时间

        # 3.整理描述
        success_des = f"测试断言成功 ==> {self.test_success} 次, 成功率: {self.cal_any_rate(self.test_success)}%"  # 报告描述
        failed_des = f"测试断言失败 ==> {self.test_failed} 次, 失败率: {self.cal_any_rate(self.test_failed)}%"  # 报告描述
        failed_time_des = f"断言失败时间: {self.failed_time}"  # 报告描述

        # 4.发送断言描述给本体
        self.add_child_report([success_des, failed_des, failed_time_des])

        # 5.修改日志窗口标题
        self.add_child_title("测试断言(1)")

        # 整合断言和录屏描述并返回
        return assert_state, "测试断言失败"
