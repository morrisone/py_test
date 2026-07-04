from z_zimport import *
from z_ui import *
from z_log import *
from z_const import *

class Demo:

    def __init__(self, dev_u2: Device = None, plog: str = None):
        super().__init__()
        self.is_debug = True  # 是否是debug模式
        self.debug_pkg = 'com.hamedata.marstek'  # APP包名
        self.debug_serial = '8924bccc'  # 手机序列号(R5CRB2Z60HR (三星flip3), R5CTC1AYNAT (三星flip4), 7t55jn7p9dsoxslv (红米10x))
        self.uv = U(dev_u2=dev_u2, phone_serial=self.debug_serial)
        if self.uv is None: show_msgbox('设备对象初始化失败', "1-请传入设备对象\n2-或指定debug_serial并将is_debug设置为True")

    def step_start(self):
        if self.is_debug: self.step0_open_app()  # 打开APP
        self.your_next_step() # 你的下一步

    def step0_open_app(self):
        return (  #
            self.uv.ui_close(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 关闭APP')  #
            .ui_sleep(2).ui_open(f'{self.debug_pkg}')  #
            .ui_print('[ step0 ]: 打开APP')  #
            .ui_print('\n')  #
        )


    def your_next_step(self):
        # toat 2024/11/22 你的接下来的步骤
        sleep(6)
        lrbd = [33, 300, 73, 340]
        self.uv.ui_saveimg(lrbd)
        pass

# if __name__ == '__main__':
#     try:
#         Demo().step_start()
#     except Exception as e:
#         print('捕获到的异常是: ', e)
pass
