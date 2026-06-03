import pandas as pd

def calculate_information_loss(original_df: pd.DataFrame, anonymized_df: pd.DataFrame) -> dict:
    total_loss = 0.0
    n_records = len(original_df)
    
    max_age = pd.to_numeric(original_df["Age"]).max()
    min_age = pd.to_numeric(original_df["Age"]).min()
    age_range = max_age - min_age if max_age != min_age else 100.0

    for i in range(n_records):
        age_val = str(anonymized_df["Age"].iloc[i])
        if "-" in age_val:
            low, high = map(int, age_val.split("-"))
            age_loss = (high - low) / age_range
        elif age_val == "*":
            age_loss = 1.0
        else:
            age_loss = 0.0
            
        zip_val = str(anonymized_df["ZipCode"].iloc[i])
        star_count = zip_val.count("*")
        zip_loss = star_count / len(zip_val) if len(zip_val) > 0 else 0.0
        
        gender_loss = 1.0 if str(anonymized_df["Gender"].iloc[i]) == "*" else 0.0
        total_loss += (age_loss + zip_loss + gender_loss) / 3.0

    loss_ratio = total_loss / n_records if n_records > 0 else 0.0
    return {
        "total_records": int(n_records),
        "information_loss_ratio": round(loss_ratio, 4)
    }