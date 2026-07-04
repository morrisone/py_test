# import json
#
# a = """	{"x":33,"y":300,"width":40,"height":40} """
# boundss = json.loads(a)
# # 计算left, top, right, bottom
# left = boundss['x']
# top = boundss['y']
# right = boundss['x'] + boundss['width']
# bottom = boundss['y'] + boundss['height']
#
# print([left, top, right, bottom])  # 30 300 66 336

import os
import subprocess
from typing import List, Union

def temp_shotscreen(phone_serial: str, ltrb: Union[List[int], str], save_path: str):
    """
    使用 adb 截图并裁剪指定范围的图片保存到本地。

    :param phone_serial: 手机序列号
    :param ltrb: 裁剪范围 [left, top, right, bottom]
    :param save_path: 本地保存路径 (Windows 文件路径)
    """

    # 检查 ltrb 类型
    if isinstance(ltrb, List):
        if len(ltrb) != 4:
            raise ValueError("ltrb 参数必须包含 [left, top, right, bottom] 四个值")

    elif isinstance(ltrb, str):
        import json
        boundss = json.loads(ltrb)
        # 计算left, top, right, bottom
        l = boundss['x']
        t = boundss['y']
        r = boundss['x'] + boundss['width']
        b = boundss['y'] + boundss['height']
        ltrb = [l, t, r, b]

    else:
        raise ValueError("ltrb 参数必须是 List[int] 或 str 类型")

    print('截取范围是: ', ltrb)

    # 检查 adb 是否连接设备
    result = subprocess.run(["adb", "devices"], capture_output=True, text=True)
    if phone_serial not in result.stdout:
        raise RuntimeError(f"设备 {phone_serial} 未连接")
    # 临时保存截图的路径
    temp_device_path = "/sdcard/temp_screenshot.png"
    temp_local_path = os.path.join(os.path.dirname(save_path), "temp_screenshot.png")
    try:
        # 获取displayid
        id_info = subprocess.run(["adb", "-s", phone_serial, "shell", "dumpsys", "SurfaceFlinger", "--display-id"], capture_output=True, text=True)
        id_params = id_info.stdout.split(" ")
        display_id = id_params[id_params.index("Display") + 1]
        # 截取整个屏幕
        subprocess.run(["adb", "-s", phone_serial, "shell", "screencap", "-d", display_id, "-p", temp_device_path], check=True)
        # 将截图从设备拉取到本地
        subprocess.run(["adb", "-s", phone_serial, "pull", temp_device_path, temp_local_path], check=True)
        # 使用 PIL 裁剪图片
        from PIL import Image
        with Image.open(temp_local_path) as img:

            l = ltrb[0]
            t = ltrb[1]
            r = ltrb[2]
            b = ltrb[3]

            cropped_img = img.crop((l, t, r, b))
            cropped_img.save(save_path)  # 保存到目标路径
    finally:
        # 清理设备上的临时文件
        subprocess.run(["adb", "-s", phone_serial, "shell", "rm", temp_device_path], check=True)
        # 删除本地临时文件
        if os.path.exists(temp_local_path):
            os.remove(temp_local_path)

    print(f"截图已保存到 {save_path}")

if __name__ == '__main__':

    method_name = temp_shotscreen.__name__
    print('执行临时方法: ', method_name)

    if method_name == 'temp_shotscreen':
        p_serial = "R5CRB2Z60HR"
        # ltrb = [30, 2117, 210, 2297]
        ltrb = """	{"x":30,"y":300,"width":36,"height":36} """
        save_path = r"D:\soft\project\py\test\envir\png\hello.png"
        temp_shotscreen(p_serial, ltrb, save_path)

    pass
