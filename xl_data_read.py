import pandas as pd

def read_excel_in_batches(file_path, desired_rows=None, batch_size=50):

    try:
        df = pd.read_excel(file_path)
        print(f"Read Excel file: {len(df)} rows")
        
        if desired_rows:
            df = df.head(desired_rows)
            print(f"Limited to {desired_rows} rows")
        
        total_rows = len(df)

        for start_idx in range(0, total_rows, batch_size):
            end_idx = min(start_idx + batch_size, total_rows)
            batch_df = df.iloc[start_idx:end_idx]
            
            batch_data = []
            for _, row in batch_df.iterrows():
                ticket_no = row.get('TicketNo', '')
                subject = str(row.get('Subject', ''))
                forward_message = str(row.get('ForwardMessage', ''))
                
                merged_message = f"{subject}. {forward_message}".replace('nan', '').strip()
                
                batch_data.append((ticket_no, merged_message))

            yield batch_data
            
    except Exception as e:
        print(f"Error reading Excel file: {e}")



# Example usage
# if __name__ == "__main__":
#     excel_file = "Ticket_Data_2025_08_27.xlsx"  # Your Excel file path
    
#     for batch in read_excel_in_batches(excel_file, desired_rows=1000, batch_size=1000):
#         for ticket_no, message in batch:
#             print(f"Ticket: {ticket_no}")
#             print(f"Message: {message}")
#             print("-" * 40)