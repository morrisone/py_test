import pandas as pd
from translate import Translator

# 读取 Excel 文件
excel_file = pd.ExcelFile('/mnt/Marstek多语言翻译文档.xlsx')

# 获取 Marstek 工作表数据
df = excel_file.parse('Marstek')

# 提取 909 行(index=908)之后的数据
new_df = df.loc[908:, :].copy()

# 提取第一行(index=0)中列名包含语言的列名
language_columns = [col for col in df.columns if 'intl' in col]

# 提取语言类型
languages = [col.split('-')[1] for col in language_columns]

# 遍历每个语言列和对应的语言类型
for col, lang in zip(language_columns, languages):
    # 创建翻译器
    translator = Translator(to_lang=lang, from_lang='zh')

    # 对每个单元格进行翻译
    new_df[col] = new_df['intl_zh-中文'].apply(lambda x: translator.translate(x) if pd.notnull(x) else x)

# 将结果保存为 Excel 文件
new_df.to_excel('/mnt/Marstek多语言翻译文档_翻译结果.xlsx', index=False)