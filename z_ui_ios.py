import PIL
import wda
from PIL import Image, ImageGrab
from PIL.Image import Resampling
from z_const import ConnState
from z_log import *
from z_zimport import *

class UiOS:

    def __init__(self, dev_u2: wda.Client = None, phone_serial: str = None, plog: str = None):
        super().__init__()
        self.plog = plog  # 日志路径
        self.chain = True  # 是否继续执行
        self.phone_serial = phone_serial  # 手机序列号
        self.dev = dev_u2  # 设备对象
        self.log_prefix = "---- [z_ui.py]- : "  # 日志前缀
        self.log_debug = True  # 是否打印日志

        try:
            if not self.dev and not phone_serial:
                raise Exception("设备对象和手机序列号不能同时为空, 至少要传入一个设备对象或者手机序列号")

            if self.dev is None: self.dev = wda.Client("http://127.0.0.1:8100") # 如果设备对象为空, 则通过手机序列号连接设备
            logging.getLogger("uiautomator2").setLevel(logging.CRITICAL)  # 设置日志级别
            sleep(3)  # 休眠3秒
            if self.dev is None:
                self.chain = False  # 不再继续执行
                self.__show_box_and_prints("设备连接异常", f"设备[{self.phone_serial}]连接异常, 请检查设备是否连接正常")
                return
        except Exception as en:
            self.__show_box_and_prints("设备连接异常", f"设备[{self.phone_serial}]连接异常, 请检查设备是否连接正常, 错误集:[{en}]")
            self.chain = False  # 不再继续执行
            return

    """ ----------------------------------------------- <1> 对外方法 ----------------------------------------------- """

    def ui_open(self, pkg_name: str) -> 'UiOS':
        if self.chain:
            try:
                self.dev.session(pkg_name)  # 启动APP
            except Exception as e:
                self.__show_box_and_prints("启动APP异常", f"启动APP[{pkg_name}]异常, 错误集:[{e}]")
                self.chain = False  # 不再继续执行
        return self

    def ui_close(self, pkg_name: str) -> 'UiOS':
        if self.chain:
            try:
                self.dev.app_stop(pkg_name)  # 关闭APP
            except Exception as e:
                self.__show_box_and_prints("关闭APP异常", f"关闭APP[{pkg_name}]异常, 错误集:[{e}]")
                self.chain = False  # 不再继续执行
        return self

    def ui_sleep(self, duration=3):
        """
        休眠
        :param duration: 休眠时间
        """
        if self.chain:
            sleep(duration)
        return self

    def ui_print(self, content):
        """
        打印
        :param content: 打印内容
        :param plog: 日志路径
        """
        if self.chain:
            prints(content, log_out_path=self.plog)
        return self

    def ui_raise(self, content=None):
        """
        抛出异常
        :param content: 异常内容
        """
        raise Exception(content if content else "主动抛出异常")

    def ui_dofun(self,func:callable, *args, **kwargs):
        """
        执行自定义方法

        :param func: 自定义方法
        """
        if self.chain:
            if func:
                self._prints(f"正在执行自定义函数: {func.__class__.__name__}")
                func(*args, **kwargs)
        return self

    def ui_go_on(self):
        """
        继续执行 (用于某些情况上一个步骤被判断为不可执行, 而业务需要执行时, 人为的让程序继续执行)
        """
        self.chain = True
        return self

    def ui_go_off(self):
        """
        不再继续执行
        """
        self.chain = False
        return self

    def ui_exist(self, ele_x,  #
                 if_exist: callable = None,  # 如果元素存在的后续操作
                 if_not_exist: callable = None,  # 如果元素不存在的后续操作
                 is_raise: bool = False,  # 是否抛出异常
                 raise_text: str = None  # 异常文本
                 ) -> 'UiOS':
        """
        判断元素是否存在
        :param ele_x: 元素(描述/id/xpath等)
        :param if_exist: 如果元素存在的后续做法
        :param if_not_exist: 如果元素不存在的后续做法
        :param is_raise: 是否抛出异常
        :param raise_text: 异常文本
        :return: 自身对象
        """
        if self.chain:
            is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise, raise_text)
            self.chain = is_exist
            self._prints(f"元素 [{ele_x}] {'存在' if is_exist else '不存在'}")

            # 类型检查，确保传入的 true_chain 和 false_chain 是可调用的函数
            if if_exist is not None and not callable(if_exist):
                raise TypeError("true_chain 参数必须是一个函数类型")
            if if_not_exist is not None and not callable(if_not_exist):
                raise TypeError("false_chain 参数必须是一个函数类型")

            # 如果找到元素，执行 if_exist 函数
            if self.chain and if_exist:
                if_exist(self)

            # 如果没找到元素，将 chain 设置为 True, 让流程继续执行
            elif not self.chain and if_not_exist:
                self.chain = True
                if_not_exist(self)

        return self

    def ui_same(self, ele_xp: str,  # 控件xpath位置
                expect_png: str,  # 期望图片路径
                if_same: callable = None,  # 如果相同的后续操作
                if_not_same: callable = None,  # 如果不同的后续操作
                is_raise: bool = False,  # 是否抛出异常
                raise_text: str = None  # 异常文本
                ):

        estate = ConnState.UNFIND  # 连接状态(默认未找到)

        if self.chain:
            # 判断ele_xp是否为xpath格式
            if not ele_xp.startswith('//'):
                self._prints(f"元素 [{ele_xp}] 不是xpath格式, 请检查")
                raise Exception(f"元素 [{ele_xp}] 不是xpath格式, 请检查")

            # 判断路径是否为文件路径
            if not is_file_path(expect_png):
                self._prints(f"图片路径 [{expect_png}] 不是文件路径, 请检查")
                raise Exception(f"图片路径 [{expect_png}] 不是文件路径, 请检查")

            # 类型检查，确保传入的 true_chain 和 false_chain 是可调用的函数
            if if_same is not None and not callable(if_same):
                raise TypeError("true_chain 参数必须是一个函数类型")
            if if_not_same is not None and not callable(if_not_same):
                raise TypeError("false_chain 参数必须是一个函数类型")

            # 匹配元素一致性
            is_exist, is_same, e = self._same_png(ele_xp, expect_png, is_raise, raise_text)
            print(f"图片是否一致{is_exist,is_same,e}")
            if is_exist and is_same:
                self._prints(f"目标元素与预期[图片一致]")
                estate = ConnState.SAME
            elif not is_exist:
                self._prints(f"目标元素[未找到]")
                estate = ConnState.UNFIND
            elif e:
                self._prints(f"目标元素发生错误, 错误集 = [{e}]")
                estate = ConnState.EXP
            else:
                self._prints(f"目标元素[图片不一致]")
                estate = ConnState.UNSAME

            # 更新chain
            self.chain = is_exist and is_same

            # 如果找到元素，执行 if_exist 函数
            if self.chain and if_same:
                if_same(self, estate)

            # 如果没找到元素，将 chain 设置为 True, 让流程继续执行
            elif not self.chain and if_not_same:
                self.chain = True
                if_not_same(self, estate)

        return self

    def _same_png(self, xpath_str: str,  #
                  expect_png: str,  #
                  is_raise: bool = False,  #
                  raise_text: str = None,  #
                  count=0,  # 重试次数
                  ) -> (bool, bool, str):
        """
        控件图片(图标)状态是否达到预期(控件图片截图与目标图片一致则认为是匹配)

        :param xpath_str: 控件位置
        :param expect_png: 预期图片
        :return 是否找到元素, 是否匹配, 异常信息
        """
        try:
            print(f"寻找图片{xpath_str}")
            ele_xp = self.dev(xpath=xpath_str,timeout=3)
            if ele_xp.exists:
                # 获取元素的坐标范围（bounds）
                x,y,w,h = ele_xp.bounds
                print(f"找到图片{x,y,w,h}")
                # 截图
                screenshot = self.dev.screenshot()
                # 截取控件位置的图片
                cropped_image = screenshot.crop((x * 2, y * 2, (x + h) * 2, (y + h) * 2)).convert('RGB')  #

                # 保存截取的图片
                cropped_image.save('cropped_image.png')

                # 打开期望的图片
                expect_image = PILImage.open(expect_png).convert('RGB')

                # 计算截取图片和期望图片的哈希值
                cropped_hash = self.__img_compare1(cropped_image)
                expect_hash = self.__img_compare1(expect_image)
                print(f"找到图片哈希:{cropped_hash, expect_hash}")

                # 返回: 是否找到元素, 是否匹配, 异常信息
                return True, cropped_hash == expect_hash, str('')

            else:
                if count < 2: self._same_png(xpath_str, expect_png, is_raise, raise_text, count + 1)
                # 返回: 是否找到元素, 是否匹配, 异常信息
                if is_raise: raise Exception(f"未找到元素[{xpath_str}] ==> {raise_text if raise_text else ''}")
                return False, False, str(f"未找到元素[{xpath_str}]")

        except Exception as e:
            if count < 2: self._same_png(xpath_str, expect_png, is_raise, raise_text, count + 1)
            if is_raise: raise Exception(f"匹配过程出错, [{str(e)}] ==> {raise_text if raise_text else ''}")
            # 返回: 是否找到元素, 是否匹配, 异常信息
            return False, False, str(f"匹配过程出错, [{str(e)}]")

    def __average_hash(self,image_path, hash_size=8):
        image = Image.open(image_path)
        image = image.resize((hash_size, hash_size), Resampling.LANCZOS)
        image = image.convert('L')
        pixels = np.asarray(image)
        avg = pixels.mean()
        hash_value = []
        for row in pixels:
            for pixel in row:
                if pixel > avg:
                    hash_value.append(1)
                else:
                    hash_value.append(0)
        return np.array(hash_value).reshape((hash_size, hash_size))

    def __img_compare1(self, image, hash_size=8):
        """
        计算带颜色信息的图片哈希值(敏感, 有颜色信息)
        可以比较图形和颜色不同

        :param image: 输入图片
        :param hash_size: 哈希因子(默认8)
        """
        # 调整图像大小并保留颜色
        image = image.resize((hash_size, hash_size), Resampling.LANCZOS)
        # 提取 RGB 通道
        r, g, b = image.split()
        # 分别计算每个通道的哈希
        hash_r = ''.join('1' if px > 128 else '0' for px in list(r.getdata()))
        hash_g = ''.join('1' if px > 128 else '0' for px in list(g.getdata()))
        hash_b = ''.join('1' if px > 128 else '0' for px in list(b.getdata()))
        # 将三个通道的哈希拼接
        return f"{hash_r}{hash_g}{hash_b}"

    def __img_compare2(self, image1, image2):
        """
        比较两张图片的直方图相似度(备用)

        :param image1: 图片1
        :param image2: 图片2
        :return: 相似度（0~1），1 表示完全相同
        """
        hist1 = image1.histogram()
        hist2 = image2.histogram()
        # 计算直方图的相似度
        diff = sum((h1 - h2) ** 2 for h1, h2 in zip(hist1, hist2)) ** 0.5
        return 1 - diff / (sum(hist1) ** 0.5 + sum(hist2) ** 0.5)

    def __img_compare3(self, image1_path, image2_path):
        """
        使用 SIFT 算法比较两张图片的相似度(备用)

        :param image1_path: 图片1路径
        :param image2_path: 图片2路径
        :return: 匹配特征点的数量
        """
        # 读取图片
        image1 = ccv2.imread(image1_path)
        image2 = ccv2.imread(image2_path)

        # 创建 SIFT 对象
        sift = ccv2.SIFT_create()

        # 检测关键点并计算描述子
        kp1, des1 = sift.detectAndCompute(image1, None)
        kp2, des2 = sift.detectAndCompute(image2, None)

        # 使用 BFMatcher 匹配描述子
        bf = ccv2.BFMatcher(ccv2.NORM_L2, crossCheck=True)
        matches = bf.match(des1, des2)

        # 返回匹配点数量
        return len(matches)

    def __img_compare4(self, image1_path, image2_path):
        """
        使用 SSIM 比较两张图片的相似度。

        :param image1_path: 图片1路径
        :param image2_path: 图片2路径
        :return: 相似度（0~1），1 表示完全相同
        """
        # 读取图片并转换为灰度图
        image1 = ccv2.imread(image1_path, ccv2.IMREAD_GRAYSCALE)
        image2 = ccv2.imread(image2_path, ccv2.IMREAD_GRAYSCALE)
        # 计算 SSIM 相似度
        similarity, _ = ssim(image1, image2, full=True)
        return similarity

    def ui_back(self):
        """
        返回
        """
        if self.chain:
            self.dev.press("back")
        return self

    def ui_keyboard_hide(self) -> 'UiOS':
        self.dev.send_keys('\n')
        return self
    def ui_click_name(self, ele_x) -> 'UiOS':
        """
        点击元素
        :param ele_x: 元素(描述/id/xpath等)
        """
        if self.chain:
            is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
            if is_exist:
                ele = self.dev(label=ele_x)
                ele.click(timeout=2)
                self.chain = True

            else:
                self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法点击")
                self.chain = False  # 不再继续执行

        return self

    def ui_click_label_contains(self, ele_x) -> 'UiOS':
        """
        点击元素
        :param ele_x: 元素(描述/id/xpath等)
        """
        if self.chain:
            is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
            if is_exist:
                ele = self.dev(labelContains=ele_x)
                ele.click(timeout=2)
                self.chain = True

            else:
                self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法点击")
                self.chain = False  # 不再继续执行

        return self

    def ui_click(self, ele_x) -> 'UiOS':
        """
        点击元素
        :param ele_x: 元素(描述/id/xpath等)
        """
        if self.chain:
            self.ui_keyboard_hide()
            is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
            if is_exist:
                print(f"找到元素了{ele_x}")
                self.chain = self._click_ele(x, y)

            else:
                self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法点击")
                self.chain = False  # 不再继续执行

        return self

    def ui_long_click(self, ele_x) -> 'UiOS':
        """
        长按元素
        :param ele_x: 元素(描述/id/xpath等)
        """
        if self.chain:
            is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
            if is_exist:
                self.dev.long_click(x, y)
            else:
                self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法长按点击")
                self.chain = False
        return self

    def ui_input(self, ele_x, input_str: str) -> 'UiOS':
        """
        输入文本
        :param ele_x: 元素(描述/id/xpath等)
        :param input_str: 输入文本
        """
        if self.chain:
            self.chain = self._input_text(ele_x, input_str)

        return self

    def ui_swipe_exe_x(self, ele_x) -> 'UiOS':
        """
        根据标题滑动文案元素
        :param ele_x: 元素(描述/id/xpath等)
        """
        if self.chain:
            ele = self.dev(labelContains=ele_x)
            x, y, w, h = ele.bounds  # Rect(x=, y=, width=, height=)
            if ele.exists:
                self.dev.swipe(x + 20, y, x - 20, y)
                self.chain = True
            else:
                self.chain = False
        return self

    def ui_swipe(self, fx: float, fy: float, tx: float, ty: float, loop_c=1) -> 'UiOS':
        """
        滑动
        :param fx: 起始x
        :param fy: 起始y
        :param tx: 终止x
        :param ty: 终止y
        :param loop_c: 滑动次数
        """
        if self.chain:
            self.chain = self._swipe(fx, fy, tx, ty, 2, loop_c)

        return self

    """ ----------------------------------------------- <2> 内部方法 ----------------------------------------------- """

    def _prints(self, content):
        """
        打印内部日志
        :param content: 内容
        """
        if self.log_debug: prints(f"{self.log_prefix}{content}")

    def _is_ele_exits(self, ele_x: str, is_raise: bool = False, raise_text: str = None) -> (bool, int, int, str):
        """
        判断元素是否存在
        :param ele_x: 元素(描述/id/xpath等)
        :param is_raise: 是否抛出异常
        :param raise_text: 异常文本
        :return:  是否找到, x坐标, y坐标, 异常信息
        """
        # 检测元素是否为xpath写法
        if ele_x.startswith('//'):
            self._prints(f"正在使用xpath查找当前元素")
            return self.__find_ele_by_xpath_wda(ele_x)

        # 先使用方法一查找
        is_exist, x, y, e = self.__find_ele_by_uianim(ele_x)
        if is_exist:
            self._prints(f"已找到元素[{ele_x}]: ({x}, {y})")
            return is_exist, x, y, e

        e = ''
        # 找不到 -- 再使用方法二查找
        self._prints(f"原始方式首次查找元素未找到, 检查错误集 = [{e if e else '无错误'}]")
        self._prints(f"正在尝试结构树方式查找...")
        is_exist2, x2, y2, e2 = self.__find_ele_by_hierarchy(ele_x)
        if is_exist2:
            self._prints(f"已找到元素[{ele_x}]: ({x2}, {y2})")
            return is_exist2, x2, y2, e2

        e = ''
        # 找不到 -- 再使用方法三查找
        self._prints(f"原始方式首次查找元素未找到, 检查错误集 = [{e if e else '无错误'}]")
        self._prints(f"正在尝试wda方式查找...")
        is_exist3, x2, y2, e2 = self.__find_ele_by_wda(ele_x)
        if is_exist3:
            self._prints(f"已找到元素[{ele_x}]: ({x2}, {y2})")
            return is_exist3, x2, y2, e2
        else:
            self._prints(f"始终未找到元素[{ele_x}], 检查错误集 = [{e2}]")
            self._prints(f"请检查脚本设计是否合理")
            if is_raise: raise Exception(f"[异常] 始终未找到元素[{ele_x}] ==> {raise_text if raise_text else ''}")
            return False, -1, -1, e2

    def _click_ele(self, x, y) -> bool:
        """
        点击坐标
        :param x: 坐标x
        :param y: 坐标y
        :return 是否点击成功
        """
        if x == -1 or y == -1:
            self._prints(f"坐标参数错误, 无法点击")
            raise Exception(f"坐标参数错误, 无法点击")
        try:
            print("开始点击")
            self.dev.click(x,y)
            return True
        except Exception as e:
            self.__show_box_and_prints("点击元素异常", f"点击坐标({x}, {y})异常, 错误集:[{e}]")
            raise Exception(f"点击坐标({x}, {y})异常, 错误集:[{e}]")

    def _input_text(self, ele_x, input_str: str) -> bool:
        """
        输入文本
        :param ele_x: 元素(描述/id/xpath等)
        :param input_str: 输入文本
        :return: 是否输入成功
        """
        is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
        if is_exist:
            try:
                for i in range(10):
                    self._prints(f"正在输入文本[{input_str}]...第{i + 1}次")
                    sleep(1)
                    for j in range(2): # 这里为了增大输入的效率 -- 连续输入2次
                        self.dev(type='TextField', name=ele_x).clear_text()
                        # 输入1次
                        self.dev(type='TextField', name=ele_x).set_text(input_str)
                        sleep(1)
                    # 休眠1秒
                    sleep(2)
                    # 检查有没有输入成功
                    if self.dev(value=input_str).exists:
                        self._prints(f'已输入字符{input_str}')
                        return True
                    else:
                        self._prints(f"输入字符{input_str}失败, 正在重试...")
                    # 否則休眠再次输入
                    sleep(1)
                    self._prints(f"清空文本框, 即将再次重试输入...")
                    self.dev(type='TextField', name=ele_x).clear_text()  # 清空文本框

                # 10次输入都失败, 那么就认为输入失败
                if not self.dev(value=input_str).exists:
                    self._prints(f"输入字符{input_str}失败, 请检查输入框是否正常")
                    raise Exception(f"输入字符{input_str}失败, 请检查输入框是否正常")
                else:
                    self._prints(f'已输入字符{input_str}')
                    return True

            except Exception as e:
                self.__show_box_and_prints("输入异常", f"输入[{input_str}]异常, 错误集:[{e}]")
                raise Exception(f"输入字符{input_str}失败, 请检查输入框是否正常")
        else:
            self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法输入")
            raise Exception(f"未找到元素[{ele_x}], 无法输入")

    def _swipe(self, fx: float, fy: float, tx: float, ty: float, duration=2, loop_c=1):
        """
        滑动
        :param fx: 从fx点开始
        :param fy: 从fy点开始
        :param tx: 到tx点结束
        :param ty: 到ty点结束
        :param duration: 滑动时间
        :param loop_c: 滑动次数
        :return: 是否滑动成功
        """

        # 参数类型检查和取值范围限制
        for arg_name, value in {'fx': fx, 'fy': fy, 'tx': tx, 'ty': ty}.items():
            if not isinstance(value, float):
                raise TypeError(f"参数 '{arg_name}' 的类型必须是 float, 但当前类型是 {type(value).__name__}.")
            if not (0 <= value <= 1):
                raise ValueError(f"参数 '{arg_name}' 必须限定取值范围在 [0, 1]. 当前值是: {value}")

        try:

            # 获取屏幕大小
            width, height = self.dev.window_size()
            prints(f"屏幕大小: (w = {width}, h = {height})")
            # 根据百分比计算坐标
            fx = int(fx * width)
            fy = int(fy * height)
            tx = int(tx * width)
            ty = int(ty * height)

            for i in range(loop_c):
                # 滑动
                self.dev.swipe(fx, fy, tx, ty, duration)
                sleep(1)
            return True
        except Exception as e:
            self.__show_box_and_prints("滑动异常", f"滑动异常, 错误集:[{e}]")
            raise Exception(f"滑动异常, 错误集:[{e}]")

    """ ----------------------------------------------- <3> 原始方法 ----------------------------------------------- """

    def __find_ele_by_xpath(self, ele_x: str) -> (bool, int, int, str):
        """
        使用xpath查找元素
        :param ele_x:  元素描述/id/xpath等
        :return:  是否找到, x坐标, y坐标, 异常信息
        """
        # 初始化参数
        is_exist = False
        x_center = -1
        y_center = -1
        excp = None
        try:
            for i in range(2):
                ele = self.dev.xpath(ele_x)  # 通过xpath查找
                if ele.exists:
                    # 得到元素的信息
                    ele_info = ele.info
                    if ele_info:
                        # 获取元素的坐标范围（bounds）
                        bounds = ele_info['bounds']
                        # 计算中心点坐标
                        x_center = (bounds['left'] + bounds['right']) // 2
                        y_center = (bounds['top'] + bounds['bottom']) // 2
                        is_exist = True
                        break
                else:
                    sleep(1)
        except Exception as e:
            is_exist = False
            excp = e
        finally:
            return is_exist, x_center, y_center, str(excp if excp else '无错误')

    def __find_ele_by_xpath_wda(self, ele_x: str) -> (bool, int, int, str):
        """
        使用xpath查找元素
        :param ele_x:  元素描述/id/xpath等
        :return:  是否找到, x坐标, y坐标, 异常信息
        """
        # 初始化参数
        is_exist = False
        x_center = -1
        y_center = -1
        excp = None
        print(f"开始查找pda==>{ele_x}")
        try:
            for i in range(2):
                ele = self.dev(xpath=ele_x)
                if ele.exists:
                    # 得到元素的信息
                    x, y, w, h = ele.bounds
                    # 获取元素的坐标范围（bounds）
                    # 计算中心点坐标
                    x_center = x + 10
                    y_center = y + 10
                    is_exist = True
                    print(f"存在{x_center},{y_center}")
                    break
                else:
                    sleep(1)
                    print("不存在")
        except Exception as e:
            is_exist = False
            excp = e
        finally:
            return is_exist, x_center, y_center, str(excp if excp else '无错误')

    def __find_ele_by_uianim(self, ele_x1: str) -> (bool, int, int, str):
        """
        使用原始方式查找元素
        :param ele_x1:  元素描述/id/xpath等
        :return:  是否找到, x坐标, y坐标, 异常信息
        """
        # 初始化参数
        is_exist1 = False
        x_center1 = -1
        y_center1 = -1
        excp1 = None
        # 先采用原始方式查找
        try:
            for i in range(1):
                ele1 = self.dev(description=ele_x1)  # 通过描述查找
                ele2 = self.dev(text=ele_x1)  # 通过文本查找
                target_ele = ele1 if ele1.exists else ele2  # 优先使用描述查找

                if target_ele.exists:
                    # 得到元素的信息
                    ele_info1 = target_ele.info
                    if ele_info1:
                        # 获取元素的坐标范围（bounds）
                        bounds1 = ele_info1['bounds']
                        # 计算中心点坐标
                        x_center1 = (bounds1['left'] + bounds1['right']) // 2
                        y_center1 = (bounds1['top'] + bounds1['bottom']) // 2
                        is_exist1 = True
                        break
                else:
                    sleep(1)
        except Exception as e1:
            is_exist1 = False
            excp1 = e1
        finally:
            return is_exist1, x_center1, y_center1, str(excp1 if excp1 else '无错误')

    def __find_ele_by_hierarchy(self, ele_x2: str) -> (bool, int, int, str):
        """
        使用结构树方式查找元素
        :param ele_x2:  元素描述/id/xpath等
        :return:  是否找到, x坐标, y坐标, 异常信息
        """
        # 初始化参数
        is_exist2 = False
        x_center2 = -1
        y_center2 = -1
        excp2 = None

        MODE_CONTENT_DESC_EXACT = 0  # 根据content-desc精确匹配
        MODE_TEXT_EXACT = 1  # 根据text精确匹配
        MODE_CONTENT_DESC_FUZZY = 2  # 根据content-desc模糊匹配
        MODE_TEXT_FUZZY = 3  # 根据text模糊匹配

        try:
            for i in range(2):
                # 找到结构树
                hierarchy2 = self.dev.dump_hierarchy()
                sleep(2)

                # 先精准匹配 (content-desc="xxx")
                mode = MODE_CONTENT_DESC_EXACT
                pattern_exact = fr'content-desc="{re.escape(ele_x2)}"'
                match2 = re.search(pattern_exact, hierarchy2)

                if match2 and mode == MODE_CONTENT_DESC_EXACT:
                    self._prints(f"精准匹配(content-desc = {ele_x2})成功")

                # 精准匹配 (text="xxx")
                if not match2:
                    mode = MODE_TEXT_EXACT
                    pattern_exact = fr'text="{re.escape(ele_x2)}"'
                    match2 = re.search(pattern_exact, hierarchy2)

                if match2 and mode == MODE_TEXT_EXACT:
                    self._prints(f"精准匹配(text = {ele_x2})成功")

                # 如果精准匹配失败，再模糊匹配
                if not match2:
                    mode = MODE_CONTENT_DESC_FUZZY
                    pattern2 = fr'content-desc=".*{re.escape(ele_x2)}.*"'
                    match2 = re.search(pattern2, hierarchy2)

                if match2 and mode == MODE_CONTENT_DESC_FUZZY:
                    self._prints(f"模糊匹配(content-desc = {ele_x2})成功")

                # 如果模糊匹配失败，再模糊匹配
                if not match2:
                    mode = MODE_TEXT_FUZZY
                    pattern2 = fr'text=".*{re.escape(ele_x2)}.*"'
                    match2 = re.search(pattern2, hierarchy2)

                if match2 and mode == MODE_TEXT_FUZZY:
                    self._prints(f"模糊匹配(text = {ele_x2})成功")

                # 强制等待2秒, 等待元素加载完成
                sleep(2)

                # print(f"match2: {match2}")

                if match2:
                    # 注意这句正则中: fr'text="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' , [{ele_x2}] 后的["]不能添加
                    bounds_match2 = re.search(fr'text="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', hierarchy2)
                    if not bounds_match2:
                        # 注意这句正则中: fr'content-desc="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' , [{ele_x2}] 后的["]不能添加
                        bounds_match2 = re.search(fr'content-desc="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', hierarchy2)

                    if bounds_match2:
                        x_center2 = (int(bounds_match2.group(1)) + int(bounds_match2.group(3))) // 3  # 取1/3处
                        y_center2 = (int(bounds_match2.group(2)) + int(bounds_match2.group(4))) // 3  # 取1/3处
                        is_exist2 = True  # 如果找到会在这里切换为True
                        break
                else:
                    sleep(1)
        except Exception as e2:
            is_exist2 = False
            excp2 = e2
        finally:
            return is_exist2, x_center2, y_center2, str(excp2 if excp2 else '无错误')

    def __find_ele_by_wda(self, ele_x: str) -> (bool, int, int, str):
        """
        使用wda查找元素
        :param ele_x:  元素描述/id/xpath等
        :return:  是否找到, x坐标, y坐标, 异常信息
        """
        # 初始化参数
        # is_exist = False
        # x_center = -1
        # y_center = -1
        # dev = wda.Client('http://127.0.0.1:8100')
        # ele = dev(labelContains=ele_x)
        # if ele.exists:
        #     print("存在")
        # else:
        #     print("不存在")
        #
        # devd = wda.Client('http://127.0.0.1:8100')
        # ele = devd(labelContains=ele_x)
        # if ele.exists:
        #     print(f"元素找到了{ele_x}")
        #     is_exist = True
        # else:
        #     print(f"元素未找到了{ele_x}")
        #     sleep(1)
        #     is_exist = False
        # return is_exist, x_center, y_center, str('无错误')

        is_exist = False
        x_center = -1
        y_center = -1
        excp = None
        try:
            for i in range(2):
                # 先按照label查找，查找不到按照labelContains查找，否则获取到的坐标可能有错
                if i == 0:
                    ele = self.dev(label=ele_x)
                else:
                    ele = self.dev(labelContains=ele_x)
                if ele.exists:
                    # 得到元素的信息
                    x, y, w, h = ele.bounds
                    print(f"{x, y, w, h}")
                    # 获取元素的坐标范围（bounds）
                    # 计算中心点坐标
                    nums = [x, y, w, h]  # 这里可以替换为实际的4个数组成的列表
                    result = all(x == 0 for x in nums)
                    if result is False:
                        x_center = x + 10
                        y_center = y + 5
                        is_exist = True
                        width, height = self.dev.window_size()
                        print(f"存在{x,y,w,h},{width,height}")
                        break
                else:
                    sleep(1)
                    print("不存在")
        except Exception as e:
            is_exist = False
            excp = e
        finally:
            return is_exist, x_center, y_center, str(excp if excp else '无错误')
        # try:
        #     dev = wda.Client('http://127.0.0.1:8100')
        #     ele = dev(labelContains=ele_x)
        #     if ele.exists:
        #         print("存在")
        #     else:
        #         print("不存在")
        #
        #     devd = wda.Client('http://127.0.0.1:8100')
        #     ele = devd(labelContains=ele_x)
        #         # ele = self.dev.xpath(ele_x)  # 通过xpath查找
        #     if ele.exists:
        #         print("存在1")
        #         # 得到元素的信息
        #         x, y, w, h = ele.bounds  # Rect(x=, y=, width=, height=)
        #         # 获取元素的坐标范围（bounds）
        #         # 计算中心点坐标
        #         x_center = x + w / 2
        #         y_center = y + h / 2
        #         is_exist = True
        # except Exception as e:
        #     is_exist = False
        #     excp = e
        # finally:
        #     return is_exist, x_center, y_center, str(excp if excp else '无错误')


    def __hide_key_board(self) -> bool:
        return True

    def __show_box_and_prints(self, title, content):
        """
        显示弹窗并打印
        :param title: 标题
        :param content: 内容
        """
        show_msgbox(title, content)
        prints(content)
