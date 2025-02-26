import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# Load the data
df = pd.read_csv("point_plot_data.csv")  # Replace with actual file

# Set figure size
plt.figure(figsize=(10, 6))

# Create the point plot
sns.pointplot(data=df, x="Parameter", y="Total HP Owners", hue="Parameter value", dodge=True, markers="o", capsize=0.1, linestyles="")

# Customize labels
plt.title("Impact of Different Parameters on Total HP Owners", fontsize=22)
plt.xlabel("Parameter Value", fontsize=16, fontweight="bold")
plt.ylabel("% of HP Owners in Total Population", fontsize=16, fontweight="bold")
plt.xticks(fontsize=16)
plt.yticks(fontsize=16)

# Show plot
plt.legend(title="Parameter Value", title_fontsize=16, fontsize=14)
plt.show()
