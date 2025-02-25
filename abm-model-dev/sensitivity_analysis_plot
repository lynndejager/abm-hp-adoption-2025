import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# Load CSV File
df = pd.read_csv("sensitivity_analysis_batch_1.csv")

df["Variation"] = pd.Categorical(df["Variation"], categories=[0.75, 1.25], ordered=True)

# Create Point Plot with Parameters on X-axis
plt.figure(figsize=(8, 10))
sns.pointplot(data=df, x="Parameter", y="Percentual change", hue="Variation",
              markers="o", linestyles="", dodge=True)

# Rotate x-axis labels vertically
plt.xticks(rotation=90)

plt.tight_layout()
# plt.subplots_adjust(bottom=0.6)  # Increase bottom margin
# plt.subplots_adjust(top=0.3)

# Labels & Title
# plt.xlabel("Parameter")
plt.ylabel("Percentual change in total HP owners")
plt.title("Impact of Parameter Variation on Total HP Owners")
plt.legend(title="Variation")
plt.grid(True)

# Show Plot
plt.show()
