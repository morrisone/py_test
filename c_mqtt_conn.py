from z_zimport import *
from z_ui import *
from z_log import *
from z_const import *

class MqttConn:

    def __init__(self, qmax_count,dev_u2: Device = None, plog: str = None):
        super().__init__()
        self.is_debug = False  # 是否是debug模式
        self.debug_pkg = 'com.hamedata.marstek'  # APP包名
        self.debug_serial = 'R5CTC1AYNAT'  # 手机序列号(R5CRB2Z60HR (三星flip3), R5CTC1AYNAT (三星flip4), 7t55jn7p9dsoxslv (红米10x))
        self.uv = U(dev_u2=dev_u2, phone_serial=self.debug_serial)
        if self.uv is None: show_msgbox('设备对象初始化失败', "1-请传入设备对象\n2-或指定debug_serial并将is_debug设置为True")

        self.QMAX_COUNT = qmax_count  # 最大测试次数
        self.mtest_count = 0  # 测试次数
        self.mstate = ConnState.UNFIND  # 检测到的状态(默认是未找到, 1=相同, 2=不相同, 3=未找到, 4=异常)

        self.mconn_success = 0  # 连接成功次数
        self.mconn_failed = 0  # 连接失败次数
        self.mconn_unfind = 0  # 未找到次数
        self.mconn_except = 0  # 异常次数

        self.mcallback = None  # 回调函数

    def step_start(self, callback: callable = None):
        if self.is_debug: self.step0_open_app()  # 打开APP
        self.step1_find_mqtt_icon(callback)  # 你的下一步

    def step0_open_app(self):
        return (  #
            self.uv.ui_close(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 关闭APP')  #
            .ui_sleep(2)  #
            .ui_open(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 打开APP')  #
            .ui_print('\n')  #
        )

    def set_mstate(self, mstate):
        self.mstate = mstate

    def find_mqtt_nconn(self):
        mbound_config = get_mqtt_nconn_bounds(self.uv.phone_serial)
        self.uv.ui_same(mbound_config[CV_BOUNDS],  # 你要检测的控件位置
                        get_png_path(mbound_config[CV_EXPECT_PNGS]),  # 预期的MQTT图标
                        if_same=lambda _, mstate: (self.set_mstate(mstate),),  #
                        if_not_same=lambda _, mstate: (self.set_mstate(mstate)))  #

    def step1_find_mqtt_icon(self, mcallback: callable):
        """
        查找蓝牙图标

        :param mcallback: 把状态传递给外部
        """
        self.mcallback = mcallback

        sleep(6)
        for i in range(self.QMAX_COUNT):
            self.uv.ui_print(f'第[{i + 1}]次测试')

            self.find_mqtt_nconn()  # 查找蓝牙图标 (先找 xp_dev_detail_ble_icon_conn)

            if self.mstate == ConnState.SAME:  # 相同
                self.mconn_failed += 1
                self.uv.ui_print('检测到=[× MQTT未连接]')
            elif self.mstate == ConnState.UNSAME:  # 不相同
                self.mconn_success += 1
                self.uv.ui_print('检测到=[√ MQTT已连接]')
            elif self.mstate == ConnState.UNFIND:  # 未找到
                self.mconn_unfind += 1
                self.uv.ui_print('未检测到=[MQTT图标]')
            else:  # 异常
                self.mconn_except += 1
                self.uv.ui_print('检测异常=[检测MQTT图标异常]')

            self.mtest_count = i + 1  # 测试次数

            if self.mcallback: self.mcallback(  # 回调函数
                self.mtest_count,  # 测试次数
                self.mconn_success,  # 连接成功次数
                self.mconn_failed,  # 连接失败次数
                self.mconn_unfind,  # 未找到次数
                self.mconn_except  # 异常次数
            )

            sleep(10)  # 等待3秒再次检测
        pass

# if __name__ == '__main__':
#     try:
#         MqttConn().step_start()
#     except Exception as e:
#         print('捕获到的异常是: ', e)
pass
