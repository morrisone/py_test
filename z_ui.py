#
# from selenium.webdriver.support.expected_conditions import none_of
# from typing_extensions import final
#
# from z_const import ConnState
# from z_zimport import *
# from z_log import *
#
# class U:
#
#     def __init__(self, dev_u2: device = None, phone_serial: str = None, plog: str = None):
#         super().__init__()
#         self.plog = plog  # 日志路径
#         self.chain = True  # 是否继续执行
#         self.phone_serial = phone_serial  # 手机序列号
#         self.dev = dev_u2  # 设备对象
#         self.log_prefix = "---- [z_ui.py]- : "  # 日志前缀
#         self.log_debug = True  # 是否打印日志
#         self.cur_etext = None  # 当前元素文本
#
#         try:
#             if not self.dev and not phone_serial:
#                 raise Exception("设备对象和手机序列号不能同时为空, 至少要传入一个设备对象或者手机序列号")
#
#             if self.dev is None: self.dev = u2.connect(self.phone_serial)  # 如果设备对象为空, 则通过手机序列号连接设备
#             logging.getLogger("uiautomator2").setLevel(logging.CRITICAL)  # 设置日志级别
#             sleep(3)  # 休眠3秒
#             if self.dev is None:
#                 self.chain = False  # 不再继续执行
#                 self.__show_box_and_prints("设备连接异常", f"设备[{self.phone_serial}]连接异常, 请检查设备是否连接正常")
#                 return
#         except Exception as en:
#             self.__show_box_and_prints("设备连接异常", f"设备[{self.phone_serial}]连接异常, 请检查设备是否连接正常, 错误集:[{en}]")
#             self.chain = False  # 不再继续执行
#             return
#
#     """ ----------------------------------------------- <1> 对外方法 ----------------------------------------------- """
#
#     def ui_open(self, pkg_name: str) -> 'U':
#         """
#         打开APP
#
#         :param pkg_name: 包名
#         """
#         if self.chain:
#             try:
#                 self.dev.app_start(pkg_name)  # 启动APP
#             except Exception as e:
#                 self.__show_box_and_prints("启动APP异常", f"启动APP[{pkg_name}]异常, 错误集:[{e}]")
#                 self.chain = False  # 不再继续执行
#         return self
#
#     def ui_close(self, pkg_name: str) -> 'U':
#         """
#         关闭APP
#
#         :param pkg_name: APP包名
#         """
#         if self.chain:
#             try:
#                 self.dev.app_stop(pkg_name)  # 关闭APP
#             except Exception as e:
#                 self.__show_box_and_prints("关闭APP异常", f"关闭APP[{pkg_name}]异常, 错误集:[{e}]")
#                 self.chain = False  # 不再继续执行
#         return self
#
#     def ui_sleep(self, duration=3):
#         """
#         休眠
#
#         :param duration: 休眠时间
#         """
#         if self.chain:
#             sleep(duration)
#         return self
#
#     def ui_dofun(self, func: callable, *args, **kwargs):
#         """
#         执行自定义方法
#
#         :param func: 自定义方法
#         """
#         if self.chain:
#             if func:
#                 self._prints(f"正在执行自定义函数: {func.__class__.__name__}")
#                 func(*args, **kwargs)
#         return self
#
#     def ui_print(self, content):
#         """
#         打印
#
#         :param content: 打印内容
#         """
#         if self.chain:
#             prints(content, log_out_path=self.plog)
#         return self
#
#     def ui_raise(self, content=None):
#         """
#         抛出异常
#
#         :param content: 异常内容
#         """
#         raise Exception(content if content else "主动抛出异常")
#
#     def ui_go_on(self):
#         """
#         继续执行 (用于某些情况上一个步骤被判断为不可执行, 而业务需要执行时, 人为的让程序继续执行)
#         """
#         self.chain = True
#         return self
#
#     def ui_go_off(self):
#         """
#         不再继续执行
#         """
#         self.chain = False
#         return self
#
#     def ui_saveimg(self, cv_bounds: List[int], save_path: str = None):
#         """
#         保存指定位置的图片
#
#         :param cv_bounds: 元素边界
#         :param save_path: 保存路径
#         """
#         if not save_path:
#             save_path = os.path.dirname(os.path.abspath(__file__)) + f'/envir/png/{nowtime()}.png'
#         self._save_crop_image(cv_bounds, save_path)
#
#     def ui_same(self, cv_bounds: List[int],  # 控件xpath位置
#                 expect_pngs: List[str],  # 期望图片路径
#                 if_same: callable = None,  # 如果相同的后续操作
#                 if_not_same: callable = None,  # 如果不同的后续操作
#                 is_raise: bool = False,  # 是否抛出异常
#                 raise_text: str = None  # 异常文本
#                 ):
#
#         """
#         判断控件图片是否一致
#
#         :param cv_bounds: 元素边界
#         :param expect_pngs: 期望图片路径
#         :param if_same: 如果相同
#         :param if_not_same:  如果不同
#         :param is_raise:  是否抛出异常
#         :param raise_text:  异常文本
#         """
#
#         cstate = ConnState.UNFIND  # 连接状态(默认未找到)
#
#         if self.chain:
#             # 判断ele_xp是否为xpath格式
#             # if not ele_xp.startswith('//'):
#             #     self._prints(f"元素 [{ele_xp}] 不是xpath格式, 请检查")
#             #     raise Exception(f"元素 [{ele_xp}] 不是xpath格式, 请检查")
#
#             # 判断路径是否为文件路径
#             for expect_png in expect_pngs:
#                 if not is_file_path(expect_png):
#                     self._prints(f"图片路径 [{expect_png}] 不是文件路径, 请检查")
#                     raise Exception(f"图片路径 [{expect_png}] 不是文件路径, 请检查")
#
#             # 类型检查，确保传入的 true_chain 和 false_chain 是可调用的函数
#             if if_same is not None and not callable(if_same):
#                 raise TypeError("true_chain 参数必须是一个函数类型")
#             if if_not_same is not None and not callable(if_not_same):
#                 raise TypeError("false_chain 参数必须是一个函数类型")
#
#             # 匹配元素一致性
#             is_exist, is_same, e = self._same_png(cv_bounds, expect_pngs, is_raise, raise_text)
#             if is_exist and is_same:
#                 self._prints(f"目标元素与预期[图片一致]")
#                 cstate = ConnState.SAME
#             elif not is_exist:
#                 self._prints(f"目标元素[未找到]")
#                 cstate = ConnState.UNFIND
#             elif e:
#                 self._prints(f"目标元素发生错误, 错误集 = [{e}]")
#                 cstate = ConnState.EXP
#             else:
#                 self._prints(f"目标元素[图片不一致]")
#                 cstate = ConnState.UNSAME
#
#             # 更新chain
#             self.chain = is_exist and is_same
#
#             # 如果找到元素，执行 if_exist 函数
#             if self.chain and if_same:
#                 if_same(self, cstate)
#
#             # 如果没找到元素，将 chain 设置为 True, 让流程继续执行
#             elif not self.chain and if_not_same:
#                 self.chain = True
#                 if_not_same(self, cstate)
#
#         return self
#
#     def ui_curtext(self):
#         """
#         获取当前元素文本
#         """
#         if self.chain and self.cur_etext:
#             return self, self.cur_etext
#         else:
#             self._prints(f"当前元素文本为空, 请检查你是否调用了ui_exist方法")
#             return self, None
#
#     def ui_exist(self, ele_x,  #
#                  if_exist: callable = None,  # 如果元素存在的后续操作
#                  if_not_exist: callable = None,  # 如果元素不存在的后续操作
#                  is_raise: bool = False,  # 是否抛出异常
#                  raise_text: str = None  # 异常文本
#                  ) -> 'U':
#         """
#         判断元素是否存在
#
#         :param ele_x: 元素(描述/id/xpath等)
#         :param if_exist: 如果元素存在的后续做法
#         :param if_not_exist: 如果元素不存在的后续做法
#         :param is_raise: 是否抛出异常
#         :param raise_text: 异常文本
#         :return: 自身对象
#         """
#         if self.chain:
#             is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise, raise_text)
#             self.chain = is_exist
#             self._prints(f"元素 [{ele_x}] {'存在' if is_exist else '不存在'}")
#
#             # 类型检查，确保传入的 true_chain 和 false_chain 是可调用的函数
#             if if_exist is not None and not callable(if_exist):
#                 raise TypeError("true_chain 参数必须是一个函数类型")
#             if if_not_exist is not None and not callable(if_not_exist):
#                 raise TypeError("false_chain 参数必须是一个函数类型")
#
#             # 如果找到元素，执行 if_exist 函数
#             if self.chain and if_exist:
#                 if_exist(self)
#
#             # 如果没找到元素，将 chain 设置为 True, 让流程继续执行
#             elif not self.chain and if_not_exist:
#                 self.chain = True
#                 if_not_exist(self)
#
#         return self
#
#     def ui_back(self):
#         """
#         返回
#         """
#         if self.chain:
#             self.dev.press("back")
#         return self
#
#     def ui_click(self, ele_x) -> 'U':
#         """
#         点击元素
#
#         :param ele_x: 元素(描述/id/xpath等) 或者 [l,t,r,b]
#         """
#         if self.chain:
#             # 如果ele_x是List[int]类型
#             if isinstance(ele_x, List):
#                 if len(ele_x) != 4:
#                     self.__show_box_and_prints("坐标参数个数不足4个", f"坐标参数异常, 请检查坐标参数是否正确")
#                     raise Exception(f"坐标参数个数不足4个, 请检查坐标参数是否正确")
#                 # 将List的left, top, right, bottom转换为x,y
#                 x = (ele_x[0] + ele_x[2]) / 2
#                 y = (ele_x[1] + ele_x[3]) / 2
#                 # 点击坐标
#                 self.chain = self._click_ele(x, y)
#
#             else:  # 如果ele_x是str类型
#                 is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
#                 if is_exist:
#                     self.chain = self._click_ele(x, y)
#
#                 else:
#                     self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法点击")
#                     self.chain = False  # 不再继续执行
#
#         return self
#
#     def ui_long_click(self, ele_x) -> 'U':
#         """
#         长按元素
#
#         :param ele_x: 元素(描述/id/xpath等)
#         """
#         if self.chain:
#             is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
#             if is_exist:
#                 self.dev.long_click(x, y)
#             else:
#                 self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法长按点击")
#                 self.chain = False
#         return self
#
#     def ui_input(self, ele_x, input_str: str) -> 'U':
#         """
#         输入文本
#
#         :param ele_x: 元素(描述/id/xpath等)
#         :param input_str: 输入文本
#         """
#         if self.chain:
#             self.chain = self._input_text(ele_x, input_str)
#
#         return self
#
#     def ui_swipe(self, fx: float, fy: float, tx: float, ty: float, loop_c=1) -> 'U':
#         """
#         滑动
#
#         :param fx: 起始x
#         :param fy: 起始y
#         :param tx: 终止x
#         :param ty: 终止y
#         :param loop_c: 滑动次数
#         """
#         if self.chain:
#             self.chain = self._swipe(fx, fy, tx, ty, 1, loop_c)
#
#         return self
#
#     """ ----------------------------------------------- <2> 内部方法 ----------------------------------------------- """
#
#     def _prints(self, content):
#         """
#         打印内部日志
#
#         :param content: 内容
#         """
#         if self.log_debug: prints(f"{self.log_prefix}{content}")
#
#     def _is_ele_exits(self, ele_x: str, is_raise: bool = False, raise_text: str = None) -> (bool, int, int, str):
#         """
#         判断元素是否存在
#
#         :param ele_x: 元素(描述/id/xpath等)
#         :param is_raise: 是否抛出异常
#         :param raise_text: 异常文本
#         :return:  是否找到, x坐标, y坐标, 异常信息
#         """
#         # 检测元素是否为xpath写法
#         if ele_x.startswith('//'):
#             self._prints(f"正在使用xpath查找当前元素")
#             return self.__find_ele_by_xpath(ele_x)
#
#         # 先使用方法一查找
#         is_exist, x, y, e = self.__find_ele_by_uianim(ele_x)
#         if is_exist:
#             self._prints(f"通过U2已找到元素[{ele_x}]: ({x}, {y})")
#             return is_exist, x, y, e
#
#         e = ''
#         # 找不到 -- 再使用方法二查找
#         self._prints(f"原始方式首次查找元素未找到, 检查错误集 = [{e if e else '无错误'}]")
#         self._prints(f"正在尝试结构树方式查找...")
#         is_exist2, x2, y2, e2 = self.__find_ele_by_hierarchy(ele_x)
#         if is_exist2:
#             self._prints(f"通过结构树已找到元素[{ele_x}]: ({x2}, {y2})")
#             return is_exist2, x2, y2, e2
#         else:
#             self._prints(f"始终未找到元素[{ele_x}], 检查错误集 = [{e2}]")
#             # self._prints(f"请检查脚本设计是否合理")
#             if is_raise: raise Exception(f"[自定义异常] 始终未找到元素[{ele_x}] ==> {raise_text if raise_text else ''}")
#             return False, -1, -1, e2
#
#     def _click_ele(self, x, y) -> bool:
#         """
#         点击坐标
#
#         :param x: 坐标x
#         :param y: 坐标y
#         :return 是否点击成功
#         """
#         if x == -1 or y == -1:
#             self._prints(f"坐标参数错误, 无法点击")
#             raise Exception(f"坐标参数错误, 无法点击")
#         try:
#             sleep(1)
#             self.dev.click(x, y)
#             return True
#         except Exception as e:
#             self.__show_box_and_prints("点击元素异常", f"点击坐标({x}, {y})异常, 错误集:[{e}]")
#             raise Exception(f"点击坐标({x}, {y})异常, 错误集:[{e}]")
#
#     def _input_text(self, ele_x, input_str: str) -> bool:
#         """
#         输入文本
#
#         :param ele_x: 元素(描述/id/xpath等)
#         :param input_str: 输入文本
#         :return: 是否输入成功
#         """
#         is_exist, x, y, e = self._is_ele_exits(ele_x, is_raise=True)
#         if is_exist:
#             try:
#                 for i in range(10):
#                     self._prints(f"正在输入文本[{input_str}]...第{i + 1}次")
#                     # 设置为FASTIME
#                     self.dev.set_fastinput_ime(True)
#                     sleep(1)
#                     for j in range(2):  # 这里为了增大输入的效率 -- 连续输入2次
#                         if ele_x.startswith('//'):
#                             self.dev.xpath(ele_x).set_text("")
#                         else:
#                             try:
#                                 self.dev(text=ele_x).set_text("")
#                             except:
#                                 try:
#                                     self.dev(description=ele_x).set_text("")
#                                 except:
#                                     self.dev(contentDescription=ele_x).set_text("")
#                         # 输入1次
#                         if ele_x.startswith('//'):
#                             self.dev.xpath(ele_x).set_text(input_str)
#                         else:
#                             try:
#                                 self.dev(text=ele_x).set_text(input_str)
#                             except:
#                                 try:
#                                     self.dev(description=ele_x).set_text("")
#                                 except:
#                                     self.dev(contentDescription=ele_x).set_text("")
#
#                         sleep(1)
#                     # 休眠1秒
#                     sleep(2)
#                     # 检查有没有输入成功
#                     if self._is_ele_exits(input_str)[0]:
#                         self._prints(f'已输入字符{input_str}')
#                         return True
#                     else:
#                         self._prints(f"输入字符{input_str}失败, 正在重试...")
#                     # 否則休眠再次输入
#                     sleep(1)
#                     self._prints(f"清空文本框, 即将再次重试输入...")
#                     if ele_x.startswith('//'):
#                         self.dev.xpath(ele_x).set_text("")
#                     else:
#                         try:
#                             self.dev(text=ele_x).set_text("")
#                         except:
#                             try:
#                                 self.dev(description=ele_x).set_text("")
#                             except:
#                                 self.dev(contentDescription=ele_x).set_text("")
#
#                 # 10次输入都失败, 那么就认为输入失败
#                 if not self._is_ele_exits(input_str)[0]:
#                     self._prints(f"输入字符{input_str}失败, 请检查输入框是否正常")
#                     raise Exception(f"输入字符{input_str}失败, 请检查输入框是否正常")
#                 else:
#                     self._prints(f'已输入字符{input_str}')
#                     return True
#
#             except Exception as e:
#                 self.__show_box_and_prints("输入异常", f"输入[{input_str}]异常, 错误集:[{e}]")
#                 raise Exception(f"输入字符{input_str}失败, 请检查输入框是否正常")
#         else:
#             self.__show_box_and_prints("元素查找异常", f"未找到元素[{ele_x}], 无法输入")
#             raise Exception(f"未找到元素[{ele_x}], 无法输入")
#
#     def _swipe(self, fx: float, fy: float, tx: float, ty: float, duration=1, loop_c=1):
#         """
#         滑动
#
#         :param fx: 从fx点开始
#         :param fy: 从fy点开始
#         :param tx: 到tx点结束
#         :param ty: 到ty点结束
#         :param duration: 滑动时间
#         :param loop_c: 滑动次数
#         :return: 是否滑动成功
#         """
#
#         # 参数类型检查和取值范围限制
#         for arg_name, value in {'fx': fx, 'fy': fy, 'tx': tx, 'ty': ty}.items():
#             if not isinstance(value, float):
#                 raise TypeError(f"参数 '{arg_name}' 的类型必须是 float, 但当前类型是 {type(value).__name__}.")
#             if not (0 <= value <= 1):
#                 raise ValueError(f"参数 '{arg_name}' 必须限定取值范围在 [0, 1]. 当前值是: {value}")
#
#         try:
#
#             # 获取屏幕大小
#             width, height = self.dev.window_size()
#             prints(f"屏幕大小: (w = {width}, h = {height})")
#             # 根据百分比计算坐标
#             fx = int(fx * width)
#             fy = int(fy * height)
#             tx = int(tx * width)
#             ty = int(ty * height)
#
#             for i in range(loop_c):
#                 # 滑动
#                 self.dev.swipe(fx, fy, tx, ty, duration)
#                 sleep(1)
#             return True
#         except Exception as e:
#             self.__show_box_and_prints("滑动异常", f"滑动异常, 错误集:[{e}]")
#             raise Exception(f"滑动异常, 错误集:[{e}]")
#
#     def _save_crop_image(self, cv_bounds: List[int], save_path: str):
#         """
#         保存截取的图片(只支持xpath获取)
#
#         :param cv_bounds: 元素位置
#         :param save_path: 保存路径
#         """
#         if self.chain:
#             if cv_bounds:
#
#                 b_l = cv_bounds[0]
#                 b_t = cv_bounds[1]
#                 b_r = cv_bounds[2]
#                 b_b = cv_bounds[3]
#
#                 screenshot = self.dev.screenshot()
#                 cropped_image = screenshot.crop((b_l, b_t, b_r, b_b))
#                 cropped_image.save(save_path)
#             else:
#                 self.__show_box_and_prints("元素边界位置异常", f"未找到元素边界[{cv_bounds}], 无法保存图片")
#                 raise Exception(f"未找到元素边界[{cv_bounds}], 无法保存图片")
#         return self
#
#     def _same_png(self, cv_bounds: List[int],  #
#                   expect_pngs: List[str],  #
#                   is_raise: bool = False,  #
#                   raise_text: str = None,  #
#                   count=0,  # 重试次数
#                   ) -> (bool, bool, str):
#         """
#         控件图片(图标)状态是否达到预期(控件图片截图与目标图片一致则认为是匹配)
#
#         :param cv_bounds: 元素坐标边界
#         :param expect_pngs: 预期图片
#         :return 是否找到元素, 是否匹配, 异常信息
#         """
#         try:
#             if cv_bounds and len(cv_bounds) == 4:
#                 # 截图
#                 screenshot = self.dev.screenshot()
#                 b_l = cv_bounds[0]
#                 b_t = cv_bounds[1]
#                 b_r = cv_bounds[2]
#                 b_b = cv_bounds[3]
#                 # 截取控件位置的图片
#                 cropped_image = screenshot.crop((b_l, b_t, b_r, b_b)).convert('RGB')  #
#
#                 # 保存截取的图片
#                 # cropped_image.save('cropped_image.png')
#
#                 # 打开期望的图片
#                 is_png_match = False
#                 # 计算截取图片的哈希值
#                 cropped_hash = self.__img_compare1(cropped_image)
#                 # 循环查找, 只要匹配中一张就认为是匹配
#                 for expect_png in expect_pngs:
#                     # 打开期望的图片
#                     expect_image = PILImage.open(expect_png).convert('RGB')
#                     # 计算期望图片的哈希值
#                     expect_hash = self.__img_compare1(expect_image)
#                     # 计算哈希值的相似度 (0~1), 1表示完全相同
#                     if self.__img_compare2(cropped_image, expect_image) > 0.9:
#                         is_png_match = True
#                         break
#
#                 # 返回: 是否找到元素, 是否匹配, 异常信息
#                 return True, is_png_match, str('')
#
#             else:
#                 self._prints(f"情况: 元素位置有误")
#                 if count < 2: self._same_png(cv_bounds, expect_pngs, is_raise, raise_text, count + 1)
#                 # 返回: 是否找到元素, 是否匹配, 异常信息
#                 if is_raise: raise Exception(f"未找到位置[{cv_bounds}] ==> {raise_text if raise_text else ''}")
#                 return False, False, str(f"未找到位置[{cv_bounds}]")
#
#         except Exception as e:
#             self._prints(f"情况: 查找元素位置异常: {str(e)}")
#             if count < 2: self._same_png(cv_bounds, expect_pngs, is_raise, raise_text, count + 1)
#             if is_raise: raise Exception(f"匹配过程出错, [{str(e)}] ==> {raise_text if raise_text else ''}")
#             # 返回: 是否找到元素, 是否匹配, 异常信息
#             return False, False, str(f"匹配过程出错, [{str(e)}]")
#
#     def _save_xpath_png(self, xpath_str):
#         """
#         保存xpath位置的图片
#
#         :param xpath_str:
#         :return:
#         """
#         ele_xp = self.dev.xpath(xpath_str)
#         if ele_xp.wait(timeout=3):
#             # 获取元素的坐标范围（bounds）
#             bounds = ele_xp.info['bounds']
#             # 截图
#             screenshot = self.dev.screenshot()
#             # 截取控件位置的图片
#             cropped_image = screenshot.crop(  #
#                 (bounds['left'], bounds['top'],  #
#                  bounds['right'], bounds['bottom'])  #
#             ).convert('RGB')  #
#
#             # 保存截取的图片
#             p_name = nowtime()
#             cropped_image.save(os.path.dirname(os.path.abspath(__file__)) + f'/envir/png/{p_name}.png')
#             prints(f"已保存图片: {p_name}.png")
#         else:
#             prints(f"未找到元素[{xpath_str}]")
#
#     """ ----------------------------------------------- <3> 原始方法 ----------------------------------------------- """
#
#     def __img_compare0(self, image, hash_size=8):
#         """
#         计算图片的哈希值(不敏感, 无颜色信息)
#         只能比较图形不同, 不能比较颜色不同
#
#         :param image: 图片
#         :param hash_size: 哈希因子(默认8)
#         """
#         # 调整图像大小
#         image = image.resize((hash_size, hash_size), PILImage.LANCZOS).convert('L')
#         # 计算平均灰度值
#         pixels = list(image.getdata())
#         avg = sum(pixels) / len(pixels)
#         # 计算哈希值
#         hash_str = ''.join('1' if p > avg else '0' for p in pixels)
#         return hash_str
#
#     def __img_compare1(self, image, hash_size=8):
#         """
#         计算带颜色信息的图片哈希值(敏感, 有颜色信息)
#         可以比较图形和颜色不同
#
#         :param image: 输入图片
#         :param hash_size: 哈希因子(默认8)
#         """
#         # 调整图像大小并保留颜色
#         image = image.resize((hash_size, hash_size), PILImage.LANCZOS)
#         # 提取 RGB 通道
#         r, g, b = image.split()
#         # 分别计算每个通道的哈希
#         hash_r = ''.join('1' if px > 128 else '0' for px in list(r.getdata()))
#         hash_g = ''.join('1' if px > 128 else '0' for px in list(g.getdata()))
#         hash_b = ''.join('1' if px > 128 else '0' for px in list(b.getdata()))
#         # 将三个通道的哈希拼接
#         return f"{hash_r}{hash_g}{hash_b}"
#
#     def __img_compare2(self, image1, image2):
#         """
#         比较两张图片的直方图相似度(备用)
#
#         :param image1: 图片1
#         :param image2: 图片2
#         :return: 相似度（0~1），1 表示完全相同
#         """
#         hist1 = image1.histogram()
#         hist2 = image2.histogram()
#         # 计算直方图的相似度
#         diff = sum((h1 - h2) ** 2 for h1, h2 in zip(hist1, hist2)) ** 0.5
#         return 1 - diff / (sum(hist1) ** 0.5 + sum(hist2) ** 0.5)
#
#     def __img_compare3(self, image1_path, image2_path):
#         """
#         使用 SIFT 算法比较两张图片的相似度(备用)
#
#         :param image1_path: 图片1路径
#         :param image2_path: 图片2路径
#         :return: 匹配特征点的数量
#         """
#         # 读取图片
#         image1 = ccv2.imread(image1_path)
#         image2 = ccv2.imread(image2_path)
#
#         # 创建 SIFT 对象
#         sift = ccv2.SIFT_create()
#
#         # 检测关键点并计算描述子
#         kp1, des1 = sift.detectAndCompute(image1, None)
#         kp2, des2 = sift.detectAndCompute(image2, None)
#
#         # 使用 BFMatcher 匹配描述子
#         bf = ccv2.BFMatcher(ccv2.NORM_L2, crossCheck=True)
#         matches = bf.match(des1, des2)
#
#         # 返回匹配点数量
#         return len(matches)
#
#     def __img_compare4(self, image1_path, image2_path):
#         """
#         使用 SSIM 比较两张图片的相似度。
#
#         :param image1_path: 图片1路径
#         :param image2_path: 图片2路径
#         :return: 相似度（0~1），1 表示完全相同
#         """
#         # 读取图片并转换为灰度图
#         image1 = ccv2.imread(image1_path, ccv2.IMREAD_GRAYSCALE)
#         image2 = ccv2.imread(image2_path, ccv2.IMREAD_GRAYSCALE)
#         # 计算 SSIM 相似度
#         similarity, _ = ssim(image1, image2, full=True)
#         return similarity
#
#     def __obtain_ele_text_decs(self, e_info):
#         """
#         获取元素完整文本
#
#         :param e_info: 元素信息
#         """
#         finall_text = None
#         tmp_arr = ['text', 'contentDescription']
#         try:
#             if e_info:
#                 e_keys = dict(e_info).keys()
#                 for key_field in tmp_arr:
#                     if key_field in e_keys:  # 字段是否存在
#                         if e_info[key_field]:  # 是否有值
#                             finall_text = e_info[key_field]
#                             break
#             else:
#                 self._prints(f"元素信息为空, 无法获取元素文本")
#         except Exception as e:
#             self._prints(f"(xpath/uianim)获取元素完整文本异常, 错误集:[{e}]")
#
#         return finall_text
#
#     def __find_ele_by_xpath(self, ele_x: str) -> (bool, int, int, str):
#         """
#         使用xpath查找元素
#
#         :param ele_x:  元素描述/id/xpath等
#         :return:  是否找到, x坐标, y坐标, 异常信息
#         """
#         # 初始化参数
#         is_exist = False
#         x_center = -1
#         y_center = -1
#         excp = None
#         try:
#             for i in range(2):
#                 ele = self.dev.xpath(ele_x)  # 通过xpath查找
#                 result = ele.wait(timeout=3)  # 等待3秒
#                 if result:
#                     # 得到元素的信息
#                     ele_info = ele.info
#                     if ele_info:
#                         # 获取元素的坐标范围（bounds）
#                         bounds = ele_info['bounds']
#                         # 计算中心点坐标
#                         x_center = (bounds['left'] + bounds['right']) // 2
#                         y_center = (bounds['top'] + bounds['bottom']) // 2
#                         is_exist = True
#                         # 获取完整的text或者content-desc
#                         self.cur_etext = self.__obtain_ele_text_decs(ele_info)
#                         if self.cur_etext: self._prints(f"(xpath)该元素的完整文本信息为:{self.cur_etext}")
#                         break
#                 else:
#                     sleep(1)
#         except Exception as e:
#             is_exist = False
#             excp = e
#         finally:
#             return is_exist, x_center, y_center, str(excp if excp else '无错误')
#
#     def __find_ele_by_uianim(self, ele_x1: str) -> (bool, int, int, str):
#         """
#         使用原始方式查找元素
#
#         :param ele_x1:  元素描述/id/xpath等
#         :return:  是否找到, x坐标, y坐标, 异常信息
#         """
#         # 初始化参数
#         is_exist1 = False
#         x_center1 = -1
#         y_center1 = -1
#         excp1 = None
#         # 先采用原始方式查找
#         try:
#             for i in range(1):
#                 ele1 = self.dev(description=ele_x1)  # 通过描述查找
#                 ele2 = self.dev(text=ele_x1)  # 通过文本查找
#                 target_ele = ele1 if ele1.exists else ele2  # 优先使用描述查找
#
#                 if target_ele.exists:
#                     # 得到元素的信息
#                     ele_info1 = target_ele.info
#                     if ele_info1:
#                         # 获取元素的坐标范围（bounds）
#                         bounds1 = ele_info1['bounds']
#                         # 计算控件的宽度和高度
#                         width = abs(bounds1['right'] - bounds1['left'])
#
#                         # 如果控件宽度大于400, 就取控件的1/3处
#                         x_center1 = (bounds1['left'] + width) // 3 if width > 400 else (bounds1['left'] + bounds1['right']) // 2
#                         # x_center1 = (bounds1['left'] + bounds1['right']) // 3
#                         y_center1 = (bounds1['top'] + bounds1['bottom']) // 2
#                         is_exist1 = True
#                         self.cur_etext = self.__obtain_ele_text_decs(ele_info1)
#                         if self.cur_etext: self._prints(f"(uianim)该元素的完整文本信息为:{self.cur_etext}")
#                         break
#                 else:
#                     sleep(1)
#         except Exception as e1:
#             is_exist1 = False
#             excp1 = e1
#         finally:
#             return is_exist1, x_center1, y_center1, str(excp1 if excp1 else '无错误')
#
#     def __find_ele_by_hierarchy(self, ele_x2: str) -> (bool, int, int, str):
#         """
#         使用结构树方式查找元素
#
#         :param ele_x2:  元素描述/id/xpath等
#         :return:  是否找到, x坐标, y坐标, 异常信息
#         """
#         # 初始化参数
#         is_exist2 = False
#         x_center2 = -1
#         y_center2 = -1
#         excp2 = None
#
#         MODE_CONTENT_DESC_EXACT = 0  # 根据content-desc精确匹配
#         MODE_TEXT_EXACT = 1  # 根据text精确匹配
#         MODE_CONTENT_DESC_FUZZY = 2  # 根据content-desc模糊匹配
#         MODE_TEXT_FUZZY = 3  # 根据text模糊匹配
#         MODE_DESC_TEXT_LOW_FUZZY = 4  # 根据content-desc和text含糊匹配(只要包含就算找到)
#
#         try:
#             for i in range(2):
#                 # 找到结构树
#                 hierarchy2 = self.dev.dump_hierarchy()
#                 sleep(2)
#
#                 # 先精准匹配 (content-desc="xxx")
#                 mode = MODE_CONTENT_DESC_EXACT
#                 pattern_exact = fr'content-desc="{re.escape(ele_x2)}"'
#                 match2 = re.search(pattern_exact, hierarchy2)
#
#                 if match2 and mode == MODE_CONTENT_DESC_EXACT:
#                     self._prints(f"精准匹配(content-desc = {ele_x2})成功")
#
#                 # 精准匹配 (text="xxx")
#                 if not match2:
#                     mode = MODE_TEXT_EXACT
#                     pattern_exact = fr'text="{re.escape(ele_x2)}"'
#                     match2 = re.search(pattern_exact, hierarchy2)
#
#                 if match2 and mode == MODE_TEXT_EXACT:
#                     self._prints(f"精准匹配(text = {ele_x2})成功")
#
#                 # 如果精准匹配失败，再模糊匹配
#                 if not match2:
#                     mode = MODE_CONTENT_DESC_FUZZY
#                     pattern2 = fr'content-desc=".*{re.escape(ele_x2)}.*"'
#                     match2 = re.search(pattern2, hierarchy2)
#
#                 if match2 and mode == MODE_CONTENT_DESC_FUZZY:
#                     self._prints(f"模糊匹配(content-desc = {ele_x2})成功")
#
#                 # 如果模糊匹配失败，再模糊匹配
#                 if not match2:
#                     mode = MODE_TEXT_FUZZY
#                     pattern2 = fr'text=".*{re.escape(ele_x2)}.*"'
#                     match2 = re.search(pattern2, hierarchy2)
#
#                 if match2 and mode == MODE_TEXT_FUZZY:
#                     self._prints(f"模糊匹配(text = {ele_x2})成功")
#
#                 # 如果仍然没有匹配成功，尝试“含糊匹配”
#                 if not match2:
#                     mode = MODE_DESC_TEXT_LOW_FUZZY
#                     pattern_low_fuzzy = fr'(content-desc|text)="[^"]*{re.escape(ele_x2)}[^"]*"'
#                     match2 = re.search(pattern_low_fuzzy, hierarchy2)
#
#                 if match2 and mode == MODE_DESC_TEXT_LOW_FUZZY:
#                     self._prints(f"含糊匹配(content-desc 或 text 包含 {ele_x2})成功")
#
#                 # 强制等待2秒, 等待元素加载完成
#                 sleep(2)
#
#                 # print(f"match2: {match2}")
#
#                 if match2:
#                     # 注意这句正则中: fr'text="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' , [{ele_x2}] 后的["]不能添加
#                     bounds_match2 = re.search(fr'text="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', hierarchy2)
#                     if not bounds_match2:
#                         # 注意这句正则中: fr'content-desc="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' , [{ele_x2}] 后的["]不能添加
#                         bounds_match2 = re.search(fr'content-desc="{ele_x2}[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', hierarchy2)
#
#                     if bounds_match2:
#                         # 计算控件的宽度
#                         x_start = int(bounds_match2.group(1))
#                         y_start = int(bounds_match2.group(2))
#                         x_end = int(bounds_match2.group(3))
#                         y_end = int(bounds_match2.group(4))
#                         width = abs(x_end - x_start)
#
#                         # 如果控件宽度大于400, 就取控件的1/3处
#                         x_center2 = (x_start + x_end) // 3 if width > 400 else (x_start + x_end) // 2  # 取1/3处
#                         y_center2 = (y_start + y_end) // 2  # 始终取1/2处的高度
#                         is_exist2 = True  # 如果找到会在这里切换为True
#
#                         # 同时获取到完整的text或者content-desc
#                         try:
#                             full_des = re.search(r'(text|content-desc)="([^"]*)"', bounds_match2.group())
#                             if full_des: self.cur_etext = full_des.group(2)
#                             if self.cur_etext: self._prints(f"(hierarchy)该元素的完整文本信息为:{self.cur_etext}")
#                         except Exception as e:
#                             self._prints(f"(hierarchy)获取完整文本信息异常, 错误集:[{e}]")
#                         break
#                 else:
#                     sleep(1)
#         except Exception as e2:
#             is_exist2 = False
#             excp2 = e2
#         finally:
#             return is_exist2, x_center2, y_center2, str(excp2 if excp2 else '无错误')
#
#     def __show_box_and_prints(self, title, content):
#         """
#         显示弹窗并打印
#
#         :param title: 标题
#         :param content: 内容
#         """
#         show_msgbox(title, content)
#         prints(content)
