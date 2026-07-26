import pandas as pd

file_name = 'Ford_Revised_Dealership_Workbook.xlsx'

print("Initializing Inventory Health Analyzer...\n")

try:
    # 1. Load the two sheets we care about for this analysis
    ytd_sales = pd.read_excel(file_name, sheet_name='2026_YTD_Summary')
    inventory = pd.read_excel(file_name, sheet_name='Current_Inventory')

    # 2. Reshape the inventory data from 'wide' to 'long' using melt()
    # This turns the model columns into a single 'Model' column to match our sales data
    inv_long = pd.melt(inventory,
                       id_vars=['Location'],
                       var_name='Model',
                       value_name='Current_Stock')

    # 3. Merge the sales and inventory data together
    # We join them where BOTH the Location and Model match
    merged_data = pd.merge(ytd_sales, inv_long, on=['Location', 'Model'])

    # 4. Do the Business Math
    # Calculate average monthly sales (Jan-Jun is 6 months)
    merged_data['Avg_Monthly_Sales'] = merged_data['Jan_Jun_Sales'] / 6

    # Calculate Months of Supply (How long until they run out?)
    # We use a tiny number (0.001) to prevent dividing by zero if sales were 0
    merged_data['Months_of_Supply'] = merged_data['Current_Stock'] / (merged_data['Avg_Monthly_Sales'] + 0.001)

    # 5. Generate the Actionable Report for the Boss
    print("================ EXECUTIVE ACTION REPORT ================\n")

    # Find Understocked (Less than 1 month supply)
    understocked = merged_data[merged_data['Months_of_Supply'] < 1.0]
    print("URGENT: UNDERSTOCKED (Order more immediately)")
    if not understocked.empty:
        for index, row in understocked.iterrows():
            print(
                f"- {row['Location']}: {row['Model']} (Only {row['Current_Stock']} in stock, selling {row['Avg_Monthly_Sales']:.1f}/month)")
    else:
        print("- No understocked vehicles detected.")

    print("\n---------------------------------------------------------\n")

    # Find Overstocked (More than 3 months supply)
    overstocked = merged_data[merged_data['Months_of_Supply'] > 3.0]
    print("WARNING: OVERSTOCKED (Offer discounts/incentives)")
    if not overstocked.empty:
        for index, row in overstocked.iterrows():
            print(
                f"- {row['Location']}: {row['Model']} ({row['Current_Stock']} sitting on lot, only selling {row['Avg_Monthly_Sales']:.1f}/month)")
    else:
        print("- No overstocked vehicles detected.")

    print("\n=========================================================")

    # Bonus: Export a clean CSV for the boss to email around
    merged_data.to_csv('Inventory_Health_Report.csv', index=False)
    print("\nSuccess: Full data exported to 'Inventory_Health_Report.csv'")

except Exception as e:
    print(f"Error analyzing data: {e}")