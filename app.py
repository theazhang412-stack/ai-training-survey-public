# 数据清洗脚本
# 需要安装 pandas: pip install pandas

import pandas as pd

# 读取 CSV 文件
df = pd.read_csv('survey_data.csv')

# 删除所有完全空白的行
df = df.dropna(how='all')

# 将满意度列转换为数字类型（处理可能的空值和字符串）
df['对政策的满意度(1-5)'] = pd.to_numeric(df['对政策的满意度(1-5)'], errors='coerce')

# 删除满意度列为空的行
df = df.dropna(subset=['对政策的满意度(1-5)'])

# 找出满意度大于等于 4 的所有人
high_score_df = df[df['对政策的满意度(1-5)'] >= 4]

# 保存为新文件
high_score_df.to_csv('high_score.csv', index=False)

print(f"处理完成！找到 {len(high_score_df)} 个满意度 >= 4 的记录")
print("\n结果预览：")
print(high_score_df)
