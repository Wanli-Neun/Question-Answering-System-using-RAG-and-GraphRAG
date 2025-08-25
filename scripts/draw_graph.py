import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Đọc dữ liệu từ file CSV
df = pd.read_csv('data/evaluation_results.csv')

# Tính giá trị trung bình cho từng chỉ số của mỗi model
avg_metrics = df.groupby('Model')[['Precision', 'Recall', 'F1', 'SBERT_Cosine']].mean()

# Vẽ biểu đồ
fig, axes = plt.subplots(4, 1, figsize=(10, 20))  # Chỉnh lại thành 4 dòng, mỗi dòng 1 biểu đồ

# Precision
sns.barplot(x=avg_metrics['Precision'], y=avg_metrics.index, ax=axes[0], palette='Blues', hue=None)
axes[0].set_title('Average Precision')
for p in axes[0].patches:
    axes[0].annotate(f'{p.get_width():.4f}', (p.get_width(), p.get_y() + p.get_height() / 2.),
                     xytext=(3, 0), textcoords='offset points', ha='left', va='center')

# Recall
sns.barplot(x=avg_metrics['Recall'], y=avg_metrics.index, ax=axes[1], palette='Greens', hue=None)
axes[1].set_title('Average Recall')
for p in axes[1].patches:
    axes[1].annotate(f'{p.get_width():.4f}', (p.get_width(), p.get_y() + p.get_height() / 2.),
                     xytext=(3, 0), textcoords='offset points', ha='left', va='center')

# F1 Score
sns.barplot(x=avg_metrics['F1'], y=avg_metrics.index, ax=axes[2], palette='Reds', hue=None)
axes[2].set_title('Average F1 Score')
for p in axes[2].patches:
    axes[2].annotate(f'{p.get_width():.4f}', (p.get_width(), p.get_y() + p.get_height() / 2.),
                     xytext=(3, 0), textcoords='offset points', ha='left', va='center')

# SBERT Cosine
sns.barplot(x=avg_metrics['SBERT_Cosine'], y=avg_metrics.index, ax=axes[3], palette='Oranges', hue=None)
axes[3].set_title('Average SBERT Cosine')
for p in axes[3].patches:
    axes[3].annotate(f'{p.get_width():.4f}', (p.get_width(), p.get_y() + p.get_height() / 2.),
                     xytext=(3, 0), textcoords='offset points', ha='left', va='center')

# Điều chỉnh khoảng cách giữa các biểu đồ
plt.subplots_adjust(hspace=0.8)

# Lưu biểu đồ dưới dạng file ảnh
plt.savefig('evaluation_results.png', dpi=300, bbox_inches='tight')

# Hiển thị biểu đồ
plt.tight_layout()
plt.show()


