# Read Excel file
import pandas as pd

dataframe1 = pd.read_excel('book2.xlsx')
print(dataframe1)


# ----------------------------------------------------------------------------

# Export Excel file
data = {
    "Name": ["Alice", "Bob", "Charlie"],
    "Age": [25, 30, 28],
    "City": ["Kolkata", "Delhi", "Mumbai"]
}

df = pd.DataFrame(data)
df.to_excel("output.xlsx", index=False)

with pd.ExcelWriter("output_with_heading.xlsx", engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Sheet1", startrow=2, index=False)  # leave space
    worksheet = writer.sheets["Sheet1"]
    worksheet["A1"] = "Employee Information"   # custom heading