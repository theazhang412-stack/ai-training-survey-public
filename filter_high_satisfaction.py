try:
    import pandas as pd
except ModuleNotFoundError:
    print("缺少依赖库：pandas")
    print("请先安装：./env_day2/bin/python -m pip install pandas")
    raise

# 读取 survey_data.csv，默认会保留文件中的所有列
df = pd.read_csv("survey_data.csv")

# 把只包含空格的单元格也当作空值处理
df = df.replace(r"^\s*$", pd.NA, regex=True)

# 删除所有空白行：整行所有单元格都是空值时才删除
df = df.dropna(how="all")

# 将满意度列转成数字，方便和 4 进行比较
df["对政策的满意度(1-5)"] = pd.to_numeric(df["对政策的满意度(1-5)"], errors="coerce")

# 找出“对政策的满意度(1-5)”大于 4 的人
high_df = df[df["对政策的满意度(1-5)"] > 4]

# 保存为新文件 high.csv，不额外保存行号
high_df.to_csv("high.csv", index=False)

print("已生成 high.csv")
