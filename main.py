import pikepdf
import os
import sys

# ================= USER CONFIGURATION =================
# Update these once, and use this script for every future payslip.
CONFIG = {
    "pdf_path": "Payslip.pdf",       # Name of the file to open
    
    # Static Details
    "birth_year": "2001",            # YYYY
    "birth_date": "1903",            # DDMM (19th March)
    
    # Variable Details (Add likely variations)
    "bank_accounts": ["4544", "0", "1234"],  # Real Acct, '0' bug, Default
    "pan_last_4": "1234",            # Update if your company uses PAN
    "emp_id_last_4": "0000"          # Update if your company uses Emp ID
}

def generate_password_candidates(conf):
    """Generates a prioritized list of likely passwords."""
    candidates = []
    
    # Common separators used in India
    separators = ["@", "", "-"] 
    
    # 1. THE "BANK" STRATEGY (Most common for you)
    # Tries: 4544@1903@2001, 0@1903@2001, 454419032001
    for acct in conf["bank_accounts"]:
        for sep in separators:
            # Format: Bank + Sep + DDMM + Sep + YYYY
            candidates.append(f"{acct}{sep}{conf['birth_date']}{sep}{conf['birth_year']}")
            
            # Format: Bank + Sep + MMYY (The "July 2010" example logic)
            # Calculate MMYY from DDMM (assuming current year joining for MMYY context)
            mmyy = f"{conf['birth_date'][2:]}25" # e.g., 0325
            candidates.append(f"{acct}{sep}{mmyy}{sep}{conf['birth_year']}")

    # 2. THE "PAN/ID" STRATEGY (Fallbacks)
    # Tries: PAN@DDMMYYYY, EMPID@DDMMYYYY
    full_dob = conf['birth_date'] + conf['birth_year'] # 19032001
    candidates.append(f"{conf['pan_last_4']}@{full_dob}")
    candidates.append(f"{conf['emp_id_last_4']}@{full_dob}")
    
    return candidates

def unlock_pdf():
    pdf_file = CONFIG["pdf_path"]
    
    if not os.path.exists(pdf_file):
        print(f"Error: File '{pdf_file}' not found.")
        return

    print(f"Attempting to unlock: {pdf_file}...")
    passwords = generate_password_candidates(CONFIG)
    
    for pwd in passwords:
        try:
            # Attempt to open
            with pikepdf.open(pdf_file, password=pwd) as pdf:
                print(f"\n[SUCCESS] Unlocked with password: '{pwd}'")
                
                # Create output filename (e.g., Payslip_Unlocked.pdf)
                output_filename = f"{os.path.splitext(pdf_file)[0]}_Unlocked.pdf"
                
                # Save without password
                pdf.save(output_filename)
                print(f"[SAVED] Clean file created: {output_filename}")
                return
        except pikepdf.PasswordError:
            continue
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return

    print("\n[FAILED] Could not unlock the PDF with standard combinations.")
    print("Double check the CONFIG values at the top of the script.")

if __name__ == "__main__":
    unlock_pdf()
