from z_zimport import *
from f_base import *
from f_pre import *
from z_log import *

class TEST_FUN2(BASE_FUNC):
    """
    本示例适用于只需要开启一次APP的场景(比如指令下发控制)
    """

    def __init__(self):
        super().__init__()
        self.max_test_count = 10
        self.test_all = self.max_test_count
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
        prints(f"{ss} <ui> [{self.phone_serial}] 子类实现的业务逻辑(2)... {ss}", log_out_path=self.patch_lop)
        sleep(3)

        # 如果不需要长时间记录视频, 可以在循环前把默认开启的录屏直接关闭
        # pre_curend(self.r,self.dev,self.cfg_dict)

        while self.test_all > 0:
            sleep(1)
            self.test_all -= 1

            # 2.随机模拟断言成功或失败
            random_num = Random().randint(1, 100)
            state_int = random_num % 3

            if state_int == 0:
                prints(f"{ss} <ui> [{self.phone_serial}] 循环断言成功 {ss}", log_out_path=self.patch_lop)
                self.test_success += 1  # 自定义的成功次数

            else:
                prints(f"{ss} <ui> [{self.phone_serial}] 循环断言失败 {ss}", log_out_path=self.patch_lop)
                self.test_failed += 1  # 自定义的失败次数
                self.failed_time.append(nowtime('-'))

            # 3.整理描述
            success_des = f"循环断言成功 ==> {self.test_success} 次, 成功率: {self.test_success / self.max_test_count * 100 :.2f}%"  # 报告描述
            failed_des = f"循环断言失败 ==> {self.test_failed} 次, 失败率: {self.test_failed / self.max_test_count * 100 :.2f}%"  # 报告描述
            failed_time_des = f"失败时间: {self.failed_time}"

            # 4.发送断言描述给本体
            self.add_child_report([success_des, failed_des, failed_time_des])

            # 5.修改日志窗口标题
            self.add_child_title("循环断言(2)")

            # 6.直接在窗口查看实时报告
            self.show_report(show_mode=BASE_STATE.LOG_MODE_ALL, is_show_message=False)

        # 整合断言和录屏描述并返回
        self.cal_success_tick()
        # assert_state = BASE_STATE.PATCH_JUST_FINISH_KEEP_VCD  # 如果结束后需要保存整个视频则return KEEP VCD, 但前提是此前没有调用过 pre_curend
        assert_state = BASE_STATE.PATCH_END_THIS_TIME_REMOVE_VCD  # 如果结束后不需要保存整个视频则return REMOVE VCD
        return assert_state, "循环断言完成"
