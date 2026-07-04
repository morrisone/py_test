import os
import shutil
import subprocess
import time
from time import sleep


class API_HTML:

    def __init__(self):
        # 统一管理目录路径
        # PROJECT_DIR = r'D:\soft\project\py\test'
        self.PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
        self.BUILD_DIR = os.path.join(self.PROJECT_DIR, 'build')
        self.SOURCE_DIR = os.path.join(self.PROJECT_DIR, 'source')
        self.RST_DIR = os.path.join(self.SOURCE_DIR, 'rst')
        self.ENVIRO_DIR = os.path.join(self.PROJECT_DIR, 'envir')
        self.API_DIR = os.path.join(self.ENVIRO_DIR, 'api')
        self.HTML_DIR = os.path.join(self.BUILD_DIR, 'html')

    # 执行命令的辅助函数
    def run_cmd(self, command, cwd=None, env=None):
        # 将命令转换为列表形式，并去掉 shell=True
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, env=env, encoding='utf-8')
        if result.returncode != 0:
            print(f"Command failed: {command}")
            print(result.stderr)
        else:
            print(result.stdout)

    def nowtimez(self):
        return time.strftime("%Y%m%d%H%M%S", time.localtime(time.time()))


    def patch_pkg(self):
        # ---------------------------------------------- 流程 ----------------------------------------------

        start_time = time.time()
        print(f"==> 开始执行打包脚本", "当前时间:", start_time)

        # 1. 切换目录到 PROJECT_DIR
        print(f'==> 切换目录到 {self.PROJECT_DIR}')
        os.chdir(self.PROJECT_DIR)  # 不需要用 subprocess 执行 cd，直接使用 os.chdir()
        print(f"==> 切换目录到 {self.PROJECT_DIR} 完成")

        # 2. 清空并删除 BUILD_DIR 目录
        if os.path.exists(self.BUILD_DIR):
            print(f'==> 清空并删除 {self.BUILD_DIR} 目录')
            shutil.rmtree(self.BUILD_DIR)
            print(f"==> 清空并删除目录: {self.BUILD_DIR} 完成")

        # 3. 删除 RST_DIR 目录下的所有 .rst 文件，如果没有 rst 目录则创建
        if not os.path.exists(self.RST_DIR):
            print(f"==> 创建RST目录: {self.RST_DIR}")
            os.makedirs(self.RST_DIR)
            print(f"==> 创建目录: {RST_DIR} 完成")

        # 删除 .rst 文件
        print(f'==> 删除 {self.RST_DIR} 目录下的所有 .rst 文件')
        for file_name in os.listdir(self.RST_DIR):
            file_path = os.path.join(self.RST_DIR, file_name)
            if file_name.endswith('.rst') and os.path.isfile(file_path):
                os.remove(file_path)
        print(f"==> 删除rst文件完成")

        # 4. 执行 sphinx-apidoc 指令生成rst文件
        sleep(2)
        print(f'==> 执行 sphinx-apidoc -o {self.RST_DIR} {self.PROJECT_DIR}')
        self.run_cmd(['sphinx-apidoc', '-o', self.RST_DIR, self.PROJECT_DIR, '-e'], cwd=self.PROJECT_DIR)

        # 删除rst目录下的 a_main.rst, f_frame.rst, z_const.rst, z_xpath.rst, z_zimport.rst, z_zz.rst
        print(f'==> 删除 {self.RST_DIR} 目录下的非必须文件')
        for file_name in [  #
            'a_main.rst',  #
            'f_frame.rst',  #
            'z_const.rst',  #
            'z_xpath.rst',  #
            'z_zimport.rst',  #
            'z_zz.rst',  #
        ]:  #
            file_path = os.path.join(self.RST_DIR, file_name)
            if os.path.exists(file_path):
                print(f"==> 删除非必须文件: {file_path}")
                os.remove(file_path)

        # 5. 执行 .\make.bat html
        sleep(2)
        print(f'==> 执行 .\\make.bat html')
        self.run_cmd([os.path.join(self.PROJECT_DIR, 'make.bat'), 'html'], cwd=self.PROJECT_DIR, env=os.environ)

        # 6. 删除 API_DIR 目录下的所有文件，如果没有 api 目录则创建
        if not os.path.exists(self.API_DIR):
            print(f"==> 创建API目录: {self.API_DIR}")
            os.makedirs(self.API_DIR)
            print(f"==> 创建API目录: {self.API_DIR} 完成")

        # 删除文件
        print(f'==> 删除 {self.API_DIR} 目录下的所有文件')
        for file_name in os.listdir(self.API_DIR):
            file_path = os.path.join(self.API_DIR, file_name)
            if os.path.isfile(file_path):
                os.remove(file_path)
        print(f"==> 删除API目录下的所有文件完成")

        # 7. 压缩 HTML_DIR 目录并保存到 API_DIR
        sleep(2)
        if os.path.exists(self.HTML_DIR):
            print(f'==> 压缩 {self.HTML_DIR} 目录并保存到 {self.API_DIR}')
            zipname = f'api_{self.nowtimez()}.zip'
            shutil.make_archive(os.path.join(self.API_DIR, zipname), 'zip', self.HTML_DIR)
            print(f"==> 压缩 {self.HTML_DIR} 目录完成, 压缩包位置: {self.API_DIR}, 压缩包名: {zipname}")

        print(f"==> 打包脚本执行完毕", "当前时间:", self.nowtimez())
        print("==> 总耗时: ", time.time() - start_time, "秒")


# if __name__ == '__main__':
#     api_html = API_HTML()
#     api_html.patch_pkg()
