import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
df = pd.read_csv('sales_data.csv')

# 1. 数据处理：计算每条记录的销售额
df['销售额'] = df['销售数量'] * df['单价']
df['销售日期'] = pd.to_datetime(df['销售日期'])
df['月份'] = df['销售日期'].dt.to_period('M').astype(str)

print("=" * 80)
print("销售数据分析报告")
print("=" * 80)

# 显示原始数据及销售额
print("\n【1. 原始数据及销售额计算】")
print(df[['销售员ID', '客户ID', '产品名称', '销售数量', '单价', '销售额', '销售日期', '客户区域']].head(10))
print(f"\n总记录数: {len(df)} 条")

# 2. 按月份聚合，生成月度销售额汇总表
print("\n" + "=" * 80)
print("【2. 月度销售额汇总表】")
monthly_sales = df.groupby('月份')['销售额'].agg(['sum', 'count', 'mean']).reset_index()
monthly_sales.columns = ['月份', '月度销售额', '订单数', '平均订单金额']
print(monthly_sales.to_string(index=False))

# 3. 各区域销售额占比
print("\n" + "=" * 80)
print("【3. 各区域销售额占比】")
region_sales = df.groupby('客户区域')['销售额'].sum().reset_index()
region_sales['占比'] = region_sales['销售额'] / region_sales['销售额'].sum() * 100
region_sales = region_sales.sort_values('销售额', ascending=False)
print(region_sales.to_string(index=False))

# 4. Top3销售员及贡献度
print("\n" + "=" * 80)
print("【4. 销售额 Top3 销售员及个人贡献度】")
salesperson_sales = df.groupby('销售员ID')['销售额'].sum().reset_index()
salesperson_sales = salesperson_sales.sort_values('销售额', ascending=False)
total_sales = salesperson_sales['销售额'].sum()
salesperson_sales['贡献度(%)'] = salesperson_sales['销售额'] / total_sales * 100

print("\n所有销售员排名：")
print(salesperson_sales.to_string(index=False))

print("\n🏆 Top 3 销售员：")
top3 = salesperson_sales.head(3)
for i, row in top3.iterrows():
    rank = i + 1
    print(f"  第{rank}名: {row['销售员ID']} - 销售额: ¥{row['销售额']:,.2f}, 贡献度: {row['贡献度(%)']:.2f}%")

# 5. 产品销售额统计
print("\n" + "=" * 80)
print("【5. 各产品销售额统计】")
product_sales = df.groupby('产品名称')['销售额'].sum().reset_index()
product_sales = product_sales.sort_values('销售额', ascending=False)
print(product_sales.to_string(index=False))

# 6. 可视化
print("\n" + "=" * 80)
print("【6. 生成可视化图表】")

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('销售数据分析可视化报告', fontsize=16, fontweight='bold')

# 6.1 月度销售额趋势折线图
ax1 = axes[0, 0]
months = monthly_sales['月份'].astype(str)
ax1.plot(months, monthly_sales['月度销售额'], marker='o', linewidth=2, markersize=8, color='#2E86AB')
ax1.fill_between(months, monthly_sales['月度销售额'], alpha=0.3, color='#2E86AB')
ax1.set_title('月度销售额趋势', fontsize=12, fontweight='bold')
ax1.set_xlabel('月份')
ax1.set_ylabel('销售额 (元)')
ax1.grid(True, alpha=0.3)
ax1.tick_params(axis='x', rotation=45)
for i, v in enumerate(monthly_sales['月度销售额']):
    ax1.annotate(f'¥{v:,.0f}', (i, v), textcoords="offset points", xytext=(0,10), ha='center', fontsize=9)

# 6.2 区域销售额占比饼图
ax2 = axes[0, 1]
colors = ['#A23B72', '#F18F01', '#C73E1D', '#3B1F2B']
wedges, texts, autotexts = ax2.pie(region_sales['销售额'], labels=region_sales['客户区域'], 
                                   autopct='%1.2f%%', colors=colors, startangle=90,
                                   textprops={'fontsize': 11})
ax2.set_title('各区域销售额占比', fontsize=12, fontweight='bold')

# 6.3 销售员销售额柱状图
ax3 = axes[1, 0]
colors_bar = ['#FFD700', '#C0C0C0', '#CD7F32', '#4682B4', '#4682B4']
bars = ax3.bar(salesperson_sales['销售员ID'], salesperson_sales['销售额'], color=colors_bar)
ax3.set_title('各销售员销售额对比', fontsize=12, fontweight='bold')
ax3.set_xlabel('销售员ID')
ax3.set_ylabel('销售额 (元)')
ax3.tick_params(axis='x', rotation=45)
for bar, value in zip(bars, salesperson_sales['销售额']):
    ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 500, 
             f'¥{value:,.0f}', ha='center', va='bottom', fontsize=9)

