import pandas as pd

QUASI_IDENTIFIERS = ["Age", "Gender", "ZipCode"]

def generalize_age(age: int, level: int) -> str:
    """
    Làm mờ thuộc tính Tuổi (Age) theo các cấp độ:
    Level 0: Giữ nguyên tuổi chính xác (Ví dụ: 25)
    Level 1: Gom về khoảng 10 năm 
    Level 2: Gom về khoảng 20 năm 
    Level 3: Ẩn hoàn toàn dữ liệu (*)
    """
    age = int(age)
    if level == 0: 
        return str(age)
    if level == 1:
        lower = (age // 10) * 10
        return f"{lower}-{lower + 9}"
    if level == 2:
        lower = (age // 20) * 20
        return f"{lower}-{lower + 19}"
    return "*"

def generalize_zipcode(zipcode: str, level: int) -> str:
    """
    Làm mờ thuộc tính Mã vùng (ZipCode) bằng cách ẩn các ký tự cuối:
    Level 0: Giữ nguyên mã vùng chính xác 
    Level 1: Ẩn 1 ký tự cuối -> 7000*
    Level 2: Ẩn 2 ký tự cuối -> 700**
    Level 3: Ẩn 3 ký tự cuối -> 70***
    Level 4: Ẩn hoàn toàn dữ liệu (*)
    """
    zipcode = str(zipcode)
    if level == 0: 
        return zipcode
    if level == 1: 
        return zipcode[:4] + "*"
    if level == 2: 
        return zipcode[:3] + "**"
    if level == 3: 
        return zipcode[:2] + "***"
    return "*"

def generalize_gender(gender: str, level: int) -> str:
    """
    Làm mờ thuộc tính Giới tính (Gender):
    Level <= 2: Giữ nguyên trạng (Male / Female)
    Level 3: Ẩn hoàn toàn dữ liệu (*)
    """
    if level <= 2: 
        return gender
    return "*"

def apply_generalization(df: pd.DataFrame, age_level: int, zip_level: int, gender_level: int) -> pd.DataFrame:
   
    generalized_df = df.copy()
    for col in ["PatientID", "Name"]:
        if col in generalized_df.columns:
            generalized_df = generalized_df.drop(columns=[col])
    generalized_df["Age"] = generalized_df["Age"].apply(lambda x: generalize_age(x, age_level))
    generalized_df["ZipCode"] = generalized_df["ZipCode"].apply(lambda x: generalize_zipcode(x, zip_level))
    generalized_df["Gender"] = generalized_df["Gender"].apply(lambda x: generalize_gender(x, gender_level))
    return generalized_df

def get_all_strategies():
   
    return [
        {"age_level": 0, "zip_level": 0, "gender_level": 0},
        {"age_level": 1, "zip_level": 1, "gender_level": 0},
        {"age_level": 1, "zip_level": 2, "gender_level": 0},
        {"age_level": 2, "zip_level": 2, "gender_level": 0},
        {"age_level": 2, "zip_level": 3, "gender_level": 0},
        {"age_level": 3, "zip_level": 4, "gender_level": 3},
    ]