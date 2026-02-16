import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog
import os

def process_reconciliation():
    # 1. File Upload Window එක Open කිරීම (Graphical User Interface)
    print("Opening file selector...")
    root = tk.Tk()
    root.withdraw() # ප්‍රධාන Window එක සඟවන්න (අපිට ඕනේ File Dialog එක විතරයි)

    # File එක තෝරාගැනීමට අසයි
    file_path = filedialog.askopenfilename(
        title="Select the Daily Transaction CSV File",
        filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
    )

    # File එකක් තෝරාගෙන නැත්නම් නවතින්න
    if not file_path:
        print("No file selected. Operation cancelled.")
        return

    print(f"Processing file: {file_path}")

    try:
        # 2. CSV ෆයිල් එක කියවීම
        df = pd.read_csv(file_path)

        # 3. Data Extraction Logic එක
        def extract_lease_account(text):
            if not isinstance(text, str):
                return None
            # 1 හෝ 2 න් පටන් ගන්න ඉලක්කම් 12 සොයන රටාව
            match = re.search(r'([12]\d{11})', text)
            if match:
                return match.group(1)
            return None

        # Lease Account වෙන් කර ගැනීම
        if 'tran_particular' in df.columns:
            df['Lease_Account'] = df['tran_particular'].apply(extract_lease_account)
        else:
            print("Error: 'tran_particular' column not found in the CSV!")
            return

        # Lease Account Code සහ Index සැකසීම
        df['Lease_Account_Code'] = df['Lease_Account'].apply(lambda x: f"A{x}" if x else None)
        
        # Index අලුතින් 1 සිට පටන් ගන්නා ලෙස සැකසීම
        df.reset_index(drop=True, inplace=True)
        df['Index'] = df.index + 1

        # 4. Column පිළිවෙලට සැකසීම
        desired_columns = [
            'Index', 'foracid', 'tran_date', 'value_date', 'tran_amt', 
            'part_tran_type', 'tran_particular', 'entry_user_id', 'tran_id', 
            'Lease_Account', 'Lease_Account_Code'
        ]

        # CSV එකේ ඇති Column පමණක් තෝරා ගැනීම (Error වළක්වා ගැනීමට)
        available_cols = [col for col in desired_columns if col in df.columns]
        df_final = df[available_cols]

        # 5. Output File එක Save කිරීම
        # මුල් ෆයිල් එක තිබ්බ තැනම 'Processed_' නමින් Save වේ
        folder_path = os.path.dirname(file_path)
        original_filename = os.path.basename(file_path)
        output_file = os.path.join(folder_path, f'Processed_{original_filename}')
        
        df_final.to_csv(output_file, index=False)
        print("------------------------------------------------------")
        print(f"Success! \nNew file saved at: {output_file}")
        print("------------------------------------------------------")

    except Exception as e:
        print(f"An error occurred: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    process_reconciliation()