# 6.4 漏斗图：客户区域→产品→销售员层级分布
ax4 = axes[1, 1]

# 计算各层级销售额
region_total = df.groupby('客户区域')['销售额'].sum()
product_total = df.groupby('产品名称')['销售额'].sum()

# 创建漏斗数据
funnel_levels = []
funnel_values = []
funnel_labels = []

# 第一层：总销售额
funnel_levels.append('总销售额')
funnel_values.append(df['销售额'].sum())
funnel_labels.append(f'总销售额\n¥{df["销售额"].sum():,.0f}')

# 第二层：区域销售额（按占比排序）
for region in region_total.sort_values(ascending=False).index:
    value = region_total[region]
    pct = value / df['销售额'].sum() * 100
    funnel_levels.append(f'区域: {region}')
    funnel_values.append(value)
    funnel_labels.append(f'{region}\n¥{value:,.0f}\n({pct:.1f}%)')

# 第三层：产品销售额（Top 3）
for product in product_total.sort_values(ascending=False).head(3).index:
    value = product_total[product]
    pct = value / df['销售额'].sum() * 100
    funnel_levels.append(f'产品: {product}')
    funnel_values.append(value)
    funnel_labels.append(f'{product}\n¥{value:,.0f}\n({pct:.1f}%)')

# 第四层：Top 3 销售员
for _, row in salesperson_sales.head(3).iterrows():
    funnel_levels.append(f'销售员: {row["销售员ID"]}')
    funnel_values.append(row['销售额'])
    funnel_labels.append(f'{row["销售员ID"]}\n¥{row["销售额"]:,.0f}\n({row["贡献度(%)"]:.1f}%)')

# 绘制漏斗图（使用水平条形图模拟）
y_pos = np.arange(len(funnel_levels))
colors_funnel = plt.cm.Blues(np.linspace(0.9, 0.3, len(funnel_levels)))

bars = ax4.barh(y_pos, funnel_values, color=colors_funnel, edgecolor='white', linewidth=1)
ax4.set_yticks(y_pos)
ax4.set_yticklabels(funnel_labels, fontsize=9)
ax4.set_xlabel('销售额 (元)')
ax4.set_title('销售漏斗：区域→产品→销售员', fontsize=12, fontweight='bold')
ax4.invert_yaxis()

# 添加数值标签
for i, (bar, value) in enumerate(zip(bars, funnel_values)):
    width = bar.get_width()
    ax4.text(width + 1000, bar.get_y() + bar.get_height()/2, 
             f'¥{value:,.0f}', ha='left', va='center', fontsize=8)

plt.tight_layout()
plt.savefig('sales_analysis_report.png', dpi=150, bbox_inches='tight', facecolor='white')
print("\n✅ 图表已保存为: sales_analysis_report.png")

# 7. 业务洞察总结
print("\n" + "=" * 80)
print("【7. 业务洞察总结】")
print("=" * 80)

# 计算关键指标
total_revenue = df['销售额'].sum()
avg_monthly_growth = ((monthly_sales['月度销售额'].iloc[-1] - monthly_sales['月度销售额'].iloc[0]) 
                      / monthly_sales['月度销售额'].iloc[0] * 100)
top_region = region_sales.iloc[0]['客户区域']
top_region_pct = region_sales.iloc[0]['占比']

print(f"""
📊 关键指标:
  • 总销售额: ¥{total_revenue:,.2f}
  • 总订单数: {len(df)} 笔
  • 平均订单金额: ¥{df['销售额'].mean():,.2f}
  • 月度增长率: {avg_monthly_growth:.2f}%

🌍 区域分析:
  • 最强势区域: {top_region} (占比 {top_region_pct:.2f}%)
  • 建议: 加大在弱势区域的营销投入，平衡区域发展

👥 人员分析:
  • Top 3 销售员贡献度合计: {top3['贡献度(%)'].sum():.2f}%
  • 建议: 总结 Top 销售员经验，开展内部培训提升整体团队业绩

📈 趋势分析:
  • 月度销售额呈现 {'上升' if monthly_sales['月度销售额'].iloc[-1] > monthly_sales['月度销售额'].iloc[0] else '波动/下降'} 趋势
  • 建议: {'保持现有策略，继续扩大市场份额' if monthly_sales['月度销售额'].iloc[-1] > monthly_sales['月度销售额'].iloc[0] else '需要调整销售策略，刺激业绩增长'}
""")

print("\n" + "=" * 80)
print("分析完成！")
print("=" * 80)