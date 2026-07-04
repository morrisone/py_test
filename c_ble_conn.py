from z_zimport import *
from z_ui import *
from z_log import *
from z_const import *

class BleConn:

    def __init__(self, cmax_count, dev_u2: Device = None, plog: str = None):
        super().__init__()
        self.plog = plog  # 日志路径
        self.is_debug = False  # 是否是debug模式
        self.debug_pkg = 'com.hamedata.marstek'  # APP包名
        self.debug_serial = '7t55jn7p9dsoxslv'  # 手机序列号(R5CRB2Z60HR (三星flip3), R5CTC1AYNAT (三星flip4))
        self.uv = U(dev_u2=dev_u2, phone_serial=self.debug_serial)
        if self.uv is None: show_msgbox('设备对象初始化失败', "1-请传入设备对象\n2-或指定debug_serial并将is_debug设置为True")

        self.MAX_COUNT = cmax_count  # 最大测试次数
        self.ctest_count = 0  # 已测试次数
        self.cstate = ConnState.UNFIND  # 检测到的状态(默认是未找到, 1=相同, 2=不相同, 3=未找到, 4=异常)

        self.conn_success = 0  # 连接成功次数
        self.conn_failed = 0  # 连接失败次数
        self.conn_unfind = 0  # 未找到次数
        self.conn_except = 0  # 异常次数

        self.callback = None  # 回调函数

    def step_start(self, callback: callable = None):
        if self.is_debug: self.step0_open_app()  # 打开APP
        self.step1_find_ble_icon(callback)

    def step0_open_app(self):
        return (  #
            self.uv.ui_close(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 关闭APP')  #
            .ui_sleep(2)  #
            .ui_open(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 打开APP')  #
            .ui_print('\n')  #
        )

    def set_cstate(self, cstate):
        self.cstate = cstate

    def find_ble_nconn_icon(self):
        bbound_config = get_ble_nconn_bounds(self.uv.phone_serial)
        self.uv.ui_same(bbound_config[CV_BOUNDS],  # 你要检测的控件位置
                        get_png_path(bbound_config[CV_EXPECT_PNGS]),  # 预期的蓝牙图标
                        if_same=lambda _, cstate: (self.set_cstate(cstate),),  #
                        if_not_same=lambda _, cstate: (self.set_cstate(cstate),))  #

    def step1_find_ble_icon(self, callback: callable):
        """
        查找蓝牙图标

        :param callback: 把状态传递给外部
        """
        self.callback = callback

        sleep(6)
        for i in range(self.MAX_COUNT):
            self.uv.ui_print(f'第[{i + 1}]次测试')

            self.find_ble_nconn_icon()  # 查找蓝牙图标 (未连接图标)

            if self.cstate == ConnState.SAME:  # 相同
                self.uv.ui_print('检测到=[× 蓝牙未连接]'),  #
                self.conn_failed += 1
            elif self.cstate == ConnState.UNSAME:  # 不相同
                self.uv.ui_print('检测到=[√ 蓝牙已连接]'),  #
                self.conn_success += 1
            elif self.cstate == ConnState.UNFIND:  # 未找到
                self.uv.ui_print('未找到=[× 蓝牙图标未找到]'),  #
                self.conn_unfind += 1
            else:  # 异常
                self.uv.ui_print('异常=[× 蓝牙图标查找异常]'),  #
                self.conn_except += 1

            self.ctest_count = i + 1  # 测试次数

            if self.callback: self.callback(  # 回调函数
                self.ctest_count,  # 测试次数
                self.conn_success,  # 连接成功次数
                self.conn_failed,  # 连接失败次数
                self.conn_unfind,  # 未找到次数
                self.conn_except  # 异常次数
            )

            sleep(10)  # 等待3秒再次检测

        pass

# if __name__ == '__main__':
#     try:
#         BleConn().step_start()
#     except Exception as e:
#         print('捕获到的异常是: ', e)
#         traceback.print_exc()
pass
