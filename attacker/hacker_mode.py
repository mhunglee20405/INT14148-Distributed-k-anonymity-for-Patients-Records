import requests
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "output" / "anonymized_result.csv"

def test_attack_1_network_sniffing():
    print("[Attack 1]  Tấn công nghe lén API tìm kiếm chiến lược...")
    try:
        res = requests.post("http://127.0.0.1:5001/summary-statistics", json={"age_level": 1, "zip_level": 1, "gender_level": 0})
        data = res.json().get("group_counts", [])
        has_disease = any("Disease" in record for record in data)
        if not has_disease and len(data) > 0:
            print("-> KẾT QUẢ: ATTACK BLOCKED! Hacker chỉ thấy tần suất nhóm, thông tin bệnh lý được bảo vệ tại chỗ.")
        else:
            print("-> KẾT QUẢ: NGUY HIỂM! Dữ liệu thô bị rò rỉ.")
    except Exception as e:
        print(f"-> Lỗi kết nối: {e}")

def test_attack_2_published_linkage():
    print("\n[Attack 2]  Tấn công liên kết danh tính trên File kết quả công khai...")
    if not OUTPUT_FILE.exists():
        print("-> File kết quả chưa được xuất, hãy chạy coordinator trước.")
        return
    df = pd.read_csv(OUTPUT_FILE)
    target_group = df[(df["Age"] == "20-29") & (df["Gender"] == "Male") & (df["ZipCode"] == "7000*")]
    if len(target_group) == 0:
        sample = df.iloc[0]
        target_group = df[(df["Age"] == sample["Age"]) & (df["Gender"] == sample["Gender"]) & (df["ZipCode"] == sample["ZipCode"])]

    distinct_diseases = target_group["Disease"].nunique()
    print(f"-> Số người có đặc điểm giống mục tiêu tìm thấy: {len(target_group)} người.")
    print(f"-> Số lượng bệnh lý khác nhau trong nhóm này: {distinct_diseases} bệnh.")
    if len(target_group) >= 5:
        print("-> KẾT QUẢ: ATTACK BLOCKED BY K-ANONYMITY! Hacker không thể chỉ đích danh bệnh.")
    else:
        print("-> KẾT QUẢ: THẤT BẠI.")

if __name__ == "__main__":
    print("=" * 70)
    print("MÔ PHỎNG TẤN CÔNG BẢO MẬT (HACKER MODE) ")
    print("=" * 70)
    test_attack_1_network_sniffing()
    test_attack_2_published_linkage()
  